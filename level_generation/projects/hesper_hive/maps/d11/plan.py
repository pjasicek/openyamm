#!/usr/bin/env python3
"""D11 The Demon Gate (M): the plan's numbers. Run it to check the links and redraw plan.svg, plan.png and the tables
in PLAN.md. The builder writes gen.py from these outlines and heights (lane K3b)."""
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from plan_draw import Room, Link, run, rect, ngon  # noqa: E402

YARD = rect(-1792, 1024, 1792, 4096)
DAIS = rect(-1536, 4800, 1536, 6144)
# Ranks of spawning cradles along the yard's west and east sides (K6 prop `hh_spawn_cradle`, 384 x 192 each).
CRADLE_RANKS = [rect(x0, y, x0 + 384, y + 192) for x0 in (-1664, 1280) for y in (2304, 2688, 3072, 3456)]
SOCKETS = {'sw': (-2448, 1664), 'se': (2448, 1664), 'nw': (-2320, 5472), 'ne': (2320, 5472)}

R = Room
rooms = [
    R(1, 'room:gate', 'Outer Gatehouse', rect(-640, -640, 640, 256), 0, 640, 'gatehouse',
      'Arrival; exit in the south wall. A horn portcullis (dressing, raised) over the exit. 1 Kreegan pack (slot 1: '
      'Troopers and an Overseer). 2 horn fire bowls by the exit (600, orange), 2 at the north door (450). Plate '
      '`plate:gate` (the whole floor) clears `in_gate` (the surges stop while the party is out of the yard).',
      features=[('pillar', rect(-512, -192, -384, -64)), ('pillar', rect(384, -192, 512, -64))]),
    R(2, 'room:passage', 'Gate Passage', rect(-256, 288, 256, 992), 0, 448, 'gatehouse',
      'Vaulted passage north; murder slots in the ceiling (dressing). The eclipse glare at its north end. Plate '
      '`plate:yard_in` on its north 128 sets `in_gate`. 2 wall braziers (400).'),
    R(3, 'room:guard_w', 'West Guardroom', rect(-1408, -384, -672, 192), 0, 448, 'gatehouse',
      'Racks of horn pikes. 1 Lancer pack (slot 3). Hoard Gizzard (treasure 6). 1 fire bowl (450).'),
    R(4, 'room:guard_e', 'East Guardroom', rect(672, -384, 1408, 192), 0, 448, 'gatehouse',
      'Weapon racks; the iris east to the Cradle Stair. 1 Kreegan pack (slot 1). 1 fire bowl (450).'),
    R(5, 'room:yard', 'The Gate Yard', YARD, 0, 1536, 'yard',
      'Painting d11 (the concept). Open to the eclipsed sky (`sky: true` ceiling, atmosphere `open_sky`). Floor '
      'lava-cracked plates: `hh_lavacrt` beds between `hh_obsflr` paths; four lava runnels (liquid lavatyl strips 64 '
      'wide, sunk 32) run north to the portal stair between the paths. Ranks of spawning cradles: eight K6 cradle '
      'props in two ranks (west and east, 384 x 192 each, y 2304-3648, clear of the bastion and kennel doors; '
      'the painting\'s left side). Two Kreegan siege engines (K6 catapult props, dressing) at (-900, 2600) and '
      '(900, 2300). The portal stair rises from the north wall. 2 Kreegan packs (slot '
      '1), 1 Harrower pack (slot 2), 2 Hellmaws (HH Hound C, placed). Surges land on the dais and pour down the stair '
      '(see The surges). Lights: the lava runnels (4 at height 24, 500, [255, 110, 40], pulse 0.2), the portal\'s '
      'glow over the north wall (on the dais light), 4 horn fire bowls at the cradle ranks\' ends (600).',
      features=[('prop', c) for c in CRADLE_RANKS]
      + [('liquid', rect(x, 1216, x + 64, 4064)) for x in (-704, -320, 256, 640)]),
    R(6, 'room:portal_stair', 'Portal Stair', rect(-448, 4128, 448, 4768), 0, 1536, 'portal',
      'Twelve steps of 32 up to the north (the painting\'s central stair), horn spines along both edges (K6 '
      '`hh_horn_spire` scaled 0.4, every 192). Open to the sky. Surges come down it.', slope='n', to=384),
    R(7, 'room:dais', 'The Portal Dais', DAIS, 384, 1920, 'portal',
      'Boss room. Open to the sky. The Demon Gate fills the north wall: a ring of horn and chitin 1536 across '
      '(K8/K6 `hh_demon_gate`: horn crown 2048 high, chitin plates, bone hooks) round a fire-vortex face (an animated '
      'portal surface, `hh_portal` picture, 1280 x 1280, centre (0, 6120, 1100)) showing another world. Four chitin '
      'cables run from the ring to the four anchor bastions (beams in `hh_chitgir`, from the ring\'s quarters to slots '
      'in the bastion walls). The Gatekeeper (HH Gatekeeper, group 120) is placed hidden at the portal mouth (0, 5760) '
      'and revealed when the anchors break; leash 900. Lights: the vortex (height 1100, 2600, [255, 110, 40], pulse '
      '0.4; its radius drops 400 per broken anchor; off after the collapse), 4 horn fire bowls at the corners (600).',
      kind='boss', features=[('prop', rect(-768, 6080, 768, 6144)), ('level', rect(-512, 5504, 512, 6016))]),
    R(8, 'room:bastion_sw', 'South-West Anchor', rect(-3072, 1024, -1824, 2304), 0, 1024, 'anchor',
      'Painting d11_b. Anchor horn 1 (destructible, `deco:anchor_1`, hp 1500, material horn/bone, 192 across, 896 '
      'high, K6 `hh_anchor_horn`) in a lava-ringed socket (sunken lava ring 8-gon r 320 at (-2448, 1664), floor -32, '
      'with a bone lip) at the room\'s centre; its chitin cable runs out through a slot high in the north-east corner '
      'toward the portal. Guard: 1 Pit Lord (HH Pit Lord A, group 110, leash 600). Lights: the lava ring (height 16, '
      '700, [255, 100, 30], pulse 0.25), the horn\'s glowing veins (emission) and its light (height 700, 500, [255, '
      '140, 60]), both off when it breaks.',
      features=[('liquid', ngon(SOCKETS['sw'], 320, 8)), ('pillar', ngon(SOCKETS['sw'], 112, 8))]),
    R(9, 'room:bastion_se', 'South-East Anchor', rect(1824, 1024, 3072, 2304), 0, 1024, 'anchor',
      'Anchor horn 2 as in the South-West Anchor (`deco:anchor_2`, socket at (2448, 1664)). Guard: 1 Pit Lord '
      '(HH Pit Lord A, group 111, leash 600). Ichor cask (Endurance, sickly green) in the south-east corner. Lights as '
      'the South-West Anchor.',
      features=[('liquid', ngon(SOCKETS['se'], 320, 8)), ('pillar', ngon(SOCKETS['se'], 112, 8))]),
    R(10, 'room:stair_w', 'West Tower Stair', rect(-2240, 2336, -1824, 3104), 0, 768, 'rampart',
      '12 steps of 32 up to the north to the rampart. Panelled risers (basalt band to the step line). 1 wall '
      'brazier (400).', slope='n', to=384),
    R(11, 'room:rampart_w', 'West Rampart', rect(-2240, 3136, -1824, 4768), 384, 768, 'rampart',
      'Wall-walk over the yard: a balcony (opening 768 wide, parapet 96) along its east side looks down on the yard. '
      '2 Siege Turrets (HH Siege Turret A, placed, facing the yard) at (-2032, 3400) and (-2032, 4400) shell the '
      'yard until destroyed. 1 Pyre-Gog pack (HH Pyre-Gog B, placed, 3). 2 fire bowls (450).'),
    R(12, 'room:bastion_nw', 'North-West Anchor', rect(-3072, 4800, -1568, 6144), 384, 1408, 'anchor',
      'Anchor horn 3 (`deco:anchor_3`, socket at (-2320, 5472)), as the South-West Anchor at 384. Guard: 1 Pit Fiend '
      '(HH Pit Lord B, group 112, leash 600). The lever (`lever:gate_nw`, on the east wall by the rib gate) raises the '
      'rib gate onto the Portal Dais. Lights as the South-West Anchor.',
      features=[('liquid', ngon(SOCKETS['nw'], 320, 8)), ('pillar', ngon(SOCKETS['nw'], 112, 8))]),
    R(13, 'room:stair_e', 'East Tower Stair', rect(1824, 2336, 2240, 3104), 0, 768, 'rampart',
      '12 steps of 32 up to the north. 1 wall brazier (400).', slope='n', to=384),
    R(14, 'room:rampart_e', 'East Rampart', rect(1824, 3136, 2240, 4768), 384, 768, 'rampart',
      'Wall-walk with a balcony (768, parapet 96) over the yard. 2 Siege Turrets (HH Siege Turret A) at (2032, 3400) '
      'and (2032, 4400). 1 Harrower pack (slot 2). 2 fire bowls (450).'),
    R(15, 'room:bastion_ne', 'North-East Anchor', rect(1568, 4800, 3072, 6144), 384, 1408, 'anchor',
      'Anchor horn 4 (`deco:anchor_4`, socket at (2320, 5472)). Guard: 1 Pit Fiend (HH Pit Lord B, group 113, leash '
      '600). Lever `lever:gate_ne` raises its rib gate onto the dais. Lights as the South-West Anchor.',
      features=[('liquid', ngon(SOCKETS['ne'], 320, 8)), ('pillar', ngon(SOCKETS['ne'], 112, 8))]),
    R(16, 'room:kennels', 'Gate Kennels', rect(-3072, -384, -1440, 992), 0, 640, 'kennel',
      'Bone pens along the west wall (cage doors, H-28: solid hinged doors with a barred picture, opened by the jaw '
      'gate\'s event). 3 Hellmaws (HH Hound C) and a Cerberus (HH Hound D) placed (group 116); they wake when the '
      'yard\'s jaw gate opens. Spoils Cage (treasure 6). Ichor cask (Might, blood red). Lights: 2 fire bowls (500); '
      'the pens dark (ambient 18).'),
    R(17, 'room:den', "Houndmaster's Den", rect(-3616, -128, -3104, 448), 0, 384, 'kennel',
      'Secret (bone leaf behind a pen, perception 15). Ichor cask (Luck, pale white). Hoard Gizzard (treasure 6, 3 '
      'items, 4,000 gold). 1 fire bowl (350).', kind='secret'),
    R(18, 'room:cradle_stair', 'Cradle Stair', rect(1440, -384, 2400, 0), 0, 448, 'cradle',
      '12 steps of 32 down to the east; ceiling falls with it. Iris at its west end. Plate at its foot clears '
      '`in_gate`. Unlit except 1 glow sac (400).', slope='e', to=-384),
    R(19, 'room:cradles', 'Cradle Hall', rect(2432, -896, 4096, 992), -384, 448, 'cradle',
      'Painting d11_c. The gate\'s spawning works: twelve spawning cradles (the yard\'s props) in three ranks of four '
      'down the hall, flesh cords from each into the ceiling. Four cradles are live: HH Egg Cluster A (group 117) '
      'hatching 3 Brood Stalkers (HH Brood C) each when the party comes within 640 (D04\'s hatch). 1 Brood pack '
      '(placed, HH Brood B, 4), 1 Overseer. War Coffer (treasure 6). Lights: 4 glow sacs (450), the cradles\' sickly '
      'green bile (2 at height 48, 500, [160, 210, 70], pulse).',
      features=[('prop', rect(x, y, x + 192, y + 384)) for x in (2688, 3328) for y in (-704, -128, 448)]),
    R(20, 'room:pool', 'Spawning Font', rect(4128, -896, 5024, 128), -384, 192, 'cradle',
      'The Black Ichor Pool: sunken 12-gon r 320 at (4576, -384), floor -448, black ichor (liquid), the pool rim (K6, '
      '`deco:x_pool_black`); click: `Hesper.blackIchorPool()` (Hive Sight + a brood wave), once a day. 1 Bile Bloat '
      '(HH Bile Bloat B). Light: the pool\'s sickly glow (height -320, 800, [120, 200, 60], pulse 0.15).',
      features=[('tar', ngon((4576, -384), 320, 12))]),
    R(21, 'room:hatchery', 'Hatchery', rect(4128, 160, 5024, 992), -384, 192, 'cradle',
      'Egg racks of fresh-poured cradle husks (dressing). 2 HH Egg Cluster A (group 117). Hoard Gizzard (treasure 6). '
      '2 glow sacs (400). The secret leaf to the Cradle Cache is in the east wall.'),
    R(22, 'room:hatch_ramp', 'Hatch Ramp', rect(3104, 1024, 3488, 2304), -384, 640, 'cradle',
      'Ramp up to the north (no steps; the last 256 is a flat landing at 0); the doorway to the South-East Anchor is '
      'in its west wall at that landing. Ceiling slopes with it. 1 Brood pack (placed, 3).', slope='n', to=0),
    R(23, 'room:cache', 'Cradle Cache', rect(5056, 320, 5568, 832), -384, -64, 'cradle',
      'Secret (flesh leaf, perception 15). Breach Cache (treasure 6, 3 items, 3,000 gold). 1 glow sac (350).',
      kind='secret'),
    R(24, 'room:hold', "The Gatekeeper's Hold", rect(-768, 6176, 768, 7200), 384, 1024, 'hold',
      'Behind the gate: the collapsed ring\'s dead arch is its doorway (sealed by the vortex until the collapse). '
      'The Gatekeeper\'s rack and the Host\'s war chest: War Coffer (treasure 6, 4 items, 10,000 gold), Spoils Cage '
      '(treasure 6). Ichor cask (Personality, sulphur yellow). The Exit Brand: a plate rect(-128, 6976, 128, 7168) '
      'that returns the party to the Outer Gatehouse once the gate is shut. Lights: 2 horn fire bowls (600), the '
      'dying vortex\'s embers (height 400, 500, [200, 80, 40]).', features=[('level', rect(-128, 6976, 128, 7168))]),
    R(25, 'room:armoury', 'Host Armoury', rect(3104, 4800, 3968, 5760), 384, 768, 'rampart',
      'Racks of lances and storm rifles for the Host that never came through. 1 Lancer pack (HH Lancer B, placed, 3). '
      'Hoard Gizzard (treasure 6). 2 fire bowls (450).'),
    R(26, 'room:muster', 'Muster Hall', rect(-3968, 4800, -3104, 5760), 384, 768, 'rampart',
      'Where the surges form up: 1 Harrower pack (HH Harrower B, placed, 3), 1 Overseer. Hoard Gizzard (treasure 6). '
      '2 fire bowls (450).'),
]

