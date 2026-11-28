#!/usr/bin/env python3
"""D09 Hellwyrm Roost (M, optional, map 2): the plan's numbers. Run it to check the links and redraw plan.svg,
plan.png and the tables in PLAN.md. The builder writes gen.py from these outlines and heights (lane K3b)."""
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from plan_draw import Room, Link, run, rect, ngon  # noqa: E402

ROOST = rect(-7680, -2304, -4608, 2304)
SHORE = rect(-5248, -2304, -4608, 2304)
CROWN = rect(-7680, -1600, -7040, 2304)
PERCH_C, PERCH_N, PERCH_S = (-5888, 0), (-5888, 1152), (-5888, -1152)
BRIDGES = {'b1': rect(-5600, -128, -5248, 128), 'b2': rect(-6016, 288, -5760, 864),
           'b3': rect(-6016, -864, -5760, -288), 'b4': rect(-7040, 1024, -6176, 1280),
           'b5': rect(-7040, -1280, -6176, -1024)}
COLUMNS = [ngon(c, 112, 6) for c in ((-6500, -3500), (-5600, -3350), (-4700, -3550), (-3900, -3400))]

R = Room
rooms = [
    R(1, 'room:mouth', 'Cave Mouth', rect(-1280, -448, 0, 448), 0, 640, 'cave',
      'Arrival; exit in the east wall to the Wyrm Cliffs. Black glass shards and wyrm-gnawed Kreegan armour (dressing). '
      'A wyrm skull half buried by the exit (K6 `hh_beast_skull` ×2). 1 Harrower pack (slot 2). Lights: daylight '
      'from the exit (the storm), 1 lava seam in the floor (rect(-900, -320, -700, 320), `hh_lavacrt` panel, 400).'),
    R(2, 'room:camp', "Keepers' Camp", rect(-2624, -832, -1312, 832), 0, 576, 'camp',
      'The wyrm keepers\' camp: Harrowers who tame whelps for the Crown. Membrane tents (K6 `hh_brood_tent`, two), a '
      'horn palisade across the middle (props) with a gap. 2 Harrower packs (slot 2), 1 Blooded Harrower (HH Harrower '
      'B, placed, group 92). Hoard Gizzard (treasure 6). Lights: 3 fire bowls (600).'),
    R(3, 'room:slope', 'Cinder Slope', rect(-3904, -256, -2656, 256), 0, 384, 'cave',
      'Ramp down to the west (no steps), ash and cinders; ceiling slopes with it. Unlit: the glow ahead.',
      slope='w', to=-512),
    R(4, 'room:hub', 'Ember Gallery', rect(-4576, -1536, -3936, 1536), -512, 128, 'cave',
      'A long gallery along the Roost\'s east wall; three windows in its west wall (openings 384 wide, sill 96 over the '
      'floor, basalt bars) look into the Roost before the party enters it. A lava runnel along the east wall (sunken '
      'strip rect(-4032, -1536, -3936, 1536) at -544, lava). 1 Hellwyrm Whelp group (slot 1). Lights: the runnel (3 × '
      '500), the Roost\'s glow through the windows.',
      features=[('liquid', rect(-4032, -1536, -3936, 1536))]),
    R(5, 'room:roost', 'The Roost', ROOST, -1280, 1024, 'roost',
      'Painting d09 (the concept). A lava lake (floor -1280, `lavatyl`, lava damage) under walkable rock at -512: the '
      'east shore (level rect(-5248, -2304, -4608, 2304), never crumbles), the crown ledge along the west wall (level '
      'rect(-7680, -1600, -7040, 2304), never crumbles; the Hoard\'s bone door in the west wall at y 0) and three '
      'basalt perches (8-gon r 320 levels at -512): C (-5888, 0), N (-5888, 1152), S (-5888, -1152). Five rock '
      'bridges (floating platforms, base -544, rise 32, 256 wide, basalt arches under them): b1 shore→C rect(-5600, '
      '-128, -5248, 128), b2 C→N rect(-6016, 288, -5760, 864), b3 C→S rect(-6016, -864, -5760, -288), b4 N→crown '
      'rect(-7040, 1024, -6176, 1280), b5 S→crown rect(-7040, -1280, -6176, -1024). **Crumbling pieces** (scene '
      '`destructibles`, see the boss section): b2, b3, b4, b5, perch N, perch S. Never crumbling: the shore, b1, '
      'perch C, the crown ledge. Whelp nests (bone rings with lava eggs, K6) on perches N and S. Lava falls down the '
      'north and south walls into the lake (liquid wall panels, x -7040 … -6400). The Cinder Matriarch (HH Cinder '
      'Matriarch, group 90, flying, leash 1800 to (-6144, 0)) asleep on the crown ledge at (-7360, 600). Ceiling: rough '
      'rock with hanging basalt columns (horn-like stalactites in `hh_basblk`). Lights: the lake (6 at height -1250, '
      '1200, [255, 100, 30], pulse 0.15), the falls (2 × 1000), the nest eggs (2 × 400, [255, 150, 60]).',
      kind='boss', features=[('liquid', ROOST), ('ground', SHORE), ('ground', CROWN),
                             ('ground', ngon(PERCH_C, 320, 8)), ('level', ngon(PERCH_N, 320, 8)),
                             ('level', ngon(PERCH_S, 320, 8))] +
      [('catwalk', b) for b in BRIDGES.values()] + [('prop', ngon(PERCH_N, 96, 6)), ('prop', ngon(PERCH_S, 96, 6))]),
    R(6, 'room:hoard', "Matriarch's Hoard", rect(-8736, -448, -7712, 448), -512, 192, 'hoard',
      'Sealed until the Matriarch dies (a bone door of fused wyrm ribs). The hoard of a hundred raids: gold heaps '
      '(props), 2 War Coffers (treasure 6, 5 items, 15,000 gold each) and a Spoils Cage (treasure 6). Lights: the '
      'gold\'s glow from a lava crack under it (2 × 500).'),
    R(7, 'room:warren_tunnel', 'Warren Tunnel', rect(-4448, 1568, -4064, 2848), -512, -128, 'cave',
      'Ramp up to the north (no steps); claw marks and shed scales. 1 Hellwyrm Whelp group (slot 1). Unlit.',
      slope='n', to=-256),
    R(8, 'room:warrens', 'Whelp Warrens', rect(-5184, 2880, -3328, 4160), -256, 384, 'nest',
      'Nest hollows in the floor (sunken levels 8-gon r 224 at -320, bone rings, lava eggs) at (-4700, 3300), '
      '(-3800, 3300), (-4250, 3800). 3 Hellwyrm Whelps (HH Hellwyrm A, placed, group 93) asleep in them; 1 Hellwyrm '
      'Drake (HH Hellwyrm B, placed, group 93). Hoard Gizzard (treasure 6). Lights: the eggs (3 × 400, pulse).',
      features=[('level', ngon(c, 224, 8)) for c in ((-4700, 3300), (-3800, 3300), (-4250, 3800))]),
    R(9, 'room:brood_ledge', 'Brood Ledge', rect(-7392, 2880, -5216, 3712), -256, 448, 'nest',
      'A shelf cave above the Roost\'s north wall: a lava fall down its north wall (liquid wall panel) into a channel '
      '(sunken strip rect(-6912, 3584, -5824, 3712) at -320, lava). The Elder Hellwyrm (HH Hellwyrm C, placed, group '
      '94) guards the way to the crown. The Bone Cache\'s secret leaf is in the north wall west of the fall. Lights: '
      'the fall (900), the channel (2 × 500).', features=[('liquid', rect(-6912, 3584, -5824, 3712))]),
    R(10, 'room:crown_pass', 'Crown Passage', rect(-7360, 2336, -7104, 2848), -256, 128, 'cave',
      '8 steps of 32 down to the south onto the crown ledge (the way to the Hoard that never crumbles). Unlit.',
      slope='s', to=-512),
    R(11, 'room:watch', "Keepers' Watch", rect(-2880, 864, -1568, 1760), 0, 448, 'camp',
      'The keepers\' captain\'s post: a horn throne, whelp chains and goads on the walls. Wyrm Keeper Ssarn (HH '
      'Harrower C, named, hp ×2, group 95) and 2 Blooded Harriers (HH Harrower B, group 95). Ichor cask (Might, blood '
      'red). Lights: 2 fire bowls (600).'),
    R(12, 'room:larder', "Keepers' Larder", rect(-1536, 864, -640, 1504), 0, 320, 'camp',
      'Carcasses hung for the whelps: hounds, a Gloamer, Kreegan Drudges. 1 Harrower pack (slot 2). Spoils Cage '
      '(treasure 6). 1 fire bowl (450).'),
    R(13, 'room:pens_ramp', 'Pens Ramp', rect(-2784, 1792, -2400, 2848), 0, 320, 'cave',
      'Ramp down to the north (no steps). Unlit.', slope='n', to=-256),
    R(14, 'room:pens', 'Taming Pens', rect(-3296, 2880, -2016, 3840), -256, 320, 'camp',
      'Three bone pens along the north wall (hinged bone gates, open) where whelps are broken. 2 Hellwyrm Drakes (HH '
      'Hellwyrm B, placed, chained, group 96), 1 Harrower pack (slot 2). Lights: 2 fire bowls (500).'),
    R(15, 'room:moult', 'Moulting Grotto', rect(-4832, 4192, -3680, 5056), -256, 256, 'glass',
      'Where the old wyrms shed: glassy black scales in drifts (props), obsidian walls. 1 Hellwyrm Drake (placed, '
      'asleep, group 97). Ichor cask (Intellect, ember orange). Hoard Gizzard (treasure 6, 3 items). Light: a crack of '
      'lava in the floor (500).'),
    R(16, 'room:bone_cache', 'Bone Cache', rect(-6912, 3744, -6144, 4352), -256, 128, 'nest',
      'Secret. An old nest the wyrms forgot. Hoard Gizzard (treasure 6, 3 items, 5,000 gold); a wyrm egg (prop). 1 '
      'lava crack (400).', kind='secret'),
    R(17, 'room:falls_descent', 'Falls Descent', rect(-4448, -2816, -4064, -1568), -512, -192, 'cave',
      'Ramp down to the south (no steps), the roar of the falls ahead. 1 Cinderling pack (slot 3). Unlit.',
      slope='s', to=-1024),
    R(18, 'room:falls', 'Lava Falls Grotto', rect(-6464, -4160, -3264, -2848), -1024, 512, 'cave',
      'Four lava falls down the south wall into a channel along it (sunken strip rect(-6464, -4160, -3264, -3904) at '
      '-1088, lava). Columnar basalt pillars (6-gon r 112) at (-6500, -3500), (-5600, -3350), (-4700, -3550), (-3900, '
      '-3400). Three cinder vents (Cinderlings, slot 3, `hh_imp_vent` props). 2 Pyre Zealots (HH Pyre-Gog C, placed, '
      'group 98) on a basalt step (level rect(-5056, -3872, -4416, -3392) at -896, a flight from (-4736, -3200)). The '
      'Obsidian Grotto\'s secret leaf is behind the westmost fall. Lights: the falls (4 × 900, pulse 0.2), the channel '
      '(3 × 600).', features=[('liquid', rect(-6464, -4160, -3264, -3904)),
                               ('level', rect(-5056, -3872, -4416, -3392)), ('flight', ((-4736, -3150), (-4736, -3392)))]
      + [('pillar', c) for c in COLUMNS]),
    R(19, 'room:slag_tunnel', 'Slag Tunnel', rect(-6336, -2816, -5952, -2336), -1280, -704, 'cave',
      'The way out of the lava: a ramp from the Roost\'s lake floor (-1280, its north end) up to the Falls Grotto '
      '(-1024). A party that falls from a crumbling piece wades here (lava damage until it is out). Its floor is '
      '`hh_lavacrt`, not lava.', slope='s', to=-1024),
    R(20, 'room:obsidian', 'Obsidian Grotto', rect(-7520, -3904, -6496, -3136), -1024, -640, 'glass',
      'Secret, behind a lava fall (the fall is a liquid wall panel the party walks through after the secret leaf '
      'opens). A black glass geode. Ichor cask (Luck, pale white). Hoard Gizzard (treasure 6, 3 items, 4,000 gold). '
      'Light: the fall behind (600).', kind='secret'),
    R(21, 'room:seep', 'Black Ichor Seep', rect(-3232, -4032, -2208, -3008), -1024, -512, 'glass',
      'The Black Ichor Pool: sunken level 12-gon r 320 at (-2720, -3520), floor -1088, black ichor (liquid), the '
      'pool-rim prop (deco:x_pool_black); click: Hive Sight + a brood wave (here Brood come up from the seep: the '
      'hive reaches even the Roost). Ichor cask (Endurance, sickly green). Light: the pool\'s glow (900, [120, 200, '
      '60], pulse 0.15).', features=[('tar', ngon((-2720, -3520), 320, 12))]),
    R(22, 'room:vents', 'Cinder Vents', rect(-2368, -1760, -1568, -864), 0, 384, 'cave',
      'Hot vents in the floor (`hh_grate` panels over embers): 2 cinder vents (Cinderlings, slot 3). Unlit except the '
      'grates (2 × 400).'),
    R(23, 'room:midden', 'Kill Midden', rect(-1152, -1408, -256, -480), 0, 384, 'cave',
      'The whelps\' midden: gnawed bones of hounds and Kreegan. 1 Hellwyrm Whelp group (slot 1). Spoils Cage '
      '(treasure 6). Light: a lava seam (400).'),
]

