#!/usr/bin/env python3
import os
import sys
import json
import requests
from dotenv import load_dotenv

load_dotenv()  # Load .env file into os.environ

def call_api(url, api_key, payload):
    headers = {'Content-Type': 'application/json'}
    # Gemini API expects the key as a query parameter, not in headers
    if api_key:
        url = url + f'?key={api_key}'
    r = requests.post(url, json=payload, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json()

def generate(prompt, repo_meta):
    url = os.environ.get('GEMINI_API_URL')
    key = os.environ.get('GEMINI_API_KEY')
    if not url or not key:
        # mocked fallback
        return {
            'result': f"# {repo_meta.get('repo','repo')}\n\n**Auto-generated (mock Python)**\n\nThis is a mocked documentation because GEMINI_API_KEY or GEMINI_API_URL is not set.\n\nPrompt excerpt:\n\n{prompt[:400]}..."
        }
    # Gemini API expects contents array with text parts
    payload = {
        'contents': [
            {
                'parts': [
                    {'text': prompt}
                ]
            }
        ]
    }
    return call_api(url, key, payload)

def summarize(text):
    url = os.environ.get('SCALE_DOWN_API_URL')
    key = os.environ.get('SCALE_DOWN_API_KEY')
    if not url or not key:
        return {'result': text}
    payload = {'text': text, 'max_words': 900}
    return call_api(url, key, payload)

def main():
    try:
        raw = sys.stdin.read()
        data = json.loads(raw)
        action = data.get('action')
        if action == 'generate':
            prompt = data.get('prompt','')
            repo_meta = data.get('repoMeta', {})
            out = generate(prompt, repo_meta)
        elif action == 'summarize':
            text = data.get('text','')
            out = summarize(text)
        else:
            out = {'error': 'unknown action'}
    except Exception as e:
        out = {'error': str(e)}
    sys.stdout.write(json.dumps(out))

if __name__ == '__main__':
    main()
