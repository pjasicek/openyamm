#!/usr/bin/env python3
"""Lane L9: write the composite viewer row (rob_<family>_claude/work/row.json) of each installed L9 family, for
publish_row.py. Usage: l9_rows.py <family> [...]"""
import json
import sys
from pathlib import Path

C = Path(__file__).resolve().parents[2]
GROUP = 'Wave 2 · R (retextures of a base)'
ROWS = {
    'troll': {
        'name': 'Brute, Berserker and Bonebreaker Troll',
        'base': 'worlds/mm7/models/mm7_m461.glb (MM7/MM8 Troll Peasant; mesh, skin, sockets, clips, club and LODs kept)',
        'numbers': 'LOD0 7,598 triangles (the base\'s); new layout atlas 75.1 %, stretch p90 1.24, fragments 1.4 % '
                   '(base 56.4 %); winding 0 inverted; shared gates and the arm and hand gate equal to the installed '
                   'Troll; club grip 0 mm over the back of the hand; far LODs repaired (r25_12). Meshy 30 credits '
                   '(three body retextures).',
        'summary': 'Installed 2026-12-11 as assets_source/engine/models/rob_troll.glb. The installed MM7 Troll '
                   'retextured per tier: one 4K Meshy paint per tier on one new body layout (2K after one downsample), '
                   'value graded to Maestro (ratio 0.98-0.99), region masks and ramps from the new paint. Carries the '
                   'base\'s bone club.',
        'look': ['B\'s belt is riveted bronze plates (the masters had a gold rope).',
                 'C\'s skull belt was cut back to the hips before the paint (it overhung them by 15-19 px).'],
        'tiers': [('a', 'Brute Troll (742)', 'xm1250', 'spotted green skin, leopard pelt, red-brown hair'),
                  ('b', 'Berserker Troll (743)', 'xm1251', 'violet tattoo stripes, black loincloth, bronze belt'),
                  ('c', 'Bonebreaker Troll (744)', 'xm1252', 'brown lumpy skin, tiger pelt, skull belt')],
    },
    'wraith': {
        'name': 'Plague Wight, Fester Wraith and Tormented Wraith',
        'base': 'worlds/mm7/models/mm7_m430.glb (MM7 Wight; mesh, skin, sockets, clips, dagger and LODs kept)',
        'numbers': 'LOD0 6,969 triangles (the base\'s); new layout atlas 78.7 %, stretch p90 1.19, fragments 0.2 % '
                   '(base 56.2 %); winding 0 inverted; shared gates and the arm and hand gate equal to the installed '
                   'Wight; dagger grip 0 mm over the back of the hand; far LODs repaired (r25_12). Meshy 30 credits '
                   '(three body retextures).',
        'summary': 'Installed 2026-12-11 as assets_source/engine/models/rob_wraith.glb. The installed MM7 Wight '
                   'retextured per tier: one 4K Meshy paint per tier on one new body layout (2K after one downsample), '
                   'value graded to Maestro (0.94-1.00), region masks and ramps from the new paint. Carries the base\'s '
                   'dagger.',
        'look': ['C\'s see-through robe holes are painted dark, not transparent.',
                 'C\'s crown is a painted band only; its spikes are not modelled.'],
        'tiers': [('a', 'Plague Wight (769)', 'xm1223', 'dark green robe, pale hair'),
                  ('b', 'Fester Wraith (770)', 'xm1224', 'blue-violet checked satin robe'),
                  ('c', 'Tormented Wraith (771)', 'xm1225', 'grey wool robe, brown sleeves, crown band')],
    },
    'crimson_lord': {
        'name': 'Crimson Lord',
        'base': 'worlds/mm7/models/mm7_m422.glb (MM7 Vampire; mesh, skin, sockets, clips and LODs kept)',
        'numbers': 'LOD0 8,093 triangles (the base\'s); new layout atlas 73.1 %, stretch p90 1.20, fragments 1.7 %; '
                   'winding 0 inverted; shared gates and the arm and hand gate equal to the installed Vampire; far '
                   'LODs repaired (r25_12). Meshy 10 credits (one body retexture).',
        'summary': 'Installed 2026-12-11 as assets_source/engine/models/rob_crimson_lord.glb. The installed MM7 Vampire '
                   'retextured: one 4K Meshy paint on a new body layout (2K after one downsample), the head graded to '
                   'Maestro\'s gaunt grey with black hair, black boots, a charcoal belt and cuffs with dull silver '
                   'buttons (value 0.89 of Maestro\'s).',
        'look': ['The masters\' white belt, cuffs and buttons are toned down to charcoal and dull silver, as Maestro\'s '
                 'lord has no bright band.'],
        'tiers': [('a', 'Crimson Lord (740)', 'xm1218', 'black coat with a dark feather mantle, grey skin, black hair, '
                   'charcoal belt, dull silver buttons')],
    },
    'gorgon': {
        'name': 'Blight Gorgon, Gorgon Huntress and Gorgon of Baa',
        'base': 'worlds/mm7/models/mm7_m282.glb (MM7 Medusa; mesh, skin, sockets, clips, bow, arrow and LOD0 kept)',
        'numbers': 'LOD0 9,756 triangles (the base\'s); new layout atlas 76.9 %, stretch p90 1.20, fragments 0.2 % '
                   '(base 48.3 %); winding 0 inverted; shared gates and the arm and hand gate equal to the installed '
                   'Medusa; LOD1 rebuilt from LOD0 on the new islands (renders 4.0 / 22.3 against the base\'s 7.2 / '
                   '31.6), LOD2/3 repaired (r25_12). Meshy 30 credits (three body retextures).',
        'summary': 'Installed 2026-12-11 as assets_source/engine/models/rob_gorgon.glb. The installed MM7 Medusa '
                   'retextured per tier: one 4K Meshy paint per tier on one new body layout (2K after one downsample), '
                   'value graded to Maestro, C\'s snake hair taken down to Maestro\'s dark grey with the scale sheen '
                   'kept, region masks and ramps from the new paint. Carries the base\'s bow and arrow.',
        'look': ['B wears a gold bra where Maestro has a cuirass (accepted).',
                 'C\'s hair is graded to xm1102\'s dark grey-black (the paint came out pale silver).'],
        'tiers': [('a', 'Blight Gorgon (805)', 'xm1100', 'olive scales, tan skin, dark hair'),
                  ('b', 'Gorgon Huntress (806)', 'xm1101', 'green scales, green snake hair, gold bra'),
                  ('c', 'Gorgon of Baa (807)', 'xm1102', 'grey scales, fishnet sleeves, dark grey snake hair')],
    },
    'ancient_vampire': {
        'name': 'Ancient Vampire',
        'base': 'worlds/mm9/models/mm9_nosferatu.glb (MM9 Nosferatu; mesh, skin, sockets, clips and LODs kept)',
        'numbers': 'body layout 62.1 -> 80.4 %, stretch p90 1.14, fragments 0.1 %; head set re-laid 55.1 -> 71.6 %, '
                   'stretch 1.24; winding 0 inverted; shared gates and the arm and hand gate equal to the installed '
                   'Nosferatu; far LODs repaired (r25_12). Meshy 20 credits (one body, one head retexture).',
        'summary': 'Installed 2026-12-11 as assets_source/engine/models/rob_ancient_vampire.glb. The installed MM9 '
                   'Nosferatu retextured: a 4K Meshy body paint on a new body layout and a 1K head set re-laid with its '
                   'own Meshy paint from L1\'s head masters (pale ashen skin, dark sockets, amber eyes), body value '
                   'graded to Maestro xm1219 (0.99).',
        'look': ['Maestro\'s spiked sleeves are not modelled: the base robe\'s shape is kept (base-shape departure).'],
        'tiers': [('a', 'Ancient Vampire (741)', 'xm1219', 'grey robe, orange fur collar and front, pale ashen head')],
    },
    'troglodyte': {
        'name': 'Troglodyte of Baa, Infernal Troglodyte and Plague Troglodyte',
        'base': 'worlds/mm9/models/mm9_troglodyte.glb (MM9 Troglodyte; mesh, skin, clips and LODs kept)',
        'numbers': 'LOD0 9,926 triangles (the base\'s) plus 840 (B) / 1,120 (C) for the spikes; body layout 56.9 -> '
                   '65.8 %, stretch 1.22, fragments 0.2 %; open-mouth head set kept (66.5 %); winding 0 inverted; '
                   'shared gates 1905 FAIL rows against the base\'s 1910; spear grip audit PASS in the 15 clips that '
                   'hold it (it lets go in Death, Death2 and Dead); spike gates PASS on every LOD and shadow mesh; '
                   'far LODs repaired (r25_12). Meshy 60 credits (three body, three head retextures).',
        'summary': 'Installed 2026-12-11 as assets_source/engine/models/rob_troglodyte.glb with the spear '
                   'rob_troglodyte_spear.glb. The installed MM9 Troglodyte retextured per tier: a 4K Meshy body paint on a '
                   'new layout and a Meshy head paint from L1\'s head masters, values graded to Maestro (0.95-1.00). '
                   'A spear socket in the right claw, the claw closed on the shaft; the wrist turns the spear clear of the '
                   'head, legs and floor, and the spear falls to the floor in the death clips. Dorsal spikes on B and C.',
        'look': ['B: six bone-tan horn spikes on red-brown collars along the head and spine; C: eight green spines on '
                 'orange collars with a head crest (built by script, rigid on the head, neck and spine joints; hidden on A).',
                 'Ranged attacks and spells play AttackMelee2 (jaws open) from the jaw: the MM9 throw clip drove the '
                 'held spear 0.5 m into the floor.',
                 'Dead troglodytes lie on their backs, so B\'s and C\'s spikes go into the ground, as in Maestro\'s '
                 'death frames.'],
        'tiers': [('a', 'Troglodyte of Baa (730)', 'xm1214', 'green skin, orange feet and claws'),
                  ('b', 'Infernal Troglodyte (731)', 'xm1215', 'dark green with light green stripes, tan spikes'),
                  ('c', 'Plague Troglodyte (732)', 'xm1216', 'cyan skin, yellow-violet back, green spines')],
    },
    'outlaw': {
        'name': 'Outlaw, Cutthroat and Master Assassin',
        'base': 'worlds/mm6/models/mm6_thf.glb (the rebuilt MM6 Thief; mesh, skin, sockets, clips and LODs kept)',
        'numbers': 'LOD0 9,882 triangles (body 6,277, head 1,510, cape 1,599 hidden on A and B, collar fill 496 '
                   'hidden on C); body layout 75.8 %, stretch 1.19; head set 64.8 %, stretch 1.10; winding 0 inverted '
                   '(body and both daggers); shared gates 1126 FAIL rows against the base\'s 1146; LOD1 rebuilt on the new layout (0 faces off their '
                   'charts, base 111); dagger grip audit PASS on both hands (worst 0.13 cm). Meshy 80 credits (three '
                   'body, three head and two no-cloak body retextures).',
        'summary': 'Installed 2026-12-11 as assets_source/engine/models/rob_outlaw.glb with the daggers '
                   'rob_outlaw_dagger.glb and rob_outlaw_dagger_left.glb. The rebuilt MM6 Thief retextured per tier: a 4K '
                   'Meshy body paint on a new layout and a Meshy head paint from L1\'s head masters, values graded to '
                   'Maestro (0.87-0.91). A and B have no cloak (user 2026-12-11: new masters and paints, the cape hidden '
                   'per tier); C keeps it. A new low-poly dagger in each hand, shown in the attacks as the base\'s.',
        'look': ['A and B: the cloak removed, as Maestro\'s xm1208/xm1209 (the cape is hidden on every LOD and shadow '
                 'mesh); C, the Master Assassin, keeps it.',
                 'The painted sheath on A\'s masters ran past the mesh sheath; the overhang is filled with vest paint.',
                 'A and B: a collar fill under the mantle hem (a closed band skinned to the neck and spine, painted as '
                 'the vest) closes the background sliver the side views showed once the cloak was gone.'],
        'tiers': [('a', 'Outlaw (736)', 'xm1208', 'black sleeveless vest, mask, tan arms, black leggings'),
                  ('b', 'Cutthroat (737)', 'xm1209', 'dark mail skirt, brown leather, violet leggings, light grey hood'),
                  ('c', 'Master Assassin (738)', 'xm1210', 'black hooded cloak over dark leather, mask')],
    },
}
GRIPS = {'troll': 'review/grip/grip_club.png', 'wraith': 'review/grip/grip_dagger_r40.png',
         'troglodyte': 'review/grip/grip_spear_final.png', 'outlaw': 'review/grip_audit/outlaw_R_sheet.png'}
