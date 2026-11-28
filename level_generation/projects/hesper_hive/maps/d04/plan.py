#!/usr/bin/env python3
"""D04 Spawning Pits (S): the plan's numbers. Run it to check the links and redraw plan.svg, plan.png and the tables in
PLAN.md. The builder writes gen.py from these outlines and heights (lane K3).

Matched to lane K2's paintings (concept/kreegfall_art/d04): the descent (room 2), the spawning hall with four
octagonal egg pits and a rear gallery (room 3), the brood nest with its raised-rim pool, tusk ring and rear dais
(room 15)."""
import math
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from plan_draw import Room, Link, run, rect, ngon, clip  # noqa: E402

PIT_C = (0, 3583)
PIT = ngon(PIT_C, 960, 12)
NEST_C = (0, 6597)
NEST = ngon(NEST_C, 1280, 16)
HALL_PITS = [(-448, 1440), (448, 1440), (-448, 2112), (448, 2112)]
CLUSTERS = [[round(NEST_C[0] + 960 * math.cos(math.radians(a))), round(NEST_C[1] + 960 * math.sin(math.radians(a)))]
            for a in (0, 60, 120, 180, 240, 300)]
TUSKS = [[round(NEST_C[0] + 760 * math.cos(math.radians(a))), round(NEST_C[1] + 760 * math.sin(math.radians(a)))]
         for a in range(15, 360, 30)]

R = Room
rooms = [
    R(1, 'room:canal', 'Birth Canal', rect(-384, -640, 384, 0), 0, 384, 'chitin',
      'Arrival; exit door in the south wall to Kreegfall. 2 fire bowls flank the exit (light 600, orange). '
      '1 Brood pack (slot 1, 3).'),
    R(2, 'room:stair', 'The Descent', rect(-224, 32, 224, 1056), 0, 384, 'membrane',
      'Painting d04_a. Ramp down to the north (no steps). Egg niches in both walls: four wall panels 192 × 256 of '
      'the busy flesh, each with an egg-sac decoration glowing red (light 300, [255, 90, 50]) at y 250, 650 on each '
      'side. The iris to the Spawning Hall at its foot.', slope='n', to=-256),
    R(3, 'room:gallery', 'Spawning Hall', rect(-896, 1088, 896, 2624), -256, 448, 'brood',
      'Painting d04_b. Rib vault (bone beams E-W every 384). Four octagonal egg pits (8-gon r 240, levels at -352, '
      'ichor floor) at (±448, 1440) and (±448, 2112), one egg cluster in each (hatch on entry, 2 Brood each); the '
      'floor between them is the cross walkway. Rear gallery: level rect(-896, 2368, 896, 2624) at -96, parapet 48 '
      'of bone along its south edge, a flight up at its west end from (-760, 2180) to (-760, 2368). The horned iris '
      'to the Lesser Pit is in the north wall at the gallery level (sill 160). Chitin pilasters (ends 64) frame flesh '
      'panels. 2 Brood packs (slot 1). Lights: the four pits glow (height -330, 600, [255, 90, 40], pulse), a fire '
      'bowl each side of the iris (450).',
      features=[('liquid', ngon(c, 240, 8)) for c in HALL_PITS] +
               [('level', rect(-896, 2368, 896, 2624)), ('flight', ((-760, 2180), (-760, 2368))),
                ('spot', HALL_PITS)]),
    R(4, 'room:cells', 'Hatching Cells', rect(-1824, 1216, -928, 1984), -256, 128, 'nest',
      'Low nest room. 1 Brood pack (slot 1) and 1 crawler pack (slot 2). Green nest glow in both niche mouths (450). '
      'The Egg Vault\'s secret door is its west wall.'),
    R(5, 'room:niche_w', 'Nest niche', rect(-1760, 960, -1472, 1184), -224, 32, 'nest',
      'Hoard Gizzard chest (treasure 5, 2 items).'),
    R(6, 'room:niche_e', 'Nest niche', rect(-1280, 960, -992, 1184), -224, 32, 'nest', 'Egg litter; empty.'),
    R(7, 'room:vault', 'Egg Vault', rect(-2560, 1344, -1856, 1856), -256, 160, 'nest',
      'Ichor cask (Personality, sulphur yellow). Hoard Gizzard (treasure 6, 3 items, 2,000 gold). 1 fire bowl (500).',
      kind='secret'),
    R(8, 'room:slime_stair', 'Slime Stair', rect(-1888, 2016, -1504, 3303), -512, 128, 'membrane',
      '8 steps of 32 rising south to the Hatching Cells (floor -512 at its north end).', slope='s', to=-256),
    R(9, 'room:ledge_w', 'Brood Ledge', rect(-1888, 3335, -959, 3831), -512, -64, 'brood',
      'West ledge of the Lesser Pit. Ichor cask (Endurance, sickly green). 1 crawler pack (slot 2).'),
    R(10, 'room:run', 'Feeding Run', rect(928, 1216, 1824, 1984), -256, 128, 'brood',
      'Gnawed carcass on a trough (platform rect(1344, 1344, 1696, 1472), rise 48). 2 crawler packs (slot 2). '
      '1 fire bowl (600).'),
    R(11, 'room:ramp', 'Crawler Ramp', rect(1504, 2016, 1888, 3303), -512, 128, 'membrane',
      'Ramp (no steps) rising south (floor -512 at its north end).', slope='s', to=-256),
    R(12, 'room:den', 'Crawler Den', rect(959, 3335, 1888, 3831), -512, -64, 'nest',
      'East ledge of the Lesser Pit. Hoard Gizzard (treasure 5, 2 items). 3 acid crawlers placed (HH Crawler B). '
      'Green vein glow (500).'),
    R(13, 'room:lesser_pit', 'The Lesser Pit', PIT, -768, 448, 'pit',
      'The vertical moment. Bone catwalk N-S at -96 (floating platform x -128..128, base -128, rise 32, bone '
      'underside) from the south iris to the north doorway, 672 above the floor. Terraces at -512: the 12-gon west '
      'of x -480 and east of x 480 (levels), each with a flight from the pit floor (-768). Pit floor: 3 egg clusters '
      'at (-280, 3272), (300, 3292), (-300, 3912) in shallow ichor beds (levels at -800). Hoard Gizzard on the floor '
      'at (300, 3912) (treasure 5). Lights: 3 bed glows (height -760, 800, pulse); the catwalk is dark.',
      spec='ngon((0, 3583), 960, 12)',
      features=[('level', clip(PIT, 0, -480, 'lt')), ('level', clip(PIT, 0, 480, 'gt')),
                ('liquid', rect(-420, 3132, -140, 3412)), ('liquid', rect(160, 3152, 440, 3432)),
                ('liquid', rect(-440, 3772, -160, 4052)), ('catwalk', rect(-128, 2656, 128, 4510)),
                ('flight', ((-300, 3112), (-600, 3372))), ('flight', ((300, 3112), (600, 3372))),
                ('spot', [(-280, 3272), (300, 3292), (-300, 3912)]), ('prop', rect(260, 3882, 340, 3942))]),
    R(14, 'room:bridge', 'Bone Bridge', rect(-448, 4542, 448, 5310), -480, 384, 'pit',
      'Ichor channel (liquid, acid: 10 Body damage every 2 s in it). Bone bridge x -128..128, base -128, rise 32 '
      '(top -96), from wall to wall. 2 channel glows (height -460, 700, pulse).',
      features=[('liquid', rect(-448, 4542, 448, 5310)), ('catwalk', rect(-128, 4542, 128, 5310))]),
    R(15, 'room:mother_pit', 'The Brood Nest', NEST, -96, 896, 'pit',
      'Painting d04_c. Ribbed dome (ceiling level 1280, top_scale 0.35; bone beams from the walls to the crown). The '
      'raised-rim pool: 12-gon r 640 at the centre, level at -160 (ichor), its rim a parapet 64 high and 48 thick '
      'with two gaps (west and east, 192 wide). A ring of twelve bone tusks (decorations, K6) at radius 760. Six egg '
      'clusters (groups 41-46) at radius 960 between the tusks. Hanging egg sacs from the ribs (K6 dressing). The '
      'Brood Mother (boss, group 40) in the pool. Rear dais before the Hoard: platforms rect(-384, 7480, 384, 7820) '
      'rise 48 and rect(-320, 7560, 320, 7820) base 48 rise 48 (two steps, top 0). Lights: the pool (height -120, '
      '1400, [255, 80, 40], pulse 0.25), each cluster (450, green, off when it dies), 2 fire bowls on the dais (600).',
      kind='boss', spec='ngon((0, 6597), 1280, 16)',
      features=[('liquid', ngon(NEST_C, 640, 12)), ('spot', CLUSTERS), ('prop', rect(-384, 7480, 384, 7820))] +
               [('pillar', rect(x - 24, y - 24, x + 24, y + 24)) for x, y in TUSKS]),
    R(16, 'room:hoard', 'Brood Hoard', rect(-288, 7884, 288, 8460), 0, 384, 'chitin',
      'Sealed by living chitin until the Brood Mother dies. War Coffer (treasure 6, 4 items, 6,000 gold). '
      '1 fire bowl (500).'),
]

