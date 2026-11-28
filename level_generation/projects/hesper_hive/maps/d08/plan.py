#!/usr/bin/env python3
"""D08 The Hellforge (M, map 2): the plan's numbers. Run it to check the links and redraw plan.svg, plan.png and the
tables in PLAN.md. The builder writes gen.py from these outlines and heights (lane K3b)."""
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from plan_draw import Room, Link, run, rect, ngon  # noqa: E402

ANVIL = [[-1024, -11008], [1024, -11008], [1408, -10624], [1408, -9120], [1024, -8736], [-1024, -8736],
         [-1408, -9120], [-1408, -10624]]
BAY_N, BAY_W, BAY_E, BAY_S = (4473, -1248), (-4057, -4512), (4057, -4512), (-3872, -9977)
TRENCHES = [rect(-1408, -10176, -768, -10080), rect(-1408, -10496, -768, -10400),
            rect(768, -10176, 1408, -10080), rect(768, -10496, 1408, -10400)]
BELTS = [rect(-1280, -1120, -384, -992), rect(384, -1120, 1280, -992),
         rect(-1280, -1440, -384, -1312), rect(384, -1440, 1280, -1312)]
HAMMERS = [rect(x - 128, y - 128, x + 128, y + 128) for x in (-832, 832) for y in (-3800, -5200)]
COLUMN_NOTE = ('the capacitor column (HH Capacitor Column A, group {g}) on a 3-step grate plinth (platforms 384, 256, '
               '160 square, rise 32 each) at the centre: a crackling chitin-and-alloy pillar 448 high, green-white arcs '
               'to two horn electrodes on the walls. Its light (900, [140, 255, 120], pulse 1.6) goes out when it dies; '
               'a green cable trench (sunken level 96 wide, -32, `hh_grate` over a green glow) runs out of the bay '
               'toward the Anvil Hall.')

