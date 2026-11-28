#!/usr/bin/env python3
"""Write MANIFEST.md (the commits) and ATTRIBUTION.md (every changed path: committed, patched, excluded, unattributed)
from split.json, messages.py, work/attribution.tsv and the hunk tags. Run after make_split.py and attribute.py."""
import collections
import json
import sys
from pathlib import Path

C = Path(__file__).resolve().parents[1]
W = C / 'work'
sys.path.insert(0, str(C / 'tools'))
import make_split  # noqa: E402
import messages  # noqa: E402


def mib(b):
    return f'{b / 2**20:.1f} MiB' if b >= 2**20 else f'{b / 1024:.0f} KiB'


def main():
    split = json.load(open(C / 'split.json'))
    checks = (C / 'CHECKS.md').read_text() if (C / 'CHECKS.md').exists() else ''
    out = []
    out.append('# Hesper release: the commit split (lane CP, DECISIONS H-111)\n')
    out.append('Prepared in a scratch index only (`output/hesper_hive/CP/index`, from HEAD '
               f"`{split['head'][:10]}`); nothing is staged or committed. The user is the sole author, no "
               'Co-Authored-By trailer. Push the submodule first (H-111).\n')
    out.append('How to stage one commit (the user, when they say so): a commit with a patch: `git apply --cached '
               'lanes/HR/commits/patches/<NN-key>.patch`; one without: `git add --pathspec-from-file='
               'lanes/HR/commits/paths/<NN-key>.add.txt`. After each, `git write-tree` should print the tree '
               'below. The working tree may have moved since this run: rerun `tools/make_split.py` first '
               '(it rebuilds everything from the tags) and compare.\n')
    out.append('Rebuild: `python3 tools/attribute.py && python3 tools/make_split.py --pots pots && python3 '
               'tools/render_manifest.py` (from this folder\'s parent repo root paths as written in the scripts).\n')
    sub = split.get('assets_source')
    out.append('## Commits\n')
    out.append('| # | Repo | Title | Paths | Lines | Size | Check |')
    out.append('|---|---|---|---|---|---|---|')
    if sub:
        out.append(f"| 00 | assets_source | {messages.SUBMODULE['title']} | {sub['paths']} | | {mib(sub['bytes'])} | "
                   f"scratch index of the submodule, tree `{sub['tree'][:10]}` |")
    for c in split['commits']:
        lines = f"+{c['plus']} -{c['minus']}" + (f", {c['binary']} binary" if c['binary'] else '')
        out.append(f"| {c['n']:02d} | main | {c['title']} | {c['paths']} | {lines} | {mib(c['bytes'])} | "
                   f"{c['check']} |")
    out.append('')
    if sub:
        out.append(f"### 00 assets_source: {messages.SUBMODULE['title']}\n")
        out.append(f"Paths: `paths/00-assets_source.txt` ({sub['paths']}; `git -C assets_source add "
                   f"--pathspec-from-file=...`). Tree `{sub['tree']}` on `{sub['head'][:10]}`.\n")
        out.append('```\n' + messages.SUBMODULE['title'] + '\n\n' + messages.SUBMODULE['body'] + '```\n')
    for c in split['commits']:
        key = f"{c['n']:02d}-{c['key']}"
        patch = C / 'patches' / f'{key}.patch'
        out.append(f"### {c['n']:02d} {c['title']}\n")
        out.append(f"Paths: `paths/{key}.txt` (with how each path is taken: whole, or Hesper hunks only)"
                   + (f"; patch `patches/{key}.patch` ({mib(patch.stat().st_size)})" if patch.exists() else
                      f"; add list `paths/{key}.add.txt`") + f". Tree after: `{c['tree']}`.\n")
        out.append('```\n' + c['title'] + '\n\n' + messages.BODIES[c['key']] + '```\n')
    out.append('## Size checks\n')
    out.append(f"- Files over 95 MiB: {', '.join(f'`{p}` {s / 2**20:.2f} MiB ({s} bytes)' for s, p in split['over_95_mib']) or 'none'}"
               ' (kept, as decided; under GitHub\'s 100 MiB limit).')
    out.append(f"- Files over 50 MiB (GitHub warns): {len(split['over_50_mib'])}: "
               + ', '.join(f'`{p}` {s / 2**20:.1f}' for s, p in split['over_50_mib']))
    if sub:
        out.append(f"- assets_source: largest `{sub['largest'][1]}` {sub['largest'][0] / 2**20:.1f} MiB; over 95 MiB: "
                   f"{sub['over_95_mib'] or 'none'}.")
    out.append('- `assets_dev/worlds/hesper/.package_files` is left out of the world commit (the packager writes and '
               'skips it; Xeen has none tracked).\n')
    if checks:
        out.append(checks)
    (C / 'MANIFEST.md').write_text('\n'.join(out) + '\n')
    # add lists for path-list commits
    for c in split['commits']:
        key = f"{c['n']:02d}-{c['key']}"
        rows = [line.split('\t') for line in (C / 'paths' / f'{key}.txt').read_text().splitlines() if line]
        whole = [r[0] for r in rows if r[1] == 'whole']
        (C / 'paths' / f'{key}.add.txt').write_text(''.join(p + '\n' for p in whole))

    # ATTRIBUTION.md
    rows = [line.split('\t') for line in (W / 'attribution.tsv').read_text().splitlines()
            if line and not line.startswith('#')]
    a = ['# Hesper release: attribution of every changed path (lane CP)\n',
         'From `git status` at the time of the last run (top level, directories collapsed as git shows them) and '
         '`git -C assets_source status`. Full table: `work/attribution.tsv`; hunk tags of shared code: '
         '`work/tags_*.tsv` (notes `work/notes_*.md`, catalogue `work/CATALOGUE.md`).\n']
    by = collections.defaultdict(list)
    for st, path, owner, action, reason in rows:
        by[action.split(':')[0]].append((st, path, owner, action, reason))
    a.append(f"Counts: {', '.join(f'{k} {len(v)}' for k, v in sorted(by.items()))}.\n")
    a.append('## Shared files: only the Hesper hunks go in\n')
    a.append('| Path | Owners of its hunks |')
    a.append('|---|---|')
    for st, path, owner, action, reason in sorted(by.get('patch', []), key=lambda r: r[1]):
        a.append(f'| `{path}` | {owner} |')
    a.append('')
    a.append('## Needs the user\'s call (not committed)\n')
    for st, path, owner, action, reason in by.get('ask', []):
        a.append(f'- `{path}` ({st.strip()}): {reason}')
    a.append('')
    a.append('## Excluded, with the reason\n')
    excl = by.get('exclude', [])
    groups = collections.defaultdict(list)
    for st, path, owner, action, reason in excl:
        groups[(owner, reason)].append(path)
    for (owner, reason), paths in sorted(groups.items(), key=lambda kv: (kv[0][0], -len(kv[1]))):
        if len(paths) > 25:
            prefixes = collections.Counter('/'.join(p.split('/')[:3]) for p in paths)
            listed = ', '.join(f'`{k}` ({n})' for k, n in prefixes.most_common())
            a.append(f'- **{owner}**: {reason}. {len(paths)} paths: {listed}')
        else:
            a.append(f'- **{owner}**: {reason}: ' + ', '.join(f'`{p}`' for p in sorted(paths)))
    a.append('')
    a.append('## Committed\n')
    com = collections.defaultdict(list)
    for st, path, owner, action, reason in by.get('commit', []):
        com[action.split(':', 1)[1]].append(path)
    for k, paths in sorted(com.items()):
        a.append(f'- {k}: ' + ', '.join(f'`{p}`' for p in sorted(paths)[:40]) + (' ...' if len(paths) > 40 else ''))
    (C / 'ATTRIBUTION.md').write_text('\n'.join(a) + '\n')
    print('wrote MANIFEST.md, ATTRIBUTION.md')


if __name__ == '__main__':
    main()
