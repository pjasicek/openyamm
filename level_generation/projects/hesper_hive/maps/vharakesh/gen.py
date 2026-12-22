#!/usr/bin/env python3
"""Vharakesh (hh_vharakesh.odm): writes project.yml, plan.yml, sketch.yml and atmosphere.yml of this Studio project.

Lane V-O of the Hesper map-2 program (../../MAP2_PLAN.md, ../../lanes/V-O.md). Map 2 (DECISIONS H-68..H-84): the
design is concept/map2/layout.json (design.py's MAP), the look concept/map2/art. Built as maps/kreegfall/gen.py (K9).
This script is the source: never edit the YAML it writes by hand.

Cells [x, y]: x east, y south, 512 map units each, on the 160 grid (ODM v2). The party walks cells 23.5..136.5.
The Brimstone Shelf (sulphur terraces, the Ruins of the Eaten, the Hellforge shelf, the Wyrm cliffs, the coast) rings
the Crown: a caldera at (102, 52) r 25 with a lava ring inside its rim, the two passes (south, west) shut by the Crown
Shield, Hornholt round the hive-ship's crater, the Demon Gate, the Forsaken Palace on its north-rim ledge, the Brood
Throne shaft. Edges: the Glass Teeth (west, the Gap's canyon cut through them), the Ashen Heights (north), the
Burning Sea (east) and the Sulphur Scarp (south).

Run: python3 gen.py   (then build.py --maps vharakesh, which also writes the terrain materials)
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
import yaml

HERE = Path(__file__).resolve().parent
SIDE = 160
HALF = SIDE // 2
WALK = (23.5, 136.5)
STEM = 'hh_vharakesh'

LAVA = 416                # the Burning Sea and the Shelf's lava rivers
CRACK_FLOOR = 320
RING_LEVEL = 1664         # the Crown's lava ring inside the rim
FORGE_Z = 2240            # the Hellforge shelf
PALACE_Z = 2560           # the Forsaken Palace's ledge on the north rim
RIM_Z = 3300
ISLAND_Z = 704


def cell_to_map(cell):
    """Cells to map units: x east, y north (the ODM's y runs north), the map's middle at 0."""
    return int(round((cell[0] - HALF) * 512)), int(round((HALF - cell[1]) * 512))


def shell(wall, roof, door, trim, window):
    return dict(wall=wall, roof=roof, door={'texture': door, 'fit': True, 'size': [256, 256]},
                trim=trim, ridge=trim, post_left=trim, post_right=trim, window=window)


TX_CHITIN = shell('hh_obsflr', 'hh_chitgdk', 'hh_jawdoor', 'hh_bone', 'hh_obsflr')   # map 2's palette (V-O2 r7: dark girder)
TX_HALL = shell('hh_obsflr', 'hh_chitgdk', 'hh_jawdoor', 'hh_horn', 'hh_fleshcm')
TX_FLESH = shell('hh_fleshcm', 'hh_skin', 'hh_iris', 'hh_bone', 'hh_fleshcm')
TX_ALLOY = shell('hh_alovgwl', 'hh_alloywl', 'hh_hatch', 'hh_alloytr', 'hh_alwin')
TX_PALACE = shell('hh_obsgilt', 'hh_chitgdk', 'hh_jawdoor', 'hh_bonegld', 'hh_obsgilt')
TX_FORGE = shell('hh_wariron', 'hh_chitgdk', 'hh_jawdoor', 'hh_bone', 'hh_wariron')

# ---------------------------------------------------------------------------------------------------------------
# The design (concept/map2/design.py MAP), cells. Moves from the design are noted in lanes/V-O.md.
ARRIVAL = (34, 122)                   # the Gap mouth, facing east (H-69)
GAP_Y, GAP_HALF = 122, 2.6            # the canyon through the Glass Teeth
GAP_GATE = (24.5, 119.5)              # NW corner of the gate shell across the canyon (back to Kreegfall)
CAMP = (40.5, 113.75)                 # the Shelf relay post, NW corner, 3 x 2.5 (V-L's cell (42, 115))
C, R = (102, 52), 25                  # the Crown caldera
CRATER, CRATER_R = (104, 46), 8
RING_R, RING_W = 22.7, 2              # the lava ring's middle and width (cells): inside the rim, the passes' gates
RIM_IN, RIM_OUT, RIM_FOOT = 23.7, 27.0, 29.7  # (V-L, (102, 77.5) and (77.5, 50)) stand in the notches outside it
PALACE_LEDGE = [(106, 27), (124, 27), (124, 34), (119, 36), (109, 35.5)]
RING_ARC = (-30, 280)                 # the ring runs clockwise from -35 to 287 degrees (y south): not under the ledge
FORGE_SHELF = [(28, 57), (45, 56), (47, 62), (46.5, 74), (44, 79), (28, 80)]
RUINS = [(50, 96), (98, 94), (100, 128), (50, 130)]
GEYSER_FIELD = [(54, 62), (70, 62), (70, 84), (54, 84)]
WYRM = [(30, 28), (62, 28), (62, 42), (30, 44)]
ISLAND, ISLAND_R = (131, 103), 5.5
sys.path.insert(0, str(HERE / 'landmarks'))
import rows_hornholt  # noqa: E402  (V-L's city plan: vault, barracks and razable pieces)
HORNHOLT_BARRACKS = rows_hornholt.BARRACKS

# Hornholt follows lane V-L's city plan (maps/vharakesh/landmarks/rows_hornholt.py): the square, the treasury court
# (iris at (102, 67.5) facing the avenue), the Blooding Ring, the spires at the design's cells (hearts at their niches).
SQUARE, SQUARE_R = (102, 67), 2.5     # the square (98-106 x 64.5-69.5), F6 at its middle
VAULT = next((cell, turn) for key, piece, cell, turn, _ in rows_hornholt.PLAN if key == 'vault')


def vault_cell(dx, dy):
    """A point of the vault court by its offset (cells) from V-L's vault row at turn 0 (door south, court north)."""
    (cx, cy), turn = VAULT
    a = math.radians(turn)
    return (round(cx + dx * math.cos(a) - dy * math.sin(a), 2), round(cy + dx * math.sin(a) + dy * math.cos(a), 2))


_court = [vault_cell(dx, dy) for dx, dy in ((-4.1, -6.8), (4.1, -6.8), (4.1, -3.5), (-4.1, -3.5))]
TREASURY = (min(p[0] for p in _court), min(p[1] for p in _court), max(p[0] for p in _court), max(p[1] for p in _court))
BLOODING = (89.5, 66.5)
BEACON = (103.5, 82.5)                # Web beacon 4 down the south pass, clear of the gatehouse (H-90)
SPIRES = [(88, 62), (94.5, 68.5), (108.5, 68), (115.5, 62.5), (112, 58), (92, 58)]   # V-L's spire centres
SPIRE_FRONT = [(85.5, 62), (92, 68.5), (111, 68), (118, 62.5), (112, 55.5), (92, 55.5)]  # the hearts (niches)


def _band(c, angle_deg, r0, r1, half=0.75):
    """A radial gutter round the crater (whole-cell corners), from radius r0 to r1 at the given angle."""
    a = math.radians(angle_deg)
    u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    pts = [(c[0] + u[0] * r + v[0] * s * half, c[1] + u[1] * r + v[1] * s * half) for r, s in
           ((r0, -1), (r1, -1), (r1, 1), (r0, 1))]
    return [(round(x), round(y)) for x, y in pts]


# Lava falls off cliffs (l03, l04, l11): (river at the top, lip, a point the sheet falls toward, foot pool index in
# GUTTERS). The foot pools are level lava pools like the gutters.
CLIFF_FALLS = [('wyrmfall_w', (38, 29.2), (38, 31.2), 3), ('wyrmfall_e', (53, 29.2), (53, 31.2), 4),
               ('palacefall_w', (111, 35.4), (111, 37.2), 5), ('palacefall_e', (118, 35.8), (118, 37.6), 6)]
GUTTERS = [[(94, 62), (98, 62), (98, 63), (94, 63)],                       # under the avenue bridge (96, 62.5)
           _band((104, 46), math.degrees(math.atan2(3.75, -9.5)), 9.6, 13.2),   # ring bridge (94.5, 49.75)
           _band((104, 46), math.degrees(math.atan2(6.25, 8.25)), 9.6, 13.2),   # ring bridge (112.25, 52.25)
           [(37, 31), (39, 31), (39, 33), (37, 33)], [(52, 31), (54, 31), (54, 33), (52, 33)],     # wyrm falls' pools
           [(110, 37), (112, 37), (112, 39), (110, 39)], [(117, 37), (119, 37), (119, 39), (117, 39)]]   # palace falls
CANNONS = [(127, 58), (127.5, 62), (127.5, 66), (126.5, 70)]
TURRETS = [(84, 83.5), (90, 83.5), (96, 83.5), (108, 83.5), (114, 83.5), (119.5, 83.5)]
GEYSERS = [(56, 66), (60, 64), (64, 66), (68, 68), (59.5, 69.5), (63, 75), (66, 77), (60.5, 80)]
LIGHTNING_CIRCLES = [((52, 46), 3), ((47, 50), 2), ((57, 42), 2), ((112, 103), 2), ((120, 103), 2), ((126, 103), 1.5)]

SEA = [(121, 86), (160, 86), (160, 160), (0, 160), (0, 135.6), (108, 135.6), (113, 128), (117, 118), (119.5, 110),
       (119.5, 106.5), (110.5, 106.5), (110.5, 99.8), (119.5, 99.8), (120.5, 94)]

# Lava rivers: (line, width cells, level). Lava 1: the Hellforge's runoff down its gorge to the Scarp's falls; lava 2
# from below the gun ridges east into the causeway bay; the ring inside the Crown's rim.
def _arc(c, r, a0, a1, step=7.5):
    n = int(abs(a1 - a0) / step) + 1
    return [(round((c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / (n - 1)))) * 2) / 2,
             round((c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / (n - 1)))) * 2) / 2) for k in range(n)]


LAVA_RIVERS = {
    'forgefall': ([(44.3, 65.5), (46.6, 65.5)], 2, FORGE_Z - 48),
    'wyrmfall_w': ([(38, 27), (38, 29)], 2, 2848), 'wyrmfall_e': ([(53, 27), (53, 29)], 2, 2848),
    'palacefall_w': ([(111, 33), (111, 35)], 2, PALACE_Z - 48), 'palacefall_e': ([(118, 34.5), (118, 35.6)], 2, PALACE_Z - 48),
    'runoff': ([(48, 66.5), (50, 68), (52, 70), (58, 76), (61.2, 83.5), (64, 90), (65.4, 103.5), (66, 110), (63, 124),
                (60, 133), (60, 140)], 2.5, LAVA),
    'shelf': ([(74, 90), (78, 92.5), (86, 95.5), (96, 96.5), (106, 98), (115, 100)], 2.5, LAVA),
    'ring': (_arc(C, RING_R, RING_ARC[0], RING_ARC[1]), RING_W, RING_LEVEL),
}
# Round 1 (the paint-over sheet r0: 1,400-deep black gorges filled the l02 and l03 views): the Shelf's rivers run in
# shallow channels that step down the terraces, each stretch with its own level a little under its banks (falls where
# two meet); the last stretch of each meets the Burning Sea. (river, [indices of the line's points where it steps]).
RIVER_STEPS = {'runoff': [0, 2, 4, 6, 8, 9, 10], 'shelf': [0, 2, 4, 5]}
RIVER_SEGMENTS = {}       # id -> (line, width, level), filled by land()

# Roads (cell lines). Bridges cut them where they cross the lava.
ROADS = {
    'gap': [(28, 122), (34, 122), (42, 120.2), (47.5, 116.5), (48, 112)],
    'shelf': [(48, 112), (60, 105.5), (70, 102.5), (76, 100.5), (96, 92), (102, 86.5), (102, 83)],
    'forge': [(48, 112), (42, 104), (40, 96), (38, 84), (40, 74), (40.5, 72)],
    'wyrm': [(40.5, 72), (43.2, 60), (44.5, 50), (46, 40), (44.5, 35)],
    'terraces': [(40, 96), (58, 90), (66, 74), (72, 57), (70.5, 51)],
    'forge_path': [(63, 69), (57.6, 70.6), (52.6, 75.6), (46.5, 73.6), (42, 70.5)],
    'ruins': [(70, 102.5), (76, 112), (92, 114), (104, 106.5), (108, 103)],
    'causeway': [(108, 103), (126.9, 103)],
    'spire': [(92, 114), (87.5, 117.5), (85.8, 120)],
    'south_pass': [(102, 83), (102, 74.7)],
    'west_pass': [(70.5, 51), (84, 49.6)],
    'palace': [(84, 49.6), (88, 44), (98, 36), (100.5, 35.5)],
    'palace_ramp': [(100.5, 35.5), (108.5, 33.3), (112.4, 32)],
    'gate_yard': [(88, 44.5), (86, 44)],
    'avenue': [(102, 74.7), (102, 67), (97, 66), (96, 65), (96, 57), (96.5, 53.5)],
    'ring_lane': _arc(CRATER, 10.5, 0, 180, 15),
    'ship_path': [(104, 56.5), (104, 57)],
    'shaft_path': [(114.5, 46), (114, 44)],
}
LANES = {'forge_path', 'spire', 'gate_yard', 'ring_lane', 'ship_path', 'shaft_path'}
# (road, bridge id, title, deck, side, pier, centre, half length in cells)
BRIDGES = [
    ('shelf', 'ruins_bridge', 'Ruins bridge', 'hh_basraw', 'hh_basraw', 'hh_basraw', (65.4, 103.9), 3.5),
    ('shelf', 'crust_causeway', 'Crust causeway', 'hh_basraw', 'hh_basraw', 'hh_basraw', (87.4, 95.6), 3.5),
    ('terraces', 'basalt_bridge', 'Basalt bridge', 'hh_basraw', 'hh_basraw', 'hh_basraw', (61.2, 83.6), 3.5),
    ('forge_path', 'geyser_span', 'Geyser span', 'hh_chitfl', 'hh_bone', 'hh_bone', (55.1, 73.1), 3.5),
    ('south_pass', 'south_pass_bridge', 'South pass bridge', 'hh_chitfl', 'hh_bone', 'hh_bone', (102, 75.9), 2.0),
    ('west_pass', 'west_pass_bridge', 'West pass bridge', 'hh_chitfl', 'hh_bone', 'hh_bone', (79.3, 50.1), 2.0),
    ('causeway', 'lm_rib_causeway', 'The rib causeway', 'hh_chitfl', 'hh_bone', 'hh_bone', (117.45, 103), 9.45),
]

