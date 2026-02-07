#!/usr/bin/env python3
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from repodocgen.agent import run_agent_for_repo, run_agent_for_api_spec_url

def main():
    if len(sys.argv) < 3:
        print('Usage: run_agent.py --repo <github_url> | --spec <api_spec_url>')
        sys.exit(1)
    if sys.argv[1] == '--repo':
        repo = sys.argv[2]
        out = run_agent_for_repo(repo)
        print(out)
    elif sys.argv[1] == '--spec':
        spec = sys.argv[2]
        out = run_agent_for_api_spec_url(spec)
        print(out)
    else:
        print('Unknown option')

if __name__ == '__main__':
    main()
