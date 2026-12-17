#!/usr/bin/env python3
"""One-off edit (lane L8, 2026-12-10): candidate rows of batch 3 live in each project's work/row.json until the
family's viewer is built and checked (publish_row.py then copies the row into viewer/families.json), so the composite
page never lists a family whose viewer does not exist yet. rob_review_viewer.py and tiers_vs_maestro.py read
families.json first, then rob_<id>_claude/work/row.json. rows_batch3.py writes the pending rows there."""
import os
from pathlib import Path

S = Path(__file__).resolve().parent


def write(p, t):
    tmp = p.with_name(f'.{p.name}.tmp')
    tmp.write_text(t)
    os.replace(tmp, p)


p = S / 'rob_review_viewer.py'
t = p.read_text()
old = "    rows = {r['id']: r for r in json.loads((ROB / 'viewer/families.json').read_text())['families']}\n"
new = ("    rows = {r['id']: r for r in json.loads((ROB / 'viewer/families.json').read_text())['families']}\n"
       "    for fid in sys.argv[1:]:\n"
       "        pending = CREATURES / f'rob_{fid}_claude' / 'work' / 'row.json'\n"
       "        if fid not in rows and pending.exists():  # a candidate not yet published (publish_row.py)\n"
       "            rows[fid] = json.loads(pending.read_text())\n")
assert old in t
write(p, t.replace(old, new, 1))

p = S / 'tiers_vs_maestro.py'
t = p.read_text()
old = "    row = next(r for r in json.loads((ROB / 'viewer/families.json').read_text())['families'] if r['id'] == a.family)\n"
new = ("    row = next((r for r in json.loads((ROB / 'viewer/families.json').read_text())['families']\n"
       "                if r['id'] == a.family), None)\n"
       "    if row is None:  # a candidate not yet published (publish_row.py): its project's work/row.json\n"
       "        row = json.loads((ROB.parent / f'rob_{a.family}_claude' / 'work' / 'row.json').read_text())\n")
assert old in t
write(p, t.replace(old, new, 1))

p = S / 'rows_batch3.py'
t = p.read_text()
old = """    for fam, name, base, tiers in PASSED:
        if fam not in rows:
            r = row_for(fam, name, base, tiers, 'candidate')
            r['summary'] = 'Candidate in progress (lane L8 batch 3).'
            data['families'].append(r)
            print('ROW added', fam)
"""
new = """    for fam, name, base, tiers in PASSED:
        if fam in rows and rows[fam].get('summary') == 'Candidate in progress (lane L8 batch 3).':
            data['families'].remove(rows.pop(fam))  # an unbuilt row from the first run of this script
        pending = PATH.parents[2] / f'rob_{fam}_claude' / 'work' / 'row.json'
        if fam not in rows and not pending.exists():
            r = row_for(fam, name, base, tiers, 'candidate')
            r['summary'] = 'Candidate in progress (lane L8 batch 3).'
            pending.write_text(json.dumps(r, indent=1, ensure_ascii=False) + '\\n')
            print('ROW pending', pending)
"""
assert old in t
t = t.replace(old, new, 1)
t = t.replace("- Families that passed the silhouette check get a candidate row with their tier list (skin, label, Maestro set), so\n"
              "  rob_review_viewer.py and tiers_vs_maestro.py can run. A row that exists keeps its colours, numbers, summary, look\n"
              "  and pics (the family's build fills them through apply_row_update.py); only missing rows are added.",
              "- Families that passed the silhouette check get a pending row (tier list: skin, label, Maestro set) in their\n"
              "  project's work/row.json, which rob_review_viewer.py and tiers_vs_maestro.py read; the family's build fills in\n"
              "  colours, numbers, summary, look and pics there, and publish_row.py copies it into families.json once its viewer\n"
              "  is built and checked. An existing work/row.json or published row is never overwritten.", 1)
write(p, t)
print('patched')
