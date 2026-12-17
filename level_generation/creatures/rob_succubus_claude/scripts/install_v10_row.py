#!/usr/bin/env python3
"""The composite viewer's succubus row after the v10 install (2026-12-12): summary dated, grip pictures v7/v6 -> v10's
sheets, a numbers note. A targeted edit of one row of rise_of_baa/viewer/families.json, written like mark_installed.py
(temp + replace)."""
import json
import os
from pathlib import Path

p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/viewer/families.json')
data = json.loads(p.read_text())
row = next(r for r in data['families'] if r['id'] == 'succubus')
old = 'Installed 2026-12-11 as assets_source/engine/models/rob_succubus.glb'
assert old in row['summary'], row['summary'][:120]
row['summary'] = row['summary'].replace(
    old, 'Installed 2026-12-11, v10 2026-12-12 (the staff inside all four fingers, the thumb across; the staff arm '
         'opened a little in the idle and travel clips so the staff stays out of the gown) as '
         'assets_source/engine/models/rob_succubus.glb', 1)
swap = {'review/grip_eye/v7/su_a_v7g_sheet.png': 'review/grip_eye/v10/su_a_v10g_sheet.png',
        'review/grip_eye/v6_more/su_a_v6g_sheet.png': 'review/grip_eye/v8_more/su_a_v8g_sheet.png'}
for pic in row['pics']:
    pic[0] = swap.get(pic[0], pic[0])
note = 'grip audit PASS (the staff is let go as she falls); '
assert note in row['numbers']
row['numbers'] = row['numbers'].replace(
    note, 'grip audit PASS (the staff is let go as she falls; v10 wrap 159/193/172/162 deg); staff into the body at most '
          '6.6 mm in the idle and travel clips (v10); ', 1)
tmp = p.with_name(f'.{p.name}.tmp{os.getpid()}')
tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n')
os.replace(tmp, p)
print('ROW succubus', row['status'], row['summary'][:90])
