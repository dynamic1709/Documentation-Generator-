import re
import json
import os
import requests
from typing import List, Optional
from dotenv import load_dotenv

load_dotenv()  # Load .env file into os.environ

from repodocgen.backend import github as gh
from repodocgen.backend import processor
from repodocgen.ai import ai_runner


def find_api_spec_in_files(files: List[dict]) -> Optional[dict]:
    keys = ['openapi.yaml', 'openapi.yml', 'openapi.json', 'swagger.json', 'swagger.yaml', 'api.yaml', 'api.yml']
    for f in files:
        name = f.get('path','').lower()
        if any(name.endswith(k) for k in keys):
            return {'path': f.get('path'), 'content': f.get('content')}
    return None


def fetch_api_spec_from_url(url: str) -> Optional[dict]:
    try:
        r = requests.get(url, timeout=20)
        r.raise_for_status()
        # try to guess format
        text = r.text
        return {'path': url, 'content': text}
    except Exception:
        return None


def extract_code_overview(files: List[dict], top_n: int = 10) -> str:
    snippets = []
    for f in files[:top_n]:
        path = f.get('path')
        content = f.get('content','')
        # take leading comments and first 80 lines
        lines = content.splitlines()
        lead = []
        for ln in lines[:80]:
            s = ln.strip()
            if s.startswith('#') or s.startswith('//') or s.startswith('/*') or s.startswith('<!--') or s.startswith('*'):
                lead.append(ln)
        snippet = '\n'.join(lead[:40])
        snippets.append(f"File: {path}\nComments:\n{snippet}\n---\n")
    return '\n'.join(snippets)


def build_prompt(repo_meta: dict, files: List[dict], api_spec: Optional[dict]=None) -> str:
    header = f"Repository: {repo_meta.get('owner')}/{repo_meta.get('repo')}\nBranch: {repo_meta.get('defaultBranch','main')}\nURL: {repo_meta.get('repoUrl')}\n\n"
    overview = extract_code_overview(files, top_n=20)
    instructions = (
        "You are a precise technical writer. Produce a concise, highly accurate Markdown documentation for the project and its API. "
        "Focus on correctness, list concrete examples, include: Project Overview, Problem Statement, Features, Tech Stack, Installation, Usage Examples, API Endpoints (derived from spec), Folder Structure, Key Code Explanations, and Possible Improvements. "
        "Avoid hallucination: if information is not present, say 'Not determinable from source' rather than inventing details. Keep length to ~800-1500 words."
    )
    prompt = header + instructions + '\n\n'
    if api_spec:
        prompt += f"API Spec ({api_spec.get('path')}):\n{(api_spec.get('content') or '')[:16000]}\n\n"
    prompt += "Code Context:\n" + overview
    return prompt


def run_agent_for_repo(repo_url: str) -> str:
    repo = gh.fetch_repo_files(repo_url)
    api_spec = find_api_spec_in_files(repo.get('files', []))
    prompt = build_prompt(repo.get('meta', {}), repo.get('files', []), api_spec)
    # call AI runner to generate
    gen = ai_runner.generate(prompt, repo.get('meta', {}))
    if isinstance(gen, dict):
        doc = gen.get('result') or gen.get('text') or json.dumps(gen)
    else:
        doc = gen
    # summarize / compress
    summ = ai_runner.summarize(doc)
    if isinstance(summ, dict):
        summary = summ.get('result') or summ.get('summary') or str(summ)
    else:
        summary = summ
    return summary


def run_agent_for_api_spec_url(spec_url: str, meta: Optional[dict]=None) -> str:
    api = fetch_api_spec_from_url(spec_url)
    files = []
    meta = meta or {'owner':'', 'repo': spec_url, 'defaultBranch':'', 'repoUrl': spec_url}
    prompt = build_prompt(meta, files, api)
    gen = ai_runner.generate(prompt, meta)
    doc = gen.get('result') if isinstance(gen, dict) else gen
    summ = ai_runner.summarize(doc)
    if isinstance(summ, dict):
        return summ.get('result') or summ.get('summary') or str(summ)
    return summ


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--repo', help='GitHub repo URL')
    p.add_argument('--spec', help='API spec URL (raw)')
    args = p.parse_args()
    if args.repo:
        out = run_agent_for_repo(args.repo)
        print(out)
    elif args.spec:
        out = run_agent_for_api_spec_url(args.spec)
        print(out)
    else:
        print('Specify --repo or --spec')
