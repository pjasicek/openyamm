#!/usr/bin/env python3
"""Crossbowman (lane L6b): work/row.json for the helmets + crossbow candidate: each tier's viewer prop is the
crossbow on Bow (xb_viewer_extra.py adds the rest), its colours and the look notes follow the new parts.
Usage: xb_row.py"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
p = HERE / 'work' / 'row.json'
row = json.loads(p.read_text())
CB = ['level_generation/creatures/rob_crossbowman_claude/export/rob_crossbowman_crossbow.glb', 'Bow']
COL = {
    'a': 'steel kettle hat over a white hood, blue tunic with a white griffin, white and blue hose, brown boots, '
         'quiver on the back, crossbow',
    'b': 'steel skull cap over a mail coif, plate pauldrons and arms, blue tunic with a white griffin, blue kite '
         'shield with a blue griffin on the back, crossbow',
    'c': 'nasal helmet with gold bands over a mail coif, silver shoulder plates, yellow-green tunic with a dark tree, '
         'thigh boots, crossbow',
}
for t in row['tiers']:
    k = t['skin'][-1]
    t['prop'] = CB
    t['colours'] = COL[k]
row['summary'] = ('Candidate 2026-12-11 (lane L6, R route, "helmets + crossbow"): the installed base retextured (one '
                  '4K Meshy paint per tier, 1K head sets) with a procedural crossbow on Bow, clips retargeted from '
                  'the humanoid set\'s 2Hand Crossbow (left hand closed on the tiller), per-tier helmets (painted '
                  'from L1 masters), B\'s kite shield and C\'s shoulder plates as rigid attachments; the old horned '
                  'helmet and the bow string removed, the quiver hidden on B and C. Not installed.')
row['look'] = [
    'Crossbow: procedural (864 triangles), no Meshy; the stock sits above the right fist, the left hand under the '
    'tiller.',
    'B: the shield follows Maestro xm1005 (blue border, white field, blue griffin); the brief\'s "white griffin" is '
    'the tunic\'s.',
    'B and C: no bolt case at the hip (Maestro shows a red one); the back quiver is hidden.',
]
p.write_text(json.dumps(row, indent=1) + '\n')
print('ROW updated', p)
