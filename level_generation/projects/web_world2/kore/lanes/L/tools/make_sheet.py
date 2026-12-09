#!/usr/bin/env python3
"""Lane L: the round-two sheet, every clip of script.yml with its facts and the three drafts' words side by side.

    python3 lanes/L/tools/make_sheet.py     # writes lanes/L/ROUND2_SHEET.md from script.yml and draft_A/B/C.md

A two-part line shows both parts together; a pool shows the union of every draft's variants (identical lines
merged, each labelled with its drafts); the twins show each draft's two choices with the row they twin.
"""
import re
from collections import OrderedDict

from common import LANE_DIR, load_script
from tally import ALIASES, build_units, form, pool_family

DRAFTS = ('A', 'B', 'C')
VERDICTS = ('keep', 'rewrite', 'new', 'split', 'cut')


def read_draft(path):
    rows = {}
    for line in path.read_text().splitlines():
        if not line.startswith('| '):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 6 or cells[2] not in VERDICTS:
            continue
        clip = ALIASES.get(cells[0], cells[0])
        rows.setdefault(clip, {'verdict': cells[2], 'line': cells[3], 'delivery': cells[4], 'why': cells[5]})
    return rows


def facts(row):
    bits = [f"{row['class']}", row['limit']]
    if row.get('moment'):
        bits.append(f"moment {row['moment']} ({'40' if row['moment'] == 'sprung' else '110'} characters)")
    if row['speaker'] == 'ship':
        bits.append('the ship, 30 characters')
    bits.append(f"state {row['state']}")
    for field in ('needs', 'unless', 'until', 'needs_said'):
        if row.get(field):
            bits.append(f'{field} {row[field]}')
    bits.append(f"wave {row.get('wave')}")
    text = '; '.join(str(b) for b in bits)
    if row.get('must_keep'):
        text += f"; must keep: {row['must_keep']}"
    if row.get('not_yet') and row.get('not_yet') != row['state']:
        text += f"; not yet: {row['not_yet']}"
    return text


def main():
    rows = load_script()['lines']
    drafts = {d: read_draft(LANE_DIR / f'draft_{d}.md') for d in DRAFTS}
    out = ['# Round 2 sheet: every clip, its facts and the three drafts', '',
           'Made by `tools/make_sheet.py` from `script.yml` and `draft_A/B/C.md`. Facts are script.yml\'s: class, '
           'limit, the earliest state the line can fire in, its QBits, the wave of its first map, what it must keep. '
           '"Baseline" is the words script.yml holds today (the baseline\'s, or lane W\'s interim words). Each '
           'draft\'s full row (with its reasons) and its set notes, text-only changes and least-sure lines are in '
           'the draft files.', '']
    for unit in build_units(rows):
        first = unit['rows'][0]
        if unit['kind'] in ('single', 'parts'):
            sounds = [r['sound'] for r in unit['rows']]
            out.append(f"## {' + '.join(sounds)}")
            out.append(f"`{first['key']}` ({facts(first)})")
            out.append('')
            base = ' / '.join(r['text'] or '(empty)' for r in unit['rows'])
            if any(r['text'] for r in unit['rows']):
                out.append(f'- Baseline: {base}')
            for d in DRAFTS:
                parts = [drafts[d].get(s) for s in sounds]
                if not any(parts):
                    out.append(f'- {d}: (no row)')
                    continue
                verdict = parts[0]['verdict'] if parts[0] else '-'
                words = ' / '.join((p['line'] if p and p['verdict'] != 'cut' else '(cut)') for p in parts)
                delivery = parts[0]['delivery'] if parts[0] else ''
                out.append(f'- {d} ({verdict}): {words}  _[{delivery}]_')
            out.append('')
        else:
            family = pool_family(first['sound'])
            label = 'twin.known' if unit['kind'] == 'twin' else first['key']
            out.append(f'## {label}: {len(unit["rows"])} clips ({family}_1 to _{len(unit["rows"])})')
            out.append(f"`{first['key']}` ({facts(first)})")
            out.append('')
            merged = OrderedDict()
            for d in DRAFTS:
                variants = sorted((c for c in drafts[d] if pool_family(c) == family),
                                  key=lambda c: int(c.rsplit('_', 1)[1]))
                for clip in variants:
                    entry = drafts[d][clip]
                    if entry['verdict'] == 'cut':
                        continue
                    line = entry['line']
                    if unit['kind'] == 'twin':
                        match = re.search(r'[Tt]win of `?([a-z_]+\.[a-z0-9_.\-]+)`?', entry['why'])
                        line = f"[{match.group(1) if match else '?'}] {line}"
                    key = form(line)
                    merged.setdefault(key, {'line': line, 'from': []})['from'].append(f"{d}{clip.rsplit('_', 1)[1]}")
            for entry in merged.values():
                out.append(f"- ({', '.join(entry['from'])}) {entry['line']}  _{len(entry['line'])} characters_"
                           if unit['kind'] != 'twin' else f"- ({', '.join(entry['from'])}) {entry['line']}")
            out.append('')
    path = LANE_DIR / 'ROUND2_SHEET.md'
    path.write_text('\n'.join(out) + '\n')
    print(f'{path}: {sum(1 for line in out if line.startswith("## "))} units')


if __name__ == '__main__':
    main()