L = Link
links = [
    L('room:mouth', 'room:camp', 'open', 384, True),
    L('room:mouth', 'room:midden', 'open', 256),
    L('room:camp', 'room:vents', 'open', 256),
    L('room:camp', 'room:slope', 'open', 384, True),
    L('room:camp', 'room:watch', 'open', 288),
    L('room:watch', 'room:larder', 'door', 224, note='Hide flap on a bone frame, opens both ways.'),
    L('room:watch', 'room:pens_ramp', 'open', 256),
    L('room:pens_ramp', 'room:pens', 'open', 256),
    L('room:slope', 'room:hub', 'open', 384, True),
    L('room:hub', 'room:roost', 'open', 384, True, note='Onto the east shore (-512); the hub\'s three windows are '
      'barred openings, not links.'),
    L('room:hub', 'room:warren_tunnel', 'open', 288),
    L('room:warren_tunnel', 'room:warrens', 'open', 288),
    L('room:warrens', 'room:pens', 'open', 256),
    L('room:warrens', 'room:moult', 'open', 256),
    L('room:warrens', 'room:brood_ledge', 'open', 320),
    L('room:brood_ledge', 'room:bone_cache', 'secret', 192, note='Scorched bone leaf; perception 15.'),
    L('room:brood_ledge', 'room:crown_pass', 'open', 256),
    L('room:crown_pass', 'room:roost', 'open', 256, note='Onto the crown ledge\'s north end (-512).'),
    L('room:roost', 'room:hoard', 'sealed', 320, True, note='Bone door in the crown ledge\'s west wall; opens when '
      'group 90 dies.'),
    L('room:hub', 'room:falls_descent', 'open', 288),
    L('room:falls_descent', 'room:falls', 'open', 288),
    L('room:roost', 'room:slag_tunnel', 'open', 384, note='From the lake floor (-1280): the way out of the lava.'),
    L('room:slag_tunnel', 'room:falls', 'open', 384),
    L('room:falls', 'room:obsidian', 'secret', 192, note='Behind the westmost fall; perception 15.'),
    L('room:falls', 'room:seep', 'open', 288),
]

plan = {
    'title': 'D09 Hellwyrm Roost (M, optional) · hh_d09.blv',
    'subtitle': 'Lava caves in the Wyrm Cliffs. Boss: the Cinder Matriarch; the Roost\'s ledges crumble under her '
                'fire. Numbers = PLAN.md room table.',
    'rooms': rooms, 'links': links, 'start': 'room:mouth',
    'critical': ['room:mouth', 'room:camp', 'room:slope', 'room:hub', 'room:roost', 'room:hoard'],
    'exit': ('room:mouth', (0, 0)),
}

if __name__ == '__main__':
    errs = run(plan, HERE)
    sys.exit(1 if errs else 0)