# Dungeons: (code, map, door cell, arrival facing out, title)
DUNGEONS = {
    'd08': ('hh_d08.blv', (38, 68), 'e', 'Enter the Hellforge'),
    'd09': ('hh_d09.blv', (44, 32), 's', 'Enter the Hellwyrm Roost'),
    'd10': ('hh_d10.blv', (128.5, 103), 'w', 'Enter the Storm Spire'),
    'd11': ('hh_d11.blv', (86, 42), 's', 'Enter the Demon Gate'),
    'd12': ('hh_d12.blv', (114, 32), 'w', 'Enter the Forsaken Palace'),
    'd13': ('hh_d13.blv', (104, 54), 's', 'Enter the Hive-Ship'),
    'd14': ('hh_d14.blv', (116, 44), 'w', 'Descend to the Brood Throne'),
}
FACE_OUT = {'s': (0, 1.2), 'w': (-1.6, 0), 'n': (0, -1.2), 'e': (1.6, 0)}
# How far out each arrival stands (cells), clear of V-L's door surrounds (landmarks/hook.py footprints).
ARRIVAL_OUT = {'d08': 4.0, 'd09': 2.5, 'd10': 2.5, 'd11': 2.0, 'd12': 1.6, 'd13': 3.0, 'd14': 2.0}


def arrival_cell(code):
    _, door, facing, _ = DUNGEONS[code]
    dx, dy = FACE_OUT[facing]
    n = math.hypot(dx, dy)
    k = ARRIVAL_OUT.get(code, n) / n
    return (round(door[0] + dx * k), round(door[1] + dy * k))

# Wells and founts (design FONTS): code, Hesper.drinkFont key, decoration, cell, title
FONTS = [
    ('F1', 'shelf_font', 'hh_hive_fount', (39.5, 112), 'Shelf Font'),
    ('F2', 'coolant', 'hh_ichor_well_green', (76, 120), 'Coolant Vat'),
    ('F3', 'sulphur', 'hh_ichor_well_orange', (58, 96), 'Sulphur Spring'),
    ('F4', 'storm_well', 'hh_ichor_well_violet', (108.5, 107.2), 'Storm Well'),
    ('F5', 'wyrm_blood', 'hh_ichor_well', (50, 36), 'Wyrm Blood Pool'),
    ('F6', 'nectar', 'hh_hive_fount_yellow', (102, 67), 'Hive Nectar'),
]
STATS = ['might', 'intellect', 'personality', 'endurance', 'accuracy', 'speed', 'luck']
# Casks (design casks; Hornholt's seven moved 1.5 cells east into the walled treasury; the forge's off the hall, the
# causeway's onto the Storm Spire's island).
CASKS = ([(vault_cell(dx, -4.3), STATS[k], 'treasury') for k, dx in enumerate((-3.4, -2.2, -1, 1, 2.2, 3.4))]
         + [(vault_cell(-3.4, -5.7), STATS[6], 'treasury')]
         + [((70, 118), 'might', 'ruins'), ((72, 118), 'speed', 'ruins'), ((33, 74), 'endurance', 'forge'),
            ((42.5, 109.5), 'luck', 'camp'), ((132.5, 106.8), 'accuracy', 'causeway'), ((54, 40), 'might', 'wyrm'),
            ((110, 36), 'intellect', 'palace')])
PODS = [(52, 120), (36, 100), (60, 54), (48, 84), (84, 104), (96, 110), (66, 40), (116, 90)]
RUIN_TOWERS = [((68, 110), 1.0, 2200), ((73, 114.5), 0.9, 1800), ((80, 109), 1.1, 2600), ((67.5, 123.5), 0.8, 1600),
               ((93, 118.5), 1.0, 2000)]
RUIN_HULL = [(75, 107), (82, 106)]

# Monster rows (world/source/monsters.yml, lanes/V-W.md).
M = dict(lancer_a=10160, lancer_b=10161, lancer_c=10162, harrower_a=10170, harrower_b=10171, harrower_c=10172,
         vreth=10179, noble_a=10180, noble_b=10181, noble_c=10182, turret=10190, bulwark=10192, cannon=10193,
         whelp=10220, drake=10221, trooper=10250, overseer=10251, prime=10252, hellmaw_a=10260, hellmaw_b=10261,
         cerberus=10262, magog=10280, zealot=10281, brood_a=10290, brood_b=10291, pitlord_a=10330, pitlord_b=10331,
         drone=10340, sentinel=10341, warden=10342, ruin_warden=10349, heart=10350, pod=10360)

# Monster groups (V-W's contract: 60 turrets, 140 hatched brood, 141-146 hearts, 150-171 Hornholt, 190 surges).
G_GAP = 2
G_PODS = 21            # 21..28
G_TURRETS = 60
G_HEARTS = 141
G_GARRISON = 150


# ---------------------------------------------------------------------------------------------------------------
# Geometry helpers (as maps/kreegfall/gen.py)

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


def grid_line_param(X, Y, line):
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


def grid_line_dist(X, Y, line):
    return grid_line_param(X, Y, line)[0]


def grid_inside(X, Y, poly):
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
    out = np.zeros(X.shape)
    for k in range(5):
        angle = hash01(seed, k) * math.pi * 2
        freq = (0.6 + 0.8 * hash01(seed, k, 1)) / scale
        phase = hash01(seed, k, 2) * math.pi * 2
        out += np.sin((X * math.cos(angle) + Y * math.sin(angle)) * freq * math.pi * 2 + phase)
    return out / 5 * amplitude


def plates(X, Y, spacing, seed, offsets):
    from scipy.spatial import cKDTree
    seeds = []
    n = int(SIDE / spacing) + 2
    for j in range(-1, n):
        for i in range(-1, n):
            seeds.append(((i + 0.15 + 0.7 * hash01(seed, i, j)) * spacing,
                          (j + 0.15 + 0.7 * hash01(seed, j, i, 7)) * spacing))
    pts = np.array(seeds)
    _, index = cKDTree(pts).query(np.stack([X.ravel(), Y.ravel()], axis=1))
    index = index.reshape(X.shape)
    off = np.array([offsets[int(hash01(seed, k, 3) * len(offsets)) % len(offsets)] for k in range(len(pts))])
    return off[index]


# ---------------------------------------------------------------------------------------------------------------
# The land

def ramps():
    """(line, start z or None for the land there, end z or None, half width in cells), applied after the caldera."""
    return [
        ([(37.8, 88), (39, 79.5)], None, FORGE_Z, 1.6),                 # road up onto the Hellforge shelf (south)
        ([(43.4, 58.5), (44.6, 48)], FORGE_Z, None, 1.6),               # and down it to the north (the Wyrm road)
        ([(52.6, 76.2), (46.4, 73.6)], None, FORGE_Z, 1.4),             # the forge path from the geyser span
        ([(102, 85), (102, 70)], None, None, 2.2),                      # the south pass through the rim
        ([(68.5, 51), (85.5, 49.5)], None, None, 2.2),                  # the west pass
        ([(99.5, 35.8), (108.4, 33.3)], None, PALACE_Z, 1.4),           # the palace ramp up the ledge
        # V-O2 r10: down from the crater lip to the hive-ship's bow door (the ship stands on the bowl's floor, 896; the
        # land at its door was 1,376 and hid the iris picture but its top edge).
        ([(104, 58), (104, 54.2)], None, 904, 1.3),
    ]