for fam in sys.argv[1:]:
    d = ROWS[fam]
    p = C / f'rob_{fam}_claude'
    pics = [[f'review/vs_maestro_{t}.png', f'Tier {t.upper()} against Maestro\'s {m}'] for t, _, m, _ in d['tiers']]
    pics += [[f'review/shots_sheet_{t}.png', f'Tier {t.upper()} clips'] for t, _, _, _ in d['tiers']]
    if fam in GRIPS:
        pics.append([GRIPS[fam], 'Grip gate'])
    for path, _ in pics:
        assert (p / path).exists(), path
    row = {'id': fam, 'name': d['name'], 'group': GROUP, 'kind': 'R', 'lane': 'L9', 'dir': p.name,
           'stem': f'rob_{fam}', 'base': d['base'], 'installed': True, 'status': 'installed',
           'default_clip': 'Standing', 'numbers': d['numbers'], 'summary': d['summary'], 'look': d['look'],
           'tiers': [{'skin': f'rob_{fam}_{t}', 'label': label, 'maestro': m, 'colours': colours}
                     for t, label, m, colours in d['tiers']],
           'pics': pics}
    (p / 'work' / 'row.json').write_text(json.dumps(row, indent=1) + '\n')
    print('WROTE', p / 'work' / 'row.json')
