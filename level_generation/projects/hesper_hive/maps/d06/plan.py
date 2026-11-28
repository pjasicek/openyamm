#!/usr/bin/env python3
"""D06 The Gullet (M): the plan's numbers. Run it to check the links and redraw plan.svg, plan.png and the tables in
PLAN.md. The builder writes gen.py from these outlines and heights (lane K3)."""
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from plan_draw import Room, Link, run, rect, ngon, clip  # noqa: E402

LIPS = [[-768, -384], [768, -384], [704, 256], [256, 448], [-256, 448], [-704, 256]]
STOMACH = [[-960, 5492], [960, 5492], [1408, 5940], [1408, 7348], [960, 7796], [-960, 7796], [-1408, 7348],
           [-1408, 5940]]
COIL = [[640, 8244], [640, 9216], [-1600, 9216], [-1600, 8800]]
TEETH = [rect(x - 48, 160, x + 48, 256) for x in (-576, -320, 320, 576)]

R = Room
rooms = [
    R(1, 'room:lips', 'The Lips', LIPS, 0, 320, 'maw',
      'Arrival; exit in the south wall. Cave walls (rough 128/48). Four tooth ridges: horn pillars rect(x-48, 160, '
      'x+48, 256) at x = -576, -320, 320, 576. 2 Kreegan Overseers (placed, guard post) and 2 fire bowls by the exit '
      '(600, orange).', features=[('pillar', t) for t in TEETH]),
    R(2, 'room:tongue', 'Tongue Ramp', rect(-224, 480, 224, 1760), 0, 320, 'throat',
      'Ramp down to the north (no steps); ceiling slopes with it (ceiling_slope to -64). Ribs: bone beams across '
      'every 256. Unlit.', slope='n', to=-384),
    R(3, 'room:pharynx', 'The Pharynx', ngon((0, 2442), 704, 8), -384, 256, 'throat',
      'Junction. Dome (ceiling level 448, top_scale 0.4), membrane ceiling. 1 Brood pack (slot 1), 1 Overseer '
      '(placed). 2 fire bowls (600). The breath is loudest here (sound hh_amb_gullet, radius 3000).',
      spec='ngon((0, 2442), 704, 8)'),
    R(4, 'room:windpipe', 'Windpipe', rect(-1600, 2234, -682, 2650), -384, -64, 'throat',
      'Ribbed tunnel west (bone beams every 256). 1 crawler pack (slot 2). Unlit.'),
    R(5, 'room:lung', 'The Lung', rect(-3392, 1920, -1632, 4224), -384, 256, 'lung',
      'Spongy chamber: five alveolus pillars (rock-island outlines, 8-gon r 192) at (-2900, 2400), (-2200, 2500), '
      '(-2600, 3150), (-3000, 3800), (-2050, 3700). 2 Bile Bloats (slot 3) and 1 Brood pack (slot 1). Hoard Gizzard '
      '(treasure 5) at (-3200, 2100). 3 glow sacs (K6 prop, 450, pale [255, 150, 150]). The Air Sac\'s secret '
      'leaf is in the west wall.',
      features=[('pillar', ngon(c, 192, 8)) for c in ((-2900, 2400), (-2200, 2500), (-2600, 3150), (-3000, 3800),
                                                      (-2050, 3700))]),
    R(6, 'room:air_sac', 'Air Sac', rect(-4032, 2560, -3424, 3136), -384, -64, 'membrane',
      'Secret. Ichor cask (Luck, pale white). Hoard Gizzard (treasure 6, 3 items, 3,000 gold). 1 glow sac (400).',
      kind='secret'),
    R(7, 'room:sal_duct', 'Salivary Duct', rect(682, 2234, 1600, 2650), -384, -64, 'throat',
      'Ribbed tunnel east. 1 crawler pack (slot 2). Unlit.'),
    R(8, 'room:gland', 'Salivary Gland', rect(1632, 1920, 3392, 4224), -384, 256, 'acid',
      'Acid pool: sunken level rect(1888, 2176, 3136, 3968) at -448, acid (7slimywtr, liquid; 10 Body damage every '
      '2 s while in it), green mist volume over it. Bone causeway (platform rect(1888, 2960, 2368, 3088), rise 64) to '
      'an island (platform rect(2368, 2880, 2656, 3168), rise 64): ichor cask (Accuracy, cold blue) and Hoard Gizzard '
      '(treasure 6). 2 crawler packs (slot 2) on the rim. Lights: the acid (2 at height -420, 900, [150, 255, 90], '
      'pulse).',
      features=[('acid', rect(1888, 2176, 3136, 3968)), ('catwalk', rect(1888, 2960, 2368, 3088)),
                ('catwalk', rect(2368, 2880, 2656, 3168))]),
    R(9, 'room:esophagus', 'Esophagus', rect(-224, 3124, 224, 4660), -384, -64, 'throat',
      'Painting d06_a. Build as a path room [[0, 3124], [0, 4660]] with the octagonal section given under Paint '
      'targets, falling to -768 (slope {to: -768}); square ends. Floor bile with a raised chitin walkway (platform '
      '192 wide, rise 32) down the middle; bone rib rings every 256 (decorations or beams at the square ends only). '
      'Iris at its south end closes 4 s after the party passes (opens again from either side). 1 Brood pack. '
      'Lights: the bile (2, height -40 over the floor, 600, [200, 230, 60]).', slope='n', to=-768,
      features=[('acid', rect(-224, 3124, -96, 4660)), ('acid', rect(96, 3124, 224, 4660)),
                ('catwalk', rect(-96, 3124, 96, 4660))]),
    R(10, 'room:cardia', 'Cardia', ngon((0, 5076), 416, 8), -768, -384, 'membrane',
      'The sphincter: a hole in the floor (8-gon r 192 at the centre) drops to the Swallow Shaft. Text on stepping '
      'to its rim: "The floor ripples and opens. The Gullet wants to swallow." 1 glow sac (400).',
      spec='ngon((0, 5076), 416, 8)', label_at=(-240, 4950), features=[('level', ngon((0, 5076), 192, 8))]),
    R(11, 'room:shaft', 'Swallow Shaft', rect(-288, 4788, 288, 5460), -1152, -800, 'membrane',
      'Under the Cardia (its floor is this room\'s roof). The party lands here (384 drop, no damage) and walks '
      'north into the Stomach.', label_at=(200, 5330)),
    R(12, 'room:stomach', 'The Stomach', STOMACH, -1216, 128, 'gut',
      'Paintings d06_b (the bile hall) and d06_c (the Maw on the far wall). Dome (ceiling level 512 over '
      'rect(-960, 5940, 960, 7348), top_scale 0.4), bone ribs E-W every 384. Floor: bile (7slimywtr, liquid; 10 Body '
      'every 2 s in it) at -1216. Walkable levels at -1152: the south landing rect(-576, 5492, 576, 6100), the causeway '
      'rect(-192, 6100, 192, 7000), the north ledge (the stomach north of y 7000), the west and east platforms '
      'rect(-1408, 5972, -832, 6968) and rect(832, 5972, 1408, 6968). Rib bridges (floating platforms, base -1184, '
      'rise 32, bone arches under them) rect(-832, 6436, -192, 6564) and rect(192, 6436, 832, 6564). Tooth props (K6) '
      'along the platform edges. The Gullet Maw (boss, group 60, immobile) at (0, 7600) against the north wall, '
      'framed by a toothed ring (horn panels round a flesh iris, as d06_c) 1024 across. Lights: the Maw\'s throat '
      '(height 160, 1500, [255, 40, 30], pulse 0.3), the bile (4 at height -1190, 700, [200, 230, 60], pulse 0.2), '
      '2 horn fire bowls on the north ledge (600).', kind='boss',
      features=[('acid', STOMACH), ('level', rect(-576, 5492, 576, 6100)), ('level', rect(-192, 6100, 192, 7000)),
                ('ground', clip(STOMACH, 1, 7000, 'gt')), ('ground', rect(-1408, 5972, -832, 6968)),
                ('ground', rect(832, 5972, 1408, 6968)), ('ground', rect(-576, 5492, 576, 6100)),
                ('ground', rect(-192, 6100, 192, 7000)),
                ('catwalk', rect(-832, 6436, -192, 6564)), ('catwalk', rect(192, 6436, 832, 6564)),
                ('prop', rect(-512, 7700, 512, 7796))]),
    R(13, 'room:bronchus', 'Bronchus', rect(-2796, 4256, -2476, 5512), -384, -64, 'throat',
      '24 steps of 32 down to the north; ceiling slopes to -832. 1 Brood pack (slot 1).', slope='n', to=-1152),
    R(14, 'room:node_w', 'West Nerve Node', ngon((-2636, 6100), 576, 12), -1152, -640, 'nerve',
      'Ganglion W (HH Ganglion, group 61) hangs from the roof at the centre; pulsing violet light (700, [190, 80, '
      '255], pulse 1.2) from it, off when it dies. 1 Brood pack guards it.', spec='ngon((-2636, 6100), 576, 12)'),
    R(15, 'room:nerve_w', 'West Nerve', rect(-2048, 5972, -1440, 6228), -1152, -864, 'nerve',
      'Short nerve tunnel; a sphincter iris at its stomach end, shut until Ganglion W dies.'),
    R(16, 'room:liver_duct', 'Hepatic Duct', rect(-1792, 7060, -1440, 7316), -1152, -896, 'throat',
      'Open both ways: the way out of the Stomach for a party that dropped in.'),
    R(17, 'room:liver', 'Liver Lobe', rect(-3456, 6688, -1824, 8000), -1152, -512, 'gut',
      'Dark red lobe. Ichor cask (Might, blood red). Hoard Gizzard (treasure 6). 2 Bile Bloats (slot 3), 1 crawler '
      'pack (slot 2). 2 glow sacs (500).'),
    R(18, 'room:liver_node', 'Liver Node', rect(-2960, 8032, -2320, 8544), -1152, -640, 'nerve',
      'Ganglion NW (group 62), violet light (600, pulse).'),
    R(19, 'room:gland_duct', 'Gland Duct', rect(2476, 4256, 2796, 5512), -384, -64, 'throat',
      '24 steps of 32 down to the north; ceiling slopes to -832.', slope='n', to=-1152),
    R(20, 'room:node_e', 'East Nerve Node', ngon((2636, 6100), 576, 12), -1152, -640, 'nerve',
      'Ganglion E (group 63), violet light (700, pulse). 1 crawler pack guards it.',
      spec='ngon((2636, 6100), 576, 12)'),
    R(21, 'room:nerve_e', 'East Nerve', rect(1440, 5972, 2048, 6228), -1152, -864, 'nerve',
      'Sphincter iris at its stomach end, shut until Ganglion E dies.'),
    R(22, 'room:gall_duct', 'Bile Duct', rect(1440, 7060, 1792, 7316), -1152, -896, 'throat', 'Open both ways.'),
    R(23, 'room:gall', 'Gall Bladder', rect(1824, 6688, 3456, 8000), -1152, -384, 'gut',
      'The Black Ichor Pool: sunken level 12-gon r 384 at (2640, 7344), floor -1216, black ichor (liquid), the '
      'pool-rim prop (K6) round it; click: Hive Sight + a brood wave. Hoard Gizzard (treasure 6). 2 Bile Bloats '
      '(slot 3). Light: the pool\'s own sickly glow (height -1100, 900, [120, 200, 60], pulse 0.15).',
      features=[('tar', ngon((2640, 7344), 384, 12))]),
    R(24, 'room:gall_node', 'Gall Node', rect(2320, 8032, 2960, 8544), -1152, -640, 'nerve',
      'Ganglion NE (group 64), violet light (600, pulse).'),
    R(25, 'room:pylorus', 'Pylorus', rect(448, 7828, 832, 8212), -1152, -832, 'membrane',
      'Iris sealed until the Maw dies ("The Pylorus is clenched shut.").'),
    R(26, 'room:coil', 'Intestine Coil', None, -1152, -832, 'throat',
      'Path room [[640, 8244], [640, 9216], [-1600, 9216], [-1600, 8800]], width 256, bend_radius 256, floor falls '
      'along the path to -1536 (slope {to: -1536}); square ends. Section tunnel (the Hive\'s: outline [[-96, 0], '
      '[96, 0], [128, 96], [96, 320], [-96, 320], [-128, 96]]) if the side doorway to the Diverticulum is allowed on '
      'that stretch; else a plain path. 2 crawler packs. Unlit except 2 glow sacs.', slope='path', to=-1536,
      path=COIL, width=256),
    R(27, 'room:divert', 'Diverticulum', rect(-1088, 9376, -512, 9856), -1376, -1056, 'membrane',
      'Secret pouch off the coil. Ichor cask (Speed, violet). Hoard Gizzard (treasure 6, 3 items).', kind='secret'),
    R(28, 'room:hoard', 'Swallowed Hoard', rect(-2048, 8128, -1152, 8768), -1536, -1088, 'gut',
      'What the Gullet could not digest: an eaten adventuring party\'s gear. War Coffer (treasure 6, 4 items, 8,000 '
      'gold) and a Spoils Cage (treasure 6). The Spit Vent: a plate rect(-1728, 8256, -1472, 8448) that throws the '
      'party back to the Lips (teleport to (0, 200, 0), facing south) once the Maw is dead. 1 glow sac (500).',
      features=[('level', rect(-1728, 8256, -1472, 8448))]),
]

