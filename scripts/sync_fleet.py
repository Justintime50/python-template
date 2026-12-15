"""Open one draft PR per repo to sync it with the latest python-template via 'copier update'.

Runs as a dry run (prints the diff only) unless '--apply' is passed.
"""

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path


OWNER = 'Justintime50'
EXCLUDED_REPOS = {'python-template', 'obsidian-easypost'}
ANSWERS_FILE = '.copier-answers.yml'
TEMPLATE_URL = f'https://github.com/{OWNER}/python-template'


def run(*command, cwd=None):
    return subprocess.run(command, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def list_repos():
    """Lists the active (not archived), non-fork Python repos."""
    output = run(
        'gh', 'repo', 'list', OWNER, '--no-archived', '--source', '--language', 'python',
        '--limit', '200', '--json', 'name', '--jq', '.[].name',
    )  # fmt: skip
    return sorted(set(output.splitlines()) - EXCLUDED_REPOS)


def sync_repo(repo, branch, apply):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / repo
        run('gh', 'repo', 'clone', f'{OWNER}/{repo}', str(path))
        if not (path / ANSWERS_FILE).exists():
            print(f'{repo}: skipped, no {ANSWERS_FILE} (adopt the template with "copier copy" first)')
            return
        run('uvx', 'copier', 'update', '--defaults', '--conflict', 'rej', '--skip-tasks', cwd=path)
        if list(path.rglob('*.rej')):
            print(f'{repo}: skipped, the update has conflicts to resolve by hand')
            return
        if not run('git', 'status', '--porcelain', cwd=path):
            print(f'{repo}: up to date')
            return
        if not apply:
            print(f'{repo}: would open a PR with this diff\n{run("git", "diff", "HEAD", cwd=path)}')
            return
        commit = re.search(r'^_commit: (\S+)', (path / ANSWERS_FILE).read_text(), re.MULTILINE)
        version = commit.group(1) if commit else 'latest'
        message = f'chore: sync python-template {version}'
        run('git', 'checkout', '-b', branch, cwd=path)
        run('git', 'add', '--all', cwd=path)
        run('git', 'commit', '-S', '-m', message, cwd=path)
        run('git', 'push', 'origin', f'HEAD:{branch}', cwd=path)
        body = f'Syncs this repo with [python-template]({TEMPLATE_URL}) {version} via BTcopier updateBT.'.replace('BT', chr(96))
        url = run('gh', 'pr', 'create', '--draft', '--title', message, '--body', body, '--head', branch, cwd=path)
        print(f'{repo}: {url}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repos', nargs='*', help=f'Repo names under {OWNER} (defaults to all active Python repos)')
    parser.add_argument('--branch', default='python_template_sync', help='The branch to push the sync to')
    parser.add_argument('--apply', action='store_true', help='Push the branches and open the draft PRs')
    args = parser.parse_args()

    failed = False
    for repo in args.repos or list_repos():
        try:
            sync_repo(repo, args.branch, args.apply)
        except subprocess.CalledProcessError as error:
            failed = True
            print(f'{repo}: failed\n{error.stderr}', file=sys.stderr)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
