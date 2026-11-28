#!/usr/bin/env python3
"""Write the scratch index (output/hesper_hive/CP/index) into the scratch worktree output/hesper_hive/CP/tree.

Like `git checkout-index -a` into a fresh folder, but a large unchanged asset file (assets_dev, assets_cooked,
level_generation; not the language templates, which l10n.py writes) is hard-linked from the working tree when its
working copy holds exactly the index's blob, so the check tree costs little disk. Code, tests, tools and every file
whose working copy differs are written from the blob (git checkout-index). The working tree is only read.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path('/home/pjasicek/github/OpenYAMM')
CP = REPO / 'output/hesper_hive/CP'
TREE = CP / 'tree'
LINK_ROOTS = ('assets_dev/', 'assets_cooked/', 'level_generation/')
NO_LINK = ('assets_dev/languages/',)


def git(*args, env=None, input=None):
    e = dict(os.environ)
    if env:
        e.update(env)
    return subprocess.run(['git', '-C', str(REPO), *args], env=e, input=input, check=True,
                          capture_output=True).stdout


def main():
    env = {'GIT_INDEX_FILE': str(CP / 'index')}
    if TREE.exists():
        # only our own check tree
        assert str(TREE).startswith(str(CP)) and TREE.name == 'tree'
        shutil.rmtree(TREE / 'src') if (TREE / 'src').exists() else None
    src = TREE / 'src'
    src.mkdir(parents=True)
    entries = git('ls-files', '-s', '-z', env=env).decode('utf-8', 'surrogateescape').split('\0')
    head_changed = set(git('diff', '--name-only', '-z', 'HEAD').decode('utf-8', 'surrogateescape').split('\0'))
    untracked = set(git('ls-files', '-o', '-z', '--exclude-standard').decode('utf-8', 'surrogateescape').split('\0'))
    head_blobs = {}
    for line in git('ls-tree', '-r', '-z', 'HEAD').decode('utf-8', 'surrogateescape').split('\0'):
        if line:
            meta, path = line.split('\t', 1)
            head_blobs[path] = meta.split()[2]
    to_link, to_write = [], []
    for e in entries:
        if not e:
            continue
        meta, path = e.split('\t', 1)
        mode, sha, _ = meta.split()
        if mode == '160000':
            (src / path).mkdir(parents=True, exist_ok=True)
            continue
        linkable = path.startswith(LINK_ROOTS) and not path.startswith(NO_LINK) and mode != '120000'
        same = False
        if linkable:
            if path not in head_changed and path not in untracked and head_blobs.get(path) == sha:
                same = True
            elif path in untracked or path in head_changed:
                # a whole file the split took from the working tree: same blob?
                wp = REPO / path
                if wp.is_file() and not wp.is_symlink():
                    same = None  # hashed in one batch below
        if same is None:
            to_link.append((path, sha, True))
        elif same:
            to_link.append((path, sha, False))
        else:
            to_write.append(path)
    # large untracked candidates: hash them in one batch
    check = [p for p, _, verify in to_link if verify]
    if check:
        out = git('hash-object', '--stdin-paths', input=('\n'.join(check) + '\n').encode('utf-8', 'surrogateescape'))
        hashed = dict(zip(check, out.decode().split()))
    else:
        hashed = {}
    linked = 0
    for path, sha, verify in to_link:
        if verify and hashed.get(path) != sha:
            to_write.append(path)
            continue
        dst = src / path
        dst.parent.mkdir(parents=True, exist_ok=True)
        os.link(REPO / path, dst)
        linked += 1
    git('checkout-index', '-z', '--stdin', f'--prefix={src}/', env=env,
        input=('\0'.join(to_write) + '\0').encode('utf-8', 'surrogateescape'))
    print(f'linked {linked}, written {len(to_write)} into {src}')


if __name__ == '__main__':
    main()
