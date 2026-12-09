#!/usr/bin/env python3
"""Build the 3.6 split in scratch indexes (lane R36). Never touches the real index (every git call that writes an
index sets GIT_INDEX_FILE to output/r36/index or output/r36/index_assets_source).

    python3 make_split.py [--pots DIR] [--pointer SHA] [--skip-submodule]

Reads work/attribution.tsv (tools/attribute.py), work/tags.tsv and work/hunks/hunks.json (hunk tags of the four shared
code files). For each commit of COMMITS, in order, it starts from the previous scratch tree, adds the commit's whole
files from the working tree (`git update-index --add`, `--remove` for a deleted one), the commit's version of each
shared file (HEAD + every hunk whose key is this commit's or an earlier one's, tools/hunks.py), the templates from
--pots (languages) and the gitlink (pointer), writes the tree, then checks the commit's patch the way the commit script
uses it: read-tree of the previous tree, `git apply --cached --check`, `git apply --cached`, the same tree again.

Outputs (lanes/R36/): patches/NN-key.patch (text commits up to PATCH_LIMIT), paths/NN-key.add.txt (every commit: the
paths it changes, for `git --literal-pathspecs add --pathspec-from-file`), paths/NN-key.txt (how each path is taken),
messages/NN-key.txt, split.json. The pointer commit's tree is known only once the submodule commit exists: run again
with --pointer <that commit> (the other trees do not change).
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path('/home/pjasicek/github/OpenYAMM')
R = REPO / 'level_generation/projects/hesper_hive/lanes/R36'
W = R / 'work'
OUT = REPO / 'output/r36'
sys.path.insert(0, str(R / 'tools'))
import hunks  # noqa: E402
import messages  # noqa: E402

PATCH_LIMIT = 40 * 1024 * 1024
NO_PATCH = {'xeen-world', 'hesper-world'}
COMMITS = ['engine', 'coop', 'maw-mm9', 'voice', 'mm6', 'studio', 'mm9-hall', 'engine-tex', 'xeen-tools', 'xeen-world',
           'xeen-docs', 'hesper-world', 'hesper-project', 'guides', 'languages', 'pointer']
POTS = ['engine.pot', 'hesper.pot', 'mm6.pot', 'xeen.pot']


def git(*args, env=None, input=None, repo=REPO, check=True):
    e = dict(os.environ)
    if env:
        e.update(env)
    r = subprocess.run(['git', '-C', str(repo), *args], env=e, input=input, capture_output=True)
    if check and r.returncode != 0:
        raise SystemExit(f"git {' '.join(args[:3])} failed: {r.stderr.decode(errors='replace')[:800]}")
    return r.stdout


def load_attribution():
    rows = []
    for line in open(W / 'attribution.tsv'):
        kind, path, action, reason = line.rstrip('\n').split('\t')
        rows.append((kind, path, action, reason))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pots', help='folder with the re-extracted templates (default: the working tree)')
    ap.add_argument('--pointer', help='the assets_source commit the pointer commit records')
    ap.add_argument('--skip-submodule', action='store_true')
    args = ap.parse_args()

    rows = load_attribution()
    unassigned = [p for _, p, a, _ in rows if a == 'UNASSIGNED']
    if unassigned:
        raise SystemExit(f'unassigned paths: {unassigned[:10]}')
    tags = hunks.load_tags(W / 'tags.tsv')
    allh = json.load(open(W / 'hunks/hunks.json'))
    shared = [p for _, p, a, _ in rows if a == 'hunks']
    for path in shared:
        for h in allh[path]:
            if tags.get(h['id']) not in COMMITS:
                raise SystemExit(f"hunk {h['id']} has no commit key")
    whole = {}
    for kind, path, action, _ in rows:
        if action.startswith('commit:'):
            whole.setdefault(action[len('commit:'):], []).append(path)
    for key in whole:
        if key not in COMMITS:
            raise SystemExit(f'unknown key {key}')

    OUT.mkdir(parents=True, exist_ok=True)
    for d in ('patches', 'paths', 'messages'):
        (R / d).mkdir(exist_ok=True)
        for old in (R / d).iterdir():
            old.unlink()
    index = OUT / 'index'
    env = {'GIT_INDEX_FILE': str(index)}
    if index.exists():
        index.unlink()
    git('read-tree', 'HEAD', env=env)
    head_tree = git('write-tree', env=env).decode().strip()
    prev = head_tree
    applied_keys = []
    report = []
    for n, key in enumerate(COMMITS, 1):
        name = f'{n:02d}-{key}'
        applied_keys.append(key)
        entries = []
        # 1. the shared files: HEAD + the hunks of the commits so far
        for path in shared:
            keys_here = {tags[h['id']] for h in allh[path]}
            if key not in keys_here:
                continue
            tagset = ','.join(k for k in applied_keys if k in keys_here)
            content = hunks.assemble(str(W / 'hunks/hunks.json'), str(W / 'tags.tsv'), tagset, path)
            work = (REPO / path).read_bytes().decode('utf-8', 'surrogateescape')
            sha = git('hash-object', '-w', '--stdin', '--path', path,
                      input=content.encode('utf-8', 'surrogateescape')).decode().strip()
            mode = '100755' if os.access(REPO / path, os.X_OK) else '100644'
            git('update-index', '--add', '--cacheinfo', f'{mode},{sha},{path}', env=env)
            entries.append((path, 'whole (its last hunks)' if content == work else f'hunks of {tagset}'))
        # 2. whole files from the working tree
        files = sorted(whole.get(key, []))
        if key == 'languages':
            files = []
            for pot in POTS:
                path = f'assets_dev/languages/templates/{pot}'
                src = Path(args.pots) / pot if args.pots else REPO / path
                sha = git('hash-object', '-w', str(src)).decode().strip()
                git('update-index', '--add', '--cacheinfo', f'100644,{sha},{path}', env=env)
                entries.append((path, f'from {src}'))
        if key == 'pointer':
            files = []
            if args.pointer:
                git('update-index', '--add', '--cacheinfo', f'160000,{args.pointer},assets_source', env=env)
                entries.append(('assets_source', f'gitlink {args.pointer}'))
            else:
                entries.append(('assets_source', 'PENDING: the submodule commit (run again with --pointer)'))
        present = [f for f in files if os.path.lexists(REPO / f)]
        gone = [f for f in files if not os.path.lexists(REPO / f)]
        if present:
            git('update-index', '--add', '-z', '--stdin', env=env,
                input=('\0'.join(present) + '\0').encode('utf-8', 'surrogateescape'))
            entries += [(f, 'whole') for f in present]
        if gone:
            git('update-index', '--remove', '-z', '--stdin', env=env,
                input=('\0'.join(gone) + '\0').encode('utf-8', 'surrogateescape'))
            entries += [(f, 'removed') for f in gone]
        tree = git('write-tree', env=env).decode().strip()
        # sizes
        plus = minus = binary = 0
        for line in git('diff-tree', '-r', '--numstat', prev, tree).decode('utf-8', 'surrogateescape').splitlines():
            a, b, _ = line.split('\t', 2)
            if a == '-':
                binary += 1
            else:
                plus += int(a)
                minus += int(b)
        raw = git('diff-tree', '-r', '-z', prev, tree).decode('utf-8', 'surrogateescape').split('\0')
        changed, shas = [], []
        for i in range(0, len(raw) - 1, 2):
            meta, path = raw[i], raw[i + 1]
            if not meta.startswith(':'):
                continue
            changed.append(path)
            new_sha, new_mode = meta.split()[3], meta.split()[1]
            if new_mode != '160000' and set(new_sha) != {'0'}:
                shas.append((new_sha, path))
        size, largest = 0, (0, '')
        if shas:
            out = git('cat-file', '--batch-check=%(objectsize)', input=('\n'.join(s for s, _ in shas) + '\n').encode())
            for (s, p), sz in zip(shas, out.split()):
                size += int(sz)
                largest = max(largest, (int(sz), p))
        with open(R / 'paths' / f'{name}.txt', 'w') as f:
            for p, how in sorted(entries):
                f.write(f'{p}\t{how}\n')
        with open(R / 'paths' / f'{name}.add.txt', 'w') as f:
            for p in sorted(changed):
                f.write(p + '\n')
        msg = messages.TITLES[key] + '\n\n' + messages.BODIES[key]
        (R / 'messages' / f'{name}.txt').write_text(msg)
        # patch + check
        patch_rel = None
        check = 'add list (git --literal-pathspecs add --pathspec-from-file)'
        if key == 'pointer':
            check = 'add list: `git add assets_source` after the submodule commit'
            if not args.pointer:
                tree = None
        elif size <= PATCH_LIMIT and key not in NO_PATCH:
            patch = git('diff-tree', '-p', '--binary', '--full-index', prev, tree)
            pf = R / 'patches' / f'{name}.patch'
            pf.write_bytes(patch)
            patch_rel = str(pf.relative_to(REPO))
            git('read-tree', prev, env=env)
            r = subprocess.run(['git', '-C', str(REPO), 'apply', '--cached', '--check', str(pf)],
                               env={**os.environ, **env}, capture_output=True)
            if r.returncode != 0:
                check = 'APPLY CHECK FAILED: ' + r.stderr.decode(errors='replace')[:500]
                git('read-tree', tree, env=env)
            else:
                git('apply', '--cached', str(pf), env=env)
                again = git('write-tree', env=env).decode().strip()
                check = 'git apply --cached --check ok, same tree' if again == tree else 'TREE DIFFERS after apply'
        hunk_files = [p for p, how in entries if how.startswith('hunks of')]
        if hunk_files and not patch_rel:
            check += ' (WARNING: shared files need the patch)'
        report.append(dict(n=n, key=key, title=messages.TITLES[key], tree=tree, parent_tree=prev,
                           patch=patch_rel, adds=str((R / 'paths' / f'{name}.add.txt').relative_to(REPO)),
                           message=str((R / 'messages' / f'{name}.txt').relative_to(REPO)),
                           paths=len(changed), plus=plus, minus=minus, binary=binary, bytes=size,
                           largest=list(largest), hunk_files=hunk_files, check=check))
        print(f"{name:20s} paths {len(changed):5d} +{plus} -{minus} bin {binary:4d} {size / 2**20:8.1f} MiB  {check}")
        if tree:
            prev = tree
    result = dict(head=git('rev-parse', 'HEAD').decode().strip(), head_tree=head_tree, final_tree=prev,
                  pointer_pending=not bool(args.pointer), commits=report,
                  over_95_mib=[c['largest'] for c in report if c['largest'][0] > 95 * 2**20])
    if not args.skip_submodule:
        sub = REPO / 'assets_source'
        sindex = OUT / 'index_assets_source'
        senv = {'GIT_INDEX_FILE': str(sindex)}
        if sindex.exists():
            sindex.unlink()
        git('read-tree', 'HEAD', env=senv, repo=sub)
        status = git('status', '--porcelain', '-z', '-uall', repo=sub).decode('utf-8', 'surrogateescape').split('\0')
        sfiles = sorted(e[3:] for e in status if e)
        git('update-index', '--add', '--remove', '-z', '--stdin', env=senv, repo=sub,
            input=('\0'.join(sfiles) + '\0').encode('utf-8', 'surrogateescape'))
        stree = git('write-tree', env=senv, repo=sub).decode().strip()
        shead_tree = git('rev-parse', 'HEAD^{tree}', repo=sub).decode().strip()
        sizes = []
        for line in git('diff-tree', '-r', shead_tree, stree, repo=sub).decode().splitlines():
            meta, path = line.split('\t', 1)
            sizes.append((int(git('cat-file', '-s', meta.split()[3], repo=sub).decode()), path))
        (R / 'paths' / '00-assets_source.add.txt').write_text(''.join(p + '\n' for p in sfiles))
        (R / 'messages' / '00-assets_source.txt').write_text(messages.SUBMODULE['title'] + '\n\n' +
                                                            messages.SUBMODULE['body'])
        result['submodule'] = dict(path='assets_source', head=git('rev-parse', 'HEAD', repo=sub).decode().strip(),
                                   tree=stree, adds=str((R / 'paths/00-assets_source.add.txt').relative_to(REPO)),
                                   message=str((R / 'messages/00-assets_source.txt').relative_to(REPO)),
                                   title=messages.SUBMODULE['title'], paths=len(sfiles),
                                   bytes=sum(s for s, _ in sizes), largest=list(max(sizes)) if sizes else None)
        print(f"00-assets_source     paths {len(sfiles):5d} {sum(s for s, _ in sizes) / 2**20:8.1f} MiB  tree {stree}")
    json.dump(result, open(R / 'split.json', 'w'), indent=1)
    print('final tree', prev, 'over 95 MiB:', result['over_95_mib'])


if __name__ == '__main__':
    main()
