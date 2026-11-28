#!/usr/bin/env python3
"""Hunk ledger for the Hesper commit split (lane CP).

dump <out_dir> <paths...>   write hunks.json and a readable hunks_<n>.txt for the given tracked files
                            (HEAD -> working tree, zero-context hunks, ids <file>#<n>).
assemble <hunks.json> <tags.tsv> <tagset> <file> [overrides_dir]  print HEAD's file with the hunks whose tag is in tagset applied
                            (tagset: comma list; overrides in tags dir: <file>.<tag>.override replace a hunk's added
                            lines for that tag).
Never touches the git index.
"""
import json
import os
import re
import subprocess
import sys

REPO = '/home/pjasicek/github/OpenYAMM'
HUNK_RE = re.compile(r'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@')


def git(*args, binary=False):
    out = subprocess.run(['git', '-C', REPO, *args], check=True, capture_output=True).stdout
    return out if binary else out.decode('utf-8', 'surrogateescape')


def parse_hunks(path):
    diff = git('diff', '-U0', '--no-color', '--', path)
    hunks = []
    cur = None
    for line in diff.split('\n'):
        m = HUNK_RE.match(line)
        if m:
            cur = {
                'old_start': int(m.group(1)), 'old_len': int(m.group(2) if m.group(2) is not None else 1),
                'new_start': int(m.group(3)), 'new_len': int(m.group(4) if m.group(4) is not None else 1),
                'minus': [], 'plus': [],
            }
            hunks.append(cur)
            continue
        if cur is None:
            continue
        if line.startswith('-') and not line.startswith('---'):
            cur['minus'].append(line[1:])
        elif line.startswith('+') and not line.startswith('+++'):
            cur['plus'].append(line[1:])
        elif line.startswith('\\'):
            cur.setdefault('nonewline', True)
    for i, h in enumerate(hunks):
        h['id'] = f'{path}#{i}'
    return hunks


def dump(out_dir, paths):
    os.makedirs(out_dir, exist_ok=True)
    allh = {}
    for p in paths:
        allh[p] = parse_hunks(p)
    with open(os.path.join(out_dir, 'hunks.json'), 'w') as f:
        json.dump(allh, f)
    with open(os.path.join(out_dir, 'hunks.txt'), 'w') as f:
        for p, hs in allh.items():
            try:
                work = open(os.path.join(REPO, p), encoding='utf-8', errors='surrogateescape').read().split('\n')
            except FileNotFoundError:
                work = []
            f.write(f'\n######## {p} ({len(hs)} hunks)\n')
            for h in hs:
                f.write(f"=== {h['id']}  HEAD {h['old_start']},{h['old_len']} -> work {h['new_start']},{h['new_len']}\n")
                s = h['new_start'] - 1 if h['new_len'] else h['new_start']
                for ln in work[max(0, s - 3):s]:
                    f.write('   ' + ln[:160] + '\n')
                for ln in h['minus']:
                    f.write(' - ' + ln[:160] + '\n')
                for ln in h['plus']:
                    f.write(' + ' + ln[:160] + '\n')
                e = s + h['new_len']
                for ln in work[e:e + 2]:
                    f.write('   ' + ln[:160] + '\n')


def load_tags(tsv):
    tags = {}
    with open(tsv) as f:
        for line in f:
            line = line.rstrip('\n')
            if not line or line.startswith('#'):
                continue
            parts = line.split('\t')
            tags[parts[0]] = parts[1]
    return tags


def assemble(hunks_json, tsv, tagset, path, override_dir=None):
    allh = json.load(open(hunks_json))
    tags = load_tags(tsv)
    want = set(tagset.split(','))
    head = git('show', f'HEAD:{path}')
    lines = head.split('\n')
    hs = allh[path]
    # apply from the bottom so earlier HEAD line numbers stay valid
    for h in sorted(hs, key=lambda x: x['old_start'], reverse=True):
        tag = tags.get(h['id'])
        if tag is None:
            raise SystemExit(f"untagged hunk {h['id']}")
        plus = h['plus']
        if override_dir and tag == 'MIXED':
            # <id>.<tagA>[+<tagB>...].override: the hunk's lines with only those tags' parts; the largest tag set
            # contained in `want` wins.
            prefix = h['id'].replace('/', '__') + '.'
            best = None
            for name in os.listdir(override_dir):
                if not (name.startswith(prefix) and name.endswith('.override')):
                    continue
                tagset_ = set(name[len(prefix):-len('.override')].split('+'))
                if tagset_ <= want and (best is None or len(tagset_) > len(best[0])):
                    best = (tagset_, name)
            if best is not None:
                with open(os.path.join(override_dir, best[1])) as f:
                    plus = f.read().split('\n')
                if plus and plus[-1] == '':
                    plus = plus[:-1]
                tag = next(iter(want))
        if tag not in want:
            continue
        start = h['old_start'] - 1 if h['old_len'] else h['old_start']
        assert lines[start:start + h['old_len']] == h['minus'], f"HEAD mismatch at {h['id']}"
        lines[start:start + h['old_len']] = plus
    return '\n'.join(lines)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'dump':
        dump(sys.argv[2], sys.argv[3:])
    elif cmd == 'assemble':
        sys.stdout.write(assemble(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5],
                                  sys.argv[6] if len(sys.argv) > 6 else None))