def land():
    """The whole map's nodes in map units (SIDE x SIDE, row = y south, column = x east)."""
    ys, xs = np.mgrid[0:SIDE, 0:SIDE].astype(float)
    X, Y = xs, ys
    jag = fractal_noise(41, 6, 900)

    # 1. The Shelf: rises to the north and the west, in sulphur terraces (steps of 160 with meandering edges, some
    # plates a step up or down for short cliffs), softened a little.
    h = 1150 + 9.0 * np.clip(128 - Y, 0, 100) + 4.0 * np.clip(60 - X, 0, 36) + wave_noise(X, Y, 3, 22, 80)
    h += plates(X, Y, 9.0, 21, [-160, 0, 0, 0, 160])
    warp = wave_noise(X, Y, 7, 7, 70) + fractal_noise(9, 2, 50)
    h = np.floor((h + warp) / 160) * 160 + 0.35 * ((h + warp) % 160)
    h += fractal_noise(5, 3, 40)

    # 2. The Hellforge shelf, level, its east face a cliff over the gorge.
    forge = ndimage.gaussian_filter(grid_inside(X, Y, FORGE_SHELF).astype(float), 0.7)
    forge = np.clip(forge * 1.8, 0, 1)
    h = h * (1 - forge) + (FORGE_Z + wave_noise(X, Y, 13, 4, 16)) * forge

    # 3. The gun ridges: a broken ridge along the caldera's south foot (the road's notch at x 102 left low).
    ridge = 300 * np.exp(-((Y - 83.5) / 1.4) ** 2) * smoothstep(2.5, 5, np.abs(X - 102)) * (X > 78) * (X < 124)
    h += ridge

    # 4. Road corridors and the land round doors and wells: smoothed, so no road meets a terrace riser head on.
    smooth = ndimage.gaussian_filter(h, 2.0)
    road_d = np.full(h.shape, 1e9)
    for key, line in ROADS.items():
        if key in ('causeway', 'south_pass', 'west_pass', 'palace', 'palace_ramp', 'avenue', 'ring_lane',
                   'ship_path', 'shaft_path', 'gate_yard'):
            continue
        road_d = np.minimum(road_d, grid_line_dist(X, Y, line))
    for _, at, _, _ in [(0, f[3], 0, 0) for f in FONTS]:
        road_d = np.minimum(road_d, np.hypot(X - at[0], Y - at[1]))
    w = 1 - smoothstep(1.4, 3.4, road_d)
    h = h * (1 - w) + smooth * w

    # 5. Edges. The Glass Teeth (west), the Ashen Heights (north) with the Wyrm cliffs' three steps, the Sulphur Scarp
    # (south: a crest the party cannot climb, then the drop to the lava falls).
    wall_x = 27.4 + 0.7 * np.sin(Y * 0.37) + 0.5 * np.sin(Y * 1.1 + 2)
    gap = (np.abs(Y - GAP_Y) < GAP_HALF + 0.4 * np.sin(X * 0.9)) & (X < 31)
    west = (X < wall_x) & ~gap
    h = np.where(west, np.maximum(h, 3300 + jag + 60 * np.clip(wall_x - X, 0, 30)), h)
    ridge_y = 27.6 + 0.7 * np.sin(X * 0.33) + 0.4 * np.sin(X * 0.87 + 1)
    north = Y < ridge_y
    h = np.where(north, np.maximum(h, 3200 + jag + 40 * np.clip(ridge_y - Y, 0, 30)), h)
    wyrm = (X > 30) & (X < 62)
    step1 = wyrm & (Y >= ridge_y) & (Y < ridge_y + 1.8)
    step2 = wyrm & (Y >= ridge_y + 1.8) & (Y < ridge_y + 3.4) & (np.abs(X - 44) > 2.2)
    h = np.where(step1, np.maximum(h, 2900 + jag * 0.3), h)
    h = np.where(step2, np.maximum(h, 2560 + jag * 0.12), h)
    scarp_y = 132.6 + 0.4 * np.sin(X * 0.5) + 0.3 * np.sin(X * 1.3)
    crest = (Y >= scarp_y) & (Y < scarp_y + 1.8)
    edge_h = h[np.clip((scarp_y - 1).astype(int), 0, SIDE - 1), X.astype(int)]
    h = np.where(crest, np.maximum(h, edge_h + 900 + jag * 0.25), h)

    # 6. The Gap's canyon: a floor through the Glass Teeth out to the map edge, glass walls either side.
    floor = 1248 + 6 * np.clip(X - 18, 0, 14) + wave_noise(X, Y, 61, 5, 24)
    h = np.where(gap, floor, h)
    mouth = (X >= 31) & (X < 36) & (np.abs(Y - GAP_Y) < 4)
    t = smoothstep(31, 36, X)
    h = np.where(mouth, floor * (1 - t) + h * t, h)

    # 7. The Crown: a terraced floor stepping down to the crater, the bowl, the rim crest and its outer slope; the
    # land east of the rim rises into the outer heights over the sea.
    d = np.hypot(X - C[0], Y - C[1])
    dc = np.hypot(X - CRATER[0], Y - CRATER[1])
    terr = 1408 + 48 * np.clip(dc - CRATER_R, 0, 14)
    terr = np.floor(terr / 96) * 96 + 0.3 * (terr % 96) + wave_noise(X, Y, 17, 6, 14)
    bowl = 896 + (1408 - 896) * smoothstep(0, CRATER_R, dc) ** 1.4
    inner = np.where(dc < CRATER_R, bowl, terr)
    crest_h = RIM_Z + jag * 0.5
    outer = h + (crest_h - h) * (1 - smoothstep(RIM_OUT, RIM_FOOT, d))
    h = np.where(d < RIM_IN, inner, np.where(d < RIM_OUT, crest_h, np.where(d < RIM_FOOT, np.maximum(h, outer), h)))
    east = (X > 126.5) & (Y < 86) & (d >= RIM_IN)
    h = np.where(east, np.maximum(h, 3000 + jag + 30 * np.clip(X - 126.5, 0, 30)), h)

    # 8. The palace ledge on the north rim; flat bastions on the east crest for the great cannons.
    ledge = grid_inside(X, Y, PALACE_LEDGE)
    h = np.where(ledge, PALACE_Z + wave_noise(X, Y, 19, 4, 12), h)
    for c in CANNONS:
        h = np.where(np.hypot(X - c[0], Y - c[1]) < 1.3, RIM_Z - 200, h)

    # 9. The Burning Sea, a lower shore along the east coast (the causeway leaves it near the lava), the island.
    sea = grid_inside(X, Y, SEA)
    dsea = ndimage.distance_transform_edt(~sea)
    coast = (X > 100) & (Y > 86) & (dsea < 9)
    h = np.where(coast, np.minimum(h, 640 + (h - 640) * smoothstep(1, 9, dsea)), h)
    h = np.where(sea, CRACK_FLOOR - 64, h)
    di = np.hypot(X - ISLAND[0], Y - ISLAND[1])
    h = np.where(di < ISLAND_R, ISLAND_Z + 24 * np.cos(di * 0.8), h)

    # 10. Ramps: the forge shelf's roads, the passes through the rim, the palace ramp.
    for line, z0, z1, half in ramps():
        a, b = line[0], line[-1]
        z0 = h[int(round(a[1])), int(round(a[0]))] if z0 is None else z0
        z1 = h[int(round(b[1])), int(round(b[0]))] if z1 is None else z1
        dd, f = grid_line_param(X, Y, line)
        grade = z0 + (z1 - z0) * f
        w = 1 - smoothstep(half, half + 1.2, dd)
        h = h * (1 - w) + grade * w

    # A level apron before the Roost's cave mouth.
    h = np.where(np.hypot((X - 44) / 2.2, (Y - 33.6) / 1.4) < 1, ndimage.gaussian_filter(h, 1.2), h)
    # Lane EN (2026-11-28): the Roost's cave throat level with its sill. V-L's roost_mouth.glb opens x 43..45 at the
    # sill (y 32) and its glowing door face stands 1,024 in (y 30); the Wyrm cliffs' first step (2,880) filled the
    # throat and buried the door, so the party met a rock face inside the mouth and nothing to click.
    throat = (np.abs(X - 44) <= 1) & (Y >= 30) & (Y <= 32)
    h = np.where(throat, h[32, 44], h)
    # Lane EN: the Descent's lift cage (V-L's brood_shaft.glb, door at (116, 44) facing west) stands at the land of
    # the shaft's middle (119, 44); the land fell away west of it, so the party stood 190 below the cage door and
    # the crosshair met the cage's plinth (the hint, not the door). A level apron at the door's sill, a ramp onto it.
    sill = h[44, 119]
    apron = (X >= 114) & (X <= 118) & (Y >= 43) & (Y <= 45)
    h = np.where(apron, np.maximum(h, sill), h)
    h = np.where((X == 113) & (Y >= 43) & (Y <= 45), np.maximum(h, (h + sill) / 2), h)

    # 11. Lava: channels floored under the lava, steep banks back to the land. The Shelf's rivers in stepped stretches.
    RIVER_SEGMENTS.clear()
    for name, (line, width, level) in LAVA_RIVERS.items():
        steps = RIVER_STEPS.get(name)
        if not steps:
            RIVER_SEGMENTS[name] = (line, width, level)
            continue
        last = None
        for k, (i0, i1) in enumerate(zip(steps, steps[1:]), 1):
            seg = line[i0:i1 + 1]
            if i1 == len(line) - 1:
                lv = LAVA
            else:
                dd = grid_line_dist(X, Y, seg)
                lv = int((h[dd < 1.6].min() - 160) // 32 * 32)
                lv = max(lv, LAVA)
            if last is not None:
                lv = min(lv, last)
            last = lv
            RIVER_SEGMENTS[f'{name}_{k}'] = (seg, width, lv)
    for line, width, level in RIVER_SEGMENTS.values():
        dd = grid_line_dist(X, Y, line)
        half = width / 2
        bed_z = level - 96
        bank = np.clip((dd - half) / 1.2, 0, 1)
        h = np.where(dd < half + 1.2, np.minimum(h, bed_z + (h - bed_z) * bank), h)
        h = np.where(dd <= half + 0.15, bed_z, h)
    # Round 4 (the route fell off the Geyser span's east head): a level pad 1.4 cells round every bridge head (not the
    # rib causeway's island end), at the land's height there, so each deck lands on flat ground clear of the banks.
    for road, bid, _, _, _, _, c, half in BRIDGES:
        if bid == 'lm_rib_causeway':
            continue
        for head in bridge_heads(bid):
            pad = np.hypot(X - head[0], Y - head[1]) < 1.4
            ring = np.hypot(X - head[0], Y - head[1]) < 2.2
            level = float(np.median(h[ring & ~pad])) if (ring & ~pad).any() else float(h[pad].mean())
            h = np.where(pad, np.maximum(h, level), h)
    # Hornholt's lava gutters: a level strip of paving, the gutter a trench 160 under it (levels kept by sketch()).
    for i, poly in enumerate(GUTTERS):
        inner = grid_inside(X, Y, poly)
        strip = ndimage.binary_dilation(inner, iterations=2)
        level = float(np.median(h[strip]))
        h = np.where(strip & ~inner, level, h)
        GUTTER_LEVELS[i] = int(level - 96) // 32 * 32
        h = np.where(inner, GUTTER_LEVELS[i] - 64, h)
    return np.clip(np.rint(h / 32), 0, 255).astype(int)


_LAND = None
GUTTER_LEVELS = {}


def land_cached():
    global _LAND
    if _LAND is None:
        _LAND = land()
    return _LAND


def ground_z(cell):
    n = land_cached() * 32
    x, y = cell
    i, j = min(int(math.floor(x)), SIDE - 2), min(int(math.floor(y)), SIDE - 2)
    u, v = x - i, y - j
    top = n[j][i] * (1 - u) + n[j][i + 1] * u
    bottom = n[j + 1][i] * (1 - u) + n[j + 1][i + 1] * u
    return int(round(top * (1 - v) + bottom * v))


def P(pts):
    """An outline in whole cells (the sketch takes half cells only on road lines and plot corners)."""
    out = []
    for p in pts:
        q = [int(round(v)) for v in p]
        if not out or q != out[-1]:
            out.append(q)
    return out[:-1] if len(out) > 1 and out[0] == out[-1] else out


def R(v, step=0.125):
    v = round(v / step) * step
    return int(v) if float(v).is_integer() else float(v)


def cogs():
    lock = HERE / 'ids.lock.yml'
    if not lock.exists():
        return {}
    return (yaml.safe_load(lock.read_text()) or {}).get('cogs') or {}


def cog(thing):
    return int(cogs().get('cog:' + thing, 0))


# Hornholt's garrison (groups 150-171, placed hidden; 112 in all): (key, monster, cell, count, spread)
GARRISON = [
    ('square_nobles', 'noble_a', (100, 66.5), 8, 1.2), ('square_overseers', 'overseer', (104, 66.5), 8, 1.2),
    ('square_duellists', 'noble_b', (102, 68.6), 5, 0.8), ('square_primes', 'prime', (102, 65.4), 3, 0.6),
    ('bridge_pitlord_avenue', 'pitlord_a', (96, 64.2), 2, 0.5), ('bridge_pitlord_w', 'pitlord_b', (94, 51.2), 2, 0.5),
    ('bridge_pitlord_e', 'pitlord_a', (111.5, 54), 2, 0.5),
    ('avenue_harrowers', 'harrower_b', (102, 71.5), 7, 1.0), ('avenue_cerberi', 'cerberus', (96, 59), 3, 0.8),
    ('ring_harrowers_w', 'harrower_c', (93.5, 46), 6, 1.0), ('ring_harrowers_e', 'harrower_b', (114.5, 46), 6, 1.0),
    ('ring_cerberi', 'cerberus', (100, 56.3), 3, 0.8),
    ('gate_zealots', 'zealot', (102, 73), 8, 1.0), ('west_zealots', 'zealot', (84, 60), 8, 1.2),
    ('east_zealots', 'zealot', (120, 58), 8, 1.2), ('kennel_hellmaws', 'hellmaw_b', (117, 57), 9, 1.2),
] + [(f'spire_guard_{i}', 'trooper', (s[0] + (1.6 if s[0] < 104 else -1.6), s[1] - 1.6), 4, 0.8)
     for i, s in enumerate(SPIRES, 1)]
GARRISON_TOTAL = sum(g[3] for g in GARRISON)

# H-106: what a placed boss leaves in its corpse (the scene's carried item, as MM8's Jerick Whistlebone): Vreth the
# second Hunter's Eye.
CARRIES = {'vreth': 11407}
# Placed actors: (id, monster key, cell, count, spread, group or None, notes, hidden)
PLACED = [
    ('gap_watch', 'lancer_a', (40, 119), 2, 0.8, G_GAP, 'Two Lancers watch the Gap mouth (the kind arrival)'),
    # Sulphur terraces and the geyser field (8 groups, 32).
    ('terr_lancers_1', 'lancer_a', (52, 92), 4, 1.5, None, 'Sulphur terraces'),
    ('terr_magogs_1', 'magog', (58, 66), 4, 1.5, None, 'Geyser field'),
    ('terr_harrowers_1', 'harrower_a', (48, 88), 4, 1.5, None, 'Sulphur terraces'),
    ('terr_lancers_2', 'lancer_b', (56, 58), 4, 1.5, None, 'Upper terraces'),
    ('terr_magogs_2', 'magog', (68, 82), 4, 1.5, None, 'Geyser field'),
    ('terr_harrowers_2', 'harrower_a', (66, 64), 4, 1.5, None, 'Geyser field'),
    ('terr_lancers_3', 'lancer_a', (70, 88), 4, 1.5, None, 'Sulphur terraces'),
    ('terr_magogs_3', 'magog', (52, 52), 4, 1.5, None, 'Upper terraces'),
    # The Ruins of the Eaten (8 groups, 30) and the Ruin Warden.
    ('ruin_drones_1', 'drone', (66, 113), 4, 1.2, None, 'Ruins of the Eaten'),
    ('ruin_drones_2', 'drone', (84, 110.5), 4, 1.2, None, 'Ruins of the Eaten'),
    ('ruin_sentinels_1', 'sentinel', (72, 117.5), 4, 1.2, None, 'Ruins of the Eaten'),
    ('ruin_sentinels_2', 'sentinel', (90, 110), 4, 1.2, None, 'Ruins of the Eaten'),
    ('ruin_wardens_1', 'warden', (82, 123), 3, 1.0, None, 'Ruins of the Eaten'),
    ('ruin_wardens_2', 'warden', (95, 122), 3, 1.0, None, 'Ruins of the Eaten'),
    ('ruin_harrowers_1', 'harrower_a', (60, 124), 4, 1.2, None, 'Ruins of the Eaten'),
    ('ruin_harrowers_2', 'harrower_a', (78, 127), 4, 1.2, None, 'Ruins of the Eaten'),
    ('ruin_warden', 'ruin_warden', (84.5, 118.5), 1, 0, None, 'The Ruin Warden keeps the Archive spire (Purge the Ruins)'),
    # The Hellforge shelf (7 groups, 26).
    ('forge_bulwark_1', 'bulwark', (42.5, 64), 2, 0.8, None, 'Hellforge'),
    ('forge_bulwark_2', 'bulwark', (37, 75.5), 2, 0.8, None, 'Hellforge'),
    ('forge_troopers_1', 'trooper', (43, 60), 4, 1.0, None, 'Hellforge'),
    ('forge_troopers_2', 'trooper', (42, 76.5), 4, 1.0, None, 'Hellforge'),
    ('forge_troopers_3', 'trooper', (31, 60), 4, 1.0, None, 'Hellforge'),
    ('forge_magogs_1', 'magog', (32, 76.5), 5, 1.2, None, 'Hellforge'),
    ('forge_magogs_2', 'magog', (44, 71.5), 5, 1.2, None, 'Hellforge'),
    # The Wyrm cliffs (5 groups, 9): whelps, and a drake on the cliff's ledge.
    ('wyrm_whelps_1', 'whelp', (40, 38), 2, 1, None, 'Wyrm cliffs'),
    ('wyrm_whelps_2', 'whelp', (50, 40.5), 2, 1, None, 'Wyrm cliffs'),
    ('wyrm_whelps_3', 'whelp', (56, 36), 2, 1, None, 'Wyrm cliffs'),
    ('wyrm_whelps_4', 'whelp', (36, 34), 2, 1, None, 'Wyrm cliffs'),
    ('wyrm_drake', 'drake', (52, 31.0), 1, 0, None, 'A Hellwyrm on the cliff ledge'),
    # The coast and the causeway (6 groups, 26).
    ('coast_lancers_1', 'lancer_b', (110, 95), 4, 1.2, None, 'Coast'),
    ('coast_lancers_2', 'lancer_b', (114, 112), 4, 1.2, None, 'Coast'),
    ('coast_harrowers_1', 'harrower_b', (116, 92), 4, 1.2, None, 'Coast'),
    ('coast_harrowers_2', 'harrower_b', (108, 112), 4, 1.2, None, 'Coast'),
    ('coast_lancers_3', 'lancer_a', (104, 108), 5, 1.2, None, 'Causeway foot'),
    ('coast_lancers_4', 'lancer_a', (114, 116), 5, 1.2, None, 'Coast'),
    # Roads (6 groups, 22).
    ('road_harrowers_1', 'harrower_a', (90, 93.5), 3, 1.0, None, 'Road'),
    ('road_harrowers_2', 'harrower_a', (99, 88.5), 4, 1.0, None, 'Road'),
    ('road_harrowers_3', 'harrower_a', (60, 99), 4, 1.0, None, 'Road'),
    ('road_hounds_1', 'hellmaw_a', (46, 104), 4, 1.2, None, 'Road'),
    ('road_hounds_2', 'hellmaw_a', (42, 89), 4, 1.2, None, 'Road'),
    ('road_hounds_3', 'hellmaw_a', (73, 96.5), 3, 1.0, None, 'Road'),
    # The Crown: the Demon Gate yard (4 x 4), the palace approach (4 x 3), the crater (8 groups, 28), the Ring.
    ('gate_lancers', 'lancer_b', (90, 40), 4, 1.0, None, 'Demon Gate yard'),
    ('gate_troopers', 'trooper', (91, 44.5), 4, 1.0, None, 'Demon Gate yard'),
    ('gate_overseers', 'overseer', (93, 42), 4, 1.0, None, 'Demon Gate yard'),
    ('gate_harrowers', 'harrower_b', (92.5, 39), 4, 1.0, None, 'Demon Gate yard'),
    ('palace_nobles_1', 'noble_b', (104, 34.8), 3, 0.8, None, 'Palace approach'),
    ('palace_nobles_2', 'noble_c', (100.5, 38.6), 3, 0.8, None, 'Palace approach'),
    ('palace_nobles_3', 'noble_b', (110, 32.2), 3, 0.8, None, 'Palace ledge'),
    ('palace_nobles_4', 'noble_c', (116.5, 36), 3, 0.8, None, 'Palace ledge'),
    ('crater_overseers_1', 'overseer', (98.5, 44), 3, 0.8, None, 'Crater'),
    ('crater_overseers_2', 'overseer', (110, 44), 3, 0.8, None, 'Crater'),
    ('crater_harrowers_1', 'harrower_b', (98.5, 49), 4, 1.0, None, 'Crater'),
    ('crater_harrowers_2', 'harrower_b', (109.5, 49), 4, 1.0, None, 'Crater'),
    ('crater_brood_1', 'brood_a', (99, 40), 4, 1.0, None, 'Crater'),
    ('crater_brood_2', 'brood_a', (109, 40), 4, 1.0, None, 'Crater'),
    ('crater_stalkers', 'brood_b', (104, 36.8), 3, 0.8, None, 'Crater'),
    ('crater_brood_3', 'brood_a', (101, 54.2), 3, 0.8, None, 'Crater'),
    ('vreth', 'vreth', (89.5, 66.5), 1, 0, None, 'Marked: Huntmaster Vreth in the Blooding Ring'),
    ('vreth_hunters', 'harrower_c', (89.5, 67.6), 2, 0.8, None, 'Vreth\'s hunters'),
]

# Groups whose spread ends under a scattered great skull (OY-863): the build steps a monster aside from a solid's walls
# and from inside it, but not from under its low overhang, so these stand one by one, in world units: the nearest free
# places round the skulls (tests/actor_prop_overlap.py reports the others as `roof`). Same order, same actor numbers.
STAND = {
    'terr_magogs_3': [(-14064, 14336), (-15069, 14212), (-14283, 14941), (-13617, 14154)],
    'ruin_harrowers_1': [(-10023, -22528), (-10517, -22782), (-10200, -22328), (-9890, -22984)],
    'forge_troopers_3': [(-24646, 10902), (-26091, 10416), (-24610, 11040), (-24269, 9943)],
    'wyrm_whelps_3': [(-11748, 22478), (-13675, 22429)],
}


_FOOTPRINTS = None


def clear_spot(at, spread=0.0, roads=False):
    """`at` moved to the nearest place outside every V-L landmark's outline (and off lava), by rings of half cells."""
    global _FOOTPRINTS
    if _FOOTPRINTS is None:
        import hook as vl_landmarks
        _FOOTPRINTS = list(vl_landmarks.footprints(0.4).values())
    sea = SEA

    def free(p):
        if any(inside(p, poly) for poly in _FOOTPRINTS) or inside(p, sea):
            return False
        if any(inside(p, g) for g in GUTTERS) or abs(dist(p, C) - RING_R) < RING_W / 2 + 0.6:
            return False
        if roads and any(line_dist(p, line) < 1.2 for line in ROADS.values()):
            return False
        return all(not any(inside((p[0] + spread * math.cos(a), p[1] + spread * math.sin(a)), poly)
                           for poly in _FOOTPRINTS) for a in (0, 1.57, 3.14, 4.71)) if spread else True

    if free(at):
        return at
    for r in np.arange(0.5, 8.01, 0.5):
        for k in range(16):
            a = 2 * math.pi * k / 16
            p = (round((at[0] + r * math.cos(a)) * 8) / 8, round((at[1] + r * math.sin(a)) * 8) / 8)
            if free(p):
                return p
    return at


def actors():
    out = []
    for aid, key, at, count, spread, group, notes in PLACED:
        at = clear_spot(at, spread)
        entry = {'id': aid, 'monster': str(M[key]), 'at': [R(at[0]), R(at[1])], 'count': count, 'spread': spread,
                 'hostile': True, 'notes': notes}
        if group is not None:
            entry['group'] = group
        if aid in CARRIES:
            entry['carries'] = CARRIES[aid]
        if aid in STAND:
            out += [{**entry, 'id': f'{aid}_{k}', 'at': [x / 512 + 80, 80 - y / 512], 'count': 1, 'spread': 0}
                    for k, (x, y) in enumerate(STAND[aid], 1)]
            continue
        out.append(entry)
    for i, at in enumerate(TURRETS):
        at = clear_spot(at)
        out.append({'id': f'turret_{i + 1}', 'monster': str(M['turret']), 'at': [R(at[0]), R(at[1])], 'count': 1,
                    'spread': 0, 'group': G_TURRETS, 'hostile': True,
                    'notes': f'Siege turret {i + 1} of 6 on the gun ridges (Silence the Guns).'})
        out.append({'id': f'turret_crew_{i + 1}', 'monster': str(M['trooper']), 'at': [R(at[0]), R(at[1] + 1.8)],
                    'count': 3, 'spread': 0.8, 'hostile': True, 'notes': 'Gun crew.'})
    for i, at in enumerate(CANNONS):
        at = clear_spot(at)
        out.append({'id': f'cannon_{i + 1}', 'monster': str(M['cannon']), 'at': [R(at[0]), R(at[1])], 'count': 1,
                    'spread': 0, 'hostile': True, 'notes': 'Great cannon on the caldera rim.'})
    for i, at in enumerate(PODS):
        at = clear_spot(at)
        out.append({'id': f'pod_{i + 1}', 'monster': str(M['pod'] + i), 'at': [R(at[0]), R(at[1])], 'count': 1,
                    'spread': 0, 'group': G_PODS + i, 'hostile': True,
                    'notes': f'Shelf pod {i + 1} of 8 (Burn the Pods: the Shelf).'})
    for i, s in enumerate(SPIRE_FRONT):
        s = clear_spot(s)
        out.append({'id': f'brood_heart_{i + 1}', 'monster': str(M['heart'] + i), 'at': [R(s[0]), R(s[1])],
                    'count': 1, 'spread': 0, 'group': G_HEARTS + i, 'hostile': True,
                    'notes': f'Brood heart {i + 1} at its spire\'s foot (H-80).'})
    for i, (key, monster, at, count, spread) in enumerate(GARRISON):
        at = clear_spot(at, spread)
        out.append({'id': f'hornholt_{key}', 'monster': str(M[monster]), 'at': [R(at[0]), R(at[1])], 'count': count,
                    'spread': spread, 'group': G_GARRISON + i, 'hostile': True, 'hidden': True,
                    'notes': 'Hornholt\'s garrison: shown when the Crown Shield falls (Hesper.hornholtMuster).'})
    return out


# Refilling encounter areas (slots: 1 Lancer, 2 Harrower, 3 Hound II), none within 20 cells of the arrival.
POPULATIONS = [
    ('pop:terraces', 'zone:terraces', 1, 'Lancer patrols on the terraces.', [((54, 80), 1.5, 1), ((64, 56), 1.5, 1)]),
    ('pop:coast', 'zone:coast', 2, 'Harrower hunting parties on the coast.', [((108, 92), 2, 1), ((102, 116), 2, 1)]),
    ('pop:roads', 'zone:shelf', 3, 'Hound packs on the Shelf roads.', [((80, 103), 2, 1), ((44, 96), 2, 1)]),
]
ITEM_AREAS = [((74, 122), 2, 2, 'zone:ruins'), ((62, 70), 2, 1, 'zone:terraces'), ((48, 36), 1.5, 1, 'zone:wyrm'),
              ((110, 110), 1.5, 1, 'zone:coast')]


# ---------------------------------------------------------------------------------------------------------------
def project():
    registry = yaml.safe_load((HERE.parents[1] / 'world/source/maps.yml').read_text())
    row = next(r for r in registry['maps'] if r['key'] == 'vharakesh')
    defaults = registry['defaults']
    neighbours = [{'id': f'door:{code}', 'to': to, 'kind': 'door', 'arrival_hint': f'Inside, at the entrance.',
                   'notes': f'{code.upper()} (lanes V-D1, V-D2).'} for code, (to, _, _, _) in DUNGEONS.items()]
    return {
        'format': 0, 'id': STEM, 'name': 'Vharakesh', 'world': 'hesper', 'kind': 'outdoor', 'profile': 'odm',
        'map_code': 'V1', 'terrain': {'side': SIDE}, 'units': {'plan_grid': 512},
        'map_stats': {
            'id': row['id'], 'continent': registry['continent']['id'],
            'encounter_chance': defaults['encounter_chance'], 'treasure_level': defaults['treasure_level'],
            'trap_dice': defaults['trap'], 'perception_difficulty': defaults['perception'],
            'lock_difficulty': defaults['lock'], 'refill_days': row.get('refill_days', defaults['refill_days']),
            'music': row['music'], 'environment': defaults['environment']['odm'].lower(),
            'slots': [{'monster': s['family'], 'tier': s['tier'], 'per_marker': s['count'], 'weight': s['weight']}
                      for s in row['slots']],
        },
        'neighbours': neighbours,
        'qbits': {'crown': 120054, 'hornholt_done': 120026, 'ship_done': 120027, 'arrived': 120056},
        'rules': {'respawn': 'entrance:gap_mouth', 'town_portal_anchor': 'entrance:gap_mouth'},
        'notes': ('Vharakesh, map 2 of Hesper (DECISIONS H-68..H-84): the Brimstone Shelf and the Crown on the 160 '
                  'grid. Lane V-O. Map settings and spawn slots come from world/source/maps.yml.'),
    }


ZONES = [
    ('zone:shelf', 'The Brimstone Shelf', 'Sulphur terraces stepping down to black glass cliffs and the Burning Sea.'),
    ('zone:gap_mouth', 'The Gap mouth', 'The arrival from Kreegfall\'s Brimstone Gap; the Shelf relay post.'),
    ('zone:terraces', 'Sulphur terraces', 'The terraces and the geyser field.'),
    ('zone:forge', 'The Hellforge shelf', 'The war-forge on its cliff (D08).'),
    ('zone:wyrm', 'The Wyrm cliffs', 'Under the Ashen Heights; the Roost (D09).'),
    ('zone:ruins', 'The Ruins of the Eaten', 'An Ancient facility the hive is digesting; the Archive spire.'),
    ('zone:coast', 'The coast', 'The shore of the Burning Sea and the rib causeway to the Storm Spire (D10).'),
    ('zone:gun_ridges', 'The gun ridges', 'Six siege turrets on the caldera\'s south foot.'),
    ('zone:crown', 'The Crown', 'The caldera inside its rim and lava ring, shut by the Crown Shield.'),
    ('zone:hornholt', 'Hornholt', 'The hive city round the crater.'),
    ('zone:crater', 'The hive-ship crater', 'The crashed hive-ship (D13).'),
    ('zone:demon_gate', 'The Demon Gate', 'The portal yard (D11).'),
    ('zone:palace', 'The Forsaken Palace', 'The nobles\' court on the north-rim ledge (D12).'),
]


def link_ends():
    """Every road's two ends as plan places: an entrance where it ends at a door, else a junction named for it."""
    door_at = {}
    for code in DUNGEONS:
        door_at[f'entrance:{code}'] = arrival_cell(code)
    names = {}

    def name_of(p):
        for eid, q in door_at.items():
            if dist(p, q) < 1.6:
                return eid
        if dist(p, ARRIVAL) < 0.5:
            return 'entrance:gap_mouth'
        key = (round(p[0] * 2) / 2, round(p[1] * 2) / 2)
        if key not in names:
            names[key] = f'junction:j_{str(key[0]).replace(".", "_")}_{str(key[1]).replace(".", "_")}'
        return names[key]

    out = {k: (name_of(line[0]), name_of(line[-1])) for k, line in ROADS.items()}
    return out, {v: k for k, v in names.items()}


def plan():
    spaces = [{'id': zid, 'name': name, 'kind': 'wild' if zid == 'zone:shelf' else 'zone', 'purpose': purpose}
              for zid, name, purpose in ZONES]
    for s in spaces[1:]:
        s['part_of'] = 'zone:shelf'
    land_cached()
    spaces += [{'id': 'lava:' + name, 'name': f'The {name} lava', 'kind': 'water'} for name in RIVER_SEGMENTS]
    spaces.append({'id': 'lava:sea', 'name': 'The Burning Sea', 'kind': 'water'})
    spaces += [{'id': f'lava:gutter_{i + 1}', 'name': f'Hornholt gutter {i + 1}', 'kind': 'water'} for i in range(len(GUTTERS))]
    ends, junctions = link_ends()
    allj = sorted(set(junctions) | set(road_layout()[1]))
    spaces += [{'id': j, 'name': j.split(':')[1].replace('_', ' ').title(), 'kind': 'junction',
                'part_of': 'zone:shelf'} for j in allj]
    by_id = {sp['id']: sp for sp in spaces}
    for pop, zone, slot, purpose, circles in POPULATIONS:
        by_id[zone].setdefault('population', []).append(
            {'id': pop, 'slot': slot, 'groups': sum(c[2] for c in circles), 'notes': purpose})
    links = []
    for link, a, b, line, width, surface, bridge in road_layout()[0]:
        entry = {'id': link, 'from': a, 'to': b, 'kind': 'bridge' if bridge else ('path' if width == 'lane' else 'road')}
        if bridge:
            bid = link.split(':')[1]
            c = next(cc for _, b, _, _, _, _, cc, _ in BRIDGES if b == bid)
            near = min(RIVER_SEGMENTS, key=lambda n: line_dist(c, RIVER_SEGMENTS[n][0]))
            entry['crosses'] = ['lava:sea' if bid == 'lm_rib_causeway' else 'lava:' + near]
        links.append(entry)
    entrances = [{'id': 'entrance:gap_mouth', 'space': 'zone:gap_mouth', 'kind': 'arrival', 'facing': 'e',
                  'how': 'Out of the Brimstone Gap\'s canyon from Kreegfall, facing the Shelf.'}]
    zone_of = {'d08': 'zone:forge', 'd09': 'zone:wyrm', 'd10': 'zone:coast', 'd11': 'zone:demon_gate',
               'd12': 'zone:palace', 'd13': 'zone:crater', 'd14': 'zone:crater'}
    for code, (to, door, facing, title) in DUNGEONS.items():
        entrances.append({'id': f'entrance:{code}', 'space': zone_of[code], 'kind': 'both',
                          'neighbour': f'door:{code}', 'facing': facing, 'how': title})
    landmarks = [{'id': f'landmark:{k}', 'space': s, 'what': w} for k, s, w, _ in LANDMARKS]
    goals = [
        {'id': 'goal:guns', 'space': 'zone:gun_ridges', 'kind': 'kill', 'what': 'Six siege turrets.'},
        {'id': 'goal:pods', 'space': 'zone:shelf', 'kind': 'kill', 'what': 'Eight Shelf pods.'},
        {'id': 'goal:ruins', 'space': 'zone:ruins', 'kind': 'kill', 'what': 'The Ruin Warden.'},
        {'id': 'goal:hornholt', 'space': 'zone:hornholt', 'kind': 'kill',
         'what': 'Annihilate Hornholt: the garrison and the six brood hearts.'},
    ]
    return {
        'format': 0, 'level': 'L3',
        'pitch': ('Map 2 of Hesper: the Brimstone Shelf (sulphur terraces, the Hellforge, the Wyrm cliffs, the Ruins '
                  'of the Eaten, the storm coast) round the Crown caldera (Hornholt, the hive-ship, the Demon Gate, the '
                  'Forsaken Palace, the Brood Throne). Arrival from Kreegfall\'s Brimstone Gap in the south-west.'),
        'purpose': 'Hesper map 2 (DECISIONS H-68..H-84): the outdoor region with D08-D14.',
        'mood': 'Purple-black storm with green-white lightning over sulphur and black glass; the Crown eclipse-red.',
        'datum': 'sea_level', 'spaces': spaces, 'links': links, 'entrances': entrances, 'landmarks': landmarks,
        'goals': goals,
    }


LANDMARKS = [('gap_mouth', 'zone:gap_mouth', 'The Brimstone Gap\'s canyon back to Kreegfall.', (26, 122)),
             ('shelf_camp', 'zone:gap_mouth', 'The empty Kreegan relay post.', (39, 109)),
             ('archive_spire', 'zone:ruins', 'The tallest Ancient tower, half swallowed.', (88, 120)),
             ('hellforge', 'zone:forge', 'The war-forge on its cliff.', (37.5, 68)),
             ('storm_spire', 'zone:coast', 'The Ancient conductor in the Burning Sea.', ISLAND),
             ('crown', 'zone:crown', 'The caldera rim and the Crown Shield.', (102, 27)),
             ('hornholt', 'zone:hornholt', 'The hive city.', SQUARE),
             ('hive_ship', 'zone:crater', 'The crashed hive-ship.', CRATER),
             ('demon_gate', 'zone:demon_gate', 'The Demon Gate\'s horn ring.', (86, 42)),
             ('palace', 'zone:palace', 'The Forsaken Palace.', (116.5, 32))]


def road_layout():
    """Every road piece as (link id, from, to, line, width, surface, bridge) and the bridge-head junctions."""
    ends, _ = link_ends()
    pieces, heads_at = [], {}
    for key, line in ROADS.items():
        width = 'lane' if key in LANES else 'road'
        surface = 'dirt' if key in LANES else 'pebbles'
        start, finish = ends[key]
        cuts = [(bid, c, half) for road, bid, _, _, _, _, c, half in BRIDGES if road == key]
        if not cuts:
            pieces.append((f'link:{key}', start, finish, list(line), width, surface, False))
            continue
        run, along = 0.0, [0.0]
        for q0, q1 in zip(line, line[1:]):
            run += dist(q0, q1)
            along.append(run)

        def proj(c):
            best = min(range(len(line) - 1), key=lambda i: seg_dist(c, line[i], line[i + 1]))
            q0, q1 = line[best], line[best + 1]
            seg = dist(q0, q1)
            t = ((c[0] - q0[0]) * (q1[0] - q0[0]) + (c[1] - q0[1]) * (q1[1] - q0[1])) / (seg * seg)
            return along[best] + t * seg

        cuts.sort(key=lambda cut: proj(cut[1]))
        prev_j, prev_pt, prev_s, n = start, None, -1.0, 0
        for bid, c, half in cuts:
            sc = proj(c)
            a, b = bridge_heads(bid)
            inner = [q for q, d in zip(line, along) if prev_s + 0.4 < d < sc - half - 0.4]
            ja, jb = f'junction:{bid}_1', f'junction:{bid}_2'
            if sc - half <= 0.05:
                ja = start
            else:
                heads_at[ja] = a
                seg = ([prev_pt] if prev_pt else []) + inner + [a]
                pieces.append((f'link:{key}' + (f'_{n}' if n else ''), prev_j, ja, seg, width, surface, False))
                n += 1
            if sc + half >= run - 0.05:
                jb = finish
            else:
                heads_at[jb] = b
            pieces.append((f'link:{bid}', ja, jb, [a, b], width, surface, True))
            prev_j, prev_pt, prev_s = jb, b, sc + half
        if prev_j != finish:
            after = [q for q, d in zip(line, along) if d > prev_s + 0.4]
            pieces.append((f'link:{key}_{n}', prev_j, finish, [prev_pt] + after, width, surface, False))
    return pieces, heads_at


def bridge_heads(bid):
    for road, b, title, deck, side, pier, c, half in BRIDGES:
        if b != bid:
            continue
        line = ROADS[road]
        best = min(range(len(line) - 1), key=lambda i: seg_dist(c, line[i], line[i + 1]))
        (ax, ay), (bx, by) = line[best], line[best + 1]
        length = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / length, (by - ay) / length
        return (c[0] - ux * half, c[1] - uy * half), (c[0] + ux * half, c[1] + uy * half)
    raise KeyError(bid)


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


# Landmark cameras (concept/map2/art_src/index.md): (name, camera cell, look-at cell, height over the land)
# How high over the land each camera looks (V-L's shots, landmarks/rows_*.py); 300 when not listed.
VIEW_Z = {'l03_hellforge': 2050}      # absolute eye height where the land under the camera is a gorge
# V-O2 round 7: cameras moved so each landmark reads as its painting frames it (r6: l08 looked into the sky, l10 at
# barracks 1's wall, l11/l12 at the switchback and the lift's girders from too close): l03 from the gorge's west lip
# (the forge whole), l05/l06 V-L's framings, l08 down at the ridges, l10 in the gate's yard, l11/l12 nearer.
LOOK_HEIGHT = {'l03_hellforge': 1300, 'l04_wyrm_cliffs': 800, 'l05_ruins_approach': 800, 'l06_archive_spire': 900,
               'l08_gun_ridges': 300, 'l09_crown_from_pass': 900, 'l10_demon_gate': 1000, 'l11_forsaken_palace': 1300,
               'l12_brood_throne_descent': 600}
VIEWS = [
    ('l01_gap_mouth', (34, 122), (102, 52), 220),         # the arrival (V-L's mouth crags stand at (30.5, 122))
    ('l02_sulphur_terraces', (60, 90), (61, 70), 260),
    ('l03_hellforge', (48.5, 66), (38.5, 67.5), 260),    # over the gorge: the lava channel, the forge on its shelf
    ('l04_wyrm_cliffs', (49, 42.5), (44.5, 31.5), 220),  # wider than V-L's: both Wyrm falls beside the mouth
    ('l05_ruins_approach', (65.1, 99.9), (72, 105.7), 200),
    ('l06_archive_spire', (84, 116), (88, 120), 200),
    ('l07_rib_causeway', (110, 103), (130, 103), 220),
    ('l08_gun_ridges', (96, 92), (98, 80), 220),
    ('l09_crown_from_pass', (102, 75), (102, 56), 240),
    ('l10_demon_gate', (86, 46.3), (86, 41), 200),        # V-L's gate faces south: in its yard
    ('l11_forsaken_palace', (116, 43), (114, 31.5), 300),
    ('l12_brood_throne_descent', (112.5, 50), (119.5, 43.5), 300),
]


def keep_clear_zones():
    zones = [(ARRIVAL, 5), ((42, 115), 4), (SQUARE, 4), ((102, 62), 4), (BLOODING, 3.5), (BEACON, 3),
             ((88, 120), 4.5), ((37.5, 68), 5), (ISLAND, 5)]
    zones += [(door, 3.5) for _, door, _, _ in DUNGEONS.values()]
    zones += [(at, 3.5) for _, at, _, _ in VIEWS]
    capsules = [(at, look, 2.0) for _, at, look, _ in VIEWS if dist(at, look) < 30]
    # V-O2 r10: scatter stays off every road and lane (r9's moved cameras redistributed the scatter tiles and put a
    # large beast skull on the Ruins road at (77, 111.9); the route stuck there).
    capsules += [(a, b, 1.4) for line in ROADS.values() for a, b in zip(line, line[1:])]
    for _, door, facing, _ in DUNGEONS.values():
        dx, dy = FACE_OUT[facing]
        n = math.hypot(dx, dy)
        capsules.append((door, (door[0] + dx / n * 6, door[1] + dy / n * 6), 2.0))
    return [(c, c, r) for c, r in zones] + capsules


def tiled(entry, tile=4):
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
        out.append(piece)
    return out


SHELF_SCATTER = [(30, 30), (72, 30), (72, 86), (120, 86), (118, 108), (108, 132), (30, 132)]


def scatter():
    out = []
    out.append({'id': 'scatter:wyrm_glass', 'decoration': 'hh_glass_spire_tall', 'count': 22, 'spacing': 2.2,
                'support_radius': 65, 'polygon': P([(30, 29), (62, 29), (62, 34), (30, 35)]),
                'notes': 'Black glass spires under the Ashen Heights (the atlas\' dark spires).'})
    out.append({'id': 'scatter:glass_teeth', 'decoration': 'hh_glass_spire', 'count': 60, 'spacing': 2.4,
                'support_radius': 65, 'polygon': P([(28, 36), (33, 36), (33, 104), (28, 104)]),
                'notes': 'Glass shards at the Glass Teeth\'s foot.'})
    out.append({'id': 'scatter:shelf_scoria', 'decoration': 'hh_hot_scoria', 'count': 140, 'spacing': 3,
                'support_radius': 40, 'polygon': P(SHELF_SCATTER), 'notes': 'Hot scoria on the terraces.'})
    out.append({'id': 'scatter:shelf_talus', 'decoration': 'hh_basalt_talus', 'count': 70, 'spacing': 4, 'steep': True,
                'support_radius': 40, 'polygon': P(SHELF_SCATTER), 'notes': 'Fractured glass and basalt on the risers.'})
    out.append({'id': 'scatter:bones', 'kinds': {'hh_beast_skull': 1}, 'count': 90, 'spacing': 3,
                'support_radius': 44, 'polygon': P(SHELF_SCATTER), 'notes': 'Bone litter.'})
    out.append({'id': 'scatter:skulls_large', 'decoration': 'hh_beast_skull_large', 'count': 18, 'spacing': 5,
                'support_radius': 60, 'polygon': P(SHELF_SCATTER), 'notes': 'Big skulls.'})
    out.append({'id': 'scatter:ruin_banners', 'decoration': 'hh_membrane_banner', 'count': 26, 'spacing': 2.5,
                'support_radius': 40, 'polygon': P(RUINS), 'notes': 'Flesh membranes over the Ancient ruins.'})
    out.append({'id': 'scatter:hornholt_banners', 'decoration': 'hh_membrane_banner', 'count': 24, 'spacing': 2.5,
                'support_radius': 40, 'polygon': P([(84, 54), (120, 54), (118, 70), (104, 72), (86, 68)]),
                'notes': 'Membrane banners in Hornholt.'})
    return [piece for entry in out for piece in (tiled(entry) if entry['id'] in (
        'scatter:shelf_scoria', 'scatter:shelf_talus', 'scatter:bones', 'scatter:skulls_large', 'scatter:wyrm_glass',
        'scatter:glass_teeth') else [entry])]


def placed_decorations():
    out = []
    bowls = [(36.5, 120), (36.5, 124), (39, 116), (39.5, 66), (39.5, 70), (45.5, 34.5), (42.5, 34.5),
             (127.2, 101.5), (127.2, 104.5), (107.6, 101.8), (107.6, 104.2), (87.5, 40.5), (87.5, 43.5),
             (111, 30.5), (111, 33.5), (106, 52.6), (102, 52.6), (118, 42.5), (118, 45.5), (85, 121.5),
             (85, 118.5), (100.5, 78), (103.5, 76), (71.5, 50), (71.5, 52), (95, 68.5), (98, 68.5)]
    bowls += [(BLOODING[0] + 2.6 * math.cos(a), BLOODING[1] + 2.6 * math.sin(a)) for a in
              np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    for i, at in enumerate(bowls, 1):
        out.append({'id': f'thing:fire_bowl_{i}', 'kind': 'decoration', 'at': [R(at[0]), R(at[1])],
                    'decoration': 'hh_fire_bowl_bright', 'title': 'Horn brazier'})
    # Geyser vents (the field's timer, Hesper.GEYSERS) and the scorched lightning circles (glass shards in a ring).
    for i, at in enumerate(GEYSERS, 1):
        # V-O2 r10: the 5.5 m vent vanished in the sulphur at fighting distance; the 8.5 m one where it keeps clear of
        # every road (two eruption points lie on the terraces road and the forge path).
        big = min(line_dist(at, line) for line in ROADS.values()) > 1.6
        out.append({'id': f'thing:geyser_{i}', 'kind': 'decoration', 'at': [R(at[0]), R(at[1])],
                    'decoration': deco_or('hh_geyser_vent_large' if big else 'hh_geyser_vent', 'hh_imp_vent'),
                    'title': 'Fire geyser'})
    for i, (c, r) in enumerate(LIGHTNING_CIRCLES[:3], 1):
        for k, a in enumerate(np.linspace(0, 2 * math.pi, 10, endpoint=False)):
            out.append({'id': f'thing:lightning_circle_{i}_{k}', 'kind': 'decoration',
                        'at': [R(c[0] + r * math.cos(a)), R(c[1] + r * math.sin(a))], 'decoration': 'hh_glass_shards',
                        'turn': int(math.degrees(a)) % 360 - 180, 'title': 'Scorched circle'})
        n = 6 if r >= 3 else 4
        for k, a in enumerate(np.linspace(0.3, 2 * math.pi + 0.3, n, endpoint=False)):
            name = 'hh_coil_stone_tall' if k == 0 else 'hh_coil_stone_split' if k == n - 1 else 'hh_coil_stone'
            name = name if deco_exists(name) else 'hh_coil_stone'
            if deco_exists(name):
                out.append({'id': f'thing:coil_{i}_{k}', 'kind': 'decoration', 'decoration': name,
                            'at': [R(c[0] + 0.85 * r * math.cos(a)), R(c[1] + 0.85 * r * math.sin(a))],
                            'turn': int(math.degrees(a)) % 360 - 180, 'title': 'Coil stone'})
    out += vp_props()
    # Wells (V-W's Hesper.drinkFont; their known pictures come with lane V-P's props).
    # The Crown Shield (H-85): V-L's translucent dome over the caldera at the rim foot's height and the two pass
    # curtains (decorations, props/hh_vharakesh_vo/binding.yml); the crown hook hides all three.
    dome_base = 1500
    out.append({'id': 'thing:crown_shield_dome', 'kind': 'decoration', 'at': list(C), 'decoration': 'hh_crown_shield_dome',
                'raise': dome_base - ground_z(C), 'title': 'The Crown Shield'})
    out.append({'id': 'thing:crown_curtain_s', 'kind': 'decoration', 'at': [102, 79], 'decoration': 'hh_crown_curtain_s',
                'title': 'The Crown Shield'})
    out.append({'id': 'thing:crown_curtain_w', 'kind': 'decoration', 'at': [75, 50], 'decoration': 'hh_crown_curtain_w',
                'turn': 90, 'title': 'The Crown Shield'})
    # Flames on V-L's glowing tops (lanes/V-L.md): the Hellforge's three chimneys, the camp's bowl, the causeway's two.
    # V-L2: the forge's chimneys moved back and up with its larger dome (hellforge.py CHIMNEYS, CHIMNEY_Y 2,432).
    flames = [((33.25, 71), 3584), ((33.25, 68), 4096), ((33.25, 65), 3584), ((42.33, 114.61), 524), ((108.75, 104.25), 576),
              ((108.75, 101.75), 576),
              # V-L2: the round Demon Gate's two horned bowls beside its stair's foot (l10's braziers).
              ((83.75, 41.25), 704), ((88.25, 41.25), 704)]
    # V-O2 r8: warm light at the Ruins' and the Archive spire's feet on the side the paintings look from, and more lava
    # glow round the Hellforge's mouth and fall (l03's hot 0.5 % against 7 %).
    if deco_exists('hh_ruin_glow'):
        for i, at in enumerate([(66.5, 103.5), (69, 101), (72.5, 100.5), (66, 108.5), (75.5, 103), (63.5, 112.5),
                                (84.5, 114.5), (86.5, 116), (83, 119.5),
                                # r9: the palace's south front on its ledge (l11 read near black: it faces away from
                                # the sun) and the ledge's foot by its falls.
                                (110.5, 34.2), (113, 34.6), (115.8, 34.6), (118.5, 34.2), (112, 38.6), (117, 38.8)], 1):
            out.append({'id': f'thing:ruin_glow_{i}', 'kind': 'decoration', 'at': [R(at[0]), R(at[1])],
                        'decoration': 'hh_ruin_glow', 'title': 'Embers'})
    for i, at in enumerate([(41.2, 66.4), (41.2, 69.6), (44.6, 64.2), (46.8, 66.8)], 1):
        out.append({'id': f'thing:forge_glow_{i}', 'kind': 'decoration', 'at': [R(at[0]), R(at[1])],
                    'decoration': 'hh_lava_glow', 'title': 'Hot scoria'})
    # Lane EN: hot scoria either side of the Roost's throat before its glowing door, so the way in reads lit.
    for i, at in enumerate([(43.4, 30.7), (44.6, 30.7)], 1):
        out.append({'id': f'thing:roost_glow_{i}', 'kind': 'decoration', 'at': [R(at[0]), R(at[1])],
                    'decoration': 'hh_lava_glow', 'title': 'Hot scoria'})
    for i, (at, height) in enumerate(flames, 1):
        if i <= 3 and deco_exists('hh_chimney_fire'):
            # V-O2 r7: the forge chimneys' tall fires (l03): a big brazier sunk into each chimney's top.
            out.append({'id': f'thing:flame_{i}_0', 'kind': 'decoration', 'at': [R(at[0], 1 / 16), R(at[1], 1 / 16)],
                        'decoration': 'hh_chimney_fire', 'raise': height - 420, 'title': 'Forge fire'})
            continue
        for k, (dx, dy) in enumerate([(0, 0), (0.12, 0), (-0.12, 0)]):
            out.append({'id': f'thing:flame_{i}_{k}', 'kind': 'decoration',
                        'at': [R(at[0] + dx, 1 / 16), R(at[1] + dy, 1 / 16)], 'decoration': 'fire01',
                        'raise': height + 8, 'title': 'Fire'})
    for code, key, deco, at, title in FONTS:
        out.append({'id': f'thing:font_{code.lower()}', 'kind': 'decoration', 'at': [R(at[0]), R(at[1])],
                    'decoration': deco, 'title': title, 'condition': {'lua': f'Hesper.drinkFont("{key}", 0)'},
                    'notes': f'{code} {title} (design FONTS; hesper_crown.lua).'})
    # Ichor casks: +4 to one stat; the treasury's open once Hornholt is annihilated.
    for i, (at, stat, place) in enumerate(CASKS, 1):
        thing = f'thing:cask_{i}'
        lua = f'Hesper.drinkCask("{stat}", {cog(thing)})'
        cond = {'lua': lua} if place != 'treasury' else {'all': [{'qbit': 'hornholt_done'}, {'lua': lua}]}
        entry = {'id': thing, 'kind': 'decoration', 'at': [R(at[0]), R(at[1])],
                 'decoration': f'hh_ichor_cask_{stat}', 'condition': cond,
                 'effects': [{'set_sprite': {'of': thing, 'to': 'hh_ichor_cask'}}]}
        if place == 'treasury':
            entry['locked_text'] = "Hornholt's treasury is sealed while the city stands."
        out.append(entry)
    chests = [((37.5, 113), 'hh_spoils_cage'), ((74, 124.5), 'hh_breach_cache'), ((58, 116), 'hh_spoils_cage'),
              ((31, 72), 'hh_war_coffer'), ((134, 100), 'hh_hoard_gizzard'), ((38, 36), 'hh_spoils_cage'),
              (vault_cell(3.4, -5.7), 'hh_war_coffer'), (vault_cell(-2.2, -5.7), 'hh_hoard_gizzard'), ((119.5, 31.5), 'hh_hoard_gizzard')]
    for i, (at, deco) in enumerate(chests, 1):
        entry = {'id': f'thing:chest_{i}', 'kind': 'decoration', 'at': [R(at[0]), R(at[1])], 'decoration': deco,
                 'title': 'Hive cache', 'chest': {'level': 6, 'random_items': 3}}
        if TREASURY[0] <= at[0] <= TREASURY[2] and TREASURY[1] <= at[1] <= TREASURY[3]:
            entry['condition'] = {'qbit': 'hornholt_done'}
            entry['locked_text'] = "Hornholt's treasury is sealed while the city stands."
        out.append(entry)
    out.append({'id': 'thing:archive_vault', 'kind': 'decoration', 'at': [84.75, 117.25], 'decoration': 'hh_breach_cache',
                'title': 'The Archive vault', 'chest': {'level': 6, 'random_items': 5},
                'condition': {'lua': 'Hesper.archiveVault()'},
                'locked_text': 'The vault is sealed. Its lock wants a Warden\'s core.',
                'notes': 'Opens with the Ruin Warden\'s core (Purge the Ruins sets hh_archive_vault); the first opening '
                         'gives the Mirror Carapace once (Hesper.archiveVault, lane KI3, H-99).'})
    return out


_DECOS = None


def deco_exists(name):
    """A decoration row of the world (V-P's and V-O's bindings land in decoration_ids.yml when build_world runs)."""
    global _DECOS
    if _DECOS is None:
        ids = yaml.safe_load((HERE.parents[1] / 'world/source/decoration_ids.yml').read_text()).get('decorations') or {}
        own = yaml.safe_load((HERE.parents[4] / 'level_generation/props/hh_vharakesh_vo/binding.yml').read_text())
        _DECOS = set(ids) | {d['name'] for d in own.get('decorations', [])}
    return name in _DECOS


def deco_or(name, fallback):
    return name if deco_exists(name) else fallback


def lava_glow_points():
    """Warm lights along the Shelf's lava (every ~4.5 cells on alternate banks), at each fall's foot and along the
    Crown's ring (every ~7 cells): the paintings' light from below."""
    land_cached()
    pts = []
    for name, (line, width, level) in RIVER_SEGMENTS.items():
        if name == 'ring':
            step, side = 7.0, width / 2 + 0.9
        elif name.startswith(('runoff', 'shelf')):
            step, side = 4.5, width / 2 + 0.8
        else:
            continue
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            L = dist((ax, ay), (bx, by))
            n = max(1, int(L / step))
            nx, ny = -(by - ay) / L, (bx - ax) / L
            for k in range(n):
                t = (k + 0.5) / n
                sgn = 1 if (len(pts) % 2) else -1
                pts.append((ax + (bx - ax) * t + nx * side * sgn, ay + (by - ay) * t + ny * side * sgn))
    for name, lip, to, pool in CLIFF_FALLS:
        pts.append((to[0] + 1.2, to[1] + 0.6))
    pts.append((48.6, 67.4))
    out = []
    for p in pts:
        q = clear_spot(p)
        if inside(q, SEA) or q[1] > 133 or any(dist(q, o) < 2.5 for o in out):
            continue
        out.append(q)
    return out


def vp_props():
    """Lane V-P's props (lanes/V-P.md "List for V-O") at their suggested places, clear of roads and landmarks."""
    out = []

    def put(tid, name, at, turn=0, **extra):
        if not deco_exists(name):
            return
        q = clear_spot(at, roads=True)
        out.append({'id': f'thing:{tid}', 'kind': 'decoration', 'decoration': name, 'at': [R(q[0]), R(q[1])],
                    'turn': int((turn + 180) % 360 - 180), 'title': extra.pop('title', 'Kreegan works'), **extra})

    for i, q in enumerate(lava_glow_points(), 1):
        put(f'lava_glow_{i}', 'hh_lava_glow', q, title='Hot scoria')
    for i, at in enumerate([(55, 81), (69, 63)], 1):
        put(f'geyser_large_{i}', 'hh_geyser_vent_large', at, title='Fire geyser')
    for i in range(14):
        put(f'fumarole_{i + 1}', 'hh_fumarole', (48 + 28 * hash01(i, 1), 58 + 32 * hash01(i, 2)), title='Fumarole')
    ruins = [(64, 101.5), (79, 99.5), (82, 113), (90, 116.5), (66, 117), (93, 125)]
    for i, at in enumerate(ruins, 1):
        put(f'ruin_pylon_{i}', 'hh_ruin_pylon_tall' if i in (1, 4) else 'hh_ruin_pylon', at, turn=37 * i % 180,
            title='Ancient pylon')
    for i, at in enumerate([(77.5, 116), (60, 110), (86, 107)], 1):
        put(f'ruin_tip_{i}', 'hh_ruin_tower_tip', at, turn=60 * i % 180, title='Fallen tower top')
    for i, at in enumerate([(70, 120.5), (74, 123), (81, 119), (84, 124.5), (67.5, 108), (92, 112.5), (62, 106)], 1):
        put(f'ruin_panel_{i}', 'hh_ruin_panel', at, turn=53 * i % 180, title='Hull panel')
    for i, at in enumerate([(84, 116), (85.5, 122.5), (110, 31), (111.5, 35), (121, 31.5)], 1):
        put(f'bonegilt_{i}', 'hh_bonegilt_debris', at, turn=71 * i % 180, title='Gilt bones')
    banners = [(f'{i}{side}', (x, y), 90 if side == 'w' else -90) for i, y in enumerate([71.5, 70, 68.5], 1)
               for side, x in (('w', 100.6), ('e', 103.4))]
    banners += [(f'sq{k}', at, t) for k, (at, t) in enumerate([((98, 64.5), 45), ((106, 64.5), -45),
                                                               ((98, 69.5), 135), ((106, 69.5), -135)], 1)]
    banners += [('gate_w', (100.2, 76.6), 0), ('gate_e', (103.8, 76.6), 0)]
    for key, at, turn in banners:
        put(f'banner_{key}', 'hh_war_banner', at, turn=turn, title='War banner')
        if deco_exists('hh_war_banner_torn') and out and out[-1]['id'] == f'thing:banner_{key}':
            out.append(dict(out[-1], id=f'thing:banner_{key}_razed', decoration='hh_war_banner_torn', hidden=True,
                            title='Torn banner'))
    for i, s_ in enumerate(SPIRE_FRONT, 1):
        put(f'brood_cage_{i}', 'hh_brood_cage', (s_[0] + 0.9, s_[1] + 0.9), title='Brood cage')
    for i, (bid, centre, size, turn) in enumerate(HORNHOLT_BARRACKS, 1):
        put(f'weapon_rack_{i}', 'hh_weapon_rack', (centre[0] + 1.8, centre[1] + 1.4), turn=turn, title='Weapon rack')
    for i, at in enumerate([(99.5, 68.8), (104.5, 68.8)], 1):
        put(f'weapon_rack_sq{i}', 'hh_weapon_rack', at, turn=0, title='Weapon rack')
    for i, at in enumerate([(114.5, 59.3), (114.5, 55.7)], 1):
        put(f'brood_cage_k{i}', 'hh_brood_cage', at, turn=90, title='Brood cage')
    # Horn lanterns (V-P 3089): the avenue every ~3 cells on alternate sides, the ring lane, the gatehouse, the vault's
    # iris; war carts (3093) in the gatehouse's yard, by the vault court and on the Hellforge's shelf.
    lanterns = [(100.8, 72.5), (103.2, 69.5), (99.2, 66.8), (97.2, 63), (94.8, 60), (97.2, 57), (100.4, 76.2),
                (103.6, 76.2), (96.8, 59.6), (96.8, 62.4)]
    lanterns += [(CRATER[0] + 11.4 * math.cos(math.radians(d)), CRATER[1] + 11.4 * math.sin(math.radians(d)))
                 for d in range(8, 180, 22)]
    for i, at in enumerate(lanterns, 1):
        put(f'horn_lantern_{i}', 'hh_horn_lantern', at, turn=37 * i, title='Horn lantern')
    for i, (at, turn) in enumerate([((99.6, 73.2), 80), ((104.4, 73.2), 100), ((102.2, 58.4), 0),
                                    ((41.8, 63.6), 30)], 1):
        put(f'war_cart_{i}', 'hh_war_cart', at, turn=turn, title='War cart')
    # Crown spikes on the south pass's approach (l09's foreground), outside the turrets' line.
    for i, at in enumerate([(100.4, 86.5), (103.6, 88), (100.4, 90), (103.6, 91.5)], 1):
        put(f'crown_spikes_s{i}', 'hh_crown_spikes', at, turn=50 * i, title='Crown spikes')
    for i, at in enumerate([(99.5, 81.5), (104.5, 81.5), (75.5, 47.5), (75.5, 53.5)], 1):
        put(f'crown_spikes_{i}', 'hh_crown_spikes_giant' if i <= 2 else 'hh_crown_spikes_large', at,
            turn=45 * i, title='Crown spikes')
    for i, deg in enumerate(range(0, 360, 30), 1):
        a = math.radians(deg)
        put(f'chitin_growth_{i}', 'hh_chitin_growth_large' if i % 3 == 0 else 'hh_chitin_growth',
            (CRATER[0] + 11.8 * math.cos(a), CRATER[1] + 11.8 * math.sin(a)), turn=deg, title='Chitin growth')
    for i, deg in enumerate(range(15, 360, 40), 1):
        a = math.radians(deg)
        put(f'egg_clutch_{i}', 'hh_egg_clutch_large' if i % 2 else 'hh_egg_clutch',
            (CRATER[0] + 10.2 * math.cos(a), CRATER[1] + 10.2 * math.sin(a)), turn=deg, title='Egg clutch')
        if deco_exists('hh_egg_husks') and out and out[-1]['id'] == f'thing:egg_clutch_{i}':
            out.append(dict(out[-1], id=f'thing:egg_clutch_{i}_razed', decoration='hh_egg_husks', hidden=True,
                            title='Burst eggs'))
    # Rubble heaps (V-P 3090) beside the razed halls and shrines, shown only by the raze (ids ending _razed with no
    # intact twin: hook_bodies shows them).
    rubble = [(87.6, 51.2), (84.6, 54.8), (120.6, 52.8), (117.4, 49.4), (88.8, 59.4), (108.4, 63.8), (90.2, 49.8),
              (112.6, 67.8), (90.6, 64.2), (109.6, 70.4)]
    for i, at in enumerate(rubble, 1):
        put(f'rubble_{i}_razed', 'hh_rubble_heap', at, turn=41 * i, title='Rubble', hidden=True)
    return out


def obelisk(tid, at, height, side, top, title, **extra):
    entry = {'id': f'thing:{tid}', 'kind': 'obelisk', 'at': [R(at[0]), R(at[1])], 'height': height, 'sides': 8,
             'title': title, 'textures': {'wall': side, 'top': top}}
    entry.update(extra)
    return entry


def building(tid, at, size, title, textures, parts, door='none', facing=None, into=None, **extra):
    entry = {'id': f'thing:{tid}', 'kind': 'building', 'at': [R(at[0]), R(at[1])], 'size': size, 'title': title,
             'textures': textures, 'parts': parts}
    if door == 'none':
        entry['door'] = 'none'
    else:
        entry['door'] = door
    if facing:
        entry['facing'] = facing
    if into:
        entry['into'] = {'map': into}
    entry.update(extra)
    return entry


def round_part(pid, cx, cy, radius, wall, roof='cone', roof_height=None, bottom=None, sides=12):
    part = {'id': pid, 'shape': 'round', 'at': [int(cx), int(cy)], 'radius': int(radius), 'sides': sides,
            'wall_height': int(wall), 'roof': roof, 'windows': 'none'}
    if roof_height:
        part['roof_height'] = int(roof_height)
    if bottom:
        part['bottom'] = int(bottom)
    return part


SEALED = [{'text': 'The hall is sealed with hardened resin.'}]
CROWN_TEXT = 'The Crown Shield fills the pass. It will not fall while the three Wards stand.'


def structures():
    out = []
    for road, bid, title, deck, side, pier, c, half in BRIDGES:
        a, b = bridge_heads(bid)
        tid = bid if bid.startswith('lm_') else bid
        out.append({'id': f'thing:{tid}', 'kind': 'bridge', 'line': [[R(a[0]), R(a[1])], [R(b[0]), R(b[1])]],
                    'width': 768, 'title': title, 'textures': {'deck': deck, 'side': side, 'pier': pier}, 'kerb': 96,
                    'arches': {'count': 9 if bid == 'lm_rib_causeway' else (1 if half <= 2 else 3), 'form': 'round'}})

    # Lava falls (the paintings' molten falls): the Hellforge's runoff over its shelf's east cliff into the gorge.
    seg = RIVER_SEGMENTS
    land_cached()
    foot = next(v[2] for n, v in RIVER_SEGMENTS.items() if n == 'runoff_1')
    out.append({'id': 'thing:forge_fall', 'kind': 'waterfall', 'line': [[46.6, 65.5], [48.2, 66.4]],
                'top': FORGE_Z - 48, 'foot': foot, 'width': 448, 'spread': 1.4, 'lean': 160, 'rocks': False, 'banks': False,
                'textures': {'water': 'hh_molten', 'rock': 'hh_glascl'}, 'title': 'The Hellforge\'s runoff'})
    for name, lip, to, pool in CLIFF_FALLS:
        out.append({'id': f'thing:{name}', 'kind': 'waterfall', 'line': [list(lip), list(to)],
                    'top': LAVA_RIVERS[name][2], 'foot': GUTTER_LEVELS[pool], 'width': 384, 'spread': 1.3, 'lean': 128,
                    'rocks': False, 'banks': False,
                    'textures': {'water': 'hh_molten', 'rock': 'hh_glascl'}, 'title': 'A lava fall'})
    # --- Landmark shells (lane V-L swaps each thing:lm_* for a GLB BModel; lanes/V-O.md "Landmark contract") ---
    # V-O2 r9 (tiling): 9 tiles long (was 10), so the centred one-tile door falls on the wall's tile grid; door at y 122.
    out.append(building('gap_return', (GAP_GATE[0], GAP_GATE[1] + 0.25), [2, 4.5],
                        'The Brimstone Gap: the way back to Kreegfall', TX_CHITIN,
                        [{'id': 'gate', 'at': [0, 0], 'size': [1024, 2304], 'wall_height': 1536, 'roof': 'flat',
                          'windows': 'none'}], door={'part': 'gate', 'wall': 'e'}, facing='e',   # V-O2: no parapet
                        effects=[{'lua': 'Hesper.toKreegfall()'}]))
    out.append(building('lm_shelf_camp', CAMP, [3, 2.5], 'The relay post', TX_CHITIN,
                        [{'id': 'post', 'at': [0, 0], 'size': [1536, 1280], 'wall_height': 512, 'roof': 'flat',
                          'parapet': 64, 'windows': 'none'},
                         round_part('chimney_a', 384, 384, 128, 1400, 'flat'),
                         round_part('chimney_b', 1152, 384, 128, 1250, 'flat')]))
    # The Ruins of the Eaten: V-L's lm_ruins_core (towers, hull wall) and fragments; the Archive spire's shell.
    out.append(building('lm_archive_spire', (86.5, 118.5), [3, 3], 'The Archive spire', TX_ALLOY,
                        [{'id': 'vault', 'at': [0, 0], 'size': [1536, 1536], 'wall_height': 768, 'roof': 'flat',
                          'windows': 'none', 'title': 'The Archive vault',
                          'effects': [{'text': 'The vault door is shut. The Ruin Warden keeps its key.'}]},
                         round_part('spire', 768, 768, 640, 4096, 'cone', 1100, bottom=768, sides=12)]))
    # The Hellforge (D08) on its shelf: a rib hall with three chimneys.
    to, door, facing, title = DUNGEONS['d08']
    out.append(building('lm_hellforge', (32, 64.5), [6, 7], title, TX_FORGE,
                        [{'id': 'hall', 'at': [0, 0], 'size': [3072, 3584], 'wall_height': 896, 'roof': 'gable',
                          'roof_height': 896, 'windows': 'none'},
                         round_part('stack_1', 640, 768, 192, 2600, 'flat'),
                         round_part('stack_2', 640, 1792, 192, 2900, 'flat'),
                         round_part('stack_3', 640, 2816, 192, 2600, 'flat')],
                        door={'part': 'hall', 'wall': 'e'}, facing='e', into=to))
    to, door, facing, title = DUNGEONS['d09']
    out.append({'id': 'thing:lm_roost_mouth', 'kind': 'doorway', 'at': [R(door[0]), R(door[1])], 'facing': 's',
                'width': 384, 'height': 448, 'depth': 512, 'hood': 160, 'title': title,
                'textures': {'wall': 'hh_glascl', 'door': {'texture': 'hh_iris', 'fit': True, 'size': [256, 256]},
                             'top': 'hh_bone'},
                'into': {'map': to}, 'notes': 'D09: the Roost\'s cave mouth in the Wyrm cliffs.'})
    to, door, facing, title = DUNGEONS['d10']
    out.append(building('lm_storm_spire', (128.5, 100.5), [5, 5], title, TX_ALLOY,
                        [{'id': 'base', 'at': [0, 0], 'size': [2560, 2560], 'wall_height': 640, 'roof': 'flat',
                          'windows': 'none'},
                         round_part('spire', 1280, 1280, 900, 4096, 'cone', 1400, bottom=640, sides=12)],
                        door={'part': 'base', 'wall': 'w'}, facing='w', into=to))
    # The Crown: the shield's pylons (red, the emitters) round the rim and the pass curtains (V-L's ids; invisible
    # collision, hidden at Break the Crown). The dome is V-L's translucent decoration GLB (H-85); the rim horns and
    # the pass gates are V-L's models.
    for i, deg in enumerate(np.arange(11.25, 360, 22.5), 1):
        p = (C[0] + 28.2 * math.cos(math.radians(deg)), C[1] + 28.2 * math.sin(math.radians(deg)))
        if p[1] < 28.5 or p[0] > 129 or min(abs(((deg - a) + 180) % 360 - 180) for a in (90, 182)) < 8:
            continue
        out.append(obelisk(f'crown_dome_{i}', p, 2600, 'hh_wardray', 'hh_wardray', 'The Crown Shield'))
    # The palace ledge's switchback (l11): a raised way up the cliff's face, two flights and a landing, in chitin and
    # bone (Studio walkway: deck height per point, piers to the land, kerbs).
    zf = ground_z((109.5, 41.2))
    zm = (zf + PALACE_Z) // 2
    out.append({'id': 'thing:palace_switchback', 'kind': 'walkway', 'width': 384, 'title': 'The palace stair',
                'line': [[109.5, 41.2, zf + 16], [118.4, 39.8, zm], [118.8, 38.6, zm], [112.6, 36.6, PALACE_Z + 16]],
                'textures': {'top': 'hh_obsflr', 'wall': 'hh_obsflr', 'under': 'hh_obsflr', 'post': 'hh_basraw'}})   # V-O2: no gilt grid; piers rock, not ivory boards
    # The passes' solid walls are V-L's rows thing:lm_crown_wall_south/_west (crown_wall.glb, drawn invisible).
    out.append(obelisk('crown_beacon', BEACON, 1568, 'hh_alloywl', 'hh_horn', 'The Crown beacon',
                       notes='Web beacon 4 (lit_qbit 120054, the shield down).'))
    # Hornholt: V-L's kit (rows_hornholt.py) plus V-O's four parametric barracks and their roofless twins (H-80 d).
    for bid, centre, (along, depth), turn in HORNHOLT_BARRACKS:
        w, d = (along, depth) if turn in (0, 180) else (depth, along)
        nw = (centre[0] - w / 2, centre[1] - d / 2)
        wall = {0: 's', 90: 'w', 180: 'n', 270: 'e'}[turn]
        for twin in (False, True):
            part = {'id': 'barracks', 'at': [0, 0], 'size': [int(w * 512), int(d * 512)],
                    'wall_height': 512 if twin else 768, 'roof': 'none' if twin else 'gable',   # V-O2: whole tiles
                    'windows': 'none', 'title': 'Burnt barracks' if twin else 'Barracks of Hornholt',
                    'effects': [{'text': 'Burnt out.' if twin else 'The barracks are sealed with hardened resin.'}]}
            if not twin:
                part['roof_height'] = 384
            out.append(building(bid.split(':')[1] + ('_razed' if twin else ''), nw, [R(w), R(d)],
                                'Barracks of Hornholt', TX_HALL if not twin else
                                shell('hh_basblk', 'hh_basblk', 'hh_jawdoor', 'hh_basraw', 'hh_basblk'), [part],
                                **({'hidden': True} if twin else {})))
    # The Demon Gate (D11): the horn ring's doorway, pillars either side.
    to, door, facing, title = DUNGEONS['d11']
    out.append({'id': 'thing:lm_demon_gate', 'kind': 'doorway', 'at': [R(door[0]), R(door[1])], 'facing': 's',
                'width': 448, 'height': 640, 'depth': 768, 'hood': 256, 'title': title,
                'textures': {'wall': 'hh_chitpan', 'door': {'texture': 'hh_portal', 'fit': True, 'size': [256, 256]},
                             'top': 'hh_horn'},
                'into': {'map': to}, 'notes': 'D11: the Demon Gate.'})
    to, door, facing, title = DUNGEONS['d12']
    out.append(building('lm_forsaken_palace', (114, 29.5), [5, 5], title, TX_PALACE,
                        [{'id': 'keep', 'at': [0, 0], 'size': [2560, 2560], 'wall_height': 1152, 'roof': 'hip',
                          'roof_height': 1024, 'windows': 'none'},
                         round_part('tower_n', 2304, 256, 352, 2400, 'cone', 900, sides=8),
                         round_part('tower_s', 2304, 2304, 352, 2400, 'cone', 900, sides=8)],
                        door={'part': 'keep', 'wall': 'w'}, facing='w', into=to))
    to, door, facing, title = DUNGEONS['d13']
    out.append(building('lm_hive_ship', (101, 40.5), [6, 12.5], title, TX_CHITIN | {'roof': 'hh_skin'},
                        [{'id': 'hull', 'at': [0, 0], 'size': [3072, 6400], 'wall_height': 1024, 'roof': 'vault',
                          'windows': 'none'}],
                        door={'part': 'hull', 'wall': 's'}, facing='s', into=to, foundation=384))
    to, door, facing, title = DUNGEONS['d14']
    out.append(building('lm_brood_shaft', (116, 42), [4, 4], title, TX_FLESH,
                        [{'id': 'head', 'at': [0, 0], 'size': [2048, 2048], 'wall_height': 768, 'roof': 'cone',
                          'roof_height': 1400, 'windows': 'none'}],
                        door={'part': 'head', 'wall': 'w'}, facing='w', into=to,
                        condition={'qbit': 'ship_done'},
                        locked_text='The Descent is sealed. The hive-ship\'s reactor still lives.'))
    return out


_THINGS = None
VL_SNAPSHOT = HERE.parents[4] / 'output/hesper_hive/V-O/vl_glb'


# Look pass (2026-11-26): map 2's palette is in V-L's generators (landmarks/vlm.py MAP2_PALETTE); this helper
# stays for one-off checks only.


def remap_glb_materials(path, remap):
    """Rename a GLB's materials (and the names Studio reads them by) in place; the binary chunk is kept."""
    import struct
    data = Path(path).read_bytes()
    n = struct.unpack('<I', data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    changed = False
    for m in doc.get('materials', []):
        if m.get('name') in remap:
            m['name'] = remap[m['name']]
            changed = True
    if not changed:
        return False
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * ((4 - len(text) % 4) % 4)
    rest = data[20 + n:]
    out = data[:12] + struct.pack('<I', len(text)) + data[16:20] + text + rest
    out = out[:8] + struct.pack('<I', len(out)) + out[12:]
    Path(path).write_bytes(out)
    return True


def vl_snapshot(live):
    """V-L rebuilds its GLBs in place while other lanes build: the map takes a copy of each finished one (unchanged
    for 30 s), keeping the previous copy of one being written, so a build never meets a half-written or missing file.
    Copies are frozen once taken (a new model needs a rebake); VO_VL_REFRESH=1 python3 gen.py takes V-L's newer ones."""
    import shutil
    import time
    VL_SNAPSHOT.mkdir(parents=True, exist_ok=True)
    import os
    refresh = os.environ.get('VO_VL_REFRESH') == '1'
    for glb in Path(live).glob('*.glb'):
        target = VL_SNAPSHOT / glb.name
        if target.exists() and not refresh:
            continue        # frozen: a rebuild keeps the baked geometry (VO_VL_REFRESH=1 takes V-L's newer models)
        st = glb.stat()
        if time.time() - st.st_mtime < 30 or st.st_size == 0:
            continue
        if not target.exists() or target.stat().st_mtime != st.st_mtime or target.stat().st_size != st.st_size:
            shutil.copy2(glb, target)
    return VL_SNAPSHOT


def final_things():
    """Structures and placed decorations, with lane V-L's GLB landmarks swapped in (lanes/V-L.md "Contract with V-O");
    the razed twins start hidden."""
    global _THINGS
    if _THINGS is None:
        import hook as vl_landmarks
        import registry as vl_registry
        vl_registry.OUT = vl_snapshot(vl_registry.OUT)
        things = vl_landmarks.apply(structures() + placed_decorations(), base=str(HERE))
        for t in things:
            if t['id'].endswith('_razed') or t['id'] == 'thing:lm_demon_gate_dead':
                t['hidden'] = True
        for t in things:
            if t.get('kind') == 'model' and t.get('click'):
                names = glb_mesh_names(HERE / t['from']['glb'])
                kept = [c for c in t['click'] if c in names]
                if kept != t['click']:
                    print(f"{t['id']}: click {t['click']} -> {kept} (meshes of its GLB)")
                    t['click'] = kept or t['click'][:1]
        things += hook_things({t['id'] for t in things})
        _THINGS = things
    return _THINGS


def glb_mesh_names(path):
    """The node and mesh names of a GLB (what a model structure's `click` may name)."""
    import struct
    data = Path(path).read_bytes()
    n = struct.unpack('<I', data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    return {x.get('name') for x in doc.get('nodes', []) + doc.get('meshes', [])}


def hook_bodies(ids):
    """V-W's map hooks (Hesper.callMapHook -> the map event titled "hook:<name>", run in the map's own program; the
    argument in map var hh_hook_<name>). Each marks its run in map var hh_hook_<name>_ran for the route's checks."""
    crown = [f'HideThing("{i}")' for i in sorted(ids) if i.startswith('thing:crown_dome_')
             or i in ('thing:lm_crown_wall_south', 'thing:lm_crown_wall_west', 'thing:lm_crown_dome',
                      'thing:crown_shield_dome', 'thing:crown_curtain_s', 'thing:crown_curtain_w')]
    spire = ['local n = evt.GetMapVar("hh_hook_spire", 0)']
    for n in range(1, len(SPIRES) + 1):
        a, b = f'thing:lm_hh_spire_{n}', f'thing:lm_hh_spire_{n}_razed'
        if a in ids:
            spire.append(f'if n == {n} then HideThing("{a}")' + (f' ShowThing("{b}")' if b in ids else '') + ' end')
    raze = [f'HideThing("{i[:-6]}") ShowThing("{i}")' for i in sorted(ids)
            if i.endswith('_razed') and not i.startswith('thing:lm_hh_spire_') and i[:-6] in ids]
    raze += [f'ShowThing("{i}")' for i in sorted(ids) if i.endswith('_razed') and i[:-6] not in ids]
    if 'thing:lm_hh_vault_iris' in ids:
        raze.append('HideThing("thing:lm_hh_vault_iris")')
    out = {}
    for name, lines in (('crown', crown), ('spire', spire), ('raze', raze)):
        out[name] = '\n'.join(lines + [f'evt.SetMapVar("hh_hook_{name}_ran", evt.GetMapVar("hh_hook_{name}_ran", 0) + 1)'])
    return out


def hook_things(ids):
    """One hidden decoration per hook up on the east rim (no BModel, so the bake keeps): its click event is the hook
    (Studio titles a thing's event with its title)."""
    out = []
    for k, (name, lua) in enumerate(hook_bodies(ids).items()):
        out.append({'id': f'thing:map_hook_{name}', 'kind': 'decoration', 'at': [128.5, 40 + k],
                    'decoration': 'hh_beast_skull', 'title': f'hook:{name}', 'hidden': True, 'lua': lua,
                    'notes': f'V-W map hook "{name}" (hesper_crown.lua Hesper.callMapHook); hidden, never clicked.'})
    return out


def load_lua(ids):
    """The Demon Gate dies with D11 (d11_cleared 120041); the ship's reactor glow with D13 (120043)."""
    lines = []
    if 'thing:lm_demon_gate_vortex' in ids:
        lines.append('if IsQBitSet(QBit(120041)) then HideThing("thing:lm_demon_gate_vortex")'
                     + (' ShowThing("thing:lm_demon_gate_dead")' if 'thing:lm_demon_gate_dead' in ids else '') + ' end')
    if 'thing:lm_storm_spire_beam' in ids:
        lines.append('if IsQBitSet(QBit(120071)) then HideThing("thing:lm_storm_spire_beam") end')
    if 'thing:lm_hive_ship_glow' in ids:
        lines.append('if IsQBitSet(QBit(120043)) then HideThing("thing:lm_hive_ship_glow") end')
    return '\n'.join(lines) or 'return'


def pod_events():
    out = []
    for i, c in enumerate(PODS, 1):
        group = 100 + i
        out.append({'id': f'evt:hatch_{i}', 'trigger': 'timer', 'every': 40,
                    'condition': {'lua': f'not IsQBitSet(QBit({120130 + i})) and {lua_near(c, 2500)} '
                                         f'and evt.CheckMonstersKilled(1, {group}, 0, true)'},
                    'effects': [{'summon': {'slot': 1 if i % 2 else 2, 'at': [*cell_to_map(c), ground_z(c) + 32],
                                            'count': 2, 'group': group}}],
                    'notes': f'Shelf pod {i} hatches while it lives and the party is near.'})
    return out


def lua_near(cell, radius):
    x, y = cell_to_map(cell)
    return (f"(function() local px, py = evt.GetPartyPosition(); "
            f"return (px - {x}) ^ 2 + (py - {y}) ^ 2 < {radius * radius} end)()")


def events():
    ids = {t['id'] for t in final_things()}
    out = [{'id': 'evt:map2_state', 'trigger': 'load', 'lua': load_lua(ids),
            'notes': 'D11 and D13 cleared: the gate\'s vortex and the ship\'s glow (the Crown, spires and raze are the '
                     'hooks, run by the world\'s Lua on every load).'}]
    out.append({'id': 'evt:hornholt_muster', 'trigger': 'load', 'condition': {'qbit': 'crown'},
                'effects': [{'show_actors': G_GARRISON + i} for i in range(len(GARRISON))],
                'notes': 'The shield is down: Hornholt\'s garrison stands (Hesper.hornholtMuster says so too).'})
    out.append({'id': 'evt:crater_shot', 'trigger': 'load',
                'condition': {'lua': 'IsQBitSet(QBit(120060)) and evt.GetGlobalVar("hh_crater_shot", 0) == 0'},
                'lua': 'evt.SetGlobalVar("hh_crater_shot", 1)\nevt.PlayCinematic("crater_shot")',
                'notes': 'H-79: the one-time crater shot on the first landing after the cleansing; the once-flag is '
                         'a saved global, so a refill never replays it (H-93).'})
    out += pod_events()
    return out


def sketch():
    s = {'format': 0, 'grid': 512, 'map_cells': SIDE,
         'notes': 'Written by maps/vharakesh/gen.py (lane V-O). Cells 0..160, the party walks 23.5..136.5.'}
    s['wall_tiles'] = {name: [256, 256] for name in
                       ('hh_chitpan', 'hh_bone', 'hh_basblk', 'hh_basraw', 'hh_alloywl', 'hh_wariron', 'hh_fleshwl',
                        'hh_skin', 'hh_fleshfl', 'hh_chitfl', 'hh_alovgwl', 'hh_hullbur', 'hh_obsgilt', 'hh_spirevn',
                        'hh_glascl')}
    s['wall_tiles'].update({'hh_alloytr': [256, 64], 'hh_chitgir': [256, 64], 'hh_chitgdk': [256, 64], 'hh_horn': [128, 256]})
    s['frame'] = {'playable': [24, 24, 112, 112]}
    nodes = land_cached()
    s['heights'] = {
        'grid': {'step': 4, 'unit': 32, 'rows': [[int(nodes[4 * j + 2][4 * i + 2]) for i in range(SIDE // 4)]
                                                 for j in range(SIDE // 4)],
                 'notes': 'Spot heights from land(); the nodes below give the land exactly.'},
        'nodes': [{'at': [0, 0], 'rows': nodes.tolist(), 'notes': 'The whole map node by node, from gen.py land().'}],
    }
    s['tile_sets'] = {'water': 'lavtyl'}
    s['water'] = {
        'bodies': [{'id': 'lava:sea', 'kind': 'lake', 'level': LAVA, 'polygon': P(SEA)}]
        + [{'id': f'lava:gutter_{i + 1}', 'kind': 'lake', 'level': GUTTER_LEVELS[i], 'polygon': P(poly)}
           for i, poly in enumerate(GUTTERS)],
        'rivers': [{'id': 'lava:' + name, 'line': P(line), 'width_cells': width,
                    'level': level} for name, (line, width, level) in RIVER_SEGMENTS.items()],
    }
    s['roads'] = road_pieces()
    s['districts'] = [
        {'space': 'zone:shelf', 'polygon': [[0, 0], [SIDE, 0], [SIDE, SIDE], [0, SIDE]], 'rest': True},
        {'space': 'zone:gap_mouth', 'polygon': P([(25, 112), (44, 110), (44, 130), (25, 131)])},
        {'space': 'zone:terraces', 'polygon': P(GEYSER_FIELD)},
        {'space': 'zone:forge', 'polygon': P(FORGE_SHELF)},
        {'space': 'zone:wyrm', 'polygon': P(WYRM)},
        {'space': 'zone:ruins', 'polygon': P(RUINS)},
        {'space': 'zone:coast', 'polygon': P([(104, 88), (120, 88), (120, 118), (104, 118)])},
        {'space': 'zone:gun_ridges', 'polygon': P([(78, 79), (126, 79), (126, 86), (78, 86)])},
        {'space': 'zone:crown', 'polygon': [[round(C[0] + 23 * math.cos(a)), round(C[1] + 23 * math.sin(a))]
                                            for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]},
        {'space': 'zone:hornholt', 'polygon': P([(84, 54), (120, 54), (120, 70), (104, 72), (86, 70)])},
        {'space': 'zone:crater', 'polygon': [[round(CRATER[0] + 8 * math.cos(a)), round(CRATER[1] + 8 * math.sin(a))]
                                             for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]},
        {'space': 'zone:demon_gate', 'polygon': P([(85, 38), (94, 38), (94, 46), (85, 46)])},
        {'space': 'zone:palace', 'polygon': P(PALACE_LEDGE)},
    ]
    points = [{'id': 'entrance:gap_mouth', 'at': list(ARRIVAL), 'facing': 'e'}]
    for code, (to, door, facing, title) in DUNGEONS.items():
        points.append({'id': f'entrance:{code}', 'at': list(arrival_cell(code)), 'facing': facing})
    _, junctions = link_ends()
    for j, at in list(junctions.items()) + list(road_layout()[1].items()):
        points.append({'id': j, 'at': [round(at[0]), round(at[1])]})
    points += [{'id': f'landmark:{k}', 'at': [round(at[0]), round(at[1])]} for k, _, _, at in LANDMARKS]
    s['points'] = points
    s['ground'] = [
        {'material': 'grass', 'polygon': P([(27, 24), (72, 24), (72, 86), (124, 86), (120, 108), (112, 132),
                                             (27, 134)]), 'notes': 'Sulphur crust over the Shelf (V-T grastyl).'},
        {'material': 'rctyl', 'polygon': P(RUINS), 'notes': 'Buried Ancient hull plates (V-T rctyl).'},
    ]
    s['areas'] = areas()
    s['scatter'] = scatter()
    s['structures'] = final_things()
    s['actors'] = actors()
    s['events'] = events()
    s['sounds'] = sounds()
    return s


def sounds():
    """Lane V-AU's beds (lanes/V-AU.md): the geyser field, the lava falls where the Shelf's rivers step and pour off
    the Sulphur Scarp, the forge's runoff head. The storm bed is the world's ambience (world.yml)."""
    land_cached()
    out = [{'id': 'sound:geysers', 'at': [62, 72], 'sound': 'hesper/hh_amb_geyser', 'radius': 4800, 'inner_radius': 2400,
            'volume': 0.8}]
    falls = [(44.5, 66), (60, 133), (63, 124)]
    for name, (line, width, level) in RIVER_SEGMENTS.items():
        if name.startswith(('runoff', 'shelf')):
            falls.append(line[0])
    seen = []
    for at in falls:
        if any(dist(at, q) < 4 for q in seen):
            continue
        seen.append(at)
        out.append({'id': f'sound:lavafall_{len(seen)}', 'at': [R(at[0]), R(at[1])], 'sound': 'hesper/hh_amb_lavafall',
                    'radius': 3600, 'inner_radius': 1200, 'volume': 0.75})
    return out


def cinematics():
    """H-79's crater shot: about 8 s from the dead Hive-Ship up to the clearing sky, once, on the first load with the
    planet cleansed (120060). Written beside the installed map (world/maps, packaged by build.py)."""
    sx, sy = cell_to_map((104, 60))
    tx, ty = cell_to_map(CRATER)
    ux, uy = cell_to_map((104, 26))
    gz = ground_z((104, 60))
    # A keyed shot carries `fov` in each key (the loader rejects it on the shot: "'fov' belongs in each of its keys").
    shot = {'duration': 8.0, 'easing': 'smooth',
            'keys': [{'at': 0, 'position': [sx, sy, gz + 260], 'look_at': [tx, ty, 1500], 'fov': 70},
                     {'at': 4.5, 'position': [sx, sy - 600, gz + 900], 'look_at': [tx, ty, 2600], 'fov': 70},
                     {'at': 8.0, 'position': [sx, sy - 900, gz + 1500], 'look_at': [ux, uy, 9000], 'fov': 70}]}
    return {'format_version': 1, 'kind': 'openyamm_cinematics',
            'source': 'maps/vharakesh/gen.py (lane V-O), DECISIONS H-79',
            'cinematics': {'crater_shot': {'skippable': True, 'shots': [shot, {'duration': 0.4, 'party': True}],
                                           'cues': [{'at': 0, 'fade': 'in', 'seconds': 0.8},
                                                    {'at': 0.2, 'sound': 'hesper/hh_crater_shot.wav'},
                                                    {'at': 7.6, 'fade': 'out', 'seconds': 0.4}]}}}


def areas():
    out = []
    for pop, _zone, slot, _purpose, circles in POPULATIONS:
        for at, r, count in circles:
            out.append({'id': pop, 'kind': 'encounter', 'slot': slot, 'count': count,
                        'circle': {'at': [int(round(at[0])), int(round(at[1]))], 'r': r}})
    for at, r, count, zone in ITEM_AREAS:
        out.append({'id': zone, 'kind': 'items', 'count': count, 'level': 6,
                    'circle': {'at': [int(round(at[0])), int(round(at[1]))], 'r': r}})
    out.append({'id': 'zone:gap_mouth', 'kind': 'keep_clear', 'polygon': P([(25, 112), (44, 110), (44, 130), (25, 131)]),
                'notes': 'The kind arrival: no refilling spawns at the Gap mouth.'})
    return out


def atmosphere():
    # view_distance: the Crown must read on the horizon from the Gap mouth (l01, about 100 cells away).
    return {'format': 0, 'sky': 'hh_cinder', 'ash': 100, 'fog_tint': [72, 24, 14], 'view_distance': 1.4}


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
    cine = HERE.parents[1] / 'world/maps/hh_vharakesh.cinematics.yml'
    cine.parent.mkdir(exist_ok=True)
    cine.write_text('# Written by maps/vharakesh/gen.py (lane V-O); do not edit.\n'
                    + yaml.safe_dump(cinematics(), sort_keys=False))
    (HERE / 'heights.json').write_text(json.dumps({'unit': 32, 'nodes': land_cached().tolist()}))
    print('wrote project.yml plan.yml sketch.yml atmosphere.yml heights.json; garrison', GARRISON_TOTAL)
