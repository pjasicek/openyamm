#!/usr/bin/env python3
"""Targeted binding edits in assets_dev/worlds/xeen/models/actors.yml (remake_a, 2026-12-01).

bind.py and rebind.py re-dump the whole file (every YAML anchor renumbered); this replaces only the text blocks of the
named descriptors, so other sessions' edits and the rest of the file stay byte for byte. A replaced block that defines
an anchor (`&id022`) used by other entries has those entries' alias lines expanded first (their blocks re-dumped from
the parsed data without anchors), so they keep their values. Afterwards the whole file is parsed again and every entry
not named must equal what it was. Run inside `flock output/xeen_locks/bindings.lock`.

    bind_blocks.py <entries.yml> [--note "<header line>"] [--dry-run]

entries.yml: {"actors": [<full binding>, ...]}; an entry whose descriptor has no block yet is appended."""
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[4]
TARGET = REPO / 'assets_dev/worlds/xeen/models/actors.yml'


class NoAliasDumper(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


def dump_entry(entry):
    text = yaml.dump([entry], Dumper=NoAliasDumper, sort_keys=False, width=120)
    return text if text.endswith('\n') else text + '\n'


def blocks(lines, start):
    """(descriptor, first line, end line) of every '- descriptor:' block after the actors key."""
    out = []
    heads = [i for i in range(start, len(lines)) if lines[i].startswith('- descriptor: ')]
    for n, i in enumerate(heads):
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        # trailing comment lines (column 0 '#') belong to the next entry
        while end > i + 1 and (lines[end - 1].startswith('#') or not lines[end - 1].strip()):
            end -= 1
        out.append((lines[i][len('- descriptor: '):].strip().strip('"\''), i, end))
    return out


def main():
    args = sys.argv[1:]
    note = None
    if '--note' in args:
        i = args.index('--note'); note = args[i + 1]; del args[i:i + 2]
    dry = '--dry-run' in args
    args = [a for a in args if a != '--dry-run']
    new = yaml.safe_load(open(args[0]))['actors']
    text = TARGET.read_text()
    before = {e['descriptor']: e for e in yaml.safe_load(text)['actors']}
    lines = text.splitlines(keepends=True)
    start = next(i for i, l in enumerate(lines) if l.rstrip() == 'actors:') + 1
    found = {d: (a, b) for d, a, b in blocks(lines, start)}
    names = {e['descriptor'] for e in new}
    replace = {}
    for e in new:
        if e['descriptor'] not in found:
            continue
        a, b = found[e['descriptor']]
        anchors = set(re.findall(r'&(id\d+)', ''.join(lines[a:b])))
        for d, (c, f) in found.items():
            if d in names or not anchors:
                continue
            if set(re.findall(r'\*(id\d+)', ''.join(lines[c:f]))) & anchors:
                replace[d] = dump_entry(before[d])
                print('EXPANDED aliases of', d)
        replace[e['descriptor']] = dump_entry(e)
    out = lines[:start]
    pos = start
    for d, a, b in blocks(lines, start):
        out += lines[pos:a]
        out.append(replace[d] if d in replace else ''.join(lines[a:b]))
        pos = b
    out += lines[pos:]
    appended = [e for e in new if e['descriptor'] not in found]
    result = ''.join(out)
    if appended:
        result = result.rstrip('\n') + '\n' + ''.join(dump_entry(e) for e in appended)
    if note:
        head, rest = result.split('\nactors:\n', 1)
        result = head + '\n# ' + note + '\nactors:\n' + rest
    after = {e['descriptor']: e for e in yaml.safe_load(result)['actors']}
    for d, e in before.items():
        if d not in names and after.get(d) != e:
            raise SystemExit(f'refused: {d} would change')
    for e in new:
        if after.get(e['descriptor']) != e:
            raise SystemExit(f'refused: {e["descriptor"]} did not land')
    if dry:
        print('DRY RUN ok:', sorted(names))
        return
    tmp = TARGET.with_name(TARGET.name + '.tmp')  # temp file + rename (hard-link scratch roots)
    tmp.write_text(result)
    tmp.chmod(0o644)
    tmp.replace(TARGET)
    print('BOUND', sorted(names), 'appended', [e['descriptor'] for e in appended])


if __name__ == '__main__':
    main()
