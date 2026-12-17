#!/usr/bin/env python3
"""Lane L8 batch 2 (2026-12-10): write the composite viewer rows (rise_of_baa/viewer/families.json) of the zombie,
ghoul, monk, bat and cerberus T candidates, and the decisions their silhouette checks raised. Rerunnable: replaces
rows and decisions with the same id. Do not rerun after the 2026-12-10 installs: it resets status and the
answered zombie_c decision (mark_installed.py and families.json hold the current state)."""
import json
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / 'viewer' / 'families.json'
GROUP = 'Wave 1 · T (colour tiers on a base)'


def pics(prefix, letters, silhouette=True):
    out = [['review/tiers_vs_maestro.png', "Maestro vs ours, every tier: front, three-quarter, side"]]
    if silhouette:
        out.append(['review/silhouette_vs_maestro.png', 'Silhouette check before tiering: Maestro\'s standing views '
                    'of every set above the base model'])
    for t in letters:
        out.append([f'review/shots_sheet_{t}.png', f'Tier {t.upper()}: viewer shots'])
    return out


ROWS = [
    {
        'id': 'zombie', 'name': 'Infected Dead, Putrid Walker (Plague Zombie flagged)', 'dir': 'rob_zombie_claude',
        'stem': 'rob_zombie', 'base': 'worlds/mm7/models/mm7_m438.glb (MM7 zombie)', 'default_clip': 'Rise',
        'numbers': 'LOD0 7,407 triangles (the base\'s); 3 regions: trousers, skin (new), headband (new, drawn as '
                   'skin); covers 87 % of the front silhouette; new clip Rise (4.8 s, Death played backwards)',
        'tiers': [
            {'skin': 'rob_zombie_a', 'label': 'Infected Dead (772)', 'maestro': 'xm1229',
             'colours': 'skin #4b4639 grey-olive, trousers #1a1613 near-black'},
            {'skin': 'rob_zombie_b', 'label': 'Putrid Walker (773)', 'maestro': 'xm1230',
             'colours': 'skin #9c96a2 pale blue-grey, trousers #2f2522 dark brown'},
        ],
        'summary': 'The MM7 zombie in Maestro\'s first two tiers: grey-olive and pale blue-grey skin, near-black and '
                   'dark brown trousers, the headband gone. Rise is its Death played backwards and slowed through '
                   'the getting-up part: it lies still, twitches, and stands. The Plague Zombie (xm1231) is not '
                   'tiered: it wears a shirt, a helmet and one boot and carries a pickaxe (decision zombie_c).',
        'look': [
            'Maestro\'s Putrid Walker holds a cleaver and has a bone peg leg; ours carries MM7\'s severed forearm '
            'prop (an attachment the binding can drop) and two legs.',
            'MM7\'s white rope belt stays; Maestro\'s zombies wear a red belt.',
            'The Plague Zombie (774) needs parts (shirt, helmet, boot, pickaxe): not tiered, see the decision.',
        ],
        'pics': pics('zombie', 'ab'),
    },
    {
        'id': 'ghoul', 'name': 'Plague, Rotting and Pestbringer Ghoul', 'dir': 'rob_ghoul_claude',
        'stem': 'rob_ghoul', 'base': 'worlds/mm7/models/mm7_m470.glb (MM7 ghoul)', 'default_clip': 'Rise',
        'numbers': 'LOD0 6,290 triangles (the base\'s); 4 regions: hair, skin (new), suit (new), the suit\'s lower '
                   'legs and torso straps (new); covers 94 % of the front silhouette; new clip Rise (4.8 s)',
        'tiers': [
            {'skin': 'rob_ghoul_a', 'label': 'Plague Ghoul (745)', 'maestro': 'xm1256',
             'colours': 'skin #ab9db0 pale lavender, shorts #3d4277 blue, hair #cfd0cf white'},
            {'skin': 'rob_ghoul_b', 'label': 'Rotting Ghoul (746)', 'maestro': 'xm1257',
             'colours': 'skin #ad9fb2, suit #6c1717 red, hair #cfd0cf white'},
            {'skin': 'rob_ghoul_c', 'label': 'Pestbringer Ghoul (747)', 'maestro': 'xm1258',
             'colours': 'skin #9c8c98, suit #1e1c1c black, hair #252624 black'},
        ],
        'summary': 'The MM7 ghoul in Maestro\'s blue shorts, red bodysuit and black bodysuit, with his pale lavender '
                   'skin. For A the suit below the knee and its torso straps are drawn as skin (knee shorts, bare '
                   'chest). MM7\'s white suit rings take the suit\'s light tones, like Maestro\'s silver slashes. '
                   'Rise as for the zombie.',
        'look': [
            'Hair: MM7\'s long mane stays a mane; Maestro\'s A and B wear a short white mohawk, C short black hair.',
            'Pestbringer: Maestro\'s black top is closed and has a shoulder pad; ours keeps the open V of MM7\'s '
            'suit, no pad.',
            'The forearm bracers take the suit colour on every tier (Maestro: only C has bracers).',
            'A\'s skin-coloured lower legs and straps keep a faint trace of the suit\'s pattern.',
        ],
        'pics': pics('ghoul', 'abc'),
    },
    {
        'id': 'monk', 'name': 'Monk, Penitent and Flagellant of Baa', 'dir': 'rob_monk_claude',
        'stem': 'rob_monk', 'base': 'worlds/mm6/models/mm6_mnk1.glb (MM6 monk)', 'default_clip': 'Standing',
        'numbers': 'LOD0 7,047 triangles (the base\'s); 4 regions: robe, rope belt (new), hem (new, a height '
                   'gradient), hood top (new, a height gradient); covers 95 % of the front silhouette',
        'tiers': [
            {'skin': 'rob_monk_a', 'label': 'Monk of Baa (781)', 'maestro': 'xm1106',
             'colours': 'robe #38291f dark brown, rope #5b4739'},
            {'skin': 'rob_monk_b', 'label': 'Penitent of Baa (782)', 'maestro': 'xm1107',
             'colours': 'robe #0b0a7a royal blue, rope #e0d820 yellow'},
            {'skin': 'rob_monk_c', 'label': 'Flagellant of Baa (783)', 'maestro': 'xm1108',
             'colours': 'robe #70140f red fading to #6e680a olive-yellow below the knees, hood #a87a10 gold, '
                        'rope #e0d820'},
        ],
        'summary': 'The MM6 hooded monk in Maestro\'s brown, royal blue and red-to-olive robes. The Flagellant\'s hem '
                   'and golden hood are soft gradients by height (a new mask step, gradient_channel.py), not hard '
                   'cuts.',
        'look': [
            'MM6\'s hood is a black void; Maestro\'s Monk and Flagellant show a face (the Flagellant blindfolded).',
            'The Penitent\'s yellow shoulder trim and white emblem are not carried over (pattern).',
            'Maestro\'s monks pray with joined hands; the pose comes from the base\'s clips.',
        ],
        'pics': pics('monk', 'abc'),
    },
    {
        'id': 'bat', 'name': 'Night, Blood and Plague Bat', 'dir': 'rob_bat_claude', 'stem': 'rob_bat',
        'base': 'worlds/mm6/models/mm6_bat.glb (MM6 bat; its cook.yml goes with the install)', 'default_clip': 'Fly',
        'numbers': 'LOD0 3,537 triangles (the base\'s); 2 regions: wing membrane, body and wing bones; covers 95 % '
                   'of the front silhouette',
        'tiers': [
            {'skin': 'rob_bat_a', 'label': 'Night Bat (760)', 'maestro': 'xm1007',
             'colours': 'membrane #7e7674 grey, body #29241f near-black'},
            {'skin': 'rob_bat_b', 'label': 'Blood Bat (761)', 'maestro': 'xm1008',
             'colours': 'membrane #a8402e red-orange, body #251b18'},
            {'skin': 'rob_bat_c', 'label': 'Plague Bat (762)', 'maestro': 'xm1009',
             'colours': 'membrane #cfa3a8 pale pink, body #3a302f'},
        ],
        'summary': 'The MM6 bat in Maestro\'s grey, red-orange and pale pink membranes over a near-black body. '
                   'Two-sided wings: export/rob_bat.cook.yml (back_faces keep) is a copy of the base\'s and must be '
                   'installed beside the GLB.',
        'look': [
            'Maestro\'s Plague Bat has large ears and dark veins on its membrane; ours keeps MM6\'s ears and '
            'membrane pattern.',
            'MM6\'s bat has red eyes on every tier.',
        ],
        'pics': pics('bat', 'abc'),
    },
    {
        'id': 'cerberus', 'name': 'Hell Hound and Cerberus', 'dir': 'rob_cerberus_claude', 'stem': 'rob_cerberus',
        'base': 'worlds/hesper/models/hh_cerberus.glb (Hesper cerberus; the tiered copy is the engine install)',
        'default_clip': 'Standing',
        'numbers': 'LOD0 12,425 + 360 (glowing maws) triangles (the base\'s); 3 regions: back sheen, hide, horns '
                   'and claws (new); covers 81 % of the front silhouette; one skin for 682-684 (one Maestro set)',
        'tiers': [
            {'skin': 'rob_cerberus_a', 'label': 'Hell Hound / Cerberus (682-684)', 'maestro': 'xm1078',
             'colours': 'hide #0f0c0b near-black (contrast 0.6), horns and claws #3a3431'},
        ],
        'summary': 'Hesper\'s three-headed hound in Maestro\'s near-black, the horns, back spines and claws darkened '
                   'so they read as part of the black body. One skin for all three rows, as Maestro drew one set.',
        'look': [
            'Hesper\'s hound has three horns per head, a spined back and a lean, hairless body; Maestro\'s is a '
            'heavy, shaggy black hound with a mane and no horns. The horns stay (dark); the mane is not there.',
            'The maws keep Hesper\'s orange glow and the hide its golden emission pulse; Maestro\'s eyes glow red.',
        ],
        'pics': pics('cerberus', 'a'),
    },
]

