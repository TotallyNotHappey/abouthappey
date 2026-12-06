"""Commit and push everything in this folder to GitHub.

Usage:
  python commit.py                       -> commit with an automatic message, then push
  python commit.py "your message here"   -> commit with your message, then push
  python commit.py --dry-run             -> show what would be committed, change nothing
  python commit.py --no-push             -> commit locally only
"""
import os
import shutil
import subprocess
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
GIT = shutil.which('git') or r'C:\Program Files\Git\cmd\git.exe'
SKIP = {'.serve.pid'}


def run(*args, check=True):
    p = subprocess.run([GIT, *args], cwd=ROOT, capture_output=True, text=True)
    if check and p.returncode:
        print((p.stdout + p.stderr).strip())
        sys.exit(p.returncode)
    return p


def main():
    if not os.path.isdir(os.path.join(ROOT, '.git')):
        sys.exit('Not a git repo: ' + ROOT)
    if not os.path.exists(GIT):
        sys.exit('git not found at ' + GIT)

    dry = '--dry-run' in sys.argv
    push = '--no-push' not in sys.argv
    msg = next((a for a in sys.argv[1:] if not a.startswith('--')), None)
    if not msg:
        msg = 'Update HappeyOS ' + datetime.now().strftime('%Y-%m-%d %H:%M')

    run('add', '-A')
    for f in sorted(SKIP):
        run('reset', '-q', '--', f, check=False)

    shown = run('status', '--short').stdout.strip()
    staged = run('diff', '--cached', '--name-only').stdout.strip()
    if not staged:
        run('reset', check=False)
        print('Nothing to commit.')
        return

    print('Files to commit:')
    print(staged)
    if shown:
        print('\nWorking tree:')
        print(shown)

    if dry:
        run('reset', check=False)
        print('\nDry run — nothing committed.')
        return

    run('commit', '-m', msg)
    print('\nCommitted: ' + msg)

    if push:
        branch = run('branch', '--show-current').stdout.strip() or 'main'
        p = run('push', '-u', 'origin', branch, check=False)
        if p.returncode:
            print('\nPush failed. Nothing was lost — the commit is local.')
            print('Resolve remote changes manually, then run:')
            print('  python commit.py "sync"')
        else:
            print('Pushed to origin/' + branch + '.')


if __name__ == '__main__':
    main()