R = Room
rooms = [
    R(1, 'room:gate', 'Gate of Horns', rect(-448, -704, 448, 0), 0, 512, 'forge_gate',
      'Arrival; exit in the north wall to the Shelf (the gate in the cliff). A horn arch over the exit (four `horn` '
      'tusks 280 high, two each side). 2 Kreegan Troopers (placed, guard post, group 50). 2 fire bowls by the exit '
      '(600, orange).'),
    R(2, 'room:ore_hall', 'Ore Hall', rect(-1280, -1632, 1280, -736), 0, 640, 'works',
      'Four conveyor belts E-W (platforms rise 48, `hh_grate` tops, iron sides): rect(±384 … ±1280, -1120, -992) '
      'and rect(±384 … ±1280, -1440, -1312); the middle aisle x -384 … 384 stays free from the gate to the Slag '
      'Ramp. Star-iron ore crates on the belts (K6 star-iron shard props, static: the engine has no moving belts). Two '
      'Siege Turrets (HH Siege Turret A, group 51) on horn plinths (platforms 192 square, rise 64) at (-1100, -1520) '
      'and (1100, -1520), facing north up the hall. 1 Kreegan pack (slot 1). Lights: 4 fire bowls (500) at the belt '
      'ends, the ore glow (2 × 400, [255, 140, 60]).', features=[('catwalk', b) for b in BELTS] +
      [('pillar', rect(-1196, -1616, -1004, -1424)), ('pillar', rect(1004, -1616, 1196, -1424))]),
    R(3, 'room:bellows', 'The Bellows', rect(-2752, -1632, -1312, -864), 0, 512, 'works',
      'Two great bellows (membrane bags `hh_skin` on chitin frames, K6 dressing) breathing into iron pipes that run '
      'south through the floor; the forge\'s wheeze is loudest here (sound loop). 1 Cinderling pack (slot 3, the '
      'stokers). The Soot Cache\'s secret leaf is in the west wall. Lights: 2 ember grates in the floor (`hh_grate` '
      'panels 256 square, 450, [255, 120, 40]).'),
    R(4, 'room:soot', 'Soot Cache', rect(-3392, -1504, -2784, -1024), 0, 288, 'works',
      'Secret. A stoker\'s hoard behind the bellows. Ichor cask (Speed, violet). Hoard Gizzard (treasure 6, 3 items, '
      '3,000 gold). 1 ember grate (350).', kind='secret'),
    R(5, 'room:bellows_ramp', 'Bellows Ramp', rect(-2720, -3616, -2400, -1664), 0, 320, 'works',
      'Ramp down to the south (no steps), ceiling slopes with it; the bellows pipes run along its east wall. 1 '
      'Cinderling pack (slot 3). Unlit except the pipes\' glowing seams (2 × 300).', slope='s', to=-384),
    R(6, 'room:ore_store', 'Ore Store', rect(1312, -1632, 2752, -864), 0, 448, 'works',
      'Heaps of star-iron ore (props) and broken crucibles. Hoard Gizzard (treasure 6). 1 Kreegan pack (slot 1). 2 '
      'fire bowls (500).'),
    R(7, 'room:conduit_n', 'North Conduit Run', rect(2784, -1376, 3968, -1120), 0, 320, 'capacitor',
      'A cable gallery: the North Column\'s green cable trench along the floor\'s south edge. 1 Lancer pack (slot 2). '
      'Lit by the trench (2 × 300, green).'),
    R(8, 'room:bay_n', 'North Capacitor Bay', ngon(BAY_N, 512, 8), 0, 576, 'capacitor',
      'Column 1: ' + COLUMN_NOTE.format(g=41) + ' 1 Heavy Lancer (HH Lancer B, placed) guards it.',
      spec='ngon((4473, -1248), 512, 8)', features=[('prop', ngon(BAY_N, 192, 8))]),
    R(9, 'room:ore_chute', 'Ore Chute', rect(2400, -3616, 2720, -1664), 0, 320, 'works',
      'Ramp down to the south beside a dry ore chute (a sloping iron trough on the west wall). 1 Kreegan pack '
      '(slot 1). Unlit.', slope='s', to=-384),
    R(10, 'room:slag_ramp', 'Slag Ramp', rect(-256, -3136, 256, -1664), 0, 384, 'foundry',
      'The main way down: a ramp to the south (no steps), its edges crusted `hh_lavacrt`; ceiling slopes with it. Heat '
      'shimmer and the Smelting Floor\'s glow ahead.', slope='s', to=-384),
    R(11, 'room:smelting', 'The Smelting Floor', rect(-1152, -5888, 1152, -3168), -384, 768, 'foundry',
      'Painting d08 (the concept). A raised chitin walkway (platform rect(-256, -5888, 256, -3168), rise 32, '
      '`hh_chitfl`, triangle-tiled) down the middle between two molten channels (sunken levels rect(-640, -5632, -288, '
      '-3424) and rect(288, -5632, 640, -3424) at -448, lava `lavatyl`: Fire damage as lava). Side floors at -384 '
      'with four anvils under drop hammers (movers: iron blocks 256 square hanging on chain decorations, travel '
      '[0, 0, -320] and back every 5 s, `hh_wariron`) at (±832, -3800) and (±832, -5200). Two crucibles on chains over '
      'the channels at (±464, -4500) (rotating movers: tilt 35° every 12 s and pour; a lava-fall wall panel shows '
      'for 3 s). Horned arches (rib vault in `hh_chitgir`, horn tusks on the piers) under a raised ceiling (level '
      '1024 over the walkway). Capacitor lanterns (green glass in chitin cages, K6) on the four corner piers. 2 '
      'Lancer packs (slot 2), 1 Kreegan pack (slot 1), Cinderlings in the channels (slot 3, fire-immune). Lights: the '
      'channels (4 at height -420, 800, [255, 110, 30], pulse 0.2), the crucible pours (2 × 900 while pouring), the '
      'lanterns (4 × 400, [140, 255, 120]).',
      features=[('catwalk', rect(-256, -5888, 256, -3168)), ('liquid', rect(-640, -5632, -288, -3424)),
                ('liquid', rect(288, -5632, 640, -3424))] + [('prop', h) for h in HAMMERS]),
    R(12, 'room:conveyor_w', 'West Conveyor', rect(-2304, -4704, -1184, -4320), -384, -64, 'works',
      'Belt tunnel to the Quench Pools (a belt platform along the north wall, rise 48). 1 Cinderling pack (slot 3). '
      'Unlit.'),
    R(13, 'room:quench', 'Quench Pools', rect(-3552, -5376, -2336, -3648), -384, 384, 'quench',
      'Three quench troughs of hive ichor (sunken levels at -448, `hh_ichor`, harmless and glowing; steam mist volume '
      'over them, devdocs/MIST.md): rect(-3328, -4224, -2592, -3968), rect(-3328, -4768, -2592, -4512) and '
      'rect(-3328, -5248, -2592, -5056); blades cool on racks between them. Ichor cask (Endurance, sickly green) on '
      'a quench plinth (platform 192 square, rise 96) at (-3424, -3776). 1 Kreegan pack (slot 1) and 2 Pyre-Magogs '
      '(HH Pyre-Gog B, placed, group 52). Lights: the troughs (3 × 500, [255, 70, 40], pulse 0.15).',
      features=[('liquid', rect(-3328, -4224, -2592, -3968)), ('liquid', rect(-3328, -4768, -2592, -4512)),
                ('liquid', rect(-3328, -5248, -2592, -5056))]),
    R(14, 'room:bay_w', 'West Capacitor Bay', ngon(BAY_W, 512, 8), -384, 192, 'capacitor',
      'Column 2: ' + COLUMN_NOTE.format(g=42) + ' 1 Lancer pack (slot 2).',
      spec='ngon((-4057, -4512), 512, 8)', features=[('prop', ngon(BAY_W, 192, 8))]),
    R(15, 'room:drain', 'Quench Drain', rect(-3456, -6848, -3072, -5408), -384, -64, 'slag',
      'Ramp down to the south (no steps) along a runnel of spent ichor (a 96 wide liquid strip down its west side, '
      'glowing). Falls 768 over 1,440: the steepest walk in the forge. Unlit except the runnel (2 × 300).',
      slope='s', to=-1152),
    R(16, 'room:conveyor_e', 'East Conveyor', rect(1184, -4704, 2304, -4320), -384, -64, 'works',
      'Belt tunnel to the Armoury, finished blades in crates on the belt. 1 Lancer pack (slot 2). Unlit.'),
    R(17, 'room:armoury', 'The Armoury', rect(2336, -5376, 3552, -3648), -384, 384, 'armoury',
      'Racks of green-edged blades and heavy blasters along all four walls (wall decorations; forge-locked: '
      '"The racks are sealed with forge-locks. Only the Forgemaster carries the key."). Ichor cask (Might, blood '
      'red). War Coffer (treasure 6, 4 items). 3 Heavy Lancers (HH Lancer B, placed, group 53) arming. Lights: 4 '
      'capacitor lanterns (400, green), 2 fire bowls (500).'),
    R(18, 'room:bay_e', 'East Capacitor Bay', ngon(BAY_E, 512, 8), -384, 192, 'capacitor',
      'Column 3: ' + COLUMN_NOTE.format(g=43) + ' 1 Kreegan pack (slot 1, Overseers).',
      spec='ngon((4057, -4512), 512, 8)', features=[('prop', ngon(BAY_E, 192, 8))]),
    R(19, 'room:hall_stair', 'Hall Stair', rect(-256, -7360, 256, -5920), -384, -64, 'foundry',
      'Ramp down to the south (no steps: stair risers count as wall in the texture share), ceiling slopes with it. '
      'Lava runnels along both feet (32 wide, glowing).', slope='s', to=-768),
    R(20, 'room:yard', 'Arming Yard', rect(-1536, -8704, 1536, -7392), -768, 512, 'yard',
      'Where machines are armed: the Bulwark (HH Bulwark C, group 45) stands in a gantry cradle (chitin frame, K6 or '
      'platforms) at (0, -7950) and wakes when the party steps off the Hall Stair (floor plate rect(-256, -7648, 256, '
      '-7424)). 2 Hellmaws (HH Hound C, placed, chained by the east wall, group 54). 1 Lancer pack (slot 2). Unarmed '
      'turret shells as dressing. The Anvil Hall\'s jaw door in the south wall. Lights: 4 fire bowls (600), a gantry '
      'lamp over the cradle (700).', features=[('prop', rect(-320, -8206, 320, -7694))]),
    R(21, 'room:range', 'Proving Range', rect(1568, -8384, 3360, -7584), -768, -384, 'armoury',
      'A blaster test range: bone-husk target dummies along the east end, scorch marks. 1 Siege Turret (HH Siege '
      'Turret A, placed, group 55) on a plinth at (3200, -7984) facing west, 2 Crown Lancers (HH Lancer C, placed, '
      'group 55). The Reject Bin\'s secret leaf is behind the middle target in the east wall. Lights: 2 capacitor '
      'lanterns (400, green).'),
    R(22, 'room:reject', 'Reject Bin', rect(3392, -8256, 3968, -7712), -768, -480, 'armoury',
      'Secret. Misfired blasters and cracked blades. Ichor cask (Accuracy, cold blue). Hoard Gizzard (treasure 6, 3 '
      'items, 4,000 gold). 1 lantern (300, green).', kind='secret'),
    R(23, 'room:slag_stair', 'Slag Stair', rect(-3040, -8384, -1568, -8000), -768, -448, 'slag',
      'Ramp down to the west (no steps), crusted `hh_lavacrt`; ceiling slopes with it. Unlit except the crust '
      'seams.', slope='w', to=-1152),
    R(24, 'room:slag_pits', 'Slag Pits', rect(-4672, -9472, -3072, -6880), -1152, 128, 'slag',
      'Where the forge dumps its slag: two slag pools (sunken levels at -1216, lava `lavatyl`) rect(-4416, -9216, '
      '-3840, -8576) and rect(-3904, -7872, -3328, -7104) with basalt causeways round them (the rest of the floor). '
      'Cave walls (rough 128/48). 2 Pyre-Gogs (HH Pyre-Gog C, placed, group 56) on a ledge (level rect(-4672, -7520, '
      '-4224, -6880) at -960, reached by a flight from (-4448, -7790)), 1 Cinderling pack (slot 3). Spoils Cage '
      '(treasure 6). Lights: the pools (2 × 900, pulse 0.2).',
      features=[('liquid', rect(-4416, -9216, -3840, -8576)), ('liquid', rect(-3904, -7872, -3328, -7104)),
                ('level', rect(-4672, -7520, -4224, -6880)), ('flight', ((-4448, -7790), (-4448, -7520)))]),
    R(25, 'room:bay_s', 'South Capacitor Bay', ngon(BAY_S, 512, 8), -1152, -576, 'capacitor',
      'Column 4: ' + COLUMN_NOTE.format(g=44) + ' 1 Kreegan pack (slot 1).',
      spec='ngon((-3872, -9977), 512, 8)', features=[('prop', ngon(BAY_S, 192, 8))]),
    R(26, 'room:cistern', 'Coolant Cistern', rect(-5952, -8576, -4704, -7424), -1152, -384, 'cistern',
      'The Black Ichor Pool: sunken level 12-gon r 384 at (-5328, -8000), floor -1216, black ichor (liquid), the '
      'pool-rim prop (deco:x_pool_black) round it; click: Hive Sight + a brood wave. Coolant pipes (iron) down the '
      'walls into it. 1 Kreegan pack (slot 1). Light: the pool\'s sickly glow (height -1100, 900, [120, 200, 60], '
      'pulse 0.15).', features=[('tar', ngon((-5328, -8000), 384, 12))]),
    R(27, 'room:anvil', 'The Anvil Hall', ANVIL, -768, 896, 'anvil',
      'The Forgemaster (HH Forgemaster, group 40, leash 900 to the dais) at his anvil on a stepped dais (platforms '
      'rect(-768, -10624, 768, -10048) rise 64 and rect(-512, -10624, 512, -10304) base 64 rise 64). Four green cable '
      'trenches (sunken levels at -800, `hh_grate` over a green glow) run from four conduit sockets in the west and '
      'east walls into the dais: rect(-1408, -10176, -768, -10080), rect(-1408, -10496, -768, -10400) and their '
      'mirrors; each has its own light (500, [140, 255, 120]) that dies with its column. The Great Forge in the south '
      'wall: a forge mouth 768 wide (x -384 … 384) behind an `hh_grate` grille with a lava fall behind it (liquid wall panel, light '
      '1400, [255, 100, 30], pulse 0.25). Two drop hammers over anvils at (±1000, -9400) (as the Smelting Floor\'s). '
      '2 Siege Turrets (HH Siege Turret A, placed, group 57) on the south chamfers at (±1200, -10700), facing north. '
      'Horned arches over a raised ceiling (level 1280 over rect(-1024, -10624, 1024, -9120)).', kind='boss',
      features=[('level', rect(-768, -10624, 768, -10048)), ('level', rect(-512, -10624, 512, -10304))] +
      [('acid', t) for t in TRENCHES] + [('prop', rect(-384, -11008, 384, -10944))]),
    R(28, 'room:vault', 'Forge Vault', rect(576, -11808, 1344, -11040), -768, -384, 'armoury',
      'Sealed until the Forgemaster dies. His own rack: the guaranteed Kreegan weapon (paid by W\'s kill hook, H-12) '
      'shown on a lit rack, War Coffer (treasure 6, 4 items, 10,000 gold), Spoils Cage (treasure 6). The Forge Lift: '
      'a plate rect(832, -11744, 1088, -11488) that lifts the party back to the Gate (teleport to (0, -300, 0), '
      'facing north) once the Forgemaster is dead. 2 lanterns (400, green).',
      features=[('level', rect(832, -11744, 1088, -11488))]),
]

