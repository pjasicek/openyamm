#!/usr/bin/env python3
"""Lane L6: the composite rows (work/row.json) of the installed Soldier / Guard / Lieutenant of Baa and Cerberus R,
for rise_of_baa/scripts/publish_row.py. Usage: write_rows.py"""
import json
import os
from pathlib import Path

CREATURES = Path(__file__).resolve().parents[2]
GROUP = 'Wave 1 · R (retextures of a base)'

soldier = {
    'id': 'soldier',
    'name': 'Soldier, Guard and Lieutenant of Baa',
    'group': GROUP,
    'kind': 'R',
    'lane': 'L6',
    'dir': 'rob_soldier_claude',
    'stem': 'rob_soldier',
    'base': 'worlds/mm6/models/mm6_gua.glb (MM6 Guard, MM9-rig rebuild; mesh, skin, sockets, clips and LODs kept)',
    'installed': True,
    'status': 'installed',
    'default_clip': 'Standing',
    'numbers': ('LOD0 9,781 triangles (LODs 4,889 / 2,439 / 1,220, the base\'s); atlas 74.4 % body (2K) / 76.7 % head '
                '(1K), stretch p90 1.20 / 1.14, fragments 0 / 3.1 %; winding 0 inverted; shared gates: the installed '
                'Guard\'s rows (the MM9 clip set\'s known fails) plus AttackThrust\'s; spear into body Attack 4.7, '
                'Attack2 10.5, Death 14.7 mm; glaive rows equal to or better than the installed halberd. '
                'Meshy 60 credits (3 body + 3 head retextures). Grip (L7 grip_sheet, every clip at 48 fps): 0 mm '
                'over the back of the hand; v2 (sha256 cb0fdd79...) curls the finger tips, little finger 156 deg '
                '(spear) / 151 deg (glaive); v3 (installed 2026-12-11, sha256 92987fb2...) closes the left hand round '
                'the haft in Attack and Attack2 and keeps it clear of the spear and the glaive head in AttackThrust '
                '(grip lane). v4 (installed 2026-12-11, sha256 cb7016e2...): tier A\'s griffin in Maestro\'s indigo '
                'with the quilting through it, B\'s pale lavender in the tunic cloth without the black halo, the red '
                'smear above A\'s sash cleaned; meshes, clips and hand fix unchanged.'),
    'summary': ('Installed 2026-12-11 (user approved the R pilot) as assets_source/engine/models/rob_soldier.glb, with '
                'rob_soldier_spear.glb (tier A) and rob_soldier_glaive.glb (tiers B and C). The installed MM6 Guard '
                'retextured per tier: one 4K Meshy paint per tier on one new body layout (2K after one downsample), '
                'a 1K head set per tier with the coif projected from the head masters, region masks from the new '
                'paint and ramps fitted to Maestro\'s sets. Tier A thrusts the spear (AttackThrust, a retargeted '
                'two-handed spear lunge); B and C chop with the glaive (the Guard\'s Attack).'),
    'look': [
        'The helmets are ours: an open steel cap over a quilted (A), mail (B) or plated (C) coif; Maestro\'s C has a '
        'closed black visor.',
        'A short jagged edge where the coif meets the skin under the eyes; tier A has a small dark mark on the chin.',
        'The visible coif keeps Meshy\'s flat relief under the projected pattern.',
        'Tier A\'s Attack2 script clip is still the halberd\'s second chop.',
    ],
    'tiers': [
        {'skin': 'rob_soldier_a', 'label': 'Soldier of Baa (703)', 'maestro': 'xm1205',
         'colours': 'grey quilted vest with a blue griffin, blue breeches with an orange stripe, red sash, spear'},
        {'skin': 'rob_soldier_b', 'label': 'Guard of Baa (704)', 'maestro': 'xm1206',
         'colours': 'blue doublet with a white griffin, silver pauldrons painted, mail coif, glaive'},
        {'skin': 'rob_soldier_c', 'label': 'Lieutenant of Baa (705)', 'maestro': 'xm1207',
         'colours': 'black steel breastplate, red striped sleeves, red breeches with an orange stripe, dark plated coif, glaive'},
    ],
    'pics': [
        ['review/vs_maestro_a.png', 'Tier A against Maestro\'s xm1205'],
        ['review/vs_maestro_b.png', 'Tier B against Maestro\'s xm1206'],
        ['review/vs_maestro_c.png', 'Tier C against Maestro\'s xm1207'],
        ['review/head/heads_sheet_abc.png', 'Heads per tier: front, three-quarter, profile'],
        ['review/shots_sheet_spear.png', 'Tier A with the spear'],
        ['review/shots_sheet_thrust.png', 'Tier A AttackThrust'],
    ],
}

cerberus = {
    'id': 'cerberus',
    'name': 'Hell Hound and Cerberus',
    'group': GROUP,
    'kind': 'R',
    'lane': 'L6',
    'dir': 'rob_cerberus_claude',
    'stem': 'rob_cerberus',
    'base': 'worlds/hesper/models/hh_cerberus.glb (Hesper cerberus; the retextured copy is the engine install)',
    'installed': True,
    'status': 'installed',
    'default_clip': 'Standing',
    'numbers': ('LOD0 12,425 + 360 (glowing maws) triangles (the base\'s); atlas 65.5 %, stretch p90 1.42, fragments '
                '0.6 %; clips, skin and geometry byte for byte the base\'s; shared gates identical to the base (42 '
                'PASS, 2 FAIL: the base\'s LOD3 ratio); winding 0 inverted. Meshy 10 credits.'),
    'summary': ('Installed 2026-12-11 (user approved) as assets_source/engine/models/rob_cerberus.glb. Hesper\'s '
                'three-headed hound repainted by a 4K Meshy retexture from the R masters, fur darkened toward '
                'Maestro\'s near-black (FUR_GAIN 0.35), horns, spines and claws dark bone, red eye glow and a dim red '
                'maw glow. One skin for all three rows, as Maestro drew one set. Replaces L8\'s T candidate.'),
    'look': [
        'Shape (the base body stays): lean and hairless with three horns per head; Maestro\'s is heavy and maned '
        'with no horns.',
        'The fur is Meshy\'s rope-like banding; close up the head reads as fine bright strands in the viewer.',
    ],
    'tiers': [
        {'skin': 'rob_cerberus_a', 'label': 'Hell Hound / Cerberus (682-684)', 'maestro': 'xm1078',
         'colours': 'near-black fur, dark bone horns and claws, red eyes'},
    ],
    'pics': [
        ['review/vs_maestro.png', 'Maestro vs ours: front, three-quarter, side'],
        ['review/shots_sheet_a.png', 'Standing four views, Walk, Bite, Hit, Death, heads'],
    ],
}

for row in (soldier, cerberus):
    project = CREATURES / row['dir']
    for pic, _ in row['pics']:
        assert (project / pic).exists(), pic
    path = project / 'work' / 'row.json'
    tmp = path.with_name('.row.json.tmp')
    tmp.write_text(json.dumps(row, indent=1, ensure_ascii=False) + '\n')
    os.replace(tmp, path)
    print('ROW', path)
