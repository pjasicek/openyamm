#!/usr/bin/env python3
"""Make the check checkout output/r36/tree/src hold exactly a given tree (lane R36), touching only what differs, so an
incremental build in the same build folders compiles only what the commit changed.

    python3 sync_tree.py <tree>        first run: a full checkout; later runs: the diff from the last synced tree

A file of the tree whose working-tree copy holds exactly that blob (assets, level_generation) is hard-linked from the
working tree, like lane HR's populate_tree.py; everything else is written from its blob. Every write is a new file
renamed into place, so a hard-linked file is never written through (assets_dev's files share inodes). Reads the
repository only; the index is never touched. Submodule entries become empty folders.
"""
import os
import subprocess
import sys
from pathlib import Path

REPO = Path('/home/pjasicek/github/OpenYAMM')
TREE = Path(os.environ.get('R36_TREE', str(REPO / 'output/r36/tree')))
SRC = TREE / 'src'
STATE = TREE / 'synced_tree.txt'
LINK_ROOTS = ('assets_dev/', 'assets_cooked/', 'level_generation/', 'assets/')
NO_LINK = ('assets_dev/languages/',)


def git(*args, input=None):
    return subprocess.run(['git', '-C', str(REPO), *args], input=input, check=True, capture_output=True).stdout


def entries_of(tree):
    out = {}
    for e in git('ls-tree', '-r', '-z', tree).decode('utf-8', 'surrogateescape').split('\0'):
        if e:
            meta, path = e.split('\t', 1)
            mode, _, sha = meta.split()
            out[path] = (mode, sha)
    return out


def place(path, mode, sha, worktree_sha):
    dst = SRC / path
    dst.parent.mkdir(parents=True, exist_ok=True)
    if mode == '160000':
        if dst.is_file() or dst.is_symlink():
            dst.unlink()
        dst.mkdir(exist_ok=True)
        return 'dir'
    tmp = dst.with_name(dst.name + '.r36sync')
    if tmp.exists() or tmp.is_symlink():
        tmp.unlink()
    linkable = path.startswith(LINK_ROOTS) and not path.startswith(NO_LINK) and mode == '100644'
    if linkable and worktree_sha.get(path) == sha:
        os.link(REPO / path, tmp)
        how = 'link'
    elif mode == '120000':
        os.symlink(git('cat-file', 'blob', sha).decode('utf-8', 'surrogateescape'), tmp)
        how = 'write'
    else:
        tmp.write_bytes(git('cat-file', 'blob', sha))
        if mode == '100755':
            os.chmod(tmp, 0o755)
        how = 'write'
    if dst.is_dir() and not dst.is_symlink():
        os.rmdir(dst)
    os.replace(tmp, dst)
    return how


def worktree_hashes(paths):
    """The blob ids of the working tree's copies of the linkable paths (one batch)."""
    cand = [p for p in paths if p.startswith(LINK_ROOTS) and not p.startswith(NO_LINK)
            and (REPO / p).is_file() and not (REPO / p).is_symlink()]
    if not cand:
        return {}
    out = git('hash-object', '--stdin-paths', input=('\n'.join(cand) + '\n').encode('utf-8', 'surrogateescape'))
    return dict(zip(cand, out.decode().split()))


def main():
    tree = git('rev-parse', sys.argv[1] + '^{tree}').decode().strip()
    new = entries_of(tree)
    if STATE.exists() and SRC.exists():
        old_tree = STATE.read_text().strip()
        old = entries_of(old_tree)
        changed = [p for p in new if old.get(p) != new[p]]
        removed = [p for p in old if p not in new]
    else:
        SRC.mkdir(parents=True, exist_ok=True)
        changed, removed = list(new), []
    # For the first, full checkout: unchanged assets are links when HEAD's blob is the working tree's (no hashing).
    head = entries_of('HEAD')
    dirty = set(git('diff', '--name-only', '-z', 'HEAD').decode('utf-8', 'surrogateescape').split('\0'))
    fast = {p for p in changed if head.get(p) == new[p] and p not in dirty and (REPO / p).is_file()}
    wsha = {p: new[p][1] for p in fast}
    wsha.update(worktree_hashes([p for p in changed if p not in fast]))
    counts = {'link': 0, 'write': 0, 'dir': 0, 'removed': 0}
    for p in removed:
        f = SRC / p
        if f.is_file() or f.is_symlink():
            f.unlink()
            counts['removed'] += 1
    for p in changed:
        mode, sha = new[p]
        counts[place(p, mode, sha, wsha)] += 1
    STATE.write_text(tree + '\n')
    print(f'synced {tree}: {counts}')


if __name__ == '__main__':
    main()
