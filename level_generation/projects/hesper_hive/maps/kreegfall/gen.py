#!/usr/bin/env python3
"""Kreegfall (hh_kreegfall.odm): writes project.yml, plan.yml, sketch.yml and atmosphere.yml of this Studio project.

Lane K9 of the Hesper map-1 program (../../MAP1_PLAN.md, ../../lanes/K9.md). Map 1 of the two-map layout
(DECISIONS H-32, H-33, H-34, H-40): the design is concept/two_maps/design.py's MAP, the look concept/kreegfall_art.
This script is the source: never edit the YAML it writes by hand.

Cells [x, y]: x east, y south, 512 map units each, on the 160 grid (ODM v2, project.yml terrain.side 160). The party
walks cells 23.5..136.5 (map units +/-28928); the four edges stand at least four cells inside that square.
The land is computed here node by node (one `nodes` block over the whole map): broken basalt plates in the Cinder
lowlands, softer creep ground north of the lava, the Glass Wall, the Creep Ridge, the Rift and the Ember Sea, the
Gate Mesa 25 m over the plain, smoothed corridors under every road.

Run: python3 gen.py   (then oymap fmt / validate / build / install: ../../tools/k9_build.sh)
"""

import json
import math
from pathlib import Path

import numpy as np
from scipy import ndimage
import yaml

HERE = Path(__file__).resolve().parent
SIDE = 160
HALF = SIDE // 2
WALK = (23.5, 136.5)
STEM = 'hh_kreegfall'

LAVA = 416
CRACK_FLOOR = 320
MESA_TOP = 3584           # 25 m over its foot (about 1,100)
ICHOR_LEVEL = 768


def cell_to_map(cell):
    """Cells to map units: x east, y north (the ODM's y runs north), the map's middle at 0."""
    return int(round((cell[0] - HALF) * 512)), int(round((HALF - cell[1]) * 512))


# ---------------------------------------------------------------------------------------------------------------
# Hesper face textures (art/textures/specs.yml names).
def shell(wall, roof, door, trim, window):
    return dict(wall=wall, roof=roof, door={'texture': door, 'fit': True, 'size': [256, 256]},
                trim=trim, ridge=trim, post_left=trim, post_right=trim, window=window)


TX_BASALT = shell('hh_basblk', 'hh_basraw', 'hh_jawdoor', 'hh_basraw', 'hh_basblk')
TX_CHITIN = shell('hh_chitpan', 'hh_chitgir', 'hh_jawdoor', 'hh_bone', 'hh_chitpan')
TX_HALL = shell('hh_chitpan', 'hh_chitgir', 'hh_jawdoor', 'hh_horn', 'hh_fleshwl')
TX_FLESH = shell('hh_fleshwl', 'hh_skin', 'hh_iris', 'hh_bone', 'hh_fleshwl')
TX_BONE = shell('hh_bone', 'hh_bone', 'hh_jawdoor', 'hh_horn', 'hh_bone')
TX_ALLOY = shell('hh_alloywl', 'hh_alloywl', 'hh_hatch', 'hh_alloytr', 'hh_alloywl')

# ---------------------------------------------------------------------------------------------------------------
# The design (concept/two_maps/design.py MAP), cells.
ARRIVAL = (33.5, 120)
GATE = (31.5, 120)                    # the Ancient gate ring behind the arrival, facing east
MESA = [(25, 112), (42, 112), (43, 127), (25, 129)]
RAMP = [(42.5, 116.5), (47, 117), (53.5, 118)]   # the mesa's east ramp, top to foot
CRATER, CRATER_R = (56, 108), 5.5
CAMP_C, CAMP_A, CAMP_B = (76, 94), 12.0, 11.2      # Ashgate's palisade: a rounded square
HALL_AT = (72, 58)                    # NW corner of the Hall of Sins' L (bar 18 x 6.5 cells, leg 7 x 8)
HALL_DOOR = (80.75, 64.5)
DERELICT_AT = (117, 89)               # the hull: 14 x 3 cells, door in its south flank
D04_AT = (114, 44)                    # the Spawning Pits mound, 4 x 4 cells, door south
D07_AT = (95.5, 27.5)                 # the Leviathan's skull, 5 x 3.5 cells, door south
GULLET = (44, 36)                     # the living throat: a doorway against its mound
FORT_X = 129.0                        # the Gap fort's curtain wall
FORT_GATE = (FORT_X, 33.0)
EXIT = (134, 28)
CREEP_BEACON = (106, 66)
PYLON = (31, 96)
ISLAND = (104, 131)
DEN = (30, 61)

REGION_CREEP = [(23.5, 23.5), (136.5, 23.5), (136.5, 96), (104, 80), (70, 62), (23.5, 58)]
GLASSFALL = [(28, 56), (50, 58), (50, 88), (28, 90)]
RIB_FOREST = [(28, 28), (58, 28), (58, 46), (28, 50)]
CLUTCH = [(102, 40), (130, 38), (130, 58), (104, 60)]
STRIKE = [(96, 106), (124, 104), (126, 122), (98, 124)]
ICHOR = [(66, 38), (77, 37), (88, 36), (90, 41), (90, 46), (79, 47), (68, 48), (67, 43)]
FOSSIL = [(62, 31), (80, 33), (98, 30)]
CRATERS = [((102, 109.6), 2.6), ((118, 110), 2.6), ((110, 116), 3.2), ((105.8, 119.8), 2.2), ((121, 118), 2.4)]

# Lava: (line, width in cells). River 1 from the Rift to the Ember Sea; river 2 from the Glass Wall to the Rift.
LAVA_RIVERS = {
    'south': ([(131, 104), (124, 106), (114, 108), (106, 106), (100, 104), (96, 108), (92, 112), (90, 120),
               (88, 128)], 3),
    'north': ([(28, 52), (37, 52), (46, 53), (53, 51), (60, 49), (68, 50), (76, 52), (86, 52), (96, 53), (103, 56),
               (110, 60), (121, 63), (131, 65.5)], 3),
}
SEA = [(0, 131), (24, 131), (30, 130), (43, 129), (60, 128), (80, 128), (100, 127), (120, 127), (136, 126),
       (160, 126), (160, 160), (0, 160)]
# Round 4: the Rift is a chasm: a dark rock floor at 160 under sheer walls, the lava a thin river at its bottom.
RIFT_LAVA = [(136, 43), (138, 43), (138, 120), (136, 120)]
RIFT_FLOOR, RIFT_LAVA_LEVEL = 160, 96
# Look round 2 (the orchestrator's review): lava is the light source. Pools carved into the land (name, polygon,
# depth under the lowest shore node); their levels are set by land() from the shore and read by sketch().
def _circle(c, r, n=14, start=0.0, end=360.0):
    import math as _m
    return [(round(c[0] + r * _m.cos(_m.radians(a)), 1), round(c[1] + r * _m.sin(_m.radians(a)), 1))
            for a in [start + (end - start) * k / (n - 1) for k in range(n)]]


LAVA_POOLS = [
    ('mesa_foot', [(26, 109), (33, 108), (41, 108.5), (43, 110.5), (42.5, 111.6), (26, 111.6)], 96),
    ('mesa_east', [(44, 120), (48, 119.5), (51, 121), (50.5, 125), (45, 126), (43.8, 123)], 96),
    ('crater', _circle(CRATER, 4.2, 12, 0, 330), 160),
    ('strike_1', _circle((102, 109.6), 1.6, 8), 48),
    ('strike_3', _circle((106, 119.5), 1.8, 10), 48), ('strike_4', _circle((121, 118), 1.6, 8), 48),
    ('derelict_crack', [(112.5, 95), (115.5, 94.2), (116.5, 95.5), (113.5, 97.8), (112, 97)], 96),
    ('glass_fissure', [(29, 76), (31, 75.5), (32, 79), (31.5, 84), (30, 86), (29, 82)], 96),
    ('gap_moat_n', [(126, 24), (127, 24), (127, 31), (126, 31)], 128),
    ('gap_moat_s', [(126, 35), (127, 35), (127, 40), (126, 40)], 128),
    ('hall_moat', [(71, 76), (76, 76), (76, 77), (71, 77)], 96),
]
# Whole cells (the sketch's water outlines take whole cells; the carve uses the same outline).
LAVA_POOLS = [(name, [q for i, q in enumerate([(round(x), round(y)) for x, y in poly])
                      if q != [(round(x), round(y)) for x, y in poly][i - 1]], depth) for name, poly, depth in LAVA_POOLS]
POOL_LEVELS = {}

# Roads (cell lines). Bridges cut them where they cross the lava; the crossings are computed below.
ROADS = {
    'mesa': [(33.5, 120), (37, 118), (42.5, 116.5)],
    'ramp': RAMP,
    'camp_west': [(53.5, 118), (51, 113), (48.5, 106.5), (51.5, 100.5), (57, 98.5), (61, 95.5), (63.5, 94)],
    'camp_north': [(76, 82.5), (77.5, 79), (80, 75.5), (81, 69), (81, 66)],
    'hall_west': [(71.5, 68), (60, 69), (50, 70.5), (38, 74)],
    'glass_den': [(38, 74), (35, 67.5), (31.5, 63)],
    'hall_east': [(90.5, 68), (97, 72.5), (104, 78), (112, 84.5), (118, 89), (120.5, 92.5)],
    'shore': [(53.5, 118), (64, 122.5), (78, 120.5), (90.67, 117.33), (100, 115.5), (110, 114), (115, 118.5)],
    'strike_font': [(100, 115.5), (100, 120.5)],
    'pylon': [(48.5, 106.5), (41, 101), (33, 97)],
    'hall_north': [(82, 56.5), (83.5, 55.5), (83.5, 49), (84, 48.5)],
    'mere': [(84, 48.5), (91.5, 35.5), (94, 34), (97, 32.5)],
    'hall_nw': [(70.5, 59.5), (60, 58), (50, 56.5), (46.5, 56), (46.5, 50), (46.5, 44), (44.5, 38.5)],
    'creep_east': [(84, 48.5), (90, 48.5), (95, 48), (106, 47.5), (113, 50), (116, 49)],
    'east': [(118, 89), (118.5, 86), (118.5, 66), (118.5, 59), (118.5, 54), (124, 44), (124.5, 38), (125, 33.5),
             (128, 33)],
    'clutch_link': [(116, 49), (118.5, 54)],
    'beacon': [(104, 78), (105, 70), (106, 67.5)],
    'gap_beyond': [(130.5, 33), (133, 30.5), (136.5, 28.5), (142, 26)],
}
ROAD_LINKS = {
    'mesa': 'link:mesa_top', 'ramp': 'link:mesa_ramp', 'camp_west': 'link:camp_road', 'camp_north': 'link:hall_road',
    'hall_west': 'link:glassfall_road', 'glass_den': 'link:den_path', 'hall_east': 'link:derelict_road',
    'shore': 'link:shore_road', 'strike_font': 'link:ember_shore', 'pylon': 'link:pylon_path',
    'hall_north': 'link:rib_bridge_road', 'mere': 'link:mere_road', 'hall_nw': 'link:gullet_road',
    'creep_east': 'link:clutch_road', 'east': 'link:gap_road', 'clutch_link': 'link:clutch_link',
    'beacon': 'link:beacon_path', 'gap_beyond': 'link:gap_beyond',
}
LANES = {'glass_den', 'strike_font', 'pylon', 'clutch_link', 'beacon'}
# The planned crossings: (road, bridge id, title, deck, side, pier, centre, half length in cells)
BRIDGES = [
    ('hall_nw', 'basalt_arch', 'Basalt arch', 'hh_basraw', 'hh_basraw', 'hh_basraw', (46.5, 53), 3.0),
    ('hall_north', 'rib_bridge', 'Rib bridge', 'hh_chitfl', 'hh_bone', 'hh_bone', (83.5, 52.3), 3.25),
    ('east', 'sinew_bridge', 'Sinew bridge', 'hh_fleshfl', 'hh_bone', 'hh_bone', (118.5, 62.2), 3.25),
    ('shore', 'crust_causeway', 'Crust causeway', 'hh_basraw', 'hh_basraw', 'hh_basraw', (90.67, 117.33), 3.25),
    ('mere', 'mere_bridge', 'Sinew bridge over the Mere', 'hh_fleshfl', 'hh_bone', 'hh_bone', (87.75, 42), 6.4),
]

# Dungeons: (code, map, door cell, arrival facing out, title)
DUNGEONS = {
    'd01': ('hh_d01.blv', (70, 91.6), 's', 'Enter the Imp Crucible'),
    'd02': ('hh_d02.blv', (83, 98), 'w', 'Enter the Kennels'),
    'd03': ('hh_d03.blv', (123.75, 92), 'w', 'Enter the Derelict'),   # K8's breach faces west
    'd04': ('hh_d04.blv', (116, 48), 's', 'Enter the Spawning Pits'),
    'd05': ('hh_d05.blv', HALL_DOOR, 's', 'Enter the Hall of Sins'),
    'd06': ('hh_d06.blv', (44, 36.3), 's', 'Enter the Gullet'),
    'd07': ('hh_d07.blv', (98, 31), 's', 'Enter the Ossuary of the Eaten'),
}
# Where the party stands outside each door (one cell out, facing away from it).
FACE_OUT = {'s': (0, 1.2), 'w': (-1.6, 0), 'n': (0, -1.2), 'e': (1.2, 0)}
# Lane PG (2026-11-28, lane EN's entrance check): a door whose arrival would fall under its landmark. The Hall of Sins'
# flight (lane ST: 13 risers on 80 treads) covers 1.2 cells out, so a party leaving D05 landed on the land under the
# stair (an exit carries the land's height) and could not get out; it lands on the causeway in front of the flight.
ARRIVAL_OUT = {'d05': (0, 4.5)}

