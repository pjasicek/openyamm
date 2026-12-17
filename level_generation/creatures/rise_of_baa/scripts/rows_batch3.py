#!/usr/bin/env python3
"""Lane L8 batch 3 (2026-12-10): the composite viewer rows (rise_of_baa/viewer/families.json) of the wave 2 T
families, and the decisions their silhouette checks raised.

- Families that passed the silhouette check get a pending row (tier list: skin, label, Maestro set) in their
  project's work/row.json, which rob_review_viewer.py and tiers_vs_maestro.py read; the family's build fills in
  colours, numbers, summary, look and pics there, and publish_row.py copies it into families.json once its viewer
  is built and checked. An existing work/row.json or published row is never overwritten.
- Families flagged before tiering (silhouette far from Maestro's) get a "blocked" row with their sheets and a
  decision with the recommended kind. They are rewritten on every run.

Written atomically (temp file + os.replace): the composite page may be reading it.

    rows_batch3.py

Do not rerun after 2026-12-10: the user decided the flags (rows_decisions_20261210.py holds the current rows)."""
import json
import os
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / 'viewer' / 'families.json'
GROUP = 'Wave 2 · T (colour tiers on a base)'

PASSED = [
    ('corrupted_angel', 'Corrupted Angel', 'worlds/mm7/models/mm7_m150.glb (MM7 angel)',
     [('a', 'Corrupted Angel (658-660)', 'xm1002w')]),
    ('skeleton', 'Blight Skeleton, Bone Knight and Grave Knight', 'worlds/mm7/models/mm7_m398.glb (MM7 skeleton warrior)',
     [('a', 'Blight Skeleton (799)', 'xm1199'), ('b', 'Bone Knight (800)', 'xm1200'),
      ('c', 'Grave Knight (801)', 'xm1201')]),
    ('griffin', 'Corrupted, Razorclaw and Fallen Griffin', 'worlds/mm7/models/mm7_m258.glb (MM7 griffin)',
     [('a', 'Corrupted Griffin (784)', 'xm1082'), ('b', 'Razorclaw Griffin (785)', 'xm1083'),
      ('c', 'Fallen Griffin (786)', 'xm1084')]),
    ('harpy', 'Plague, Carrion and Evil Harpy', 'worlds/mm7/models/mm7_m262.glb (MM7 harpy)',
     [('a', 'Plague Harpy (787)', 'xm1085'), ('b', 'Carrion Harpy (788)', 'xm1086'),
      ('c', 'Evil Harpy (789)', 'xm1087')]),
    ('roc', 'Carrion, Corrupted and Fallen Roc', 'worlds/mm7/models/mm7_m390.glb (MM7 roc)',
     [('a', 'Carrion Roc (793)', 'xm1193'), ('b', 'Corrupted Roc (794)', 'xm1194'),
      ('c', 'Fallen Roc (795)', 'xm1195')]),
    ('hydra', 'Plague, Rotting and Doom Hydra', 'worlds/mm7/models/mm7_m266.glb (MM7 hydra, five heads)',
     [('a', 'Plague Hydra (790)', 'xm1088'), ('b', 'Rotting Hydra (791)', 'xm1089'),
      ('c', 'Doom Hydra (792)', 'xm1090')]),
    ('djinn', 'Corrupted, Withered and Fallen Djinn', 'worlds/mm6/models/mm6_djn.glb (MM6 djinn)',
     [('a', 'Corrupted Djinn (766)', 'xm1067'), ('b', 'Withered Djinn (767)', 'xm1068'),
      ('c', 'Fallen Djinn (768)', 'xm1069')]),
    ('titan', 'Corrupted, Fallen and Doom Titan', 'worlds/mm7/models/mm7_m414.glb (MM7 titan)',
     [('a', 'Corrupted Titan (757)', 'xm1211'), ('b', 'Fallen Titan (758)', 'xm1212'),
      ('c', 'Doom Titan (759)', 'xm1213')]),
    ('drake', 'Plague, Venom and Black Drake', 'worlds/mm8/models/mm8_m560.glb (MM8 wyvern)',
     [('a', 'Plague Drake (751)', 'xm1226'), ('b', 'Venom Drake (752)', 'xm1227'),
      ('c', 'Black Drake (753)', 'xm1228')]),
    ('dragon', 'Venom, Frost, Inferno, Rotting, Void and Ashen Dragon', 'worlds/mm7/models/mm7_m182.glb (MM7 dragon)',
     [('a', 'Venom Dragon (748)', 'xm1025'), ('b', 'Frost Dragon (749)', 'xm1026'),
      ('c', 'Inferno Dragon (750)', 'xm1027'), ('d', 'Rotting Dragon (754)', 'xm1431'),
      ('e', 'Void Dragon (755)', 'xm1432'), ('f', 'Ashen Dragon (756)', 'xm1262')]),
    ('earth_elemental', 'Cracked, Blight Terra and Magma Elemental',
     'worlds/mm8/models/mm8_m504.glb (MM8 earth elemental)',
     [('a', 'Cracked Elemental (814)', 'xm1037'), ('b', 'Blight Terra Elemental (815)', 'xm1038'),
      ('c', 'Magma Elemental (816)', 'xm1039')]),
]

