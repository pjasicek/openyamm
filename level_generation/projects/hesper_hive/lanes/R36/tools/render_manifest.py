#!/usr/bin/env python3
"""Write lanes/R36/MANIFEST.md from split.json, the messages and work/attribution.tsv (lane R36)."""
import collections
import json
from pathlib import Path

REPO = Path('/home/pjasicek/github/OpenYAMM')
R = REPO / 'level_generation/projects/hesper_hive/lanes/R36'


def mib(b):
    return f'{b / 2**20:.1f} MiB' if b >= 2**20 else f'{b / 1024:.0f} KiB'


def main():
    s = json.load(open(R / 'split.json'))
    rows = [line.rstrip('\n').split('\t') for line in open(R / 'work/attribution.tsv')]
    out = []
    w = out.append
    w('# Release 3.6: the commit split (lane R36)')
    w('')
    w(f"Prepared in scratch indexes only (`output/r36/index`, `output/r36/index_assets_source`); nothing is staged or "
      f"committed. Base: `main` at `{s['head'][:10]}` (the 20 unpushed Hesper commits of lane HR on origin/main "
      f"`77fa3d8287`), HEAD tree `{s['head_tree'][:10]}`. The user is the sole author; no Co-Authored-By trailer.")
    w('')
    w('How to make one commit (the commit script): `git apply --cached <patch>` when the commit has a patch, else '
      '`git --literal-pathspecs add --pathspec-from-file=<adds>`; `git write-tree` must print the tree below; then '
      '`git commit -F <message>`. The submodule first (its own add list, in `assets_source`), and the pointer commit '
      'last: `git add assets_source` after the submodule commit, whose tree is then the one before it plus that '
      'gitlink (`tools/make_split.py --pointer <sha>` recomputes it). If the working tree moved, run '
      '`tools/attribute.py` and `tools/make_split.py` again first and compare the trees.')
    w('')
    w('Rebuild: `python3 tools/attribute.py && python3 tools/make_split.py && python3 tools/render_manifest.py` '
      '(lanes/R36). Hunk tags of the four shared code files: `work/tags.tsv` (from lane HR\'s tags, `tools/match_tags.py`).')
    w('')
    w('## Commits')
    w('')
    w('| # | Repo | Title | Paths | Lines | Size | Expected tree | Check |')
    w('|---|---|---|---|---|---|---|---|')
    sm = s['submodule']
    w(f"| 00 | assets_source | {sm['title']} | {sm['paths']} | | {mib(sm['bytes'])} | `{sm['tree'][:10]}` | "
      f"scratch index of the submodule |")
    for c in s['commits']:
        lines = f"+{c['plus']} -{c['minus']}" + (f", {c['binary']} binary" if c['binary'] else '')
        tree = f"`{c['tree'][:10]}`" if c['tree'] else 'after the submodule commit'
        w(f"| {c['n']:02d} | main | {c['title']} | {c['paths']} | {lines} | {mib(c['bytes'])} | {tree} | {c['check']} |")
    w('')
    total = sum(c['bytes'] for c in s['commits'])
    w(f"New blobs in main: {mib(total)} over 16 commits (largest file "
      f"{max(c['largest'][0] for c in s['commits']) / 2**20:.1f} MiB); submodule {mib(sm['bytes'])}. No file reaches "
      f"95 MiB. Final tree (before the pointer) `{s['final_tree']}`.")
    w('')
    w('## Messages')
    w('')
    w(f"### 00 assets_source\n\nAdds: `{sm['adds']}`. Tree `{sm['tree']}` on `{sm['head'][:10]}`.\n")
    w('```')
    w((REPO / sm['message']).read_text().rstrip())
    w('```')
    w('')
    for c in s['commits']:
        w(f"### {c['n']:02d} {c['title']}")
        w('')
        how = f"patch `{c['patch']}`" if c['patch'] else f"add list `{c['adds']}`"
        hf = f" Shared files taken by hunk: {', '.join('`' + p + '`' for p in c['hunk_files'])}." if c['hunk_files'] else ''
        w(f"{how}; path notes `{c['adds'].replace('.add.txt', '.txt')}`. Tree after: "
          f"`{c['tree'] or 'after the submodule commit'}`.{hf}")
        w('')
        w('```')
        w((REPO / c['message']).read_text().rstrip())
        w('```')
        w('')
    # left out and ask
    w('## Left out of every commit')
    w('')
    excl = collections.defaultdict(list)
    for kind, path, action, reason in rows:
        if action == 'exclude':
            excl[reason].append(path)
    for reason, paths in sorted(excl.items(), key=lambda x: -len(x[1])):
        shown = paths if len(paths) <= 12 else paths[:3] + [f'... {len(paths) - 3} more']
        w(f"- {reason} ({len(paths)}): " + ', '.join(f'`{p}`' if not p.startswith('...') else p for p in shown))
    w('- Not listed by git status at all (their folders were left out before the listing): `.claude/`, `assets_hd/`, '
      '`build-hesper/`, `build-mx/`, `build-release35/`, `certificates/`, `codex/`, `design/` (with '
      '`design/kreegan_world`, 6.4 GB), `review/`, `showcase/`, `third_party/{DLSS5VKLayer,dlss,rizin,rz-ghidra}/`, '
      '`tmp/`, `level_generation/projects/hesper/` (the old Starport Reach project); and everything `.gitignore` or '
      '`level_generation/.gitignore` keeps out (git ls-files -o --exclude-standard).')
    w('')
    w('## Ask (not in any commit)')
    w('')
    ask = collections.defaultdict(list)
    for kind, path, action, reason in rows:
        if action == 'ask':
            ask[reason].append(path)
    for reason, paths in ask.items():
        top = sorted({p.split('/')[0] + '/' + p.split('/')[1] + '/' for p in paths})
        w(f"- {', '.join('`' + t + '`' for t in top)} ({len(paths)} files): {reason}.")
    (R / 'MANIFEST.md').write_text('\n'.join(out) + '\n')
    print('MANIFEST.md written')


if __name__ == '__main__':
    main()