links = [
    Link('room:gate', 'room:passage', 'open', 384, True),
    Link('room:gate', 'room:guard_w', 'door', 224),
    Link('room:gate', 'room:guard_e', 'door', 224),
    Link('room:passage', 'room:yard', 'open', 384, True, note='Jaw-arched mouth; no door.'),
    Link('room:yard', 'room:portal_stair', 'open', 768, True),
    Link('room:portal_stair', 'room:dais', 'open', 768, True),
    Link('room:yard', 'room:bastion_sw', 'door', 320, True, note='Horn door (jaw), open both ways.'),
    Link('room:yard', 'room:bastion_se', 'door', 320, note='Horn door (jaw), open both ways.'),
    Link('room:bastion_sw', 'room:stair_w', 'open', 256, True),
    Link('room:stair_w', 'room:rampart_w', 'open', 256, True),
    Link('room:rampart_w', 'room:yard', 'open', 768, note='Balcony, parapet 96, sill 384 over the yard (down only).'),
    Link('room:rampart_w', 'room:bastion_nw', 'open', 256, True),
    Link('room:bastion_nw', 'room:dais', 'gate', 320, True,
         note='Rib gate; its lever is in the bastion (lever:gate_nw).'),
    Link('room:bastion_se', 'room:stair_e', 'open', 256),
    Link('room:stair_e', 'room:rampart_e', 'open', 256),
    Link('room:rampart_e', 'room:yard', 'open', 768, note='Balcony, parapet 96, sill 384 (down only).'),
    Link('room:rampart_e', 'room:bastion_ne', 'open', 256),
    Link('room:bastion_ne', 'room:dais', 'gate', 320, note='Rib gate; lever:gate_ne in the bastion.'),
    Link('room:guard_w', 'room:kennels', 'door', 224),
    Link('room:kennels', 'room:yard', 'door', 256, note='Jaw gate; opening it wakes the pens.'),
    Link('room:kennels', 'room:den', 'secret', 192, note='Bone leaf behind a pen; perception 15.'),
    Link('room:guard_e', 'room:cradle_stair', 'iris', 256),
    Link('room:cradle_stair', 'room:cradles', 'open', 256),
    Link('room:cradles', 'room:pool', 'iris', 256),
    Link('room:cradles', 'room:hatchery', 'iris', 256),
    Link('room:pool', 'room:hatchery', 'open', 256),
    Link('room:cradles', 'room:hatch_ramp', 'open', 256),
    Link('room:hatch_ramp', 'room:bastion_se', 'open', 224, note='In the ramp\'s west wall at its top landing (along '
         '0.85), floor 0.'),
    Link('room:hatchery', 'room:cache', 'secret', 192, note='Flesh leaf; perception 15.'),
    Link('room:dais', 'room:hold', 'sealed', 512, True,
         note='Through the dead ring after the collapse (the vortex face is hidden, the arch opens).'),
    Link('room:bastion_ne', 'room:armoury', 'door', 224),
    Link('room:bastion_nw', 'room:muster', 'door', 224),
]

plan = {
    'title': 'D11 The Demon Gate (M) · hh_d11.blv',
    'subtitle': 'The gate yard in the Crown caldera. Break four anchor horns to stop the surges; the Gatekeeper steps '
                'through. Numbers = PLAN.md room table.',
    'rooms': rooms, 'links': links, 'start': 'room:gate',
    'critical': ['room:gate', 'room:passage', 'room:yard', 'room:bastion_sw', 'room:stair_w', 'room:rampart_w',
                 'room:bastion_nw', 'room:dais', 'room:hold'],
    'exit': ('room:gate', (0, -640)),
}

if __name__ == '__main__':
    errs = run(plan, HERE)
    sys.exit(1 if errs else 0)