FLAGGED = [
    ('spider', 'Dread, Wolf and Black Widow Spider', 'worlds/mm6/models/mm6_spi1.glb (MM6 spider)',
     [('a', 'Dread Spider (733)', 'xm1203'), ('b', 'Wolf Spider (734)', 'xm1202'),
      ('c', 'Black Widow Spider (735)', 'xm1204')],
     'Not tiered: Maestro\'s spiders stand on very long, thin, arched legs (the legs are about three times the body '
     'height) under a small body and a large round abdomen; MM6\'s spider is a squat tarantula with short, thick, '
     'striped legs. MM7\'s spider (mm7_m402) has the large abdomen but low, red-furred legs; the Xeen spider is the MM6 '
     'mesh. Wolf Spider\'s yellow-and-purple pattern and the Black Widow\'s hairy abdomen are patterns ramps cannot draw.',
     [('review/silhouette_vs_maestro.png', 'Maestro\'s three sets above MM6\'s spider'),
      ('review/silhouette_alt_mm7_m402.png', 'The same sets above MM7\'s spider (mm7_m402), the nearest other base')],
     ('spider_kind', 'Dread, Wolf and Black Widow Spider (733-735): how should they be made?',
      'Maestro\'s long-legged spiders differ from every installed spider (sheets on the Spiders page).',
      [('n', 'N: a new long-legged spider from Maestro\'s masters (L1 masters, Meshy, own rig)', True),
       ('v', 'V: MM6\'s spider with its leg bones lengthened and repainted (clips re-timed)'),
       ('t', 'T anyway on MM6\'s squat spider (colour only; the silhouette stays a tarantula)')])),
    ('serpentfly', 'Serpentfly, Venom and Plague Serpentfly', 'worlds/mm6/models/mm6_drg1.glb (MM6 dragon)',
     [('a', 'Serpentfly (724)', 'xm1028'), ('b', 'Venom Serpentfly (725)', 'xm1029'),
      ('c', 'Plague Serpentfly (726)', 'xm1030')],
     'Not tiered: Maestro\'s Serpentfly is a legless serpent hanging in an S under dragonfly wings; the planned base '
     'mm6_drg1 is a four-legged dragon with bat wings. MM9\'s dragonfly (worlds/mm9/models/mm9_dfly.glb) is exactly '
     'Maestro\'s shape (S-shaped serpent body, four dragonfly wings at the head) and carries its own MM9 clips.',
     [('review/silhouette_vs_maestro.png', 'Maestro\'s three sets above MM6\'s dragon (the planned base)'),
      ('review/silhouette_alt_mm9_dfly.png', 'The same sets above MM9\'s dragonfly, which matches them')],
     ('serpentfly_base', 'Serpentflies (724-726): which base?',
      'The planned base, MM6\'s dragon, is a legged dragon; MM9\'s dragonfly is Maestro\'s serpent-with-dragonfly-wings '
      'shape. A T on it is engine content bound outside MM9 (the model would be copied as rob_serpentfly.glb).',
      [('mm9', 'T on MM9\'s dragonfly (mm9_dfly): same shape, ramps for green, red and the green-to-blue Plague', True),
       ('n', 'N: a new model from Maestro\'s masters'),
       ('t', 'T anyway on MM6\'s dragon (colour only)')])),
    ('storm_elemental', 'Whispering, Tempest and Storm Elemental', 'worlds/mm6/models/mm6_aie1.glb (MM6 air elemental)',
     [('a', 'Whispering Elemental (817)', 'xm1034'), ('b', 'Tempest Elemental (818)', 'xm1035'),
      ('c', 'Storm Elemental (819)', 'xm1036')],
     'Not tiered: Maestro\'s storm elementals are a muscular, translucent cyan torso with fists above a whirling '
     'tornado tail; MM6\'s air elemental is a faceless whirlwind cone (shells). MM6\'s djinn (mm6_djn) has that '
     'torso-over-whirl shape. Storm\'s lightning streaks would be an emissive pattern.',
     [('review/silhouette_vs_maestro.png', 'Maestro\'s three sets above MM6\'s air elemental (the planned base)'),
      ('review/silhouette_alt_mm6_djn.png', 'The same sets above MM6\'s djinn, which has their shape')],
     ('storm_base', 'Storm elementals (817-819): which base?',
      'MM6\'s air elemental is a whirlwind cone; Maestro shows a muscular cyan torso over a tornado. MM6\'s djinn has '
      'that shape; it is also the base of the Rise of Baa djinns (766-768), so the two families would share a body.',
      [('djinn', 'T on MM6\'s djinn, translucent cyan, the tail as a whirl (an emissive lightning pattern on C)', True),
       ('n', 'N: a new model from Maestro\'s masters'),
       ('t', 'T anyway on MM6\'s air elemental (colour only)')])),
    ('fire_elemental', 'Smoldering, Flame and Energy Elemental', 'worlds/mm6/models/mm6_fie1.glb (MM6 fire elemental)',
     [('a', 'Smoldering Elemental (808)', 'xm1040'), ('b', 'Flame Elemental (809)', 'xm1041'),
      ('c', 'Energy Elemental (810)', 'xm1042')],
     'Not tiered: Maestro\'s fire elementals are human figures (a dark-skinned woman wreathed in flames, a man inside '
     'a fire aura, a glossy blue man with white lightning seams), floating with one knee raised; MM6\'s fire '
     'elemental is a flame shell with no body inside.',
     [('review/silhouette_vs_maestro.png', 'Maestro\'s three sets above MM6\'s fire elemental')],
     ('fire_elemental_kind', 'Smoldering, Flame and Energy Elemental (808-810): how should they be made?',
      'Maestro shows human figures in fire (A, B) and a blue energy man (C); MM6\'s fire elemental is a body-less flame '
      'shell.',
      [('n', 'N: a humanoid body (masters, Meshy, humanoid rig) with MM6\'s flame shells around it for A and B, '
             'emissive seams for C', True),
       ('t', 'T anyway on MM6\'s flame shell (colour only; blue for Energy)')])),
]

