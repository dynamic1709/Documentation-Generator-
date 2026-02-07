"""Simple script to POST a repository URL to the local backend and print the generated markdown."""
import os
import sys
import json
import requests

def main():
    url = os.environ.get('API_URL', 'http://localhost:8000/generate')
    if len(sys.argv) < 2:
        print('Usage: python scripts/request_sample.py <github_repo_url>')
        sys.exit(1)
    repo = sys.argv[1]
    resp = requests.post(url, json={'repoUrl': repo}, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    print('\n--- Generated Markdown ---\n')
    print(data.get('markdown') or data)

if __name__ == '__main__':
    main()
