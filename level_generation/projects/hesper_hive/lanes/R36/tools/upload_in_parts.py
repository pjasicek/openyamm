#!/usr/bin/env python3
"""Push one large commit to GitHub in parts under its 2 GB push limit (lane R36, PUSH_PLAN.md).

    python3 upload_in_parts.py --repo assets_source --commit 9d3bd6fa8a --remote origin --branch main [--part-mib 1200]
        [--dry-run]

A single commit cannot be split, but the objects of a push are only those the remote lacks. This makes temporary
commits (git commit-tree on trees built in a temporary index file, never the repository's own index, never a local
branch) that hold the commit's new files in parts of about --part-mib each, pushes each to a temporary remote branch
`upload-tmp-<n>`, then pushes the real commit to --branch (only its remaining objects travel) and deletes the temporary
branches. Each temporary commit's parent is the commit's own parent, so nothing of it ever reaches a real branch.

Sizes are the objects' on-disk (compressed) sizes, which is about what a push sends. Run it with --dry-run first.
"""
import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path('/home/pjasicek/github/OpenYAMM')


def git(repo, *args, env=None, input=None):
    e = dict(os.environ)
    if env:
        e.update(env)
    r = subprocess.run(['git', '-C', str(repo), *args], env=e, input=input, capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.decode(errors='replace')[:800]}")
    return r.stdout.decode('utf-8', 'surrogateescape')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    ap.add_argument('--commit', required=True)
    ap.add_argument('--remote', default='origin')
    ap.add_argument('--branch', default='main')
    ap.add_argument('--part-mib', type=int, default=1200)
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    repo = (REPO_ROOT / args.repo).resolve()
    commit = git(repo, 'rev-parse', args.commit + '^{commit}').strip()
    parent = git(repo, 'rev-parse', commit + '^').strip()
    # the commit's new or changed blobs (path, sha, disk size), largest first
    rows = []
    for line in git(repo, 'diff-tree', '-r', '--no-renames', parent, commit).splitlines():
        meta, path = line.split('\t', 1)
        parts = meta.split()
        if parts[4] in ('A', 'M') and parts[1] != '160000':
            rows.append([path, parts[3], parts[1]])
    sizes = git(repo, 'cat-file', '--batch-check=%(objectsize:disk)',
                input=('\n'.join(r[1] for r in rows) + '\n').encode()).split()
    for r, s in zip(rows, sizes):
        r.append(int(s))
    rows.sort(key=lambda r: -r[3])
    limit = args.part_mib * 2**20
    parts, cur, cur_size = [], [], 0
    for r in rows:
        if cur and cur_size + r[3] > limit:
            parts.append(cur)
            cur, cur_size = [], 0
        cur.append(r)
        cur_size += r[3]
    if cur:
        parts.append(cur)
    total = sum(r[3] for r in rows)
    print(f'{commit[:10]}: {len(rows)} new blobs, {total / 2**20:.0f} MiB on disk, {len(parts)} part(s)')
    for i, p in enumerate(parts, 1):
        print(f'  part {i}: {len(p)} files, {sum(r[3] for r in p) / 2**20:.0f} MiB')
    if len(parts) == 1:
        print(f'one push is enough: git -C {repo} push {args.remote} {commit}:{args.branch}')
        if not args.dry_run:
            git(repo, 'push', args.remote, f'{commit}:refs/heads/{args.branch}')
        return
    temps = []
    # every part but the last goes up on a temporary commit; the last travels with the real commit
    for i, p in enumerate(parts[:-1], 1):
        with tempfile.TemporaryDirectory() as d:
            env = {'GIT_INDEX_FILE': str(Path(d) / 'index')}
            git(repo, 'read-tree', parent, env=env)
            git(repo, 'update-index', '--add', '--index-info', env=env,
                input=''.join(f'{mode} {sha}\t{path}\n' for path, sha, mode, _ in p).encode('utf-8', 'surrogateescape'))
            tree = git(repo, 'write-tree', env=env).strip()
        temp = git(repo, 'commit-tree', tree, '-p', parent, '-m', f'Temporary upload part {i} of {commit[:10]}').strip()
        ref = f'refs/heads/upload-tmp-{i}'
        print(f'part {i}: temporary commit {temp[:10]} -> {args.remote} {ref}')
        temps.append(ref)
        if not args.dry_run:
            git(repo, 'push', args.remote, f'{temp}:{ref}')
    print(f'real commit {commit[:10]} -> {args.remote} {args.branch}')
    if not args.dry_run:
        git(repo, 'push', args.remote, f'{commit}:refs/heads/{args.branch}')
        for ref in temps:
            git(repo, 'push', args.remote, f':{ref}')
        print('temporary branches deleted')


if __name__ == '__main__':
    main()
