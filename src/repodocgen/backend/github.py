import re
import os
import requests
from dotenv import load_dotenv

load_dotenv()  # Load .env file into os.environ

def parse_repo_url(url):
    http_match = re.search(r'github\.com/(.+?)/(.+?)(?:\.git|$|/)', url, re.IGNORECASE)
    if http_match:
        return http_match.group(1), http_match.group(2)
    ssh_match = re.search(r'git@github\.com:(.+?)/(.+?)\.git', url)
    if ssh_match:
        return ssh_match.group(1), ssh_match.group(2)
    raise ValueError('Invalid GitHub repo URL')


def api_get(path, token=None):
    headers = {'User-Agent': 'repodocgen'}
    if token:
        headers['Authorization'] = f'token {token}'
    url = f'https://api.github.com{path}'
    r = requests.get(url, headers=headers, timeout=15)
    r.raise_for_status()
    return r.json()


def fetch_repo_files(repo_url):
    token = os.environ.get('GITHUB_TOKEN')
    owner, repo = parse_repo_url(repo_url)

    repo_info = api_get(f'/repos/{owner}/{repo}', token)
    default_branch = repo_info.get('default_branch', 'main')

    branch = api_get(f'/repos/{owner}/{repo}/branches/{default_branch}', token)
    tree_sha = branch['commit']['commit']['tree']['sha']

    tree = api_get(f'/repos/{owner}/{repo}/git/trees/{tree_sha}?recursive=1', token)

    exts = ['.js', '.ts', '.py', '.java', '.c', '.cpp', '.h', '.html', '.css', '.md', '.json']
    files = []
    for item in tree.get('tree', []):
        if item.get('type') != 'blob':
            continue
        path = item.get('path','')
        lower = path.lower()
        if any(lower.endswith(e) for e in exts):
            files.append({'path': path, 'size': item.get('size', 0)})

    max_files = 40
    max_bytes = 200 * 1024
    selected = files[:max_files]
    contents = []
    bytes_count = 0
    for f in selected:
        if bytes_count >= max_bytes:
            break
        raw_url = f'https://raw.githubusercontent.com/{owner}/{repo}/{default_branch}/{f["path"]}'
        try:
            r = requests.get(raw_url, timeout=15)
            if not r.ok:
                continue
            text = r.text
            bytes_count += len(text.encode('utf8'))
            contents.append({'path': f['path'], 'content': text})
        except Exception:
            continue

    return {'meta': {'owner': owner, 'repo': repo, 'defaultBranch': default_branch, 'repoUrl': repo_url}, 'files': contents}
