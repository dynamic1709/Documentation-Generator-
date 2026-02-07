import re


def take_top_lines(text, n=300):
    lines = re.split(r'\r?\n', text)
    return '\n'.join(lines[:n])


def detect_language(path):
    p = path.lower()
    if p.endswith('.py'):
        return 'Python'
    if p.endswith('.js'):
        return 'JavaScript'
    if p.endswith('.ts'):
        return 'TypeScript'
    if p.endswith('.java'):
        return 'Java'
    if p.endswith('.c') or p.endswith('.cpp') or p.endswith('.h'):
        return 'C/C++'
    if p.endswith('.html'):
        return 'HTML'
    if p.endswith('.css'):
        return 'CSS'
    if p.endswith('.md'):
        return 'Markdown'
    return 'Text'


def extract_comments_sample(content):
    lines = re.split(r'\r?\n', content)
    sample = []
    for i, l in enumerate(lines[:200]):
        s = l.strip()
        if s.startswith('#') or s.startswith('//') or s.startswith('/*') or s.startswith('*') or s.startswith('<!--'):
            sample.append(lines[i])
        if len(sample) >= 20:
            break
    return '\n'.join(sample)


def prepare_prompt(repo):
    meta = repo.get('meta', {})
    header = f"Repository: {meta.get('owner','')}/{meta.get('repo','')}\nBranch: {meta.get('defaultBranch','main')}\nURL: {meta.get('repoUrl','')}\n\n"
    body = ''
    for f in repo.get('files', []):
        lang = detect_language(f.get('path',''))
        snippet = take_top_lines(f.get('content',''), 120)
        comments = extract_comments_sample(f.get('content','')) or '[no comments]'
        body += f"File: {f.get('path')}\nLanguage: {lang}\nComments:\n{comments}\n---\nCode snippet:\n{snippet}\n\n"

    instructions = ("You are a technical writer. Given the repository context and code snippets, generate a concise Markdown documentation "
                    "suitable for a student internship submission. Include: project overview, problem statement, features, tech stack, high-level folder structure explanation, "
                    "installation steps (if detectable), usage, and future enhancements. Keep it concise (800-1200 words) and academic in tone.")

    return header + instructions + '\n\n' + body


if __name__ == '__main__':
    print('processor module')