links = [
    Link('room:lips', 'room:tongue', 'open', 256, True),
    Link('room:tongue', 'room:pharynx', 'open', 256, True),
    Link('room:pharynx', 'room:windpipe', 'open', 256),
    Link('room:windpipe', 'room:lung', 'open', 256),
    Link('room:lung', 'room:air_sac', 'secret', 192, note='Soft flesh leaf; perception 15.'),
    Link('room:pharynx', 'room:sal_duct', 'open', 256),
    Link('room:sal_duct', 'room:gland', 'open', 256),
    Link('room:pharynx', 'room:esophagus', 'iris', 256, True, note='Closes behind the party (auto 4 s).'),
    Link('room:esophagus', 'room:cardia', 'open', 256, True),
    Link('room:cardia', 'room:shaft', 'drop', 0, True, note='Hole 8-gon r 192 in the Cardia floor; one way down.'),
    Link('room:shaft', 'room:stomach', 'open', 288, True),
    Link('room:lung', 'room:bronchus', 'open', 256),
    Link('room:bronchus', 'room:node_w', 'open', 224),
    Link('room:node_w', 'room:nerve_w', 'open', 224),
    Link('room:nerve_w', 'room:stomach', 'gate', 224, note='Sphincter: opens when Ganglion W dies.'),
    Link('room:node_w', 'room:liver', 'open', 224),
    Link('room:liver', 'room:liver_duct', 'open', 224),
    Link('room:liver_duct', 'room:stomach', 'open', 224),
    Link('room:liver', 'room:liver_node', 'open', 224),
    Link('room:gland', 'room:gland_duct', 'open', 256),
    Link('room:gland_duct', 'room:node_e', 'open', 224),
    Link('room:node_e', 'room:nerve_e', 'open', 224),
    Link('room:nerve_e', 'room:stomach', 'gate', 224, note='Sphincter: opens when Ganglion E dies.'),
    Link('room:node_e', 'room:gall', 'open', 224),
    Link('room:gall', 'room:gall_duct', 'open', 224),
    Link('room:gall_duct', 'room:stomach', 'open', 224),
    Link('room:gall', 'room:gall_node', 'open', 224),
    Link('room:stomach', 'room:pylorus', 'sealed', 256, True,
         note='Iris in the north wall east of the Maw (along 0.83); opens when the Maw (group 60) dies.'),
    Link('room:pylorus', 'room:coil', 'open', 256, True, note='The coil\'s square start.'),
    Link('room:coil', 'room:divert', 'secret', 192, note='Side doorway in the coil\'s north wall; perception 15.'),
    Link('room:coil', 'room:hoard', 'open', 256, True, note='The coil\'s square end.'),
]

plan = {
    'title': 'D06 The Gullet (M) · hh_d06.blv',
    'subtitle': 'A living throat in the Rib Forest. Boss: the Gullet Maw, shielded by four ganglia. '
                'Numbers = PLAN.md room table.',
    'rooms': rooms, 'links': links, 'start': 'room:lips',
    'critical': ['room:lips', 'room:tongue', 'room:pharynx', 'room:esophagus', 'room:cardia', 'room:shaft',
                 'room:stomach', 'room:pylorus', 'room:coil', 'room:hoard'],
    'exit': ('room:lips', (0, -384)),
}

if __name__ == '__main__':
    errs = run(plan, HERE)
    sys.exit(1 if errs else 0)