DIRE_WOLF_DECISION = (
    'dire_wolf', 'Dire Wolf Yearling (910-912): a new model?',
    'Rise of Baa\'s rows 910-912 use MM8\'s own Dire Wolf A sprite (m513, no tint) at the same height (160) and radius '
    '(100) as MM8\'s Dire Wolf A, so they already look like the installed MM8 wolf\'s first skin; Maestro made no art '
    'for them. Lane L8 made no model; the draft binding points at mm8_wolf with skin wolf_a.',
    [('bind', 'Bind 910-912 to the installed MM8 wolf, skin wolf_a (no new model)', True),
     ('t', 'T: a rob_dire_wolf with a younger, lighter or smaller look (say which)')])


def row_for(fam, name, base, tiers, status):
    return {'id': fam, 'name': name, 'group': GROUP, 'kind': 'T', 'lane': 'L8', 'dir': f'rob_{fam}_claude',
            'stem': f'rob_{fam}', 'base': base, 'installed': False, 'status': status, 'default_clip': None,
            'numbers': '', 'summary': '', 'look': [],
            'tiers': [{'skin': f'rob_{fam}_{letter}', 'label': label, 'maestro': maestro, 'colours': ''}
                      for letter, label, maestro in tiers],
            'pics': [['review/silhouette_vs_maestro.png',
                      'Silhouette check before tiering: Maestro\'s standing views of every set above the base model']]}


def main():
    data = json.loads(PATH.read_text())
    rows = {r['id']: r for r in data['families']}
    for fam, name, base, tiers in PASSED:
        if fam in rows and rows[fam].get('summary') == 'Candidate in progress (lane L8 batch 3).':
            data['families'].remove(rows.pop(fam))  # an unbuilt row from the first run of this script
        pending = PATH.parents[2] / f'rob_{fam}_claude' / 'work' / 'row.json'
        if fam not in rows and not pending.exists():
            r = row_for(fam, name, base, tiers, 'candidate')
            r['summary'] = 'Candidate in progress (lane L8 batch 3).'
            pending.write_text(json.dumps(r, indent=1, ensure_ascii=False) + '\n')
            print('ROW pending', pending)
    decisions = {d['id']: d for d in data['decisions']}
    for fam, name, base, tiers, why, pics, (did, title, text, opts) in FLAGGED:
        r = row_for(fam, name, base, tiers, 'blocked')
        r['kind'] = 'T (flagged)'
        r['summary'] = why
        r['pics'] = [list(p) for p in pics]
        r['look'] = [f'Waiting for your decision "{title}" (Decisions page).']
        stem = base.split()[0]
        short = Path(stem).stem.split('_', 1)[1]
        r['viewer_source'] = 'assets_source/' + stem
        r['viewer_models'] = [[f'{short}_{x}', f'{Path(stem).stem} skin {x.upper()} (the base, untiered)']
                              for x in 'abc']
        r['default_clip'] = None
        if fam in rows:
            rows[fam].clear()
            rows[fam].update(r)
        else:
            data['families'].append(r)
        print('ROW flagged', fam)
        d = {'id': did, 'area': 'T batch 3', 'who': name, 'title': title, 'text': text,
             'opts': [[o[0], o[1]] + ([True] if len(o) > 2 and o[2] else []) for o in opts]}
        if did in decisions:
            decisions[did].clear()
            decisions[did].update(d)
        else:
            data['decisions'].append(d)
    did, title, text, opts = DIRE_WOLF_DECISION
    d = {'id': did, 'area': 'T batch 3', 'who': 'Dire Wolf Yearling', 'title': title, 'text': text,
         'opts': [[o[0], o[1]] + ([True] if len(o) > 2 and o[2] else []) for o in opts]}
    if did in decisions:
        decisions[did].clear()
        decisions[did].update(d)
    else:
        data['decisions'].append(d)
    tmp = PATH.with_name('.families.json.tmp')
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n')
    os.replace(tmp, PATH)
    print('WROTE', PATH)


if __name__ == '__main__':
    main()
