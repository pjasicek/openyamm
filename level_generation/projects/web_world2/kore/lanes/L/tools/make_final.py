#!/usr/bin/env python3
"""Lane L: write `lanes/L/FINAL_SCRIPT.md` from script.yml once the writers' rounds are done (lanes/L.md 5, wave 1).

    python3 lanes/L/tools/make_final.py

One table a section of the triggers file (A to H), every clip in script order with its key, class and limit, the
earliest state, its QBits, its sound name and id, the agreed words and the delivery note; then the cut clips, the
Hesper twins, the text-only changes the writers agreed, and the counts. The words are exactly script.yml's: that file
is the source lane W's build reads; this page is for people.
"""
from collections import Counter

from common import LANE_DIR, load_script

SECTIONS = [
    ('A. The Web, the gate, coming and going', ('web.', 'voice.arrival', 'voice.no_flight', 'voice.first_directive',
                                               'voice.return', 'voice.leave', 'hesper.')),
    ('B. First entry of each dungeon', ('enter.',)),
    ('C. Directives', ('directive.',)),
    ('D. Kills that are no Directive\'s', ('kill.',)),
    ('E. Teaching lines', ('voice.',)),
    ('F. Surprises: own lines and pools', ('surprise.', 'pool.drop', 'pool.burst', 'pool.hatch', 'pool.cells',
                                           'pool.thaw', 'pool.reveal', 'pool.broke')),
    ('G. Things that happen to the party', ('event.', 'pool.', 'place.', 'twin.')),
    ('H. The ship', ('ship.',)),
]
ROUND_OF = {'tally.json': 'round 2', 'tally3.json': 'round 3', 'tally4.json': 'round 4'}


def section_of(row):
    key = row['key']
    if row['speaker'] == 'ship':
        return SECTIONS[7][0]
    if row.get('twin') == 'known' and row.get('twin_of'):
        return 'Twins'
    for title, prefixes in SECTIONS:
        if key.startswith(prefixes):
            return title
    return 'G. Things that happen to the party'


def qbits(row):
    bits = []
    for field in ('needs', 'needs_also', 'unless', 'unless_also', 'until', 'needs_said'):
        if row.get(field):
            bits.append(f'{field} {row[field]}')
    return ', '.join(bits) or '-'


def cell(text):
    return (text or '').replace('|', '/').replace('\n', ' ')


def main():
    document = load_script()
    rows = document['lines']
    status = Counter(r['status'] for r in rows)
    worded = [r for r in rows if r['status'] in ('agreed', 'recorded', 'installed')]
    characters = sum(len(r['text']) for r in worded if r.get('world') != 'hesper')
    out = [f"# The Lantern's script on Kore, v1 (lane L, {document.get('date', '2026-12-05')})", '',
           'Every line the Lantern and the ship say on Kore, as the three writers agreed it (`lanes/L.md` 6.1): round '
           'two\'s votes (`vote_A/B/C.md`, `tally.json`), round three over the split lines (`ROUND3.md`, '
           '`vote3_A/B/C.md`, `tally3.json`) and round four for Hesper\'s gate line, reopened under lane W\'s '
           'condition that it not repeat `beacon_home` (`GATE_BRIEF.md`, `gate_A/B/C.md`, `ROUND4.md`, '
           '`vote4_A/B/C.md`, `tally4.json`); two of three votes carried every line. The words are exactly '
           '`script.yml`\'s, which lane W\'s build reads; the words on screen are the words spoken. Ship lines are '
           'written voice-neutral until the user picks the ship\'s voice at G0.', '',
           f"{len(rows)} clips: " + ', '.join(f'{k} {v}' for k, v in sorted(status.items())) +
           f'. {len(worded)} worded clips, {characters} characters of Kore\'s (Hesper\'s three clips aside): about '
           f'{round(1.38 * characters):,} credits for three takes at Hesper\'s charged rate. Delivery notes are '
           'for the recording; the humour is in the words and the take stays flat.', '']
    groups = {}
    for row in rows:
        groups.setdefault(section_of(row), []).append(row)
    order = [title for title, _ in SECTIONS[:7]] + ['Twins', SECTIONS[7][0]]
    for title in order:
        members = [r for r in groups.get(title, []) if r['status'] != 'cut']
        if not members:
            continue
        heading = 'Hesper twins (played instead of their row when Hesper\'s QBit 120000 is set)' \
            if title == 'Twins' else title
        out += [f'## {heading}', '', '| Clip (id) | Key | Class, limit | State | QBits | Line | Delivery |',
                '| --- | --- | --- | --- | --- | --- | --- |']
        for row in members:
            ident = f"`{row['sound']}` ({row.get('id') or '-'})"
            kind = f"{row['class']}, {row['limit']}" + (f", {row['moment']}" if row.get('moment') else '')
            out.append(f"| {ident} | {row['key']} | {kind} | {row['state']} | {qbits(row)} | {cell(row['text'])} | "
                       f"{cell(row.get('note'))} |")
        out.append('')
    cut = [r for r in rows if r['status'] == 'cut']
    if cut:
        out += ['## Cut', '', '| Clip | Key | Why |', '| --- | --- | --- |']
        out += [f"| `{r['sound']}` | {r['key']} | {cell(r.get('note'))} |" for r in cut]
        out.append('')
    changes = document.get('text_changes') or []
    if changes:
        out += ['## Text-only changes the writers agreed (requests to lane W where the text is in its files)', '',
                '| Where | Now | New |', '| --- | --- | --- |']
        out += [f"| {c['where']} | {cell(c.get('now'))} | {cell(c['new'])} |" for c in changes]
        out.append('')
    open_rows = [r for r in rows if r['status'] in ('open', 'baseline')]
    if open_rows:
        out += ['## Not yet agreed', '']
        out += [f"- `{r['sound']}` ({r['key']}, {r['status']})" for r in open_rows]
        out.append('')
    path = LANE_DIR / 'FINAL_SCRIPT.md'
    path.write_text('\n'.join(out) + '\n')
    print(f'{path}: {len(worded)} worded, {len(cut)} cut, {len(open_rows)} not agreed')


if __name__ == '__main__':
    main()