DECISIONS = [
    {'id': 'zombie_c', 'area': 'T batch 2', 'who': 'Zombies',
     'title': 'Plague Zombie (774): how should it be made?',
     'text': "Maestro's Plague Zombie (xm1231) wears a torn shirt, a helmet and one boot and carries a pickaxe; MM7's "
             "zombie is bare-chested in trousers, so ramps cannot reach it. The Infected Dead and Putrid Walker are "
             "tiered; this one waits.",
     'opts': [['paint', 'Colour-only tier: a shirt painted on the torso, no helmet, boot or pickaxe'],
              ['parts', 'R: the MM7 zombie plus a helmet, a boot and a pickaxe attachment (L6/L7 route)', True],
              ['reuse', "Reuse the Putrid Walker's skin for 774"]]},
]


def main():
    data = json.loads(PATH.read_text())
    ids = {r['id'] for r in ROWS}
    fams = [f for f in data['families'] if f['id'] not in ids]
    for r in ROWS:
        row = {'id': r['id'], 'name': r['name'], 'group': GROUP, 'kind': 'T', 'lane': 'L8', 'dir': r['dir'],
               'stem': r['stem'], 'base': r['base'], 'installed': False, 'status': 'candidate',
               'default_clip': r['default_clip'], 'numbers': r['numbers'], 'tiers': r['tiers'],
               'summary': r['summary'], 'look': r['look'], 'pics': r['pics']}
        fams.append(row)
    data['families'] = fams
    dec_ids = {d['id'] for d in DECISIONS}
    old = [d for d in data.get('decisions', []) if d['id'] not in dec_ids]
    old.extend(DECISIONS)
    data['decisions'] = old
    PATH.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n')
    print('WROTE', PATH, len(fams), 'families', len(old), 'decisions')


if __name__ == '__main__':
    main()