# Wells and founts (design FONTS): code, key for Hesper.drinkFont, unknown decoration, known decoration, cell
FONTS = [
    ('F1', 'ember_font', 'hh_hive_fount', 'hh_font_ember', (47, 103.5), 'Ember Font'),
    ('F2', 'fury', 'hh_ichor_well', 'hh_well_fury', (77, 91), 'Well of Fury'),
    ('F3', 'brood', 'hh_ichor_well_green', 'hh_well_brood', (122, 56), 'Brood Well'),
    ('F4', 'hive_mind', 'hh_hive_fount_violet', 'hh_font_hive_mind', (92.5, 35), 'Font of the Hive Mind'),
    ('F5', 'furnace', 'hh_ichor_well_orange', 'hh_well_furnace', (116, 120), 'Furnace Well'),
    ('F6', 'ember_skin', 'hh_hive_fount_yellow', 'hh_font_ember_skin', (100, 122), 'Ember Skin Font'),
    ('F7', 'queen', 'hh_ichor_well_violet', 'hh_well_queen', (30.5, 59.5), "Queen's Spring"),
]
# Ichor casks (design casks; DECISIONS H-42): cell, stat, place; Ashgate's seven open once the camp is razed.
CASKS = [((67, 101), 'might', 'ashgate'), ((69, 101), 'intellect', 'ashgate'), ((71, 101), 'personality', 'ashgate'),
         ((73, 101), 'endurance', 'ashgate'), ((75, 101), 'accuracy', 'ashgate'), ((67, 103), 'speed', 'ashgate'),
         ((69, 103), 'luck', 'ashgate'),
         ((104, 110.5), 'might', 'strike'), ((106, 110.5), 'speed', 'strike'),
         ((120, 96), 'accuracy', 'derelict'), ((122, 96), 'endurance', 'derelict'),
         ((110, 52.5), 'luck', 'clutch'),
         ((124, 34.5), 'might', 'gapfort'), ((124, 32), 'personality', 'gapfort')]
# The twelve spawning pods (Burn the Pods): six in the Cinder lowlands, six in the Creepmire.
PODS = [(52, 92), (94, 100), (60, 116), (108, 96), (40, 80), (64, 72),
        (36, 40), (54, 58), (101, 58.5), (124, 50), (70, 30), (112, 72)]
# The tents' collision models must stay the last ones of the installed map: tents_last.py after every build (OY-864).
TENTS = [(73, 88.5), (80, 88.5), (70.5, 97.5), (78.5, 99.5)]
VENTS = [(58, 102), (48, 96), (62, 88), (44, 90), (88, 108), (60, 80), (52, 84), (84, 112)]
EGG_CLUSTERS = [(106, 44), (112, 42), (120, 42), (126, 46), (108, 54), (114, 56), (126, 54), (120, 50)]

# Monster groups (this map's own; G_MESA is HesperData.beachhead_group, pods from HesperData.pods.first_group).
G_MESA = 1
G_PODS = 21            # 21..32
G_ASHJAW = 41
G_KITES = 42
G_ASHGATE = 43
G_CREEP = 44           # the creep round the Creep beacon
G_EGGS = 50            # 50..57 the hatching clusters, 60..67 their brood
G_VENTS = 70           # 70..77 the vents' swarms
VENT_WAVES = 3         # swarms a whole vent spits per visit to the map (OY-1205)
G_TENTS = 80           # 80..83 the tents' brood
G_WAVES = 85

M_CINDERLING = 10030
M_BROOD = 10080

# ---------------------------------------------------------------------------------------------------------------
# Geometry helpers


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))


def line_dist(p, line):
    return min(seg_dist(p, line[i], line[i + 1]) for i in range(len(line) - 1))


def inside(p, poly):
    x, y = p
    c = False
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def grid_line_dist(X, Y, line):
    """Distance in cells from every node to a polyline."""
    best = np.full(X.shape, 1e9)
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        best = np.minimum(best, np.hypot(X - (ax + t * dx), Y - (ay + t * dy)))
    return best


def grid_line_param(X, Y, line):
    """For every node: distance to the line and the fraction along it (0 at the first point) of the nearest point."""
    lengths = [dist(a, b) for a, b in zip(line, line[1:])]
    total = sum(lengths)
    best = np.full(X.shape, 1e9)
    frac = np.zeros(X.shape)
    run = 0.0
    for ((ax, ay), (bx, by)), length in zip(zip(line, line[1:]), lengths):
        dx, dy = bx - ax, by - ay
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        d = np.hypot(X - (ax + t * dx), Y - (ay + t * dy))
        closer = d < best
        best = np.where(closer, d, best)
        frac = np.where(closer, (run + t * length) / total, frac)
        run += length
    return best, frac


def grid_inside(X, Y, poly):
    """Even-odd point-in-polygon for every node."""
    c = np.zeros(X.shape, dtype=bool)
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        if y1 == y2:
            continue
        crosses = (y1 > Y) != (y2 > Y)
        xi = (x2 - x1) * (Y - y1) / (y2 - y1) + x1
        c ^= crosses & (X < xi)
    return c


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def hash01(*values):
    h = 2166136261
    for v in values:
        for byte in str(round(v, 3)).encode():
            h = ((h ^ byte) * 16777619) & 0xFFFFFFFF
    return h / 0xFFFFFFFF


def fractal_noise(seed, scale, amplitude, octaves=4):
    """Deterministic fractal value noise over the whole node grid, about -1..1 times `amplitude`."""
    rng = np.random.default_rng(seed)
    out = np.zeros((SIDE, SIDE))
    weight, total = 1.0, 0.0
    for octave in range(octaves):
        sigma = max(scale / (2 ** octave), 0.6)
        layer = ndimage.gaussian_filter(rng.standard_normal((SIDE, SIDE)), sigma, mode='wrap')
        layer /= max(layer.std(), 1e-9)
        out += weight * layer
        total += weight
        weight *= 0.5
    return out / total / 2 * amplitude


def wave_noise(X, Y, seed, scale, amplitude):
    """Deterministic smooth noise: a few rotated sine waves."""
    out = np.zeros(X.shape)
    for k in range(5):
        angle = hash01(seed, k) * math.pi * 2
        freq = (0.6 + 0.8 * hash01(seed, k, 1)) / scale
        phase = hash01(seed, k, 2) * math.pi * 2
        out += np.sin((X * math.cos(angle) + Y * math.sin(angle)) * freq * math.pi * 2 + phase)
    return out / 5 * amplitude


# ---------------------------------------------------------------------------------------------------------------
# The land

def plates(X, Y, spacing, seed, offsets):
    """Broken basalt plates: a jittered Voronoi of shelves, each raised or sunk by one of `offsets`, slightly tilted."""
    seeds = []
    n = int(SIDE / spacing) + 2
    for j in range(-1, n):
        for i in range(-1, n):
            sx = (i + 0.15 + 0.7 * hash01(seed, i, j)) * spacing
            sy = (j + 0.15 + 0.7 * hash01(seed, j, i, 7)) * spacing
            seeds.append((sx, sy))
    pts = np.array(seeds)
    from scipy.spatial import cKDTree
    tree = cKDTree(pts)
    _, index = tree.query(np.stack([X.ravel(), Y.ravel()], axis=1))
    index = index.reshape(X.shape)
    off = np.array([offsets[int(hash01(seed, k, 3) * len(offsets)) % len(offsets)] for k in range(len(pts))])
    tilt_x = np.array([(hash01(seed, k, 4) - 0.5) * 24 for k in range(len(pts))])
    tilt_y = np.array([(hash01(seed, k, 5) - 0.5) * 24 for k in range(len(pts))])
    h = off[index] + tilt_x[index] * (X - pts[index, 0]) + tilt_y[index] * (Y - pts[index, 1])
    return h, index