links = [
    Link('room:canal', 'room:stair', 'open', 256, True),
    Link('room:stair', 'room:gallery', 'iris', 256, True, note='Painting d04_a\'s iris at the foot of the descent.'),
    Link('room:gallery', 'room:cells', 'open', 224),
    Link('room:gallery', 'room:run', 'open', 224),
    Link('room:cells', 'room:niche_w', 'open', 224),
    Link('room:cells', 'room:niche_e', 'open', 224),
    Link('room:cells', 'room:vault', 'secret', 192, note='Membrane leaf in the wall texture; perception 15.'),
    Link('room:cells', 'room:slime_stair', 'open', 224),
    Link('room:slime_stair', 'room:ledge_w', 'open', 224),
    Link('room:ledge_w', 'room:lesser_pit', 'open', 256, note='Onto the west terrace (-512).'),
    Link('room:run', 'room:ramp', 'open', 224),
    Link('room:ramp', 'room:den', 'open', 224),
    Link('room:den', 'room:lesser_pit', 'open', 256, note='Onto the east terrace (-512).'),
    Link('room:gallery', 'room:lesser_pit', 'iris', 224, True,
         note='Horned iris from the rear gallery onto the catwalk: sill 160 (at -96). Opens both ways.'),
    Link('room:lesser_pit', 'room:bridge', 'open', 224, True, note='Catwalk to bridge, at -96.'),
    Link('room:bridge', 'room:mother_pit', 'open', 256, True, note='Onto the nest floor (-96).'),
    Link('room:mother_pit', 'room:hoard', 'sealed', 224, True, note='From the dais top (0); opens when group 40 dies.'),
]

plan = {
    'title': 'D04 Spawning Pits (S) · hh_d04.blv',
    'subtitle': 'Under the Clutch Fields. Boss: the Brood Mother. Numbers = PLAN.md room table.',
    'rooms': rooms, 'links': links, 'start': 'room:canal',
    'critical': ['room:canal', 'room:stair', 'room:gallery', 'room:lesser_pit', 'room:bridge', 'room:mother_pit',
                 'room:hoard'],
    'exit': ('room:canal', (0, -640)),
}

if __name__ == '__main__':
    errs = run(plan, HERE)
    sys.exit(1 if errs else 0)
