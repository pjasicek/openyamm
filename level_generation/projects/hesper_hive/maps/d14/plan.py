#!/usr/bin/env python3
"""D14 The Brood Throne (L, the finale): the plan's numbers. Run it to check the links and redraw plan.svg, plan.png
and the tables in PLAN.md (lane K3b). Rooms are placed against their neighbour with a 32-unit wall (`N`, `S`, `E`,
`W` below), so every opening has its parallel facing walls; the builder writes gen.py from the printed outlines."""
import math
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from plan_draw import Room, Link, run, rect, ngon, bbox  # noqa: E402

G = 32  # wall between two rooms (the opening's depth)


def N(base, w, h, cx=None):
    x0, y0, x1, y1 = bbox(base)
    cx = (x0 + x1) // 2 if cx is None else cx
    return rect(cx - w // 2, y1 + G, cx + w // 2, y1 + G + h)


def S(base, w, h, cx=None):
    x0, y0, x1, y1 = bbox(base)
    cx = (x0 + x1) // 2 if cx is None else cx
    return rect(cx - w // 2, y0 - G - h, cx + w // 2, y0 - G)


def E(base, w, h, cy=None):
    x0, y0, x1, y1 = bbox(base)
    cy = (y0 + y1) // 2 if cy is None else cy
    return rect(x1 + G, cy - h // 2, x1 + G + w, cy + h // 2)


def W(base, w, h, cy=None):
    x0, y0, x1, y1 = bbox(base)
    cy = (y0 + y1) // 2 if cy is None else cy
    return rect(x0 - G - w, cy - h // 2, x0 - G, cy + h // 2)


def spoke(c, a_deg, r0, r1, width):
    """A bridge from radius r0 to r1 along angle a_deg from c (counter-clockwise outline)."""
    a = math.radians(a_deg)
    nx, ny, tx, ty = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    h = width / 2
    pts = [(r0, -h), (r1, -h), (r1, h), (r0, h)]
    return [[round(c[0] + nx * d + tx * s), round(c[1] + ny * d + ty * s)] for d, s in pts]


# ---- level 1: the crust (0 to -896) -------------------------------------------------------------------------------
BREACH = rect(-640, -6400, 640, -5504)
SHAFT = W(BREACH, 960, 640, -5952)
SHARD = N(BREACH, 2304, 1152)
SLOPE1 = N(SHARD, 448, 1536)
SEAM = N(SLOPE1, 2816, 1536)
CAMP = W(SHARD, 1888, 1280, -4704)
ORE = W(CAMP, 512, 512, -4768)
BARRACKS = N(CAMP, 1280, 768, -2128)
MAGMA = E(SHARD, 1664, 1152, -4896)
SLAG = S(MAGMA, 896, 640, 2016)
BORE_C = (2406, -1952)                       # its west flat meets the Seam Hall, its south flat the East Drift
DRIFT_E = rect(2182, -4288, 2630, -2950)
BORE = ngon(BORE_C, 1000, 12)
RIFT = W(SEAM, 2304, 1664, -1952)
RIVER = rect(-2976, bbox(RIFT)[1], -2592, bbox(RIFT)[3])
HOLLOW = W(RIFT, 544, 704, -2048)
STAIR_W = N(RIFT, 448, 1536, -3520)
SINK = N(SEAM, 1408, 1280)
SINK_HOLE = ngon((0, -512), 400, 8)

# ---- level 2: the root caverns (-896 to -2048) --------------------------------------------------------------------
RIM_W = N(STAIR_W, 1024, 768)
BASIN = rect(-960, -1088, 960, 1280)
ROOTWAY = rect(-2976, 800, -992, 1184)       # from the Rootfall Ledge's east wall to the Basin's west wall
ICHOR = E(BASIN, 768, 896, -320)
SUMP = rect(2086, -2272, 2726, -1632)        # under the Bore's hole
GNAWED = N(SUMP, 448, 2112)
KNOT = rect(1766, 544, 4000, 1568)
ROOT_SLOPE = N(BASIN, 512, 1536)
NEXUS = N(ROOT_SLOPE, 2816, 1792)
FEN_WALK = W(NEXUS, 1472, 448, 3904)
FENS = W(FEN_WALK, 2048, 2304, 3904)
STAIR_RW = N(RIM_W, 448, bbox(FENS)[1] - G - (bbox(RIM_W)[3] + G))
FX0, FY0, FX1, FY1 = bbox(FENS)
FEN_TAR = rect(FX0 + 256, FY0 + 256, FX1 - 256, FY1 - 256)
FEN_ISLAND = ((FX0 + FX1) // 2, 3904)
FEN_NEST = W(FENS, 768, 768, 4608)
DROWNED = S(FENS, 640, 576, -4672)
CHANNEL = N(FENS, 448, 1024, -4672)
SPAWN_POOL = N(CHANNEL, 1280, 1024)
NURSE_WALK = E(NEXUS, 1472, 448, 3904)
NURSERY = E(NURSE_WALK, 2048, 2304, 3904)
NX0, NY0, NX1, NY1 = bbox(NURSERY)
NURSE_HEART = ((NX0 + NX1) // 2, 3904)
EGG_VAULT = E(NURSERY, 768, 768, 4608)
GASBAG = S(NURSERY, 1280, NY0 - G - (bbox(KNOT)[3] + G), 4224)
CRECHE = N(NURSERY, 448, 1024, 4224)
DEN = N(CRECHE, 1280, 1024)
MARROW_STAIR = E(KNOT, 1280, 448, 1056)
MARROW = E(MARROW_STAIR, 1536, 1920, 1056)
OSSUARY = S(MARROW, 640, 576, 6112)
ROOT_GATE = N(NEXUS, 768, 512)

# ---- level 3: the throne (-2304 to -4736) -------------------------------------------------------------------------
DESCENT1 = N(ROOT_GATE, 640, 2304)
LANDING1 = N(DESCENT1, 1408, 1024)
SHEDS = E(LANDING1, 768, 768)
DESCENT2 = W(LANDING1, 2048, 640)
LANDING2 = W(DESCENT2, 1024, 1024)
WEEPING = N(LANDING2, 768, 640)
THROAT = S(LANDING2, 640, 2560)
COURT = S(THROAT, 1792, 1280)
RELIQUARY = W(COURT, 768, 1024, 4448)
QSTAIR = E(COURT, 1536, 512, 4448)
ARENA_C = (1024, 4448)                       # apothem 1728: west flat x -704 (the Queen's Stair), south flat y 2720
ARENA = ngon(ARENA_C, 1762, 16)
PLATFORM = ngon(ARENA_C, 1100, 16)
HEARTROOT = E(ARENA, 1280, 1280, 4448)
HOARD = S(ARENA, 1024, 768, 1024)
SAC_ANGLES = (135, 45, 225, 315)
SACS = [(round(ARENA_C[0] + 1450 * math.cos(math.radians(a))), round(ARENA_C[1] + 1450 * math.sin(math.radians(a))))
        for a in SAC_ANGLES]
QUEEN_AT = (2330, 4448)

R = Room
rooms = [
    # ---- the crust ----
    R(1, 'room:breach', 'Reactor Breach', BREACH, 0, 896, 'breach',
      'Arrival from D13: the party climbs down the dead reactor\'s torn floor (the transition back up to D13 is the '
      'slagged plate funnel in the south half of the ceiling, reached by a root ladder at (0, -6300)). Hull plates '
      'driven into the basalt by the crash. 2 HH Harrower C (placed, group 90) landed from the ship. Lights: the '
      'reactor\'s dying green glow through the funnel (height 860, 900, [120, 255, 140], pulse 0.2), 2 slag heaps '
      '(hh_lavacrt mounds, 400, orange).'),
    R(2, 'room:shaft_foot', 'Crater Shaft Foot', SHAFT, 0, 1536, 'dig',
      'The bottom of the Kreegan dig shaft from the crater: their lift cage (scorched iron, chains up into the dark) is '
      'the outdoor transition to the crater (sealed from outside until Kill the Ship; from inside it always works). '
      'Ceiling open to the sky 1536 up (sky: true, the eclipse). 1 Pit Lord B (placed, group 91) at the cage. Light: '
      'daylight shaft from above (height 1400, 700, [255, 110, 80]), 1 fire bowl (450).'),
    R(3, 'room:shard', 'Shard Gallery', SHARD, 0, 640, 'crust',
      'The crash split the crust: three hull shards (chitin and scorched iron slabs, props 512 high) stand in the floor '
      'like teeth. Lava seams glow in the wall cracks (liquid wall strips 64 wide, 3 per long wall). 2 Harrower packs '
      '(slot 2). Lights: the seams (4 at height 96, 500, [255, 100, 40]), 2 fire bowls of the diggers (500).'),
    R(4, 'room:slope1', 'The Long Slope', SLOPE1, 0, 384, 'crust',
      'Ramp down 384 to the north over 1536 (no steps); ceiling slopes with it. A lava runnel 64 wide down its west '
      'side is its only light (2 at height 32, 500). 1 Brood pack (slot 1) climbing up.', slope='n', to=-384,
      features=[('liquid', rect(-224, -4288, -160, -2752))]),
    R(5, 'room:seam', 'Seam Hall', SEAM, -384, 448, 'crust',
      'Painting target. Ceiling level 768 over rect(-1024, -2464, 1024, -1440). A lava channel crosses the hall E-W '
      '(sunken -512, `lavatyl` liquid) with two basalt bridges (platforms 256 wide, rise 32) at x ±704. Kreegan shoring '
      '(chitin girder beams) every 384. 1 Pit Lord B (placed, group 92) on the north bridge, 1 Harrower pack (slot 2), '
      '1 crawler pack (slot 3). Lights: the channel (4 at height -480, 800, [255, 90, 30], pulse 0.2).',
      features=[('liquid', rect(-1408, -2080, 1408, -1824)), ('catwalk', rect(-832, -2080, -576, -1824)),
                ('catwalk', rect(576, -2080, 832, -1824))]),
    R(6, 'room:dig_camp', 'Kreegan Dig Camp', CAMP, 0, 576, 'dig',
      'Where the Kreegan dug the Queen\'s way to the surface: spoil heaps, a winch, chitin shoring. 2 Kreegan '
      'Overseers (HH Kreegan C) and 3 Troopers (B), placed, group 93. War Coffer (treasure 6) by the winch. 4 fire '
      'bowls (550).'),
    R(7, 'room:ore_store', 'Ore Store', ORE, 0, 320, 'dig',
      'Ichor cask (Might, blood red). Hoard Gizzard (treasure 6). 1 fire bowl (400).'),
    R(8, 'room:barracks', 'Diggers\' Barracks', BARRACKS, 0, 448, 'dig',
      'Bone bunks along the walls. 1 Kreegan pack (Troopers, placed 3, group 93). Breach Cache (treasure 6). 2 fire '
      'bowls (450).'),
    R(9, 'room:magma', 'Magma Chamber', MAGMA, 0, 768, 'crust',
      'A magma pool (sunken -128, `lavatyl` liquid) rect(1504, -5216, 2528, -4576) with a basalt rim walk 256 wide. '
      '1 Pit Lord B (placed, group 94), 1 crawler pack (slot 3). Light: the pool (3 at height -100, 900, [255, 110, '
      '40], pulse 0.15).', features=[('liquid', rect(1504, -5216, 2528, -4576))]),
    R(10, 'room:slag', 'Slag Pit', SLAG, 0, 384, 'crust',
      'Cooled slag in terraces (two levels rise 64 and 128 to the south). Spoils Cage (treasure 6) on the top '
      'terrace. 1 crawler pack. Light: a lava seep in the south wall (450).'),
    R(11, 'room:drift_e', 'East Drift', DRIFT_E, 0, 384, 'crust',
      'Ramp down 384 to the north over 1338; ceiling slopes with it. Unlit but for the Bore\'s glow ahead.',
      slope='n', to=-384),
    R(12, 'room:bore', 'The Kreegan Bore', BORE, -384, 896, 'dig',
      'A round chamber the Kreegan drilled: the drill rig (scorched iron and chitin, K6 prop) hangs over a hole '
      '(8-gon r 320) in the middle that drops 512 into the Bore Sump (one way). Text at the rim: "The drill hole '
      'falls into the dark. You hear wet roots below." 1 Pit Lord C (placed, group 95), 1 Harrower pack. Lights: the '
      'drill head glows (hh_lavacrt, height 600, 700, [255, 120, 50]), 2 fire bowls (500).',
      spec='ngon((2406, -1952), 1000, 12)', features=[('level', ngon(BORE_C, 320, 8))]),
    R(13, 'room:rift', 'West Lava Rift', RIFT, -384, 704, 'crust',
      'A lava river runs N-S (sunken -512, `lavatyl`) rect(-2976, -2784, -2592, -1120); one basalt bridge (platform '
      'rect(-2976, -2080, -2592, -1824), rise 32). 1 Pit Lord B (placed, group 96) on the bridge, 1 Harrower pack '
      '(slot 2). Lights: the river (4 at height -480, 800, [255, 90, 30], pulse 0.2).',
      features=[('liquid', RIVER), ('catwalk', rect(-2976, -2080, -2592, -1824))]),
    R(14, 'room:hollow', 'Last Native\'s Hollow', HOLLOW, -384, -64, 'crust',
      'Secret. The bones of one of Hesper\'s eaten natives who hid here, scratched star-maps on the wall (an autonote, '
      'W). Ichor cask (Intellect, ember orange). Hoard Gizzard (treasure 6, 3 items, 4,000 gold). Light: a cold '
      'native lamp (pale blue, 350).', kind='secret'),
    R(15, 'room:stair_w', 'West Stair', STAIR_W, -384, 0, 'crust',
      '16 steps of 32 down to the north (plus landings); ceiling slopes to -512. Roots begin to show in the walls '
      '(flesh panels). 1 Brood pack (slot 1).', slope='n', to=-896),
    R(16, 'room:sinkhole', 'The Sinkhole', SINK, -384, 512, 'crust',
      'Critical. The taproot pushed up through here and the floor gave way: a hole (8-gon r 400) at (0, -512), ringed '
      'by broken crust plates and root-ends, drops 512 into the Taproot Basin (one way; a flesh mound breaks the fall, '
      'no damage). Step on its rim (floor plate): "The crust is thin as eggshell here. Below, something vast is '
      'breathing." 1 Brood pack. Lights: lava seams round the rim (2, 600).',
      features=[('level', SINK_HOLE)]),
    # ---- the root caverns ----
    R(17, 'room:rim_w', 'Rootfall Ledge', RIM_W, -896, -256, 'rootrock',
      'The first roots of the Queen burst out of the rock walls as thick as pillars (2 root pillars). 1 Brood pack. '
      '2 glow sacs (450, pale [255, 150, 150]).'),
    R(18, 'room:basin', 'Taproot Basin', BASIN, -896, -416, 'flesh',
      'Painting target. Where the Sinkhole drops in: a flesh mound under the hole, the taproot plunging past it '
      'northward. Low under the Sinkhole (ceiling -416); ceiling level 64 over rect(-960, 160, 960, 1280) where nothing '
      'is above. 2 Brood packs (slot 1), 1 Bile Bloat C (placed, group 97). Lights: ichor seeps in the root bark (3, '
      '600, [235, 52, 36]), 2 glow sacs (450).', features=[('level', ngon((0, -512), 400, 8))]),
    R(19, 'room:rootway', 'West Rootway', ROOTWAY, -896, -448, 'rootrock',
      'Tunnel between root and rock; the way back up for a party that dropped. 1 crawler pack. 2 glow sacs.'),
    R(20, 'room:ichor', 'Black Ichor Sump', ICHOR, -896, -384, 'flesh',
      'The Black Ichor Pool: sunken level 12-gon r 288 at (1376, -320), floor -960, black ichor (liquid), the pool-rim '
      'decoration `x_pool_black`; click: Hesper.blackIchorPool() (Hive Sight + a brood wave of 6-8), once a day. '
      'Light: the pool\'s own sickly glow (height -880, 800, [120, 200, 60], pulse 0.15).',
      features=[('tar', ngon((1376, -320), 288, 12))]),
    R(21, 'room:sump', 'Bore Sump', SUMP, -896, -416, 'rootrock',
      'Under the Bore\'s hole: a crushed digger\'s gear in the spoil. Breach Cache (treasure 6). 1 crawler pack. '
      'Light: the drill glow from above (through the hole).'),
    R(22, 'room:gnawed', 'Gnawed Drift', GNAWED, -896, -448, 'rootrock',
      'Ramp down 640 to the north over 2112, the diggers\' spoil tunnel the roots have taken over. 1 Brood pack. '
      '2 glow sacs.', slope='n', to=-1536),
    R(23, 'room:knot', 'Root Knot Cave', KNOT, -1536, -896, 'rootrock',
      'Roots knotted into a mass the size of a house (root pillars). 1 Brood Mother (HH Brood D, placed, group 98), '
      '1 Brood pack. Hoard Gizzard (treasure 6). 3 glow sacs (500).'),
    R(24, 'room:gasbag', 'Bloat Roost', GASBAG, -1536, -512, 'flesh',
      'Tall gas chamber, flesh walls. 3 Bile Bloats C (placed, group 97) drifting at 300-600 over the floor. Bile '
      'pool (acid, sunken -1600) in the middle. Light: the bile (2, 700, [200, 230, 60]).',
      features=[('acid', rect(3904, 1856, 4544, 2336))]),
    R(25, 'room:root_slope', 'The Root Slope', ROOT_SLOPE, -896, -384, 'taproot',
      'Critical. Ramp down 640 to the north over 1536 along the taproot\'s flank (root ribs across as low steps); '
      'ceiling slopes with it. 1 Brood pack. 2 glow sacs.', slope='n', to=-1536),
    R(26, 'room:nexus', 'The Root Nexus', NEXUS, -1536, -256, 'flesh',
      'Painting target. Every root of the Queen converges here and plunges through the floor toward the throne: six '
      'root columns (pillars, 8-gon r 160) round the middle. The Root Gate (a knot of roots as thick as towers, mover) '
      'closes the north wall until the two Root Hearts burn. Text on entry (floor plate): "The roots knot shut to the '
      'north. Two hearts pump through them: one in the west, one in the east." 2 Brood packs, 1 Brood Mother (Brood D, '
      'placed). Lights: 4 glow sacs (600), ichor seeps on the root columns (2, 500, [235, 52, 36]).',
      features=[('pillar', ngon(c, 160, 8)) for c in ((-900, 3400), (900, 3400), (-1100, 4100), (1100, 4100),
                                                     (-450, 4380), (450, 4380))]),
    R(27, 'room:stair_rw', 'Root Stair', STAIR_RW, -896, -384, 'rootrock',
      '20 steps of 32 down to the north over 1184 into the Tar Fens; ceiling slopes. 1 crawler pack.',
      slope='n', to=-1536),
    R(28, 'room:fen_walk', 'Fen Passage', FEN_WALK, -1536, -1088, 'rootrock',
      'Corridor west from the Nexus. 1 Brood pack. 2 glow sacs.'),
    R(29, 'room:fens', 'The Tar Fens', FENS, -1536, -640, 'tar',
      'Painting target. A tar lake (sunken -1664, `hh_tar` liquid, 12 Body every 2 s) inside a shore 256 wide; root '
      'bridges (platforms 256 wide, rise 32, bone) to an island (level 8-gon r 320 at (-3968, 3904), rise 32) from '
      'the east, north and west. Root Heart I (destructible, hp 1200, flesh, burns) on the island. Gloamers rise '
      'from the tar on each bridge step (`evt:fen_rise_*`, 2 HH Gloamer C each, group 100). Lights: the Heart\'s '
      'pulse (height 300, 900, [255, 60, 60], pulse 0.8), glow sacs on the roots (4, 450).',
      features=[('tar', FEN_TAR), ('level', ngon(FEN_ISLAND, 320, 8)),
                ('catwalk', rect(FEN_ISLAND[0] + 288, 3776, FX1 - 256, 4032)),
                ('catwalk', rect(FEN_ISLAND[0] - 128, 4192, FEN_ISLAND[0] + 128, FY1 - 256)),
                ('catwalk', rect(FX0 + 256, 3776, FEN_ISLAND[0] - 288, 4032))]),
    R(30, 'room:fen_nest', 'Gloamer Nest', FEN_NEST, -1536, -1152, 'tar',
      '3 Gloamers C (placed, group 100). Ichor cask (Endurance, sickly green). Hoard Gizzard (treasure 6). 1 glow '
      'sac (400).'),
    R(31, 'room:drowned', 'Drowned Shrine', DROWNED, -1536, -1152, 'marrow',
      'Secret. A native shrine the tar swallowed: a stone idol (prop) up to its chest in tar (tar floor except a ring '
      'level). Ichor cask (Luck, pale white). War Coffer (treasure 6, 4 items, 6,000 gold). Light: the idol\'s cold '
      'eyes (pale blue, 350).', kind='secret'),
    R(32, 'room:channel', 'Tar Channel', CHANNEL, -1536, -1152, 'tar',
      'Tar to the knee down the middle (tar 192 wide); a root walk each side. 1 Gloamer pack (placed, 2).',
      features=[('tar', rect(-4768, bbox(CHANNEL)[1], -4576, bbox(CHANNEL)[3]))]),
    R(33, 'room:spawn_pool', 'Gloamer Spawning Pool', SPAWN_POOL, -1536, -896, 'tar',
      'Where the Gloamers breed: a tar pool (sunken, 8-gon r 384) with egg strings on the roots. 4 Gloamers C '
      '(placed), 2 egg clusters (HH Egg Cluster A, burnable). Spoils Cage (treasure 6). 2 glow sacs.',
      features=[('tar', ngon((-4672, (bbox(SPAWN_POOL)[1] + bbox(SPAWN_POOL)[3]) // 2), 384, 8))]),
    R(34, 'room:nurse_walk', 'Nursery Passage', NURSE_WALK, -1536, -1088, 'rootrock',
      'Corridor east from the Nexus. 1 Brood pack. 2 glow sacs.'),
    R(35, 'room:nursery', 'The Brood Nurseries', NURSERY, -1536, -640, 'flesh',
      'Six sunken flesh beds (levels -1600, 512 × 448) of egg clusters (8 HH Egg Cluster A, burnable; `evt:nursery_'
      'hatch` as D04), walks between them; Root Heart II (destructible, hp 1200) at the centre on a root dais (level '
      'rise 64). 2 Brood Mothers (Brood D, placed, group 101), 1 Brood pack. Lights: the Heart (900, pulse 0.8), bile '
      'in the beds (4, 500, [200, 230, 60]).',
      features=[('level', rect(x, y, x + 512, y + 448)) for x in (NX0 + 192, NX1 - 704)
                for y in (NY0 + 192, 3680, NY1 - 640)] + [('level', ngon(NURSE_HEART, 256, 8))]),
    R(36, 'room:egg_vault', 'Egg Vault', EGG_VAULT, -1536, -1152, 'flesh',
      'Ichor cask (Personality, sulphur yellow). Hoard Gizzard (treasure 6). 1 Brood pack. 1 glow sac.'),
    R(37, 'room:creche', 'Crèche Duct', CRECHE, -1536, -1152, 'rootrock', 'Duct north. 1 crawler pack.'),
    R(38, 'room:den', 'Mother\'s Den', DEN, -1536, -896, 'flesh',
      'The oldest Brood Mother ("Mother of the Deep", Brood D named, level 130, hp ×2, placed, group 102) and 2 egg clusters. '
      'War Coffer (treasure 6). 2 glow sacs (500).'),
    R(39, 'room:marrow_stair', 'Marrow Stair', MARROW_STAIR, -1536, -1024, 'marrow',
      '16 steps of 32 down to the east over 1280; ceiling slopes.', slope='e', to=-2048),
    R(40, 'room:marrow', 'The Marrow Pits', MARROW, -2048, -1280, 'marrow',
      'Painting target. Heaps of the bones of eaten races in four sunken pits (levels -2176), the Queen\'s feeding '
      'roots sunk into them (an optional side cavern; no Root Heart since H-75). 2 Pit '
      'Lords B (placed, group 103), 2 crawler packs. Lights: 2 fire bowls the Kreegan '
      'tenders left (500), ichor seeps on the feeding roots (2, 500, [235, 52, 36]).',
      features=[('level', rect(x, y, x + 512, y + 512)) for x in (5504, 6208) for y in (320, 1248)]),
    R(41, 'room:ossuary', 'Ossuary of the Last Natives', OSSUARY, -2048, -1664, 'marrow',
      'Secret. The natives\' bones laid out by someone who cared (Kreegan did not). Ichor cask (Accuracy, cold blue). '
      'Hoard Gizzard (treasure 6, 3 items). Light: a native lamp (pale blue, 350).', kind='secret'),
    R(42, 'room:root_gate', 'Root Gate', ROOT_GATE, -1536, -768, 'taproot',
      'Behind the Root Gate: the taproot\'s mouth. Text when the gate withers: "The roots of the gate blacken and '
      'part. The way down to the Queen is open."'),
    # ---- the throne ----
    R(43, 'room:descent1', 'Taproot Descent', DESCENT1, -1536, -1024, 'taproot',
      'Critical. 24 steps of 32 down to the north along the taproot (landing every 8 steps); ceiling slopes. Root '
      'columns in the walls. 1 Brood pack, 1 Harrower pack. 3 glow sacs.', slope='n', to=-2304),
    R(44, 'room:landing1', 'Rootcoil Landing', LANDING1, -2304, -1536, 'taproot',
      'The taproot coils round the landing\'s middle (pillar 8-gon r 256). 1 Pit Lord C (placed, group 104). 2 '
      'ichor seeps (500).', features=[('pillar', ngon((0, 8352), 256, 8))]),
    R(45, 'room:sheds', 'Moulting Hollow', SHEDS, -2304, -1856, 'flesh',
      'Shed brood skins in heaps. 2 Bile Bloats C. Hoard Gizzard (treasure 6). 1 glow sac.'),
    R(46, 'room:descent2', 'Lower Descent', DESCENT2, -2304, -1792, 'taproot',
      'Ramp down 768 to the west over 2048; ceiling slopes. 1 Brood pack.', slope='w', to=-3072),
    R(47, 'room:landing2', 'Deep Landing', LANDING2, -3072, -2304, 'taproot',
      'The heat of the core starts here: lava seams in the floor (liquid strips). 1 Harrower pack. Lights: seams (2, '
      '600).'),
    R(48, 'room:weeping', 'Weeping Root', WEEPING, -3072, -2624, 'core',
      'A root that weeps hot ichor into a basin (prop). 1 Pit Lord B (placed). Hoard Gizzard (treasure 6). Light: the '
      'ichor (600, [235, 52, 36]).'),
    R(49, 'room:throat', 'The Root Throat', THROAT, -3072, -2560, 'core',
      'Critical. Ramp down 768 to the south over 2560 through the last rock; the walls turn to flesh and lava crust. '
      '1 Brood pack, 1 Harrower pack. Lights: lava seams (3, 600).', slope='s', to=-3840),
    R(50, 'room:court', 'Court of Husks', COURT, -3840, -2816, 'throne',
      'Painting target. The Queen\'s antechamber: the husks of champions of eaten worlds hang in the walls\' flesh. '
      'Text on entry (floor plate): "The floor beats. Ahead, down the stair, the Queen of the hive is waiting." 2 Brood '
      'Mothers (placed), 1 Brood pack, 1 Harrower pack. 4 horn fire bowls (600).'),
    R(51, 'room:reliquary', 'Husk Reliquary', RELIQUARY, -3840, -3328, 'throne',
      'Secret (a husk on the west wall is a door). Ichor cask (Speed, violet). Hoard Gizzard (treasure 6, 3 items). '
      '1 glow sac.', kind='secret'),
    R(52, 'room:qstair', 'The Queen\'s Stair', QSTAIR, -3840, -3328, 'throne',
      'Critical. 24 steps of 32 down to the east over 1536 onto the causeway; tusks (horn props) line both sides.',
      slope='e', to=-4608),
    R(53, 'room:arena', 'The Brood Throne', ARENA, -4736, -2560, 'throne',
      'Painting target (the concept painting). 16-gon, apothem 1728. Lava (`lavatyl`) at -4736 everywhere except: the '
      'causeway (level rect(-704, 4320, -40, 4576) at -4608, tusk props along it), the round platform (level 16-gon r '
      '1100 at -4608, cracked obsidian), the root mass the Queen sits in (level rect(2176, 3712, 2752, 5184) at -4608, '
      'joined to the platform) and four tusked egg niches (levels 8-gon r 224 at -4608) at 135°, 45°, 225° and 315°, '
      'each joined to the platform by a rib bridge 192 wide. The Hive Queen (HH Hive Queen, group 99, immobile) at '
      '(2330, 4448) facing west, her roots up into the ceiling. Four Queen\'s Egg Sacs (HH Egg Cluster B, groups '
      '110-113) in the niches. Four brood vents (flesh mouths in the wall at 0.4 of the height, props) at north, '
      'south, west-north-west and west-south-west. Rib bridges of the old hive arch across the upper air (dressing). '
      'Lights: the lava (8, height -4700, 1000, [255, 90, 30], pulse 0.2), the Queen\'s belly (height -4000, 1600, '
      '[255, 110, 60], pulse 0.4), each sac (500, [200, 230, 60], pulse 1.0, off when it dies).',
      kind='boss', spec='ngon((1024, 4448), 1762, 16)',
      features=[('liquid', ARENA), ('ground', PLATFORM), ('ground', rect(-704, 4320, -40, 4576)),
                ('ground', rect(2176, 3712, 2752, 5184))] +
               [('ground', ngon(s, 224, 8)) for s in SACS] +
               [('catwalk', spoke(ARENA_C, a, 1080, 1240, 192)) for a in SAC_ANGLES] +
               [('prop', ngon(QUEEN_AT, 260, 10))]),
    R(54, 'room:heartroot', 'The Heartroot', HEARTROOT, -4608, -2560, 'core',
      'Behind the Queen, sealed by her flesh until she dies. The root she grew from, glowing over the planet\'s '
      'molten core (a lava shaft in the floor, liquid 8-gon r 320). The Ascent Root: a floor plate at its east wall; '
      'when the Queen is dead it contracts and hauls the party up through the crust (fade, `exit:crater`) to the Descent '
      'shaft\'s mouth in the crater under the cleansed sky. Light: the core (height -4500, 1400, [255, 140, 60]).',
      features=[('liquid', ngon((3424, 4448), 320, 8))]),
    R(55, 'room:hoard', 'The Queen\'s Hoard', HOARD, -4608, -4096, 'core',
      'Sealed by a flesh sphincter until she dies. What the hive took from every world it ate: 2 War Coffers '
      '(treasure 6, 5 items each), Spoils Cage (treasure 6). Ichor cask (Might, blood red). Light: 2 ichor bowls (500).'),
]

L = Link
links = [
    L('room:breach', 'room:shaft_foot', 'open', 256),
    L('room:breach', 'room:shard', 'open', 384, True),
    L('room:shard', 'room:slope1', 'open', 320, True),
    L('room:slope1', 'room:seam', 'open', 320, True),
    L('room:seam', 'room:sinkhole', 'open', 384, True),
    L('room:sinkhole', 'room:basin', 'drop', 0, True, 'Hole 8-gon r 400 at (0, -512); a 512 fall onto a flesh mound.'),
    L('room:shard', 'room:dig_camp', 'open', 320),
    L('room:dig_camp', 'room:ore_store', 'door', 192),
    L('room:dig_camp', 'room:barracks', 'open', 256),
    L('room:shard', 'room:magma', 'open', 320),
    L('room:magma', 'room:slag', 'open', 256),
    L('room:magma', 'room:drift_e', 'open', 320),
    L('room:drift_e', 'room:bore', 'open', 320),
    L('room:seam', 'room:bore', 'open', 320),
    L('room:bore', 'room:sump', 'drop', 0, note='The drill hole (8-gon r 320); one way down 512.'),
    L('room:seam', 'room:rift', 'open', 320),
    L('room:rift', 'room:hollow', 'secret', 192, note='Basalt leaf; perception 15.'),
    L('room:rift', 'room:stair_w', 'open', 320),
    L('room:stair_w', 'room:rim_w', 'open', 320),
    L('room:rim_w', 'room:rootway', 'open', 320),
    L('room:rootway', 'room:basin', 'open', 320),
    L('room:basin', 'room:ichor', 'open', 256),
    L('room:sump', 'room:gnawed', 'open', 320),
    L('room:gnawed', 'room:knot', 'open', 320),
    L('room:knot', 'room:gasbag', 'open', 320),
    L('room:gasbag', 'room:nursery', 'open', 320),
    L('room:knot', 'room:marrow_stair', 'open', 320),
    L('room:marrow_stair', 'room:marrow', 'open', 320),
    L('room:marrow', 'room:ossuary', 'secret', 192, note='A bone-heap leaf; perception 15.'),
    L('room:basin', 'room:root_slope', 'open', 384, True),
    L('room:root_slope', 'room:nexus', 'open', 384, True),
    L('room:rim_w', 'room:stair_rw', 'open', 320),
    L('room:stair_rw', 'room:fens', 'open', 320),
    L('room:nexus', 'room:fen_walk', 'open', 320),
    L('room:fen_walk', 'room:fens', 'open', 320),
    L('room:fens', 'room:fen_nest', 'open', 256),
    L('room:fens', 'room:drowned', 'secret', 192, note='Under the tar line; perception 15.'),
    L('room:fens', 'room:channel', 'open', 320),
    L('room:channel', 'room:spawn_pool', 'open', 320),
    L('room:nexus', 'room:nurse_walk', 'open', 320),
    L('room:nurse_walk', 'room:nursery', 'open', 320),
    L('room:nursery', 'room:egg_vault', 'iris', 256),
    L('room:nursery', 'room:creche', 'open', 320),
    L('room:creche', 'room:den', 'open', 320),
    L('room:nexus', 'room:root_gate', 'gate', 512, True, 'The Root Gate: withers when Root Hearts I and II are destroyed.'),
    L('room:root_gate', 'room:descent1', 'open', 512, True),
    L('room:descent1', 'room:landing1', 'open', 512, True),
    L('room:landing1', 'room:sheds', 'open', 256),
    L('room:landing1', 'room:descent2', 'open', 512, True),
    L('room:descent2', 'room:landing2', 'open', 512, True),
    L('room:landing2', 'room:weeping', 'open', 256),
    L('room:landing2', 'room:throat', 'open', 512, True),
    L('room:throat', 'room:court', 'open', 512, True),
    L('room:court', 'room:reliquary', 'secret', 192, note='A husk in the west wall; perception 20.'),
    L('room:court', 'room:qstair', 'open', 384, True),
    L('room:qstair', 'room:arena', 'open', 384, True, 'Onto the causeway (sill -4608).'),
    L('room:arena', 'room:heartroot', 'sealed', 384, True, 'The flesh wall behind the Queen parts when she dies.'),
    L('room:arena', 'room:hoard', 'sealed', 256, note='Flesh sphincter; opens when the Queen dies.'),
]

plan = {
    'title': 'D14 The Brood Throne (L) · hh_d14.blv',
    'subtitle': 'The Descent from the Hive-Ship through the crust and the Queen\'s roots to her throne over the core. '
                'Boss: the Hive Queen. Numbers = PLAN.md room table.',
    'rooms': rooms, 'links': links, 'start': 'room:breach',
    'critical': ['room:breach', 'room:shard', 'room:slope1', 'room:seam', 'room:sinkhole', 'room:basin',
                 'room:root_slope', 'room:nexus', 'room:root_gate', 'room:descent1', 'room:landing1',
                 'room:descent2', 'room:landing2', 'room:throat', 'room:court', 'room:qstair', 'room:arena',
                 'room:heartroot'],
    'exit': ('room:breach', (0, -6400)),
    'panels': [('Level 1: the crust (0 to -896)', -800, 999), ('Level 2: the root caverns (-896 to -2048)', -2048, -801),
               ('Level 3: the throne (-2304 to -4736)', -9999, -2049)],
    'panel_columns': 3,
    'bands': [(-99999, '#3a1010', 'below -4000 (the throne)'), (-4000, '#141c33', '-4000 to -2501'),
              (-2500, '#1f2b48', '-2500 to -1601'), (-1600, '#24406a', '-1600 to -1001'),
              (-1000, '#2f5d7c', '-1000 to -401'), (-400, '#4a4a5a', '-400 to -201'),
              (-200, '#5b5148', '-200 to 191 (crust top)'), (192, '#7a5a3a', '192 and up')],
}

if __name__ == '__main__':
    errs = run(plan, HERE)
    sys.exit(1 if errs else 0)
