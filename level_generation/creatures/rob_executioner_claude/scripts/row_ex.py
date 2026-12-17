#!/usr/bin/env python3
"""Composite viewer row of the Archdevil Executioner (installed 2026-12-11, e3), inserted after the Archdevil's row or
replaced in place (copy of rob_archdevil_claude row_ad.py). Written atomically (temp file, parse check, rename);
every picture path is checked first. Args: <numbers text>"""
import json, os, sys
from pathlib import Path
ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
F = ROOT / 'rise_of_baa/viewer/families.json'
doc = json.load(open(F))
fams = doc['families']
row = {
    'id': 'executioner', 'name': 'Archdevil Executioner', 'group': 'Wave 1 · V (variants of a base)', 'kind': 'V',
    'lane': 'L2', 'dir': 'rob_executioner_claude', 'stem': 'rob_executioner',
    'base': 'rob_devil (the Baa devil, L2 r6): its MM9 STAGE1DEMON rig, five-finger hands and clips, with a heavier '
            'body; new Meshy body with vest, pteruges and greaves; a scythe prop on a right-hand socket',
    'installed': True, 'status': 'installed', 'default_clip': 'Standing',
    'numbers': sys.argv[1],
    'summary': ('Installed 2026-12-11 as assets_source/engine/models/rob_executioner.glb and '
                'rob_executioner_scythe.glb (orchestrator 2: e2 accepted, then the eye tint e3); binding block '
                '"L2 executioner" in bindings_draft.yml with the Scythe attachment. Head round: pointed ears, a black '
                'beard on the body paint, and a 1K head set from L1\'s head turnaround (retexture_head_v2) with '
                'orange burning eyes and brow flames (emission 1.0,0.28,0.01, Maestro\'s eye median). Meshy Smart Topology from the Executioner HD masters, registered onto the '
                'devil\'s body, inflated to the masters\' heavier arms, shoulders and legs (up to 1.5 cm), carried onto '
                'the devil\'s rig with the skirt strips weighted as strips. The scythe (Meshy, blade lengthened 1.5x, '
                'haft 0.95 of his height) is a separate GLB on the socket node Scythe under the right hand (actors.yml '
                'attachment): fist solved on its round wrap, held upright with the blade forward over every clip, kept '
                'out of the floor and the body by a wrist turn, and in Death let go so it tips over and lies beside the '
                'corpse. The swing is MM9\'s AttackMelee with the hold. Arms turned out of the heavier torso where '
                'MM9\'s clips bring them in.'),
    'look': ['Maestro holds the scythe in his left hand; the brief puts it in the right (as here).',
             'Maestro floats with a raised knee; this model stands on both feet (the masters\' choice).',
             'The swing is a diagonal cut from high right to low left; Maestro\'s is a flat sweep at hip height.',
             'The flames\' cores read light yellow-orange in this viewer (ACES tone mapping); the engine adds the emission untone-mapped, about sRGB 255,136,25 at the core.'],
    'tiers': [{'skin': 'ex_a', 'label': 'Executioner A (667)', 'maestro': 'xm1024',
               'colours': 'maroon skin, black scale vest with gold skull and point-down pentagram, red and black '
                          'pteruges, olive-gold greaves, ivory horns, glowing eyes'},
              {'skin': 'ex_b', 'label': 'Executioner B (668)', 'maestro': 'xm1024',
               'colours': 'oxblood skin, bronze trim'},
              {'skin': 'ex_c', 'label': 'Executioner C (669, 671)', 'maestro': 'xm1024',
               'colours': 'charcoal and steel'}],
    'pics': [['review/maestro_stand.png', 'Standing, four views, beside Maestro xm1024'],
             ['review/maestro_head.png', 'Head beside Maestro'],
             ['review/maestro_clips.png', 'The swing, Death and Dead beside Maestro'],
             ['review/sheet_ex_a_stand.png', 'Standing, four views'],
             ['review/sheet_ex_a_head.png', 'Head and feet'],
             ['review/sheet_ex_a_clips.png', 'Walk; the swing: windup, side, sweep'],
             ['review/sheet_ex_a_clips2.png', 'Sweep from the front, hit, the scythe falling, Death, Dead'],
             ['review/head_tiers_e3.png', 'Heads of the three tiers, front and three-quarter (orange eyes, e3)'],
             ['review/sheet_ex_b_stand.png', 'Tier B'],
             ['review/sheet_ex_c_stand.png', 'Tier C'],
             ['review/hands/e2_grip_sheet.png', 'The fist on the scythe (Standing, Walking, the swing)'],
             ['review/scythe_lods.png', 'The scythe\'s four levels, each with its own texture']],
}
for p, _ in row['pics']:
    assert (ROOT / row['dir'] / p).exists(), p
ids = [r['id'] for r in fams]
if 'executioner' in ids:
    fams[ids.index('executioner')] = row
else:
    fams.insert(ids.index('archdevil') + 1, row)
tmp = F.with_suffix('.json.tmp')
tmp.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + '\n')
json.load(open(tmp))
os.replace(tmp, F)
print('ROW executioner', len(row['pics']), 'pictures')
