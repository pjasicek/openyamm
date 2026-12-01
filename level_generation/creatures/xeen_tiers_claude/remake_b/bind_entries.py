#!/usr/bin/env python3
"""Targeted binding edits in assets_dev/worlds/xeen/models/actors.yml (agent xr-rebind-b, 2026-12-01).

Unlike bind.py and rebind.py, which re-dump the whole file (and so rewrite other entries' flow style), this replaces
only the text block of each named descriptor ("- descriptor: X" up to the next entry) with the new entry, dumped in
block style, and appends entries that are not bound yet. An entry that uses an anchor defined in a replaced block
is re-written expanded (same content). The result must load and hold exactly the new entries for those descriptors.

    bind_entries.py <entries.yml> [--note "<header line>"] [--dry-run]

entries.yml: {"actors": [ {descriptor: ..., model: ..., ...}, ... ]}. Run it inside
`flock output/xeen_locks/bindings.lock` (REMAKE_BRIEF.md).
"""
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[4]
TARGET = REPO / 'assets_dev/worlds/xeen/models/actors.yml'


def blocks(text):
    """(descriptor, start, end) of each top-level actor entry."""
    starts = [(m.group(1).strip().strip('"\''), m.start()) for m in re.finditer(r'^- descriptor: (.+)$', text, re.M)]
    out = []
    for i, (name, start) in enumerate(starts):
        end = starts[i + 1][1] if i + 1 < len(starts) else len(text)
        out.append((name, start, end))
    return out


def main():
    args = sys.argv[1:]
    note = None
    if '--note' in args:
        i = args.index('--note')
        note = args[i + 1]
        del args[i:i + 2]
    dry = '--dry-run' in args
    args = [a for a in args if a != '--dry-run']
    new = yaml.safe_load(open(args[0]))['actors']
    text = TARGET.read_text()
    loaded = {e['descriptor']: e for e in yaml.safe_load(text)['actors']}
    index = {name: (start, end) for name, start, end in blocks(text)}
    # An entry using an anchor defined in a replaced block is re-written expanded (the same content, no alias).
    replaced = {e['descriptor'] for e in new}
    expand = []
    changed = True
    while changed:
        changed = False
        anchors = set()
        for name in replaced | {e['descriptor'] for e in expand}:
            if name in index:
                start, end = index[name]
                anchors |= set(re.findall(r'&(\w+)', text[start:end]))
        for name, (start, end) in index.items():
            if name in replaced or any(e['descriptor'] == name for e in expand):
                continue
            if any(re.search(r'\*' + a + r'\b', text[start:end]) for a in anchors):
                expand.append(loaded[name])
                changed = True
    if expand:
        print('expanded (unchanged content, aliases resolved):', [e['descriptor'] for e in expand])
    edits = []
    appended = []
    for entry in new + expand:
        dumped = yaml.dump([entry], sort_keys=False, width=120)
        name = entry['descriptor']
        if name in index:
            start, end = index[name]
            edits.append((start, end, dumped))
        else:
            appended.append(dumped)
    for start, end, dumped in sorted(edits, reverse=True):
        text = text[:start] + dumped + text[end:]
    if appended:
        if not text.endswith('\n'):
            text += '\n'
        text += ''.join(appended)
    if note:
        head, body = text.split('\nactors:\n', 1)
        text = head + '\n# ' + note + '\nactors:\n' + body
    doc = yaml.safe_load(text)
    got = {e['descriptor']: e for e in doc['actors']}
    for entry in new + expand:
        if got.get(entry['descriptor']) != entry:
            raise SystemExit(f'{entry["descriptor"]}: the written entry differs after reload')
    names = [e['descriptor'] for e in doc['actors']]
    if len(names) != len(set(names)):
        raise SystemExit('duplicate descriptors after the edit')
    if dry:
        print('DRY RUN ok:', len(edits), 'replaced,', len(appended), 'appended')
        return
    tmp = TARGET.with_name(TARGET.name + '.tmp')  # temp file + rename: assets_dev files share inodes with snapshots
    tmp.write_text(text)
    tmp.chmod(0o644)
    tmp.replace(TARGET)
    print('BOUND', [e['descriptor'] for e in new], 'replaced', len(edits), 'appended', len(appended),
          'total', len(names))


if __name__ == '__main__':
    main()