def land():
    """The whole map's nodes in map units (SIDE x SIDE, row = y south, column = x east)."""
    ys, xs = np.mgrid[0:SIDE, 0:SIDE].astype(float)
    X, Y = xs, ys
    creep = grid_inside(X, Y, REGION_CREEP).astype(float)
    creep = ndimage.gaussian_filter(creep, 3.0)

    # Base: the lowlands fall from the Glass Wall and the lava toward the Ember Sea; the Creepmire lies lower.
    low = 1040 + 3.4 * np.clip(122 - Y, 0, 70) + 5.0 * np.clip(58 - X, 0, 34) - 2.0 * np.clip(X - 100, 0, 40)
    mire = 960 + 4.0 * np.clip(40 - Y, 0, 14) + wave_noise(X, Y, 11, 18, 70)
    h = low * (1 - creep) + mire * creep
    h += wave_noise(X, Y, 3, 26, 90)

    # Broken shelves: strong in the lowlands, soft in the creep.
    shelf, _ = plates(X, Y, 8.5, 21, [-192, -96, 0, 0, 96, 160, 256, 352])
    soft, _ = plates(X, Y, 12.0, 37, [-64, 0, 0, 64, 128])
    h += shelf * (1 - creep) + soft * creep
    h += fractal_noise(5, 3, 60)

    # Level grounds: the Hall's rise, Ashgate's yard, the Gap canyon floor, the Clutch Fields.
    def level(mask_poly, height, blend, mask=None):
        nonlocal h
        m = grid_inside(X, Y, mask_poly).astype(float) if mask is None else mask
        m = ndimage.gaussian_filter(m, blend) if blend else m
        m = np.clip(m * 1.8, 0, 1)
        h = h * (1 - m) + height * m

    level([(70, 56.5), (92, 56.5), (92, 77), (70, 77)], 1408, 1.6)
    camp = (((np.abs(X - CAMP_C[0]) / (CAMP_A + 1)) ** 3 + (np.abs(Y - CAMP_C[1]) / (CAMP_B + 1)) ** 3) < 1)
    level(None, 1152, 1.5, camp.astype(float))
    level([(118, 23), (160, 23), (160, 39.5), (118, 39.5)], 1216, 1.2)
    level([(102, 40), (130, 38), (130, 58), (104, 60)], 1024, 2.0)
    level([(112, 84), (131, 84), (131, 100), (112, 100)], 1056, 1.6)

    # Road corridors: smoothed land under every road so no road meets a scarp.
    smooth = ndimage.gaussian_filter(h, 2.2)
    road_d = np.full(h.shape, 1e9)
    for key, line in ROADS.items():
        if key in ('ramp', 'mesa', 'gap_beyond'):
            continue
        road_d = np.minimum(road_d, grid_line_dist(X, Y, line))
    for _, (_, door, _, _) in DUNGEONS.items():
        road_d = np.minimum(road_d, np.hypot(X - door[0], Y - door[1]))
    for _, _, _, _, at, _ in FONTS:
        road_d = np.minimum(road_d, np.hypot(X - at[0], Y - at[1]))
    w = 1 - smoothstep(1.6, 3.6, road_d)
    h = h * (1 - w) + smooth * w

    # Craters: the Fallen Pod and the Strike Field's old drops.
    def crater(c, r, rim, floor):
        nonlocal h
        d = np.hypot(X - c[0], Y - c[1])
        around = h.copy()
        bowl = floor + (around + rim - floor) * smoothstep(0, r, d) ** 1.6
        ridge = around + rim * np.exp(-((d - r) / 1.3) ** 2)
        h = np.where(d < r, bowl, np.where(d < r + 3.5, np.maximum(around, ridge), around))

    crater(CRATER, CRATER_R, 260, 760)
    for c, r in CRATERS:
        crater(c, r, 140, 820)

    # The Ichor Mere's hollow; the Gullet's mound; Ashjaw's den against the Glass Wall.
    mere = grid_inside(X, Y, ICHOR).astype(float)
    md = ndimage.distance_transform_edt(mere < 0.5)
    bank = smoothstep(0, 3.0, md)
    h = np.where(mere > 0.5, ICHOR_LEVEL - 96, h * bank + (ICHOR_LEVEL + 48) * (1 - bank))
    d = np.hypot((X - GULLET[0]) / 4.5, (Y - (GULLET[1] - 3.2)) / 3.4)
    h = np.maximum(h, h + 880 * np.clip(1 - d, 0, 1) ** 0.8 * (Y < GULLET[1] + 0.2))

    # The Creep Ridge (north) and the Glass Wall (west): sheer, jagged, rising on into the rim.
    ridge_y = 27.0 + 0.7 * np.sin(X * 0.37) + 0.5 * np.sin(X * 0.91 + 1)
    ridge_y = np.where(X > 118, 27.0 - np.clip(X - 118, 0, 4) * 1.0, ridge_y)
    north = Y < ridge_y
    jag = fractal_noise(41, 6, 900)
    h = np.where(north, 3000 + jag + 26 * np.clip(ridge_y - Y, 0, 30), h)
    wall_x = np.where(Y < 111, 27.2 + 0.6 * np.sin(Y * 0.41) + 0.4 * np.sin(Y * 1.07), 24.2)
    west = X < wall_x
    h = np.where(west, np.maximum(h, 3300 + jag + 40 * np.clip(wall_x - X, 0, 30)), h)
    # Scree at the foot of both walls (one cell, walkable).
    foot = (~north) & (~west) & ((Y < ridge_y + 1.2) | (X < wall_x + 1.2))
    h = np.where(foot, h + 160, h)

    # The Gap canyon in the north-east corner: its floor runs out to the map edge between the ridge and the rift.
    canyon = (X >= 120) & (Y >= 23) & (Y < 41.5)
    h = np.where(canyon & (X > 126), 1216 + 6 * (X - 126) + wave_noise(X, Y, 61, 6, 40), h)
    h = np.where((X > 120) & (Y < 23) & (Y >= 18) & ~canyon, np.maximum(h, 2600 + jag), h)

    # The Rift: a chasm from y 40 to the sea, the lava far below, the far wall rising into the rim.
    lip = 132.6 + 0.4 * np.sin(Y * 0.53) + 0.2 * np.sin(Y * 1.3)
    rift = (X >= lip) & (Y >= 41.5)
    far = 1600 + 240 * np.clip(X - 140, 0, 12) + jag * 0.8
    h = np.where(rift, np.where(X < 139.5, RIFT_FLOOR + 48 * np.clip(np.abs(X - 137) - 1.2, 0, 3),
                                np.maximum(RIFT_FLOOR, far)), h)
    # Its south end is a rock dam under the Ember Sea's shore (the sea's lava stands far higher than the river).
    h = np.where((X >= lip) & (Y > 120.5) & (Y < 125.6), np.maximum(h, 960 + jag * 0.2), h)

    # The Ember Sea and the mesa's foot in it.
    sea = grid_inside(X, Y, SEA)
    h = np.where(sea, CRACK_FLOOR - 64, h)
    # A shore bank: the last land node above the sea at most a cell from the lava stays a steep bank.

    # The lava-island cache.
    d = np.hypot(X - ISLAND[0], Y - ISLAND[1])
    h = np.where(d < 2.2, np.maximum(h, 736 + 40 * np.cos(d * 1.4)), h)

    # The Gate Mesa: a basalt table, sheer all round, and its ramp east to the plain.
    mesa = grid_inside(X, Y, MESA)
    h = np.where(mesa, MESA_TOP + wave_noise(X, Y, 71, 5, 24), h)
    rd, rf = grid_line_param(X, Y, RAMP)
    foot_h = 1088
    ramp_h = MESA_TOP + (foot_h - MESA_TOP) * rf
    on_ramp = (rd < 1.7) & ~mesa
    h = np.where(on_ramp, ramp_h, h)

    # Lava rivers: channels floored under the lava, steep banks back to the land.
    for line, width in LAVA_RIVERS.values():
        d = grid_line_dist(X, Y, line)
        half = width / 2
        bed = np.where(d <= half + 0.15, CRACK_FLOOR, h)
        bank = np.clip((d - half) / 1.2, 0, 1)
        h = np.where(d < half + 1.2, np.minimum(h, CRACK_FLOOR + (h - CRACK_FLOOR) * bank), h)
        h = np.where(d <= half + 0.15, bed, h)
    rift_lava = grid_inside(X, Y, RIFT_LAVA)
    # The Leviathan skull's lower jaw (K8's model) stands about 190 over the land: a short ramp of ground up to its lip
    # in front of the D07 door, so the party can walk onto the jaw (the walk scenario stopped at y 33.8).
    for row, lift in ((34, 192), (35, 128), (36, 64)):
        for col in range(95, 102):
            h[row, col] += lift * (1.0 if 96 <= col <= 100 else 0.5)
    # Lava pools: each lies at its lowest shore node less `depth`, floored 64 under its level.
    for name, poly, depth in LAVA_POOLS:
        inner = grid_inside(X, Y, poly)
        shore = ndimage.binary_dilation(inner, iterations=1) & ~inner
        level = int((h[shore].min() - depth) // 32 * 32)
        POOL_LEVELS[name] = level
        h = np.where(inner, level - 64, h)
    h = np.where(rift_lava, RIFT_LAVA_LEVEL - 64, h)

    return np.clip(np.rint(h / 32), 0, 255).astype(int)


_LAND = None


def land_cached():
    global _LAND
    if _LAND is None:
        _LAND = land()
    return _LAND


def ground_z(cell):
    """The land's height at a cell in map units (bilinear over the nodes; roads and plots level it a little)."""
    n = land_cached() * 32
    x, y = cell
    i, j = min(int(math.floor(x)), SIDE - 2), min(int(math.floor(y)), SIDE - 2)
    u, v = x - i, y - j
    top = n[j][i] * (1 - u) + n[j][i + 1] * u
    bottom = n[j + 1][i] * (1 - u) + n[j + 1][i + 1] * u
    return int(round(top * (1 - v) + bottom * v))


def P(pts):
    return [[float(x) if isinstance(x, float) and not float(x).is_integer() else int(x) for x in p] for p in pts]


def R(v, step=0.125):
    v = round(v / step) * step
    return int(v) if float(v).is_integer() else float(v)


def camp_point(theta):
    """A point of Ashgate's rounded-square palisade at angle theta (y south)."""
    c, s = math.cos(theta), math.sin(theta)
    r = 1.0 / ((abs(c) / CAMP_A) ** 3 + (abs(s) / CAMP_B) ** 3) ** (1 / 3)
    return CAMP_C[0] + r * c, CAMP_C[1] + r * s


def camp_point_at(theta, out=0.0):
    """A point `out` cells outside Ashgate's palisade at angle theta (y south)."""
    x, y = camp_point(theta)
    return x + out * math.cos(theta), y + out * math.sin(theta)


# Where no tall scatter stands (K8 round-3 review): Ashgate, the Hall, every door, every landmark camera, the gate ring,
# the Fallen Pod, the beacon, the relay and the Gap fort. Cells: (centre, radius).
def keep_clear_zones():
    zones = [(CAMP_C, 14.5), ((81, 66.5), 12.5), (GATE, 4.5), (CRATER, 7.5), (CREEP_BEACON, 3.5), (PYLON, 3),
             (FORT_GATE, 6), ((124, 92), 6), ((116, 46.5), 5), ((98, 30), 6), ((44, 35), 5)]
    zones += [(door, 3.5) for _, door, _, _ in DUNGEONS.values()]
    zones += [(at, 4.5) for _, at, _, _ in VIEWS]
    # Capsules (round 4, K8's review): every landmark camera's line to its subject, and every door's approach
    # (eight cells straight out of the door).
    capsules = [(at, look, 2.5) for _, at, look, _ in VIEWS]
    for _, door, facing, _ in DUNGEONS.values():
        dx, dy = FACE_OUT[facing]
        n = math.hypot(dx, dy)
        capsules.append((door, (door[0] + dx / n * 8, door[1] + dy / n * 8), 2.5))
    return [(c, c, r) for c, r in zones] + capsules


TILED = ('scatter:bones', 'scatter:skulls_large', 'scatter:scoria', 'scatter:talus', 'scatter:glass_strays',
         'scatter:glass_shards_out', 'scatter:creep_banners', 'scatter:glassfall', 'scatter:glass_tall',
         'scatter:glass_shards', 'scatter:rib_arches', 'scatter:rib_large', 'scatter:rib_bones')


def tiled(entry, tile=4):
    """A whole-area scatter cut into tiles of `tile` cells; tiles that touch a keep-clear zone get nothing."""
    poly = [tuple(q) for q in entry['polygon']]
    xs, ys = [q[0] for q in poly], [q[1] for q in poly]
    tiles = []
    for ty in range(int(min(ys)) // tile * tile, int(max(ys)) + 1, tile):
        for tx in range(int(min(xs)) // tile * tile, int(max(xs)) + 1, tile):
            if inside((tx + tile / 2, ty + tile / 2), poly):
                tiles.append((tx, ty))
    zones = keep_clear_zones()

    def near(tx, ty):
        samples = [(tx + u * tile / 2, ty + v * tile / 2) for u in range(3) for v in range(3)]
        return any(min(seg_dist(q, a, b) for q in samples) < r
                   or (tx <= a[0] <= tx + tile and ty <= a[1] <= ty + tile) for a, b, r in zones)

    # The whole count goes to the tiles that stay (the dressing the review asked for), not a share lost per cleared tile.
    tiles = [t for t in tiles if not near(*t)]
    share, carry, out = entry['count'] / max(len(tiles), 1), 0.0, []
    for tx, ty in tiles:
        carry += share
        count = int(carry)
        carry -= count
        if count == 0:
            continue
        piece = dict(entry)
        piece['id'] = f"{entry['id']}_{tx}_{ty}"
        piece['count'] = count
        piece['polygon'] = [[tx, ty], [tx + tile, ty], [tx + tile, ty + tile], [tx, ty + tile]]
        piece.pop('clusters', None)
        piece.pop('edge_thin', None)
        out.append(piece)
    return out


def cogs():
    lock = HERE / 'ids.lock.yml'
    if not lock.exists():
        return {}
    return (yaml.safe_load(lock.read_text()) or {}).get('cogs') or {}


def cog(thing):
    return int(cogs().get('cog:' + thing, 0))


# ---------------------------------------------------------------------------------------------------------------
# Monsters. Slots (world/source/maps.yml kreegfall): 1 HH Kreegan, 2 HH Hound, 3 HH Brood. Everything else is placed.
# Encounter areas: (population, zone, slot, purpose, [(cell, radius, markers)...]).
POPULATIONS = [
    ('pop:shore_squads', 'zone:lowlands', 1, 'Kreegan on the shore road below the mesa.',
     [((66, 119), 1.5, 2), ((80, 117.5), 1.5, 1)]),
    # Farther east than before, out of the mesa ramp's reach (the arrival must not be rushed).
    ('pop:shore_hounds', 'zone:lowlands', 2, 'Ash Hounds on the shore road.', [((84, 122), 2, 2)]),
    ('pop:plain_squads', 'zone:lowlands', 1, 'Kreegan squads on the ash plain round the Fallen Pod.',
     [((62, 106), 1.5, 2), ((50, 96), 1.5, 1), ((58, 88), 1.5, 1)]),
    ('pop:strike_squads', 'zone:strike_field', 1, 'Squads out of the old drop pods.',
     [((106, 113), 1.5, 1), ((114, 120), 1.5, 1), ((122, 112), 1.5, 1)]),
    ('pop:derelict_squads', 'zone:derelict', 1, 'Troopers stripping the hull.', [((116, 96), 1.5, 2), ((126, 98), 1.5, 1)]),
    ('pop:hall_court', 'zone:hall', 1, "The Hall of Sins' court.", [((84, 73), 1.5, 1), ((88, 70), 1.5, 1)]),
    ('pop:road_packs', 'zone:lowlands', 2, 'Hound packs on the roads; you hear the howl first.',
     [((56, 69.5), 2, 1), ((98, 73), 2, 1), ((112, 85), 2, 1), ((46, 72.5), 2, 1), ((94, 116.5), 2, 1)]),
    ('pop:rib_brood', 'zone:rib_forest', 3, 'Brood among the ribs.',
     [((36, 34), 2, 1), ((52, 34), 2, 1), ((40, 46), 2, 1), ((54, 44), 2, 1)]),
    ('pop:gullet_brood', 'zone:gullet', 3, "Brood at the Gullet's mouth.", [((46, 40.5), 1.5, 2)]),
    ('pop:mere_squads', 'zone:mere', 1, 'Overseers on the Mere shore.',
     [((70, 51.5), 1.5, 1), ((94, 44), 1.5, 1), ((78, 34), 1.5, 1)]),
    ('pop:clutch_brood', 'zone:clutch', 3, 'Brood between the egg clusters.',
     [((110, 46), 1.5, 1), ((122, 44), 1.5, 1), ((116, 56), 1.5, 1), ((106, 52), 1.5, 1)]),
    ('pop:fort_watch', 'zone:gap_fort', 1, 'The watch before the Gap fort.', [((124, 38), 1.5, 2), ((121, 46), 1.5, 1)]),
]

ITEM_AREAS = [((62, 110), 2, 2, 'zone:fallen_pod'), ((112, 118), 2, 2, 'zone:strike_field'),
              ((40, 66), 2, 1, 'zone:glassfall'), ((124, 98), 1.5, 1, 'zone:derelict'),
              ((60, 36), 2, 1, 'zone:rib_forest'), ((118, 40), 1.5, 1, 'zone:clutch')]

# Placed actors: (id, monster, cell, count, spread, group or None, notes)
PLACED = [
    # Beachhead: the picket on the Gate Mesa (group 1).
    # The user (after playing, 2026-11-25): Town Portal's arrival must not be an ambush. Beachhead is two Kreegan
    # Troopers in sight of the gate ring; the rest of the old picket (four Drudges, an Overseer, two Ash Hounds) now
    # holds the ash plain east of the Fallen Pod, out of the mesa's reach. Seven actors as before stand here, so every
    # later actor keeps its index.
    ('mesa_troopers', 'Kreegan Trooper', (38.5, 118.5), 2, 0.8, G_MESA, 'Beachhead'),
    ('plain_drudges_e1', 'Kreegan Drudge', (66, 112), 2, 1, None, 'Ash plain east of the Fallen Pod'),
    ('plain_drudges_e2', 'Kreegan Drudge', (68, 108), 2, 1, None, 'Ash plain east of the Fallen Pod'),
    ('plain_overseer_e', 'Kreegan Overseer', (67, 110), 1, 0, None, 'Ash plain east of the Fallen Pod'),
    ('plain_hounds_e', 'Ash Hound', (72, 104), 2, 1, None, 'Ash plain east of the Fallen Pod'),
    # The ash plain.
    ('plain_gogs_1', 'Pyre-Gog', (56, 103), 3, 1, None, 'Pyre-Gogs round the crater'),
    ('plain_gogs_2', 'Pyre-Gog', (46, 88), 3, 1, None, 'Pyre-Gogs on the ash'),
    # Ashgate's defenders (Raze Ashgate counts group 43).
    ('ashgate_drudges_1', 'Kreegan Drudge', (70, 93), 4, 1.5, G_ASHGATE, 'Ashgate'),
    ('ashgate_drudges_2', 'Kreegan Drudge', (81, 94), 4, 1.5, G_ASHGATE, 'Ashgate'),
    ('ashgate_drudges_3', 'Kreegan Drudge', (66.5, 95), 3, 1, G_ASHGATE, 'Ashgate west gate'),
    ('ashgate_drudges_4', 'Kreegan Drudge', (76, 84.5), 3, 1, G_ASHGATE, 'Ashgate north gate'),
    ('ashgate_troopers_1', 'Kreegan Trooper', (74, 96.5), 4, 1.5, G_ASHGATE, 'Ashgate'),
    ('ashgate_troopers_2', 'Kreegan Trooper', (83, 90), 3, 1, G_ASHGATE, 'Ashgate'),
    ('ashgate_troopers_3', 'Kreegan Trooper', (71, 86), 3, 1, G_ASHGATE, 'Ashgate'),
    ('ashgate_overseers', 'Kreegan Overseer', (76, 92), 2, 1, G_ASHGATE, 'Ashgate'),
    ('ashgate_overseer_gate', 'Kreegan Overseer', (77, 85.5), 1, 0, G_ASHGATE, 'Ashgate north gate'),
    ('ashgate_overseer_stores', 'Kreegan Overseer', (71, 99.5), 1, 0, G_ASHGATE, 'Ashgate stores'),
    ('ashgate_hellhounds_1', 'Hellhound', (79, 101.5), 4, 1.5, G_ASHGATE, 'Ashgate kennels'),
    ('ashgate_hellhounds_2', 'Hellhound', (84.5, 101), 4, 1.5, G_ASHGATE, 'Ashgate kennels'),
    ('ashgate_gogs_1', 'Pyre-Gog', (67, 93.5), 4, 1, G_ASHGATE, 'Ashgate crucible'),
    ('ashgate_gogs_2', 'Pyre-Gog', (79.5, 86), 4, 1, G_ASHGATE, 'Ashgate'),
    # Glassfall's flocks; Ashjaw at night.
    ('ashkites_1', 'Ashkite', (34, 70), 5, 2, G_KITES, 'Glassfall'),
    ('ashkites_2', 'Ashkite', (44, 78), 5, 2, G_KITES, 'Glassfall'),
    ('ashkites_3', 'Carrion Ashkite', (36, 84), 5, 2, G_KITES, 'Glassfall'),
    ('ashkites_4', 'Ashkite', (46, 64), 5, 2, G_KITES, 'Glassfall'),
    ('ashkites_5', 'Ashkite Matriarch', (32, 76), 3, 1, G_KITES, 'Glassfall'),
    # Strike Field and the Derelict.
    ('strike_gogs', 'Pyre-Gog', (112, 121), 3, 1, None, 'Strike Field'),
    ('strike_magogs', 'Pyre-Magog', (118, 114), 3, 1, None, 'Strike Field'),
    ('derelict_drones_1', 'Corrupted Drone', (120, 94.5), 3, 1, None, 'Derelict'),
    ('derelict_drones_2', 'Corrupted Drone', (126, 97.5), 3, 1, None, 'Derelict'),
    ('derelict_sentinels', 'Corrupted Sentinel', (114, 92), 4, 1.5, None, 'Derelict'),
    # The Hall of Sins' court.
    ('hall_gogs', 'Pyre-Gog', (83, 70), 4, 1, None, 'Hall court'),
    ('hall_magogs', 'Pyre-Magog', (87, 74), 4, 1, None, 'Hall court'),
    ('hall_overseers', 'Kreegan Overseer', (81, 67.5), 2, 1, None, 'Hall door'),
    ('hall_gogs_w', 'Pyre-Gog', (69, 70), 4, 1, None, 'Hall west'),
    # Road pack leaders.
    ('cerberus_1', 'Cerberus', (56, 69.5), 1, 0, None, 'Road pack alpha'),
    ('cerberus_2', 'Cerberus', (112, 85), 1, 0, None, 'Road pack alpha'),
    ('cerberus_3', 'Cerberus', (94, 116.5), 1, 0, None, 'Road pack alpha'),
    # The Creepmire.
    ('rib_crawlers_1', 'Acid Crawler', (42, 31), 4, 1.5, None, 'Rib Forest'),
    ('rib_crawlers_2', 'Bile Crawler', (50, 40), 4, 1.5, None, 'Rib Forest'),
    ('rib_crawlers_3', 'Acid Crawler', (32, 44), 3, 1, None, 'Rib Forest'),
    ('gullet_overseers', 'Kreegan Overseer', (42, 39.5), 2, 1, None, 'Gullet mouth'),
    ('gullet_brood', 'Brood Warrior', (47, 38.5), 4, 1, None, 'Gullet mouth'),
    ('mere_gloamers_1', 'Gloamer', (74, 42), 4, 1.5, None, 'Ichor Mere'),
    ('mere_gloamers_2', 'Gloamer', (84, 40), 4, 1.5, None, 'Ichor Mere'),
    ('mere_gloamers_3', 'Tar Gloamer', (70, 46), 4, 1.5, None, 'Ichor Mere'),
    ('mere_bloats_1', 'Bile Bloat', (80, 50), 4, 1.5, None, 'Ichor Mere'),
    ('mere_bloats_2', 'Gall Bloat', (90, 33), 4, 1.5, None, 'Fossil'),
    ('mere_overseers', 'Kreegan Overseer', (66, 34), 2, 1, None, 'Fossil'),
    ('skull_pitlord', 'Pit Lord', (98, 33.5), 1, 0, None, "The Pit Lord at the skull's jaw (D07)"),
    ('clutch_mothers', 'Brood Mother', (118, 46), 2, 1, None, 'Clutch Fields'),
    ('fort_overseers', 'Kreegan Overseer', (123.5, 30.5), 2, 1, None, 'Gap fort'),
    ('fort_troopers', 'Kreegan Trooper', (123, 37), 4, 1, None, 'Gap fort'),
    ('fort_troopers_2', 'Kreegan Trooper', (124.5, 33), 4, 1, None, 'Gap fort'),
    ('fort_pitlord', 'Pit Lord', (124.5, 33.5), 1, 0, None, 'The Pit Lord before the moat'),
]


def eggs_and_creep():
    out = []
    for i, at in enumerate(EGG_CLUSTERS, 1):
        out.append((f'egg_cluster_{i}', 'Egg Clutch', at, 1, 0, G_EGGS + i - 1, 'Clutch Fields: hatches 4 Brood'))
    # Unhatching clusters fill the field between them (stationary; burned for their experience only).
    field = [(104, 42), (110, 40), (116, 40.5), (124, 40), (128, 42), (128, 50), (104, 50), (110, 57),
             (118, 58), (124, 57), (114, 46), (122, 48), (108, 47.5), (128, 55.5)]
    roads = [ROADS['creep_east'], ROADS['clutch_link'], ROADS['east']]
    for y in (40.5, 43, 52.5, 55):
        for x in [103 + 2.4 * k for k in range(11)]:
            pt = (x + (0.6 if y in (43, 55) else 0), y)
            if min(line_dist(pt, r) for r in roads) < 1.5 or dist(pt, (116, 46)) < 3.4 or dist(pt, (122, 56)) < 1.5 \
                    or dist(pt, (110, 52.5)) < 1.5 or not inside(pt, CLUTCH) or any(dist(pt, q) < 1.4 for q in field):
                continue
            field.append(pt)
    for i, at in enumerate(field, 1):
        out.append((f'egg_field_{i}', 'Egg Clutch', at, 1, 0, None, 'Clutch Fields'))
    # The creep round the Creep beacon: clusters and their brood keepers (group 44).
    for i, at in enumerate([(103.5, 64), (108.5, 64), (104, 68.5), (109, 68)], 1):
        out.append((f'beacon_creep_{i}', 'Egg Clutch', at, 1, 0, G_CREEP, 'The creep on the Creep beacon'))
    out.append(('beacon_keepers', 'Brood Stalker', (106, 70), 3, 1, G_CREEP, 'The creep on the Creep beacon'))
    return out


# ---------------------------------------------------------------------------------------------------------------
def project():
    registry = yaml.safe_load((HERE.parents[1] / 'world/source/maps.yml').read_text())
    row = next(r for r in registry['maps'] if r['key'] == 'kreegfall')
    defaults = registry['defaults']
    neighbours = []
    for code, (to, door, facing, title) in DUNGEONS.items():
        neighbours.append({'id': f'door:{code}', 'to': to, 'kind': 'door',
                           'arrival_hint': f'Inside the {title[6:]} at its entrance.',
                           'notes': f'{code.upper()} (lanes D, KD).'})
    return {
        'format': 0,
        'id': STEM,
        'name': 'Kreegfall',
        'world': 'hesper',
        'kind': 'outdoor',
        'profile': 'odm',
        'map_code': 'K1',
        'terrain': {'side': SIDE},
        'units': {'plan_grid': 512},
        'map_stats': {
            'id': row['id'],
            'continent': registry['continent']['id'],
            'encounter_chance': defaults['encounter_chance'],
            'treasure_level': defaults['treasure_level'],
            'trap_dice': defaults['trap'],
            'perception_difficulty': defaults['perception'],
            'lock_difficulty': defaults['lock'],
            'refill_days': row.get('refill_days', defaults['refill_days']),
            'music': row['music'],
            'environment': defaults['environment']['odm'].lower(),
            'slots': [{'monster': s['family'], 'tier': s['tier'], 'per_marker': s['count'], 'weight': s['weight']}
                      for s in row['slots']],
        },
        'neighbours': neighbours,
        'qbits': {'ward1_broken': 120005, 'creep_beacon': 120052, 'arrived': 120000, 'raze_done': 120007},
        'rules': {'respawn': 'entrance:gate_mesa', 'town_portal_anchor': 'entrance:gate_mesa'},
        'notes': ('Kreegfall, map 1 of Hesper (DECISIONS H-32..H-40): the Cinder lowlands and the Creepmire on the '
                  '160 grid. Lane K9. Map settings and spawn slots come from world/source/maps.yml.'),
    }


ZONES = [
    ('zone:lowlands', 'The Cinder lowlands', 'Charcoal ash on broken basalt shelves, cut by lava.'),
    ('zone:gate_mesa', 'Gate Mesa', 'The arrival: the Ancient gate ring on a basalt table 25 m over the plain.'),
    ('zone:fallen_pod', 'The Fallen Pod', 'A hive pod cracked open in its crater.'),
    ('zone:ashgate', 'Ashgate', 'The walled Kreegan war camp: defenders, four brood tents, the ichor stores.'),
    ('zone:glassfall', 'Glassfall', 'The black glass forest under the Glass Wall; Ashkites; Ashjaw at night.'),
    ('zone:strike_field', 'The Strike Field', 'Old drop craters on the shore; meteors fall here three times as often.'),
    ('zone:derelict', 'The Derelict on the Rift', 'An Ancient hull at the lip of the Rift (D03).'),
    ('zone:hall', 'Hall of Sins', 'The temple complex in the middle of the map (D05, Ward I).'),
    ('zone:creepmire', 'The Creepmire', 'Living creep over the land north of the lava.'),
    ('zone:rib_forest', 'Rib Forest', 'Ribs of eaten beasts; the Gullet breathes among them (D06).'),
    ('zone:gullet', 'The Gullet', 'A living throat in a mound of flesh.'),
    ('zone:mere', 'The Ichor Mere', 'A lake of hive ichor under the Leviathan fossil (D07 in its skull).'),
    ('zone:clutch', 'Clutch Fields', 'Egg clusters in rows; the Spawning Pits below (D04).'),
    ('zone:gap_fort', 'The Gap fort', 'The fort that holds the Brimstone Gap, the way to the second map.'),
]


def plan():
    spaces = [{'id': zid, 'name': name, 'kind': 'wild' if zid == 'zone:lowlands' else 'zone', 'purpose': purpose}
              for zid, name, purpose in ZONES]
    for s in spaces[1:]:
        s['part_of'] = 'zone:lowlands'
    spaces[1]['floor'] = MESA_TOP
    spaces += [{'id': 'lava:' + name, 'name': f'The {name} lava', 'kind': 'water'} for name in LAVA_RIVERS]
    spaces += [{'id': f'lava:{name}', 'name': name.replace('_', ' ').title(), 'kind': 'water'}
               for name, _, _ in LAVA_POOLS]
    spaces += [{'id': 'lava:sea', 'name': 'The Ember Sea', 'kind': 'water'},
               {'id': 'lava:rift', 'name': 'The Rift', 'kind': 'water'},
               {'id': 'ichor:mere', 'name': 'The Ichor Mere', 'kind': 'water'}]
    junctions = sorted(set(JUNCTIONS) | set(road_layout()[1]) | {f'junction:view_{n}{e}' for n in view_lanes()
                                                                  for e in ('', '_end')})
    spaces += [{'id': j, 'name': j.split(':')[1].replace('_', ' ').title(), 'kind': 'junction',
                'part_of': 'zone:lowlands'} for j in junctions]
    spaces.append({'id': 'edge:gap', 'name': 'Brimstone Gap', 'kind': 'road', 'part_of': 'zone:gap_fort',
                   'purpose': 'The canyon on to the second map, closed until it is built.'})
    by_id = {sp['id']: sp for sp in spaces}
    for pop, zone, slot, purpose, circles in POPULATIONS:
        by_id[zone].setdefault('population', []).append(
            {'id': pop, 'slot': slot, 'groups': sum(c[2] for c in circles), 'notes': purpose})
    links = []
    for link, a, b, line, width, surface, bridge in road_layout()[0]:
        entry = {'id': link, 'from': a, 'to': b, 'kind': 'bridge' if bridge else ('path' if width == 'lane' else 'road')}
        if bridge:
            bid = link.split(':')[1]
            entry['crosses'] = ['ichor:mere' if bid == 'mere_bridge' else
                                'lava:south' if bid == 'crust_causeway' else 'lava:north']
        links.append(entry)
    entrances = [{'id': 'entrance:gate_mesa', 'space': 'zone:gate_mesa', 'kind': 'arrival', 'facing': 'e',
                  'how': 'Out of the Ancient gate ring on Gate Mesa, facing the lowlands.'},
]
    zone_of = {'d01': 'zone:ashgate', 'd02': 'zone:ashgate', 'd03': 'zone:derelict', 'd04': 'zone:clutch',
               'd05': 'zone:hall', 'd06': 'zone:gullet', 'd07': 'zone:mere'}
    for code, (to, door, facing, title) in DUNGEONS.items():
        entrances.append({'id': f'entrance:{code}', 'space': zone_of[code], 'kind': 'both',
                          'neighbour': f'door:{code}', 'facing': facing, 'how': title})
    landmarks = [
        {'id': 'landmark:gate_ring', 'space': 'zone:gate_mesa', 'what': 'The Ancient gate ring, cold blue light.'},
        {'id': 'landmark:fallen_pod', 'space': 'zone:fallen_pod', 'what': 'The crashed hive pod in its crater.'},
        {'id': 'landmark:ashgate', 'space': 'zone:ashgate', 'what': 'The tusk palisade, brood domes and crucible.'},
        {'id': 'landmark:hall', 'space': 'zone:hall', 'what': 'The Hall of Sins with Ward I\'s red beam.'},
        {'id': 'landmark:derelict', 'space': 'zone:derelict', 'what': 'The Ancient hull on the Rift\'s lip.'},
        {'id': 'landmark:fossil', 'space': 'zone:mere', 'what': 'The Leviathan fossil along the Creep Ridge.'},
        {'id': 'landmark:gap_fort', 'space': 'zone:gap_fort', 'what': 'Horn towers and the jaw gate of the Gap.'},
    ]
    goals = [
        {'id': 'goal:beachhead', 'space': 'zone:gate_mesa', 'kind': 'kill', 'what': 'Every Kreegan on Gate Mesa.'},
        {'id': 'goal:pods', 'space': 'zone:lowlands', 'kind': 'kill', 'what': 'All 12 spawning pods.'},
        {'id': 'goal:raze', 'space': 'zone:ashgate', 'kind': 'kill',
         'what': "Raze Ashgate: every defender and the four brood tents."},
        {'id': 'goal:ashjaw', 'space': 'zone:glassfall', 'kind': 'kill', 'what': 'Ashjaw, the night hunter.'},
    ]
    return {
        'format': 0,
        'level': 'L3',
        'pitch': ('Map 1 of Hesper: the Cinder lowlands (ash on broken basalt shelves, lava, Glassfall, Ashgate) and '
                  'the Creepmire (living creep, the Ichor Mere, the Leviathan fossil, the Clutch Fields). The party '
                  'steps out of the Ancient gate on Gate Mesa in the south-west corner; the only way on is the '
                  'Brimstone Gap in the north-east, held by a fort. Seven dungeons, twelve pods, seven wells.'),
        'purpose': 'Hesper map 1 (DECISIONS H-32): the outdoor region with D01-D07.',
        'mood': 'Oxblood overcast, charcoal ash, light from the lava below.',
        'datum': 'sea_level',
        'spaces': spaces,
        'links': links,
        'entrances': entrances,
        'landmarks': landmarks,
        'goals': goals,
    }


# Road ends as plan junctions (each road joins two named places).
LINK_ENDS = {
    'mesa': ('entrance:gate_mesa', 'junction:mesa_edge'),
    'ramp': ('junction:mesa_edge', 'junction:mesa_foot'),
    'camp_west': ('junction:mesa_foot', 'junction:ashgate_west'),
    'camp_north': ('junction:ashgate_north', 'entrance:d05'),
    'hall_west': ('junction:hall_west', 'junction:glassfall'),
    'glass_den': ('junction:glassfall', 'junction:den'),
    'hall_east': ('junction:hall_east', 'entrance:d03'),
    'shore': ('junction:mesa_foot', 'junction:strike_field'),
    'strike_font': ('junction:strike_fork', 'junction:ember_shore'),
    'pylon': ('junction:crater_fork', 'junction:pylon'),
    'hall_north': ('junction:hall_north', 'junction:mere_south'),
    'mere': ('junction:mere_south', 'entrance:d07'),
    'hall_nw': ('junction:hall_nw', 'entrance:d06'),
    'creep_east': ('junction:mere_south', 'entrance:d04'),
    'east': ('junction:derelict_fork', 'junction:gap_gate'),
    'clutch_link': ('entrance:d04', 'junction:clutch_fork'),
    'beacon': ('junction:beacon_fork', 'junction:creep_beacon'),
    'gap_beyond': ('junction:gap_inside', 'edge:gap'),
}
JUNCTIONS = {e for ends in LINK_ENDS.values() for e in ends if e.startswith('junction:')}
JUNCTION_AT = {
    'junction:mesa_edge': (42.5, 116.5), 'junction:mesa_foot': (53.5, 118), 'junction:ashgate_west': (63.5, 94),
    'junction:ashgate_north': (76, 82.5), 'junction:hall_west': (71.5, 68), 'junction:glassfall': (38, 74),
    'junction:den': (31.5, 63), 'junction:hall_east': (90.5, 68), 'junction:strike_field': (115, 118.5),
    'junction:strike_fork': (100, 115.5), 'junction:ember_shore': (100, 120.5), 'junction:crater_fork': (48.5, 106.5),
    'junction:pylon': (33, 97), 'junction:hall_north': (82, 56.5), 'junction:mere_south': (84, 48.5),
    'junction:hall_nw': (70.5, 59.5), 'junction:derelict_fork': (118, 89), 'junction:gap_gate': (128, 33),
    'junction:clutch_fork': (118.5, 54), 'junction:beacon_fork': (104, 78), 'junction:gap_inside': (130.5, 33), 'junction:creep_beacon': (106, 68),
}


def view_lanes():
    """Short dirt paths from each landmark camera along its view (scatter keeps off roads, so the K2 cameras see
    their subject): (key, line). Kept off water by stopping early."""
    out = {}
    for name, at, look, _ in VIEWS:
        dx, dy = look[0] - at[0], look[1] - at[1]
        n = math.hypot(dx, dy)
        length = {'l08_ichor_mere': 1.5, 'l11_rift_edge': 1.5, 'l02_fallen_pod': 1.5, 'l09_clutch_fields': 1.0}.get(name, 4.0)
        out[name] = [(round(at[0] * 2) / 2, round(at[1] * 2) / 2),
                     (round((at[0] + dx / n * length) * 2) / 2, round((at[1] + dy / n * length) * 2) / 2)]
    return out


def road_layout():
    """Every road piece as (link id, from, to, line, width, surface, bridge) and the bridge-head junctions.

    A road with a bridge is cut at the bridge's heads: the road to the first head, the bridge's own link (a road line
    with `bridge: true` under the deck structure), the road on from the second head."""
    pieces, heads_at = [], {}
    for name, line in view_lanes().items():
        pieces.append((f'link:view_{name}', f'junction:view_{name}', f'junction:view_{name}_end', line, 'lane', 'dirt',
                       False))
    for key, line in ROADS.items():
        width = 'lane' if key in LANES else 'road'
        surface = 'dirt' if key in LANES else 'pebbles'
        start, finish = LINK_ENDS[key]
        cuts = [(bid, c, half) for road, bid, _, _, _, _, c, half in BRIDGES if road == key]
        if not cuts:
            pieces.append((ROAD_LINKS[key], start, finish, list(line), width, surface, False))
            continue
        (bid, c, half), = cuts
        # arc length of every point and of the bridge's centre (projected on the line)
        run, along = 0.0, [0.0]
        for q0, q1 in zip(line, line[1:]):
            run += dist(q0, q1)
            along.append(run)
        best = min(range(len(line) - 1), key=lambda i: seg_dist(c, line[i], line[i + 1]))
        q0, q1 = line[best], line[best + 1]
        seg = dist(q0, q1)
        t = ((c[0] - q0[0]) * (q1[0] - q0[0]) + (c[1] - q0[1]) * (q1[1] - q0[1])) / (seg * seg)
        sc = along[best] + t * seg
        before = [q for q, d in zip(line, along) if d < sc - half - 0.4]
        after = [q for q, d in zip(line, along) if d > sc + half + 0.4]
        a, b = bridge_heads(key)
        ja, jb = f'junction:{bid}_1', f'junction:{bid}_2'
        heads_at[ja], heads_at[jb] = a, b
        pieces.append((ROAD_LINKS[key], start, ja, before + [a], width, surface, False))
        pieces.append((f'link:{bid}', ja, jb, [a, b], width, surface, True))
        pieces.append((ROAD_LINKS[key] + '_on', jb, finish, [b] + after, width, surface, False))
    return pieces, heads_at


def road_pieces():
    out = []
    for link, _a, _b, line, width, surface, bridge in road_layout()[0]:
        entry = {'link': link, 'line': [[R(x, 0.5), R(y, 0.5)] for x, y in line], 'width': width}
        if bridge:
            entry['bridge'] = True
        else:
            entry['surface'] = surface
        out.append(entry)
    return out


def bridge_heads(key):
    for road, bid, title, deck, side, pier, c, half in BRIDGES:
        if road != key:
            continue
        line = ROADS[road]
        # direction of the road through the centre
        best = min(range(len(line) - 1), key=lambda i: seg_dist(c, line[i], line[i + 1]))
        (ax, ay), (bx, by) = line[best], line[best + 1]
        length = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / length, (by - ay) / length
        return (c[0] - ux * half, c[1] - uy * half), (c[0] + ux * half, c[1] + uy * half)
    raise KeyError(key)


def sketch():
    s = {'format': 0, 'grid': 512, 'map_cells': SIDE,
         'notes': 'Written by maps/kreegfall/gen.py (lane K9). Cells 0..160, the party walks 23.5..136.5.'}
    s['wall_tiles'] = {name: [256, 256] for name in
                       ('hh_chitpan', 'hh_bone', 'hh_basblk', 'hh_basraw', 'hh_alloywl', 'hh_wariron', 'hh_fleshwl',
                        'hh_skin', 'hh_fleshfl', 'hh_chitfl')}
    s['wall_tiles'].update({'hh_alloytr': [256, 64], 'hh_chitgir': [256, 64], 'hh_horn': [128, 256]})
    s['frame'] = {'playable': [24, 24, 112, 112]}

    nodes = land_cached()
    s['heights'] = {
        'grid': {'step': 4, 'unit': 32, 'rows': [[int(nodes[4 * j + 2][4 * i + 2]) for i in range(SIDE // 4)]
                                                 for j in range(SIDE // 4)],
                 'notes': 'Spot heights from land(); the nodes below give the land exactly.'},
        'nodes': [{'at': [0, 0], 'rows': nodes.tolist(),
                   'notes': 'The whole map node by node, from gen.py land() (32-unit steps).'}],
    }

    s['tile_sets'] = {'water': 'lavtyl'}
    s['water'] = {
        'bodies': [
            {'id': 'lava:sea', 'kind': 'lake', 'level': LAVA, 'polygon': P(SEA)},
            {'id': 'lava:rift', 'kind': 'lake', 'level': RIFT_LAVA_LEVEL, 'polygon': P(RIFT_LAVA)},
            *[{'id': f'lava:{name}', 'kind': 'lake', 'level': POOL_LEVELS[name],
               'polygon': [[round(x), round(y)] for x, y in poly]} for name, poly, _ in LAVA_POOLS],
            {'id': 'ichor:mere', 'kind': 'lake', 'level': ICHOR_LEVEL, 'polygon': P(ICHOR),
             'tile_set': 'tartyl'},
        ],
        'rivers': [{'id': 'lava:' + name, 'line': [[int(round(x)), int(round(y))] for x, y in line],
                    'width_cells': width, 'level': LAVA} for name, (line, width) in LAVA_RIVERS.items()],
    }
    s['roads'] = road_pieces()

    districts = [{'space': 'zone:lowlands', 'polygon': [[0, 0], [SIDE, 0], [SIDE, SIDE], [0, SIDE]], 'rest': True},
                 {'space': 'zone:gate_mesa', 'polygon': P(MESA)},
                 {'space': 'zone:fallen_pod', 'polygon': [[round(CRATER[0] + 7 * math.cos(a)),
                                                           round(CRATER[1] + 7 * math.sin(a))]
                                                          for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]},
                 {'space': 'zone:ashgate', 'polygon': [[round(p[0]), round(p[1])] for p in
                                                       (camp_point(a) for a in np.linspace(0, 2 * math.pi, 16,
                                                                                            endpoint=False))]},
                 {'space': 'zone:glassfall', 'polygon': P(GLASSFALL)},
                 {'space': 'zone:strike_field', 'polygon': P(STRIKE)},
                 {'space': 'zone:derelict', 'polygon': P([(112, 84), (131, 84), (131, 100), (112, 100)])},
                 {'space': 'zone:hall', 'polygon': P([(71, 57), (91, 57), (91, 76), (71, 76)])},
                 {'space': 'zone:rib_forest', 'polygon': P(RIB_FOREST)},
                 {'space': 'zone:gullet', 'polygon': P([(40, 31), (49, 31), (49, 41), (40, 41)])},
                 {'space': 'zone:mere', 'polygon': P([(62, 29), (100, 28), (100, 49), (62, 50)])},
                 {'space': 'zone:clutch', 'polygon': P(CLUTCH)},
                 {'space': 'zone:gap_fort', 'polygon': P([(118, 26), (134, 26), (134, 40), (118, 40)])}]
    s['districts'] = districts

    points = [{'id': 'entrance:gate_mesa', 'at': [round(ARRIVAL[0]), round(ARRIVAL[1])], 'facing': 'e'},
]
    for code, (to, door, facing, title) in DUNGEONS.items():
        dx, dy = ARRIVAL_OUT.get(code, FACE_OUT[facing])
        points.append({'id': f'entrance:{code}', 'at': [round(door[0] + dx), round(door[1] + dy)], 'facing': facing})
    views_at = {f'junction:view_{n}{e}': line[k] for n, line in view_lanes().items()
                for k, e in ((0, ''), (1, '_end'))}
    for j, at in list(JUNCTION_AT.items()) + list(road_layout()[1].items()) + list(views_at.items()):
        points.append({'id': j, 'at': [round(at[0]), round(at[1])]})
    points.append({'id': 'edge:gap', 'at': [136, 28]})
    landmark_at = {'landmark:gate_ring': GATE, 'landmark:fallen_pod': CRATER, 'landmark:ashgate': CAMP_C,
                   'landmark:hall': (81, 61), 'landmark:derelict': (124, 90.5), 'landmark:fossil': (80, 32),
                   'landmark:gap_fort': FORT_GATE}
    points += [{'id': k, 'at': [round(v[0]), round(v[1])]} for k, v in landmark_at.items()]
    s['points'] = points

    # Ground: basalt on the mesa, the steep faces and a share of the shelves; the Ichor Mere is its own (tartyl) set.
    # The creep flesh and Glassfall's obsidian are painted into the terrain material weights (tools/materials.py).
    s['ground'] = [
        {'material': 'volcanic', 'polygon': P(MESA), 'notes': "The mesa's basalt top."},
        {'material': 'volcanic', 'polygon': P([(70, 57), (92, 57), (92, 77), (70, 77)]),
         'notes': "The Hall of Sins' basalt rise."},
        *[{'material': 'volcanic', 'polygon': P(poly), 'notes': 'A bare basalt shelf.'} for poly in BASALT_SHELVES],
        {'material': 'volcanic', 'steeper_than': 104, 'polygon': [[0, 0], [SIDE, 0], [SIDE, SIDE], [0, SIDE]],
         'notes': 'Basalt on every steep face.'},
    ]
    s['areas'] = areas()
    s['scatter'] = scatter()
    # K8 landmarks (lanes/K8.md): swaps the thing:lm_* shells and the tusk palisade for the Blender BModels.
    import sys
    import landmarks_k8
    s['structures'] = landmarks_k8.apply(structures() + placed_decorations(), sys.modules[__name__])
    s['actors'] = actors()
    s['events'] = events()
    return s


# Bare basalt shelves in the lowlands (a few of the plates, by outline).
BASALT_SHELVES = [
    [(44, 110), (49, 108), (50, 112), (46, 114)],
    [(58, 92), (63, 90), (64, 94), (60, 96)],
    [(86, 98), (92, 96), (94, 102), (88, 104)],
    [(92, 84), (98, 82), (100, 88), (94, 90)],
    [(56, 74), (62, 76), (60, 80), (54, 78)],
    [(100, 92), (106, 90), (108, 94), (102, 96)],
    [(36, 100), (42, 98), (42, 104), (37, 106)],
    [(66, 112), (74, 110), (76, 116), (68, 117)],
    [(124, 106), (130, 104), (130, 112), (125, 112)],
    [(96, 64), (102, 62), (100, 68), (95, 68)],
]


def areas():
    out = []
    for pop, _zone, slot, _purpose, circles in POPULATIONS:
        for at, r, count in circles:
            out.append({'id': pop, 'kind': 'encounter', 'slot': slot, 'count': count,
                        'circle': {'at': [int(round(at[0])), int(round(at[1]))], 'r': r}})
    for at, r, count, zone in ITEM_AREAS:
        out.append({'id': zone, 'kind': 'items', 'count': count, 'level': 6,
                    'circle': {'at': [int(round(at[0])), int(round(at[1]))], 'r': r}})
    out.append({'id': 'zone:gate_mesa', 'kind': 'keep_clear', 'polygon': P(MESA),
                'notes': 'No refilling spawns on the mesa: its picket is placed (Beachhead) and stays dead.'})
    return out


def clutch_foreground():
    """Round 4: egg clusters by the dozen in the l09 camera's foreground and middle ground (rows off the roads, the
    mound, the well, the cask and the river; the camera line itself kept open)."""
    field = [a[2] for a in eggs_and_creep()]
    roads = [ROADS['creep_east'], ROADS['clutch_link'], ROADS['east']]
    river = LAVA_RIVERS['north'][0]
    cam = next((at, look) for name, at, look, _ in VIEWS if name == 'l09_clutch_fields')
    out = []
    for row, y in enumerate([49.5 + 1.4 * k for k in range(6)]):
        for x in [104.5 + 1.6 * k + (0.8 if row % 2 else 0) for k in range(13)]:
            pt = (x, y)
            if (min(line_dist(pt, r) for r in roads) < 1.2 or dist(pt, (116, 46.5)) < 3.2 or dist(pt, (122, 56)) < 1.4
                    or dist(pt, (110, 52.5)) < 1.3 or line_dist(pt, river) < 3.2 or seg_dist(pt, *cam) < 0.8
                    or dist(pt, cam[0]) < 1.6 or any(dist(pt, q) < 1.1 for q in field + out)):
                continue
            out.append(pt)
    return out


# A group whose spread ends under a scattered rock (OY-863; see the same table in maps/vharakesh/gen.py): its monsters
# stand one by one, in world units. Same order, same actor numbers.
STAND = {
    'rib_crawlers_2': [(-15088, 20480), (-15515, 20162), (-15307, 21085), (-14923, 19910)],
}


def actors():
    out = []
    for aid, monster, at, count, spread, group, notes in PLACED + eggs_and_creep():
        entry = {'id': aid, 'monster': monster, 'at': [R(at[0]), R(at[1])], 'count': count, 'spread': spread,
                 'hostile': True, 'notes': notes}
        if group is not None:
            entry['group'] = group
        if aid in STAND:
            out += [{**entry, 'id': f'{aid}_{k}', 'at': [x / 512 + 80, 80 - y / 512], 'count': 1, 'spread': 0}
                    for k, (x, y) in enumerate(STAND[aid], 1)]
            continue
        out.append(entry)
    for i, at in enumerate(PODS):
        row = 10070 + i if i < 10 else 10150 + (i - 10)
        out.append({'id': f'pod_{i + 1}', 'monster': str(row), 'at': [R(at[0]), R(at[1])], 'count': 1, 'spread': 0,
                    'group': G_PODS + i, 'hostile': True, 'notes': f'Spawning pod {i + 1} of 12 (Burn the Pods).'})
    out.append({'id': 'ashjaw', 'monster': 'Ashjaw', 'at': [38, 64], 'count': 1, 'spread': 0, 'group': G_ASHJAW,
                'hostile': True, 'hidden': True, 'notes': 'Marked: Ashjaw. Shown at dusk, hidden at dawn.'})
    for i, at in enumerate(clutch_foreground(), 1):
        out.append({'id': f'egg_near_{i}', 'monster': 'Egg Clutch', 'at': [R(at[0]), R(at[1])], 'count': 1,
                    'spread': 0, 'hostile': True, 'notes': 'Clutch Fields: the egg field before the l09 camera.'})
    return out


def scatter():
    out = []
    glass = P(GLASSFALL)
    out.append({'id': 'scatter:glassfall', 'kinds': {'hh_glass_spire': 1}, 'count': 200, 'spacing': 1.3,
                'close_share': 0.15, 'close_spacing': 0.9, 'support_radius': 65,
                'edge_thin': {'width': 3, 'keep': 0.4}, 'polygon': glass,
                'notes': 'Glassfall: a dense stand of black glass spires.'})
    out.append({'id': 'scatter:glass_shards', 'decoration': 'hh_glass_shards', 'count': 70, 'clusters': 16,
                'polygon': glass, 'spacing_group': 'glass', 'support_radius': 36, 'notes': 'Shards from the spires.'})
    out.append({'id': 'scatter:glass_strays', 'decoration': 'hh_glass_spire', 'count': 40, 'spacing': 3,
                'support_radius': 65, 'polygon': P([(28, 50), (60, 54), (62, 80), (48, 98), (36, 108), (28, 108)]),
                'notes': 'Lone spires round the forest (clear of the Fallen Pod).'})
    out.append({'id': 'scatter:bones', 'kinds': {'hh_beast_skull': 1}, 'count': 110, 'spacing': 3,
                'support_radius': 44, 'polygon': P([(28, 28), (132, 28), (132, 126), (28, 126)]),
                'notes': 'Bone litter of eaten beasts over the whole map.'})
    out.append({'id': 'scatter:rib_bones', 'kinds': {'hh_beast_skull': 1}, 'count': 30, 'spacing': 2,
                'support_radius': 44, 'polygon': P(RIB_FOREST), 'notes': 'Skulls among the ribs.'})
    out.append({'id': 'scatter:rib_arches', 'decoration': 'hh_rib_arch', 'count': 34, 'spacing': 2.6,
                'support_radius': 90, 'polygon': P(RIB_FOREST), 'notes': 'The Rib Forest: rib arches of eaten beasts.'})
    out.append({'id': 'scatter:talus', 'decoration': 'hh_basalt_talus', 'count': 70, 'spacing': 4, 'steep': True,
                'support_radius': 40, 'polygon': P([(28, 56), (132, 66), (132, 126), (28, 126)]),
                'notes': 'Fractured basalt on the shelves and scarps.'})
    out.append({'id': 'scatter:scoria', 'decoration': 'hh_hot_scoria', 'count': 110, 'spacing': 3,
                'support_radius': 40, 'polygon': P([(28, 56), (132, 66), (132, 126), (28, 126)]),
                'notes': 'Hot scoria on the ash plain (glows, emits embers).'})
    out.append({'id': 'scatter:glass_tall', 'decoration': 'hh_glass_spire_tall', 'count': 45, 'spacing': 2.2,
                'support_radius': 65, 'polygon': P(GLASSFALL), 'notes': "Glassfall's great shards."})
    out.append({'id': 'scatter:glass_shards_out', 'decoration': 'hh_glass_shards', 'count': 60, 'clusters': 14,
                'support_radius': 36, 'polygon': P([(28, 50), (60, 54), (66, 80), (60, 110), (44, 112), (28, 110)]),
                'notes': 'Glass shards round the forest.'})
    out.append({'id': 'scatter:rib_large', 'decoration': 'hh_rib_arch_large', 'count': 18, 'spacing': 3.5,
                'support_radius': 90, 'polygon': P(RIB_FOREST), 'notes': 'The Rib Forest: great ribs.'})
    out.append({'id': 'scatter:skulls_large', 'decoration': 'hh_beast_skull_large', 'count': 30, 'spacing': 4,
                'support_radius': 60, 'polygon': P([(28, 28), (132, 28), (132, 126), (28, 126)]),
                'notes': 'Big skulls of eaten beasts.'})
    # Horn spires round Ashgate, outside the palisade and clear of its gates and roads (K8 round-3 review).
    horns = [camp_point_at(math.radians(a), 3.2) for a in (25, 65, 110, 140, 215, 325)]
    out.append({'id': 'scatter:ashgate_horns', 'decoration': 'hh_horn_spire', 'count': len(horns),
                'line': [[R(x), R(y)] for x, y in horns], 'notes': 'Horn spires round Ashgate.'})
    out.append({'id': 'scatter:clutch_banners', 'decoration': 'hh_membrane_banner', 'count': 18, 'spacing': 2.5,
                'support_radius': 40, 'polygon': P(CLUTCH), 'notes': 'Membranes among the egg rows.'})
    out.append({'id': 'scatter:strike_pods', 'decoration': 'hh_crashed_pod', 'count': 2, 'spacing': 8,
                'support_radius': 110, 'polygon': P(STRIKE), 'notes': 'Two cold pod husks in the Strike Field.'})
    out.append({'id': 'scatter:creep_banners', 'decoration': 'hh_membrane_banner', 'count': 26, 'spacing': 5,
                'support_radius': 40, 'polygon': P([(58, 30), (132, 30), (132, 62), (60, 54)]),
                'notes': 'Membranes grown over the Creepmire.'})
    # The fossil: rib arches in a row along the Creep Ridge, the skull at the east end is the D07 building.
    # The Hall's four horn spires, clear of its roads (a spire's roots reach 1,448 units).
    out.append({'id': 'scatter:hall_spires_s', 'decoration': 'hh_horn_spire', 'count': 2,
                'line': [[69.5, 55.5], [91.5, 56.5]]})
    out.append({'id': 'scatter:hall_spires_n', 'decoration': 'hh_horn_spire', 'count': 2,
                'line': [[70, 74.5], [92.5, 63]]})
    return [piece for entry in out for piece in (tiled(entry) if entry['id'] in TILED else [entry])]


def placed_decorations():
    out = []
    out.append({'id': 'thing:gate_ring_model', 'kind': 'decoration', 'at': [R(GATE[0]), R(GATE[1])],
                'decoration': 'hh_gate_ring', 'turn': -90, 'title': 'The Ancient Gate',
                # Kore's lane W, task 0.4 (K-22): the way home's box (hesper_common.lua Hesper.gateRing).
                'lua': 'Hesper.gateRing(eventId, continueStep)',
                'notes': "Lane M's gate ring on the mesa, facing east over the lowlands (K8: the ring platform). "
                         "A click opens the way home (K-22)."})
    out.append({'id': 'thing:fallen_pod', 'kind': 'decoration', 'at': list(CRATER), 'decoration': 'hh_crashed_pod_giant',
                'title': 'The Fallen Pod', 'notes': 'The hive pod cracked open in its crater.'})
    out.append({'id': 'thing:crucible_model', 'kind': 'decoration', 'at': [66.5, 89], 'decoration': 'hh_crucible_chimney_tall',
                'title': 'Crucible Chimney'})
    bowls = [(36.5, 119), (36.5, 121), (62.5, 91.5), (62.5, 96.5), (73.5, 81.5), (78.5, 81.5), (79.5, 65.2), (82, 65.2),
             (122, 93), (125.5, 93), (96, 33), (100, 33), (114.5, 49.5), (117.5, 49.5),
             (42.5, 37.5), (45.5, 37.5)]
    # Look round 2: a lit subject in every landmark view (K9 binding hh_fire_bowl_bright, light radius 1,400).
    bowls += [(31, 117.5), (31, 122.5), (35.5, 117.5), (35.5, 122.5),             # the gate ring
              (50, 104), (62, 104), (50.5, 112.5), (61.5, 112),                    # the Fallen Pod's rim
              (114.5, 88.5), (114.5, 93), (120, 96.5), (127, 96.5),                # the Derelict
              (130.5, 67), (130.5, 73.5),                                          # the Rift's lip
              (110, 46.5), (122, 46), (113, 52), (121.5, 52),                      # the Clutch Fields
              (93.5, 36.5), (101.5, 34),                                           # the skull
              (124, 30.5), (124, 36), (121, 41),                                   # the Gap fort
              (77, 74.5), (85, 74.5), (88, 70),                                    # the Hall's forecourt
              (72, 49.5), (82, 49.5), (34, 63.5), (36, 87.5), (40, 84)]            # Mere shore, Glassfall
    for i, at in enumerate(bowls, 1):
        out.append({'id': f'thing:fire_bowl_{i}', 'kind': 'decoration', 'at': [R(at[0]), R(at[1])],
                    'decoration': 'hh_fire_bowl_bright', 'title': 'Horn brazier'})
    # Glowing hot scoria among the near eggs (the field's own light), every third egg.
    for i, at in enumerate(clutch_foreground()[::3], 1):
        out.append({'id': f'thing:clutch_glow_{i}', 'kind': 'decoration', 'at': [R(at[0] + 0.5), R(at[1] - 0.4)],
                    'decoration': 'hh_hot_scoria', 'turn': (i * 47) % 360 - 180, 'title': 'Hot scoria'})
    # Flames in the Gap fort's horn fire bowls (K8's round-4 models: three on the north run, four on the fort, one at
    # the south run's corner; bowl tops measured in the built map, map units).
    fort_bowls = [((129.29, 23.13), 2688), ((129.29, 25.08), 2688), ((129.29, 27.03), 2688),
                  ((129.03, 29.68), 2588), ((129.03, 31.63), 2588), ((129.03, 34.37), 2588), ((129.03, 36.32), 2588),
                  ((130.61, 40.33), 2744)]
    for i, (at, top) in enumerate(fort_bowls, 1):
        for k, (dx, dy) in enumerate([(0, 0), (0, -0.125), (0, 0.125)]):
            q = (at[0] + dx, at[1] + dy)
            out.append({'id': f'thing:gap_flame_{i}_{k}', 'kind': 'decoration', 'at': [R(q[0], 1 / 16), R(q[1], 1 / 16)],
                        'decoration': 'fire01', 'raise': top - ground_z(q) + 8, 'title': 'Fire'})
    # Round 4: the Leviathan is one skeleton along the Creep Ridge's foot, behind the Mere: a spine of vertebrae from
    # the tail (x 60) to its skull (K8's, the D07 door at 98, 31), ribs that grow toward mid-body and shrink toward
    # the neck, two leaning and one broken off (its rib lies as a skull-and-bone heap).
    ribs = [(61, 'hh_rib_arch', 90), (64, 'hh_rib_arch_h900', 90), (67, 'hh_rib_arch_large', 82),
            (70, 'hh_rib_arch_giant', 90), (73, 'hh_rib_arch_h2000', 90), (76, 'hh_rib_arch_h2000', 100),
            (79, None, 0), (82, 'hh_rib_arch_giant', 90), (85, 'hh_rib_arch_large', 68), (88, 'hh_rib_arch_h900', 90),
            (91, 'hh_rib_arch', 90)]
    for i, (x, deco, turn) in enumerate(ribs, 1):
        at = [x, 32]   # legs clear of the Mere's north shore path (the walk stopped at a mid-body rib at y 33)
        if deco is None:
            out.append({'id': f'thing:leviathan_rib_{i}', 'kind': 'decoration', 'at': [x, 33],
                        'decoration': 'hh_beast_skull_large', 'turn': 30, 'title': 'Broken rib'})
            continue
        out.append({'id': f'thing:leviathan_rib_{i}', 'kind': 'decoration', 'at': at, 'decoration': deco,
                    'turn': turn, 'title': 'Leviathan rib'})
    for i, x in enumerate([59.5 + 1.5 * k for k in range(24)], 1):
        y = 32 if x < 92 else 32 - (x - 92) * 0.2
        out.append({'id': f'thing:leviathan_spine_{i}', 'kind': 'decoration', 'at': [R(x), R(y)],
                    'decoration': 'hh_beast_skull', 'turn': 90 if i % 2 else -90, 'title': 'Leviathan vertebra'})
    # Ashgate's tusk palisade: panels along the rounded square, open at the west and north gates.
    panels = []
    n = 64
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        x, y = camp_point(a)
        if abs(math.atan2(math.sin(a - math.pi), math.cos(a - math.pi))) < 0.13:      # west gate
            continue
        if abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < 0.13:   # north gate
            continue
        x2, y2 = camp_point(a + 0.01)
        turn = math.degrees(math.atan2(-(y2 - y), x2 - x))
        panels.append((x, y, turn))
    for i, (x, y, turn) in enumerate(panels, 1):
        out.append({'id': f'thing:palisade_panel_{i}', 'kind': 'decoration', 'at': [R(x, 1 / 16), R(y, 1 / 16)],
                    'decoration': 'hh_horn_palisade', 'turn': int(round(turn)), 'raise': -4, 'title': 'Tusk palisade'})
    # The gates are marked by fire bowls: lane M's horn spire has roots 1,448 wide (Cinder NOTES) and would block them.
    # The brood tents (Raze Ashgate): clicked, they burn for good; while alive each hatches brood near the party.
    for i, at in enumerate(TENTS, 1):
        out.append({'id': f'thing:brood_tent_{i}', 'kind': 'decoration', 'at': [R(at[0]), R(at[1])],
                    'decoration': 'hh_brood_tent', 'title': 'Brood tent',
                    'condition': {'lua': f'evt.GetMapVar("tent{i}_razed", 0) == 0'},
                    'effects': [{'set_sprite': {'of': f'thing:brood_tent_{i}', 'to': 'hh_brood_tent_burnt'}},
                                {'lua': f'evt.SetMapVar("tent{i}_razed", 1)'},
                                {'text': 'You put the brood tent to the torch. It burns down to its ribs.'},
                                {'lua': raze_lua()}],
                    'notes': 'Raze Ashgate: burned by a click; hatches brood while it stands (evt:tent_N).'})
    # Imp vents on the ash plain: smashed by a click; spit Cinderlings while whole, VENT_WAVES swarms a visit.
    for i, at in enumerate(VENTS, 1):
        out.append({'id': f'thing:vent_{i}', 'kind': 'decoration', 'at': [R(at[0]), R(at[1])],
                    'decoration': 'hh_imp_vent', 'title': 'Imp vent',
                    'condition': {'not': {'map_var': f'vent{i}_dead'}},
                    'effects': [{'set_sprite': {'of': f'thing:vent_{i}', 'to': 'hh_imp_vent_dead'}},
                                {'set': {'var': {'map_var': f'vent{i}_dead'}, 'value': 1}},
                                {'text': 'You smash the vent. It goes cold.'}]})
    # Wells and founts (K10's Hesper.drinkFont: the decoration turns to its known row on the first drink).
    for code, key, unknown, known, at, title in FONTS:
        thing = f'thing:font_{code.lower()}'
        lua = f'Hesper.drinkFont("{key}", 0)'
        cond = {'lua': lua}
        if code == 'F2':
            cond = {'all': [{'qbit': 'raze_done'}, {'lua': lua}]}
        entry = {'id': thing, 'kind': 'decoration', 'at': [R(at[0]), R(at[1])], 'decoration': unknown,
                 'condition': cond,
                 'effects': [{'set_sprite': {'of': thing, 'to': known}}],
                 'notes': f'{code} {title} (design FONTS; lane K10 hesper_common.lua).'}
        if code == 'F2':
            entry['locked_text'] = 'Kreegan guard the well. Raze Ashgate first.'
        out.append(entry)
    # Ichor casks: +4 to one stat (K10's Hesper.drinkCask); Ashgate's open once the camp is razed.
    for i, (at, stat, place) in enumerate(CASKS, 1):
        thing = f'thing:cask_{i}'
        lua = f'Hesper.drinkCask("{stat}", {cog(thing)})'
        cond = {'lua': lua} if place != 'ashgate' else {'all': [{'qbit': 'raze_done'}, {'lua': lua}]}
        entry = {'id': thing, 'kind': 'decoration', 'at': [R(at[0]), R(at[1])],
                 'decoration': f'hh_ichor_cask_{stat}', 'condition': cond,
                 'effects': [{'set_sprite': {'of': thing, 'to': 'hh_ichor_cask'}}]}
        if place == 'ashgate':
            entry['locked_text'] = "Ashgate's stores are sealed while the camp stands."
        out.append(entry)
    # Chests (treasure level 6).
    chests = [((61, 109), 'hh_spoils_cage'), ((76, 103.5), 'hh_war_coffer'), ((112, 118), 'hh_spoils_cage'),
              ((126.5, 95.5), 'hh_breach_cache'), ((34, 61), 'hh_hoard_gizzard'), ((54, 32), 'hh_spoils_cage'),
              ((94.5, 33), 'hh_hoard_gizzard'), ((128, 52), 'hh_spoils_cage'), ((125, 37.5), 'hh_war_coffer'),
              ((ISLAND[0], ISLAND[1]), 'hh_hoard_gizzard'), ((32.5, 98.5), 'hh_spoils_cage')]
    for i, (at, deco) in enumerate(chests, 1):
        out.append({'id': f'thing:chest_{i}', 'kind': 'decoration', 'at': [R(at[0]), R(at[1])], 'decoration': deco,
                    'title': 'Hive hoard' if i == 10 else 'Hive cache', 'chest': {'level': 6, 'random_items': 3}})
    return out


def structures():
    out = []
    # Bridges at the planned crossings.
    for road, bid, title, deck, side, pier, c, half in BRIDGES:
        a, b = bridge_heads(road)
        entry = {'id': f'thing:{bid}', 'kind': 'bridge', 'line': [[R(a[0]), R(a[1])], [R(b[0]), R(b[1])]],
                 'width': 512 if bid != 'mere_bridge' else 384, 'title': title,
                 'textures': {'deck': deck, 'side': side, 'pier': pier}, 'kerb': 96}
        if bid == 'basalt_arch':
            entry['arches'] = {'count': 1, 'form': 'round'}
        elif bid == 'crust_causeway':
            entry['arches'] = {'count': 3, 'form': 'round'}
        else:
            entry['arches'] = {'count': 3, 'form': 'round'}
        out.append(entry)

    # --- Landmarks (Studio parametric shells; lane K8 swaps each `thing:lm_*` for a Blender GLB BModel) ---
    # Ashgate: the crucible's furnace mouth (D01) and the kennel hive (D02).
    to, door, facing, title = DUNGEONS['d01']
    out.append({'id': 'thing:lm_ashgate_crucible', 'kind': 'doorway', 'at': [R(door[0]), R(door[1])], 'facing': 's',
                'width': 192, 'height': 288, 'depth': 384, 'hood': 96, 'title': title,
                'textures': {'wall': 'hh_wariron', 'door': {'texture': 'hh_grate', 'fit': True, 'size': [128, 128]},
                             'top': 'hh_wariron'},
                'into': {'map': to}, 'notes': "D01: the furnace mouth at the crucible chimney's foot."})
    to, door, facing, title = DUNGEONS['d02']
    out.append({'id': 'thing:lm_ashgate_kennels', 'kind': 'building', 'at': [83, 95.5], 'size': [5, 5],
                'facing': 'w', 'title': title, 'textures': TX_CHITIN, 'into': {'map': to},
                'door': {'part': 'hive', 'wall': 'w', 'frame': {'step': 16, 'texture': 'hh_bone'}},
                'parts': [{'id': 'hive', 'at': [0, 0], 'size': [2560, 2560], 'wall_height': 448, 'roof': 'hip',
                           'roof_height': 896, 'windows': 'none'}],
                'notes': 'D02: the kennel hive, rib and membrane over chitin.'})
    # The Hall of Sins: an L of chitin and horn with Ward I's beam.
    to, door, facing, title = DUNGEONS['d05']
    bar_w, bar_d, leg_w, leg_d = 18 * 512, 6.5 * 512, 7 * 512, 8 * 512
    left = int(HALL_DOOR[0] * 512 - HALL_AT[0] * 512 - 128)
    walls_s = [['wall', 256]] * (left // 256) + ([['wall', left % 256]] if left % 256 else []) + [['door', 256]]
    rest = int(bar_w - left - 256)
    walls_s += [['wall', 256]] * (rest // 256) + ([['wall', rest % 256]] if rest % 256 else [])
    out.append({'id': 'thing:lm_hall_of_sins', 'kind': 'building', 'at': list(HALL_AT), 'size': [18, 14.5],
                'facing': 's', 'title': title, 'textures': TX_HALL, 'into': {'map': to},
                'door': {'part': 'nave', 'wall': 's', 'frame': {'steps': 2, 'step': 16, 'texture': 'hh_horn'}},
                'parts': [{'id': 'nave', 'at': [0, 0], 'size': [int(bar_w), int(bar_d)], 'wall_height': 1024,
                           'roof': 'vault', 'windows': 'none', 'walls': {'s': walls_s}},
                          {'id': 'wing', 'at': [0, int(bar_d)], 'size': [int(leg_w), int(leg_d)], 'wall_height': 896,
                           'roof': 'vault', 'windows': 'none'}],
                'notes': 'D05: the Hall of Sins, an L; the jaw door in the nave\'s south wall faces the forecourt.'})
    out.append({'id': 'thing:hall_beam', 'kind': 'building', 'at': [R(HALL_AT[0] + 8.75), R(HALL_AT[1] + 3)],
                'size': [0.5, 0.5], 'door': 'none', 'title': 'The red beam',
                'textures': dict.fromkeys(TX_BASALT, 'hh_wardray'),
                'parts': [{'id': 'beam', 'shape': 'round', 'at': [128, 128], 'radius': 96, 'sides': 8,
                           'bottom': 2304, 'wall_height': 4096, 'roof': 'flat'}],
                'notes': "Ward I's beam: hidden on load once Ward I is broken (QBit 120005)."})
    # The Derelict on the Rift.
    to, door, facing, title = DUNGEONS['d03']
    hull_w = 14 * 512
    left = int(door[0] * 512 - DERELICT_AT[0] * 512 - 96)
    walls_s = [['wall', 256]] * (left // 256) + ([['wall', left % 256]] if left % 256 else []) + [['door', 192]]
    rest = hull_w - left - 192
    walls_s += [['wall', 256]] * (rest // 256) + ([['wall', rest % 256]] if rest % 256 else [])
    out.append({'id': 'thing:lm_derelict', 'kind': 'building', 'at': list(DERELICT_AT), 'size': [14, 3],
                'facing': 's', 'foundation': 256, 'title': title, 'textures': TX_ALLOY, 'into': {'map': to},
                'door': {'part': 'hull', 'wall': 's', 'sill': 96},
                'parts': [{'id': 'hull', 'at': [0, 0], 'size': [hull_w, 1536], 'wall_height': 768, 'roof': 'vault',
                           'windows': 'none', 'walls': {'s': walls_s}}],
                'notes': 'D03: the Ancient hull at the lip of the Rift (K8 overhangs it).'})
    # The Spawning Pits mound (D04).
    to, door, facing, title = DUNGEONS['d04']
    out.append({'id': 'thing:lm_spawning_pits', 'kind': 'building', 'at': list(D04_AT), 'size': [4, 4],
                'facing': 's', 'title': title, 'textures': TX_CHITIN | {'door': {'texture': 'hh_iris', 'fit': True,
                                                                                 'size': [256, 256]}},
                'into': {'map': to}, 'door': {'part': 'mound', 'wall': 's'},
                'parts': [{'id': 'mound', 'at': [0, 0], 'size': [2048, 2048], 'wall_height': 384, 'roof': 'hip',
                           'roof_height': 1024, 'windows': 'none'}],
                'notes': 'D04: a chitin mound with an iris door in the Clutch Fields.'})
    # The Gullet (D06): a living throat in its mound.
    to, door, facing, title = DUNGEONS['d06']
    out.append({'id': 'thing:lm_gullet', 'kind': 'doorway', 'at': [R(door[0]), R(door[1])], 'facing': 's',
                'width': 320, 'height': 352, 'depth': 512, 'hood': 128, 'title': title,
                'textures': {'wall': 'hh_fleshwl', 'door': {'texture': 'hh_iris', 'fit': True, 'size': [256, 256]},
                             'top': 'hh_bone'},
                'into': {'map': to}, 'notes': 'D06: the Gullet, a breathing throat in a mound of flesh.'})
    # The Leviathan's skull (D07).
    to, door, facing, title = DUNGEONS['d07']
    out.append({'id': 'thing:lm_fossil_skull', 'kind': 'building', 'at': list(D07_AT), 'size': [5, 3.5],
                'facing': 's', 'title': title, 'textures': TX_BONE, 'into': {'map': to},
                'door': {'part': 'skull', 'wall': 's'},
                'parts': [{'id': 'skull', 'at': [0, 0], 'size': [2560, 1792], 'wall_height': 640, 'roof': 'vault',
                           'windows': 'none'}],
                'notes': "D07: the Leviathan fossil's skull; its jaw is the door."})
    # The Gap fort: curtain wall across the canyon, horn towers, the closed jaw gate.
    gap_text = ('The jaw gate of the Brimstone Gap is shut and fused with brimstone. '
                'The way on to the Brimstone Shelf is not open yet.')
    out.append({'id': 'thing:lm_gap_fort_wall_n', 'kind': 'wall', 'line': [[FORT_X, 22], [FORT_X, 31.75]],
                'height': 896, 'thickness': 384, 'title': 'The Gap fort',
                'textures': {'wall': 'hh_chitpan', 'top': 'hh_horn'}, 'effects': [{'text': gap_text}]})
    # H-59: the south wall turns east to the Rift's lip, so neither the lip nor a lava walk up the Rift passes it.
    out.append({'id': 'thing:lm_gap_fort_wall_s', 'kind': 'wall', 'line': [[FORT_X, 34.25], [FORT_X, 40.5], [138, 40.5]],
                'height': 896, 'thickness': 384, 'title': 'The Gap fort',
                'textures': {'wall': 'hh_chitpan', 'top': 'hh_horn'}, 'effects': [{'text': gap_text}]})
    out.append({'id': 'thing:lm_gap_fort_gate', 'kind': 'building', 'at': [FORT_X - 0.75, 31.75], 'size': [1.5, 2.5],
                'facing': 'w', 'title': 'The jaw gate of the Brimstone Gap', 'textures': TX_CHITIN,
                'door': {'part': 'gate', 'wall': 'w'},
                # Lane V-W (lanes/V-W.md "Gap link"): shut until Break the Gap Fort, then the way to Vharakesh.
                'effects': [{'lua': 'Hesper.gapGate()'}],
                'parts': [{'id': 'gate', 'at': [0, 0], 'size': [768, 1280], 'wall_height': 1024, 'roof': 'flat',
                           'parapet': 128, 'windows': 'none'}],
                'notes': 'The Brimstone Gap: opens with Break the Gap Fort (hesper_crown.lua Hesper.gapGate).'})
    for i, y in enumerate([28.5, 37.5], 1):
        out.append({'id': f'thing:lm_gap_fort_tower_{i}', 'kind': 'building', 'at': [FORT_X - 1, y - 1],
                    'size': [2, 2], 'door': 'none', 'title': 'Horn tower', 'textures': TX_CHITIN,
                    'parts': [{'id': 'tower', 'shape': 'round', 'at': [512, 512], 'radius': 448, 'sides': 8,
                               'wall_height': 1536, 'roof': 'cone', 'roof_height': 896}]})
    # Web beacon 2: the Ancient pylon under the creep; the Ancient relay pylon by Glassfall.
    out.append({'id': 'thing:creep_beacon', 'kind': 'obelisk', 'at': list(CREEP_BEACON), 'height': 1400, 'sides': 8,
                'title': 'Ancient beacon', 'textures': {'side': 'hh_alloywl', 'top': 'hh_alloytr'},
                # Kore's lane W, task 0.4 (K-22): once lit, a click opens the way home (Hesper.beacon).
                'lua': ('if IsQBitSet(QBit(120052)) then Hesper.beacon(eventId, continueStep) '
                        'elseif evt.CheckMonstersKilled(ActorKillCheck.Group, %d, 0, false) then '
                        'SetQBit(QBit(120052)); '
                        'Hesper.lantern("creep_beacon") '
                        'else Hesper.say("Living creep chokes the pylon. Burn it away first.") end') % G_CREEP,
                'notes': 'Web beacon 2 (lit_qbit 120052): lit once the creep round it (group 44) is dead; '
                         'then the way home (K-22).'})
    out.append({'id': 'thing:ancient_pylon', 'kind': 'obelisk', 'at': list(PYLON), 'height': 1100, 'sides': 8,
                'title': 'Ancient relay', 'textures': {'side': 'hh_alloywl', 'top': 'hh_alloytr'},
                'condition': {'lua': 'evt.GetMapVar("pylon_restored", 0) == 0'},
                'lua': PYLON_LUA,
                'notes': 'The Lantern restores it: +5 to the active member\'s lowest base stat (once).'})
    return out


def raze_lua():
    """Raze Ashgate (Directive raze, done 120007): the four tents burned (named map vars) and group 43 dead."""
    tents = ' and '.join(f'evt.GetMapVar("tent{i}_razed", 0) == 1' for i in range(1, len(TENTS) + 1))
    return (f'if not IsQBitSet(QBit(120007)) and {tents} and '
            f'evt.CheckMonstersKilled(ActorKillCheck.Group, {G_ASHGATE}, 0, false) then Hesper.complete("raze") end')


# The Ancient relay: +5 to the clicking member's lowest base stat, once (the Lantern must be with the party).
PYLON_LUA = '\n'.join([
    'if IsQBitSet(QBit(120000)) then',
    '  local stats = {{BaseMight, "Might"}, {BaseIntellect, "Intellect"}, {BasePersonality, "Personality"},',
    '    {BaseEndurance, "Endurance"}, {BaseAccuracy, "Accuracy"}, {BaseSpeed, "Speed"}, {BaseLuck, "Luck"}}',
    '  evt.ForPlayer(evt.GetCurrentPlayerIndex())',
    '  local low, pick = 100000, stats[1]',
    '  for _, s in ipairs(stats) do',
    '    local v = 0',
    '    while v < 1000 and IsAtLeast(s[1], v + 1) do v = v + 1 end',
    '    if v < low then low, pick = v, s end',
    '  end',
    '  AddValue(pick[1], 5)',
    '  evt.ForPlayer(Players.Current)',
    '  evt.SetMapVar("pylon_restored", 1)',
    '  Hesper.lantern("relay")',
    '  Hesper.sayAfter(tr("+5 {stat} (permanent).", {stat = tr(pick[2])}))',
    'end',
])


def events():
    out = [
        {'id': 'evt:arrival', 'trigger': 'load', 'condition': {'qbit': 'ward1_broken'},
         'effects': [{'hide': 'thing:hall_beam'}], 'notes': "Ward I broken (D05): the Hall's red beam is gone."},
    ]
    out.append({'id': 'evt:raze_check', 'trigger': 'timer', 'every': 5,
                'condition': {'not': {'qbit': 'raze_done'}}, 'lua': raze_lua(),
                'notes': 'Raze Ashgate completes when the four tents are burned and every defender is dead.'})
    # Pods hatch while they live and the party is near.
    for i, c in enumerate(PODS, 1):
        group = 100 + i
        out.append({'id': f'evt:hatch_{i}', 'trigger': 'timer', 'every': 40,
                    'condition': {'lua': f'not Hesper.podDestroyed({i}) and {lua_near(c, 2500)} '
                                         f'and evt.CheckMonstersKilled(1, {group}, 0, true)'},
                    'effects': [{'summon': {'slot': 1 if c[1] > 62 else 3, 'at': [*cell_to_map(c), ground_z(c) + 32],
                                            'count': 2, 'group': group}}]})
    # Imp vents spit six Cinderlings (by row), VENT_WAVES times a visit and never again once smashed; the first swarm
    # says so once. Leaving the map ends the visit (a save keeps the count). Brood tents hatch brood until razed.
    for i, c in enumerate(VENTS, 1):
        group = G_VENTS + i - 1
        x, y = cell_to_map(c)
        z = ground_z(c) + 48
        out.append({'id': f'evt:vent_{i}', 'trigger': 'timer', 'every': 4,
                    'condition': {'all': [{'not': {'map_var': f'vent{i}_dead'}},
                                          {'lua': f'evt.GetMapVar("vent{i}_waves", 0) < {VENT_WAVES}'},
                                          {'lua': f'{lua_near(c, 1400)} and evt.CheckMonstersKilled(1, {group}, 0, true)'}]},
                    'lua': summon_lua(M_CINDERLING, x, y, z, 6, group)
                    + f'\nevt.SetMapVar("vent{i}_waves", evt.GetMapVar("vent{i}_waves", 0) + 1)'
                    + '\nif evt.GetMapVar("vent_hint", 0) == 0 then'
                    + '\n  evt.SetMapVar("vent_hint", 1)'
                    + '\n  evt.StatusText("The vent spits out a swarm of imps. Smash the vent, or more will follow.", 6)'
                    + '\nend',
                    'notes': f'Vent {i}: {VENT_WAVES} swarms of six Cinderlings a visit while whole.'})
    out.append({'id': 'evt:vents_rest', 'trigger': 'leave',
                'lua': f'for i = 1, {len(VENTS)} do evt.SetMapVar("vent" .. i .. "_waves", 0) end',
                'notes': 'The visit ends: a vent left whole spits again the next time.'})
    for i, c in enumerate(TENTS, 1):
        group = G_TENTS + i - 1
        x, y = cell_to_map(c)
        z = ground_z(c) + 48
        out.append({'id': f'evt:tent_{i}', 'trigger': 'timer', 'every': 30,
                    'condition': {'all': [{'lua': f'evt.GetMapVar("tent{i}_razed", 0) == 0'},
                                          {'lua': f'{lua_near(c, 2000)} and evt.CheckMonstersKilled(1, {group}, 0, true)'}]},
                    'lua': summon_lua(M_BROOD, x, y, z, 3, group), 'notes': f'Brood tent {i} hatches while it stands.'})
    # Egg clusters hatch four Brood once, when the party passes (their cluster still alive).
    for i, c in enumerate(EGG_CLUSTERS, 1):
        x, y = cell_to_map(c)
        z = ground_z(c) + 48
        out.append({'id': f'evt:egg_{i}', 'trigger': 'timer', 'every': 3,
                    'condition': {'all': [{'lua': f'evt.GetMapVar("egg{i}_hatched", 0) == 0'},
                                          {'lua': f'{lua_near(c, 900)} and '
                                                  f'not evt.CheckMonstersKilled(1, {G_EGGS + i - 1}, 0, false)'}]},
                    'lua': summon_lua(M_BROOD, x, y, z, 4, 60 + i - 1) + f'\nevt.SetMapVar("egg{i}_hatched", 1)',
                    'notes': f'Egg cluster {i}: four Brood hatch as the party passes.'})
    # Brood waves of ten at night in the Clutch Fields.
    for hour in (22, 2):
        c = (116, 50)
        x, y = cell_to_map(c)
        out.append({'id': f'evt:brood_wave_{hour}', 'trigger': 'daily', 'hour': hour,
                    'condition': {'lua': f'not evt.IsTurnBased() and evt.CheckMonstersKilled(1, {G_WAVES}, 0, true)'},
                    'lua': summon_lua(M_BROOD, x, y, ground_z(c) + 48, 10, G_WAVES),
                    'notes': 'A brood wave of ten crawls out of the Clutch Fields at night.'})
    out.append({'id': 'evt:ashjaw_dusk', 'trigger': 'daily', 'hour': 21, 'effects': [{'show_actors': G_ASHJAW}],
                'notes': 'Ashjaw hunts Glassfall at night.'})
    out.append({'id': 'evt:ashjaw_dawn', 'trigger': 'daily', 'hour': 5, 'effects': [{'hide_actors': G_ASHJAW}]})
    out.append({'id': 'evt:ashjaw_load', 'trigger': 'load',
                'condition': {'lua': '(function() local h = (evt.CurrentGameMinutes() // 60) % 24; '
                                     'return h >= 21 or h < 5 end)()'},
                'effects': [{'show_actors': G_ASHJAW}], 'notes': 'Entering the map at night: Ashjaw is out.'})
    # The burned tents and razed camp stay so across saves (decoration pictures are saved with the map). A refill
    # drops the map's saved state, so once Raze Ashgate is done every load burns the tents again from the QBit
    # (DECISIONS H-93): burnt pictures, no hatching, no click.
    out.append({'id': 'evt:tents_razed_load', 'trigger': 'load', 'condition': {'qbit': 'raze_done'},
                'effects': [effect for i in range(1, len(TENTS) + 1) for effect in (
                    {'set_sprite': {'of': f'thing:brood_tent_{i}', 'to': 'hh_brood_tent_burnt'}},
                    {'lua': f'evt.SetMapVar("tent{i}_razed", 1)'})],
                'notes': 'Raze Ashgate done: the four tents stand burnt after a refill too (H-93).'})
    return out


def summon_lua(monster, x, y, z, count, group):
    return '\n'.join([
        f'for i = 1, {count} do',
        f'  local a = i * {2 * math.pi / max(count, 1):.4f}',
        f'  evt.SummonMonstersById({{monster = {monster}, x = {x} + math.floor(220 * math.cos(a)), '
        f'y = {y} + math.floor(220 * math.sin(a)), z = {z}, group = {group}, radius = 128}})',
        'end',
    ])


def lua_near(cell, radius):
    x, y = cell_to_map(cell)
    return (f"(function() local px, py = evt.GetPartyPosition(); "
            f"return (px - {x}) ^ 2 + (py - {y}) ^ 2 < {radius * radius} end)()")


# Landmark cameras (concept/kreegfall_art/index.md): (name, camera cell, look-at cell, height over the land)
VIEWS = [
    ('l01_gate_mesa', (33.5, 120), (60, 106), 260),
    ('l02_fallen_pod', (56, 102), (56, 108), 260),
    ('l03_ashgate_square', (76, 94), (76, 86), 200),
    ('l04_strike_field', (100, 116), (122, 114), 200),
    ('l05_glassfall', (38, 88), (38, 66), 200),
    ('l06_derelict', (114, 90), (126, 90.5), 200),
    ('l07_hall_of_sins', (81, 77), (81, 62), 200),
    ('l08_ichor_mere', (76, 50), (78, 36), 260),
    ('l09_clutch_fields', (112, 58), (116, 44), 220),
    ('l10_gap_fort', (124, 44), (129, 33), 200),
    ('l11_rift_edge', (130, 70), (137, 71), 200),
]


def views():
    out = []
    for name, at, look, height in VIEWS:
        out.append({'id': f'view:{name}', 'at': [R(at[0]), R(at[1])], 'height': height,
                    'look': [R(look[0]), R(look[1])], 'purpose': f'Landmark camera {name} (concept/kreegfall_art).'})
    return out


def atmosphere():
    return {'format': 0, 'sky': 'hh_cinder', 'ash': 100, 'fog_tint': [69, 27, 23]}


class Dumper(yaml.SafeDumper):
    pass


def _list(dumper, data):
    flow = all(not isinstance(v, (list, dict)) for v in data) or (
        all(isinstance(v, list) and all(not isinstance(w, (list, dict)) for w in v) for v in data) and len(data) <= 40)
    return dumper.represent_sequence('tag:yaml.org,2002:seq', data, flow_style=flow)


Dumper.add_representer(list, _list)


def write(name, data):
    (HERE / name).write_text(yaml.dump(data, Dumper=Dumper, sort_keys=False, width=120, allow_unicode=True))


if __name__ == '__main__':
    write('project.yml', project())
    write('plan.yml', plan())
    write('sketch.yml', sketch())
    write('atmosphere.yml', atmosphere())
    (HERE / 'heights.json').write_text(json.dumps({'unit': 32, 'nodes': land_cached().tolist()}))
    print('wrote project.yml plan.yml sketch.yml atmosphere.yml heights.json')
