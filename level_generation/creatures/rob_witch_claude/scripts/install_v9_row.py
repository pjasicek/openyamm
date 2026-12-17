#!/usr/bin/env python3
"""The composite viewer's witch row after the v9 install (2026-12-12): summary dated, grip pictures v8 -> v9, a numbers
note. A targeted edit of one row of rise_of_baa/viewer/families.json, written like mark_installed.py (temp + replace)."""
import json
import os
from pathlib import Path

p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/viewer/families.json')
data = json.loads(p.read_text())
row = next(r for r in data['families'] if r['id'] == 'witch')
old = 'Installed 2026-12-11 as assets_source/engine/models/rob_witch.glb'
assert old in row['summary'], row['summary'][:120]
row['summary'] = row['summary'].replace(
    old, 'Installed 2026-12-11, v9 2026-12-12 (the wand fist refit: the wand inside all four fingers, the thumb '
         'across) as assets_source/engine/models/rob_witch.glb', 1)
swap = {'review/grip_eye/v8/wi_a_v8g_sheet.png': 'review/grip_eye/v9/wi_a_v9g_sheet.png',
        'review/grip_eye/v8_more/wi_a_v8g_sheet.png': 'review/grip_eye/v9_more/wi_a_v9g_sheet.png'}
for pic in row['pics']:
    pic[0] = swap.get(pic[0], pic[0])
row['numbers'] = row['numbers'].replace('grip audit PASS on every clip; ',
                                        'grip audit PASS on every clip (v9: wrap 162/193/169/154 deg, sink 0.4 cm); ', 1)
tmp = p.with_name(f'.{p.name}.tmp{os.getpid()}')
tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n')
os.replace(tmp, p)
print('ROW witch', row['status'], row['summary'][:90])
