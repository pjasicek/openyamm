#!/usr/bin/env python3
"""Composite viewer row of the devil after r6 (the whip in a closed fist, reinstalled 2026-12-11): numbers, summary,
look notes and pictures (adds the hand close-ups and the grip sheet). Written atomically (temp file, parse check,
rename); every picture path is checked first. Args: <numbers text>"""
import json, os, sys
from pathlib import Path
ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
F = ROOT / 'rise_of_baa/viewer/families.json'
doc = json.load(open(F))
fams = doc['families'] if isinstance(doc, dict) else doc
row = next(r for r in fams if r.get('id') == 'devil')
row['numbers'] = sys.argv[1]
row['summary'] = ('Installed 2026-12-11 as assets_source/engine/models/rob_devil.glb; r6 (same day) after user feedback: the '
                  'whip is held in a closed right fist. The handle crosses the palm channel under the curled fingers, '
                  'the butt just past the little finger, the lash leaving on the thumb-index side; the fist is solved '
                  'per finger around it and held in every clip (gates: grip_gate_dv.py and L7 grip_sheet.py, every '
                  'frame at 48 fps). Meshy Smart Topology from the HD masters on MM9 STAGE1DEMON rig and clips, '
                  'five-finger hands, an upright posture layer, a 24-bone burning lash with a rope simulation (coiled '
                  'when standing, uncoiled in AttackMelee) and emission. Spit attack (AttackRanged) from the mouth as MM9.')
row['look'] = ['The whip\'s flame is emission in the paint; no particle fire in this viewer.',
               'Maestro stands straighter than the donor\'s crouch; the posture layer brings it most of the way.',
               'The thumb wraps the handle and meets the index fingertip (the 4.6 cm handle in a 16 cm devil hand).',
               'B and C are our choice: all four MonList rows share xm1023 and one tint.']
pics = [['review/grip/closeups_sheet.png', 'r6: the right hand at idle, walk, attack contact and death start (front, side, below)'],
        ['review/grip/sheet.png', 'r6: grip gate sheet (L7 grip_sheet.py), every clip']]
row['pics'] = pics + [p for p in row['pics'] if not p[0].startswith('review/grip/')]
for p, _ in row['pics']:
    assert (ROOT / row['dir'] / p).exists(), p
tmp = F.with_suffix('.json.tmp')
tmp.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + '\n')
json.load(open(tmp))
os.replace(tmp, F)
print('ROW devil', len(row['pics']), 'pictures')
