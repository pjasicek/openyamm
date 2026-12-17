#!/usr/bin/env python3
"""Composite viewer row of the Archdevil (installed 2026-12-11), inserted after the devil's row or replaced in
place. Written atomically (temp file, parse check, rename); every picture path is checked first.
Args: <numbers text, or - to keep the row's current numbers>"""
import json, os, sys
from pathlib import Path
ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
F = ROOT / 'rise_of_baa/viewer/families.json'
doc = json.load(open(F))
fams = doc['families']
row = {
    'id': 'archdevil', 'name': 'Archdevil (boss)', 'group': 'Wave 1 · V (variants of a base)', 'kind': 'V',
    'lane': 'L2', 'dir': 'rob_archdevil_claude', 'stem': 'rob_archdevil',
    'base': 'rob_devil (the Baa devil, L2 r6): its MM9 STAGE1DEMON rig, five-finger hands and clips, without the whip; '
            'new Meshy body with armour and larger horns',
    'installed': True, 'status': 'installed', 'default_clip': 'Standing',
    'numbers': sys.argv[1] if sys.argv[1] != '-' else next(r['numbers'] for r in fams if r['id'] == 'archdevil'),
    'summary': ('Installed 2026-12-11 as assets_source/engine/models/rob_archdevil.glb (coordinator: a2c read right '
                'against xm1430); binding block "L2 archdevil" in bindings_draft.yml. Candidate a2c: Meshy Smart Topology from the Archdevil HD masters, registered and warped onto '
                'the devil\'s body and carried onto its rig (MM9 STAGE1DEMON skeleton and clips, grafted MPFB hands, '
                'upright posture layer), plus four tabard cloth bones (front and back panel, two links each) keyed '
                'per clip by a damped spring, low-passed, the lower link held within 28 deg of the upper. Death and '
                'Dead: the arms turned clear of the body (the tabard and the other hand count as body) over a raised-cosine window, held into the corpse pose. '
                'LOD1 by a seam-locked reduction (no face off its texture chart). 1K head set with glowing eyes and '
                'brow flames.'),
    'look': ['The tabard is narrower than Maestro\'s and its sigil differs (accepted by the coordinator).',
             'The paint gives him a black mane, which Maestro does not have.',
             'Maestro stands with his arms crossed; this model keeps the devil\'s MM9 stand.',
             'Maestro\'s death burns him to a horned skull; this model falls as the devil does.'],
    'tiers': [{'skin': 'ad_a', 'label': 'Archdevil (672)', 'maestro': 'xm1430',
               'colours': 'red skin, black and gold armour with a red sigil, ivory ram horns, glowing yellow eyes'}],
    'pics': [['review/maestro_stand.png', 'Standing, four views, beside Maestro xm1430'],
             ['review/maestro_head.png', 'Head beside Maestro'],
             ['review/maestro_clips.png', 'AttackMelee, Death and Dead beside Maestro'],
             ['review/sheet_ad_a_stand.png', 'Standing, four views'],
             ['review/sheet_ad_a_head.png', 'Head and feet'],
             ['review/sheet_ad_a_clips.png', 'Walk, attacks'],
             ['review/sheet_ad_a_clips2.png', 'Hit, death, dead'],
             ['review/hands/a2c_death_sheet.png', 'a2c: hands in Death and Dead after the arm clear']],
}
for p, _ in row['pics']:
    assert (ROOT / row['dir'] / p).exists(), p
ids = [r['id'] for r in fams]
if 'archdevil' in ids:
    fams[ids.index('archdevil')] = row
else:
    fams.insert(ids.index('devil') + 1, row)
tmp = F.with_suffix('.json.tmp')
tmp.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + '\n')
json.load(open(tmp))
os.replace(tmp, F)
print('ROW archdevil', len(row['pics']), 'pictures')