L = Link
links = [
    L('room:gate', 'room:ore_hall', 'open', 320, True),
    L('room:ore_hall', 'room:bellows', 'open', 288),
    L('room:bellows', 'room:soot', 'secret', 192, note='Soot-black iron leaf; perception 15.'),
    L('room:bellows', 'room:bellows_ramp', 'open', 256),
    L('room:bellows_ramp', 'room:quench', 'open', 256),
    L('room:ore_hall', 'room:ore_store', 'open', 288),
    L('room:ore_store', 'room:conduit_n', 'door', 224, note='Iron door (`hh_wariron`), opens both ways.'),
    L('room:conduit_n', 'room:bay_n', 'open', 224),
    L('room:ore_store', 'room:ore_chute', 'open', 256),
    L('room:ore_chute', 'room:armoury', 'open', 256),
    L('room:ore_hall', 'room:slag_ramp', 'open', 384, True),
    L('room:slag_ramp', 'room:smelting', 'open', 384, True),
    L('room:smelting', 'room:conveyor_w', 'open', 288),
    L('room:conveyor_w', 'room:quench', 'open', 288),
    L('room:quench', 'room:bay_w', 'door', 224, note='Iron door, opens both ways.'),
    L('room:quench', 'room:drain', 'open', 256),
    L('room:smelting', 'room:conveyor_e', 'open', 288),
    L('room:conveyor_e', 'room:armoury', 'open', 288),
    L('room:armoury', 'room:bay_e', 'door', 224, note='Iron door, opens both ways.'),
    L('room:smelting', 'room:hall_stair', 'open', 384, True),
    L('room:hall_stair', 'room:yard', 'open', 384, True),
    L('room:yard', 'room:range', 'open', 288),
    L('room:range', 'room:reject', 'secret', 192, note='Behind the middle target; perception 15.'),
    L('room:yard', 'room:slag_stair', 'open', 288),
    L('room:slag_stair', 'room:slag_pits', 'open', 288),
    L('room:drain', 'room:slag_pits', 'open', 256),
    L('room:slag_pits', 'room:bay_s', 'door', 224, note='Iron door, opens both ways.'),
    L('room:slag_pits', 'room:cistern', 'open', 256),
    L('room:yard', 'room:anvil', 'door', 512, True, note='The jaw door (`hh_jawdoor`), opens both ways.'),
    L('room:anvil', 'room:vault', 'sealed', 384, True, note='Iron shutter in the south wall east of the Great Forge; opens when group 40 dies.'),
]

plan = {
    'title': 'D08 The Hellforge (M) · hh_d08.blv',
    'subtitle': 'The Kreegan war-forge in the Shelf\'s west cliff. Boss: the Forgemaster, healed by four capacitor '
                'columns (H-74). Numbers = PLAN.md room table.',
    'rooms': rooms, 'links': links, 'start': 'room:gate',
    'critical': ['room:gate', 'room:ore_hall', 'room:slag_ramp', 'room:smelting', 'room:hall_stair', 'room:yard',
                 'room:anvil', 'room:vault'],
    'exit': ('room:gate', (0, 0)),
}

if __name__ == '__main__':
    errs = run(plan, HERE)
    sys.exit(1 if errs else 0)
