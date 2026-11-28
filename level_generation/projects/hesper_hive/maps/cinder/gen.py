#!/usr/bin/env python3
"""Cinder Reach (hh_cinder.odm): writes project.yml, plan.yml, sketch.yml and atmosphere.yml of this Studio project.

Lane O of the Hesper hive slice 1. This script is the source: never edit the YAML it writes by hand.
Cells [x, y]: x east, y south, 512 map units each; the playable square is 19..109 on both axes.
Heights are map units over sea level. Lava at 416 runs between broken basalt shelves, below the Gate Mesa at 2016.

Run: python3 gen.py   (then oymap fmt / validate / record; see NOTES.md "Build").
"""

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
# Ground heights of the built map (cells -> map units), written by tools/heights.py from the last build; used to place
# the scripted summons (meteor sites, vents) on the land.
HEIGHTS = HERE / 'heights.json'


def ground_z(cell):
    """The built land's height at a cell (map units), or the design's base height before the first build."""
    if HEIGHTS.exists():
        data = json.loads(HEIGHTS.read_text())
        x, y = cell
        i, j = min(math.floor(x), 126), min(math.floor(y), 126)
        u, v = x-i, y-j
        n = data['heights']
        nw, ne, sw, se = n[j][i], n[j][i+1], n[j+1][i], n[j+1][i+1]
        return round(nw + u*(ne-nw) + v*(se-ne) if u >= v else nw + v*(sw-nw) + u*(se-sw))
    return int(base_height(*cell))


def cell_to_map(cell):
    """Cells to map units: x east, y north (the ODM's y runs north), the map's middle at 0."""
    return int((cell[0] - 64) * 512), int((64 - cell[1]) * 512)

LAVA = 416
CRACK_FLOOR = 320
MESA_TOP = 2016

# Lane T's face textures (art/textures/specs.yml names; art/textures/INDEX.md when published).
def shell(wall, roof, door, trim, window):
    return dict(wall=wall, roof=roof, door={'texture': door, 'fit': True, 'size': [256, 256]},
                trim=trim, ridge=trim, post_left=trim, post_right=trim,
                window=window)


def entrance_bays(wall_width, door_width):
    # The original click and return positions sit half a legacy bay west of the middle.
    left = (wall_width - door_width) // 2 - 64
    right = wall_width - left - door_width

    def wall(span):
        full, end = divmod(span, 256)
        return [['wall', 256] for _ in range(full)] + ([['wall', end]] if end else [])

    return {'s': wall(left) + [['door', door_width]] + wall(right)}


TX_BASALT = shell('hh_basblk', 'hh_basraw', 'hh_jawdoor', 'hh_basraw', 'hh_basblk')
TX_CHITIN = shell('hh_chitpan', 'hh_chitgir', 'hh_jawdoor', 'hh_bone', 'hh_chitpan')
TX_ALLOY = shell('hh_alloywl', 'hh_alloywl', 'hh_hatch', 'hh_alloytr', 'hh_alloywl')

# ---------------------------------------------------------------------------------------------------------------
# Fissures follow the breaks between shelves. The two principal crossings still carry the old road.
F1 = (76, 46)
LAVA_EAST = [(127, 39), (116, 39), (108, 39), (100, 41), (92, 43), (84, 44), F1]
LAVA_WEST = [F1, (68, 45), (60, 44), (53, 45), (48, 47), (43, 48), (38, 48)]
LAVA_SOUTH = [F1, (74, 52), (72, 59), (72, 66), (72, 68), (72, 69), (71, 70), (70, 71), (70, 74), (71, 80),
              (72, 88), (70, 96), (69, 104), (68, 112),
              (68, 127)]
FISSURES = {
    'east': (LAVA_EAST, 3), 'west': (LAVA_WEST, 2), 'south': (LAVA_SOUTH, 2),
    'crucible_spur': ([(54, 45), (56, 46), (57, 48), (56, 50), (56, 52), (54, 55)], 2),
    'north_scar': ([(74, 52), (71, 53), (68, 52), (65, 54), (63, 54),
                    (61, 53), (58, 55), (55, 55)], 2),
    'ramp_spur': ([(72, 62), (74, 62), (75, 62)], 2),
    'overlook': ([(85, 61), (83, 61), (82, 60), (81, 59), (81, 58), (83, 56)], 2),
    'crater_scar': ([(72, 64), (70, 62), (68, 63), (66, 63)], 2),
    'southern_scar': ([(70, 75), (67, 74), (64, 76), (61, 75),
                       (59, 77), (56, 78)], 2),
    'glassfall_spur': ([(67, 74), (66, 77), (63, 79), (60, 80)], 2),
    'strike_spur': ([(71, 82), (74, 83), (77, 82), (79, 83)], 2),
    'glassfall_scar': ([(71, 82), (68, 83), (65, 83), (62, 85), (59, 85),
                        (56, 87), (53, 87), (49, 87), (46, 86), (44, 88), (42, 88), (40, 89)], 2),
    # A new tongue surfaces on the far side of the solid causeway through the forest.
    'glass_flame': ([(35, 85), (34, 87), (34, 89), (33, 91), (33, 93), (31, 94)], 2),
}

# The finer cracks continue over the cooled plain and onto the lip beside the gate. They are paint, safe to cross.
EMBER_SEAMS = [
    [(89.1, 64.5), (87.6, 65.0), (87.1, 64.6), (86.2, 65.0), (85.4, 64.6), (83.8, 65.4), (82.8, 65.1)],
    [(81.3, 65.7), (80.7, 65.1), (80, 65.4), (79.5, 64.8), (78.4, 64.6), (77.8, 63.5), (75.4, 62.5)],
    [(66.0, 62.5), (64.6, 61.1), (62.3, 61.5), (60.5, 59.6), (58.6, 59.8)],
    [(58, 53.8), (55.7, 55.3), (54.1, 55.1), (52.5, 57.4), (50, 58), (48.4, 59.9)],
    [(55.6, 77.4), (53.8, 75), (51.3, 75.3), (49.8, 72.9), (47.5, 72.7), (45.6, 70)],
    [(50.7, 68.9), (49.3, 67.5), (47.9, 67.8), (47, 66.3), (44.8, 66.7), (42.1, 64.6)],
    [(52.6, 87.3), (51.4, 90), (48.8, 90.7), (47.2, 93), (45, 91.9), (43.2, 93.6)],
    [(35, 86), (36.3, 84.8), (36.5, 83.7), (37.8, 83.3), (38.4, 81.5)],
    [(34, 89), (35.9, 90), (36.1, 91.6), (38, 92.3), (39.5, 94.5)],
    [(92, 43.4), (92.7, 45.4), (95.2, 45.8), (96.8, 48.2), (99.6, 48.2)],
    [(71.8, 46), (70.8, 43.6), (68.9, 42.9), (69.1, 40.7), (67, 39.4), (66.8, 37)],
    [(53, 44.8), (51.5, 42.5), (49.8, 43), (48.7, 40.7), (45.9, 40.1), (44.2, 37.5)],
    [(36.1, 23.8), (35.3, 25.6), (36, 26.8), (35.3, 28.6), (36, 30), (34.6, 31.2),
     (34.8, 32.3), (33.3, 33.2), (33.4, 34.8), (31.8, 35.9)],
    [(39.3, 24.9), (38.2, 25.7), (38.8, 27.0), (37.5, 28), (38.1, 30.2), (39.1, 31.8), (38.1, 32.9)],
]

# Basalt beds tilted and broken by the eruption. Each upper surface is traversable; its exposed scarp is short.
# Heights in map units; the last number is the width in cells of its scree apron.
SHELVES = [
    ('Crucible shoulder', [(34, 46), (43, 43), (49, 44), (49, 47), (44, 48), (40, 50), (35, 50)], 1152, 1),
    ('Northern bench', [(45, 34), (54, 31), (55, 34), (62, 36), (61, 39), (55, 38), (51, 41), (46, 39)], 1344, 1),
    ('Cinder table', [(54, 48), (60, 47), (65, 48), (69, 49), (67, 52), (64, 53), (61, 51), (56, 52)], 1088, 1),
    ('Crater tongue', [(63, 59), (66, 59), (68, 61), (66, 62), (63, 61)], 960, 0),
    ('Split west shelf', [(51, 66), (55, 67), (59, 70), (56, 71), (52, 69), (49, 70)], 1120, 1),
    ('Glassfall shelf', [(37, 68), (44, 69), (46, 71), (42, 75), (36, 78), (30, 77), (31, 73)], 1248, 1),
    ('Arch scarp', [(62, 73), (65, 71), (68, 71), (70, 72), (67, 73), (64, 73)], 928, 0),
    ('Black hearth', [(50, 79), (55, 80), (59, 79), (59, 81), (63, 82), (60, 84), (53, 82)], 1120, 1),
    ('South tables', [(73, 77), (77, 76), (82, 78), (85, 82), (81, 85), (78, 82), (74, 81)], 1248, 1),
    ('Strike headland', [(86, 76), (94, 72), (102, 76), (101, 82), (96, 80), (92, 83), (87, 81)], 1440, 1),
    ('East ledge', [(86, 52), (92, 51), (96, 53), (100, 53), (100, 57), (94, 56), (89, 55)], 1184, 1),
    ('Outer crag', [(59, 91), (63, 88), (67, 89), (68, 94), (64, 93), (62, 97), (58, 96)], 1088, 1),
]

# ---------------------------------------------------------------------------------------------------------------
# Landmarks (cell coordinates)
MESA = [(79, 66), (80, 64), (81, 64), (82, 65), (85, 65),
        (88, 64), (90, 64), (90, 62), (91, 61), (92, 59),
        (94, 61), (94, 70), (89, 74), (82, 74), (79, 68)]
GATE = (89, 65)                 # the Ancient gate ring on the mesa's east side
ARRIVAL = (87, 65)
CRATER = (58, 63)               # the Fallen Pod
CRATER_R = 6
HALL = (64.5, 26.5)            # NW corner of the ziggurat's plot (7 x 7 cells)
HALL_SIZE = 7
DERELICT = (31, 31)            # the hull's middle on the ridge
DERELICT_DOOR = (31.846, 31.213)   # where the party stands at the breach (from the built map)
COMPOUND = [(31, 51), (31, 64), (49, 64), (49, 51)]  # palisade: west, south, east sides (lava on the north)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def seg_dist(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def line_dist(p, line):
    return min(seg_dist(p, line[i], line[i + 1]) for i in range(len(line) - 1))


def inside(p, poly):
    x, y = p
    n = len(poly)
    c = False
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def base_height(x, y):
    """The gentle fall of the ash basin between the explicit stepped shelves and their cuts."""
    h = 864 + 2.0 * (65 - y) + 1.7 * (70 - x)
    h += 240 * max(0.0, (44 - y) / 23.0)
    if inside((x, y), [(18, 70), (52, 70), (56, 110), (18, 110)]):
        h -= 96
    # the compound's shelf and the crater's apron are kept gentle
    if inside((x, y), [(30, 50), (50, 50), (50, 65), (30, 65)]):
        h = 1184
    d = dist((x, y), CRATER)
    if d < CRATER_R + 4:
        h = 1056 + (h - 1056) * max(0.0, (d - CRATER_R) / 4.0)
    return h


def height_grid():
    rows = []
    for j in range(32):
        row = []
        for i in range(32):
            x, y = 4 * i + 2, 4 * j + 2
            row.append(int(round(base_height(x, y) / 32)))
        rows.append(row)
    return rows


def ring(center, r, n=12):
    return [[round(center[0] + r * math.cos(2 * math.pi * k / n), 1), round(center[1] + r * math.sin(2 * math.pi * k / n), 1)]
            for k in range(n)]


def P(pts):
    return [[float(x) if isinstance(x, float) and not x.is_integer() else int(x) for x in p] for p in pts]


# ---------------------------------------------------------------------------------------------------------------
# Monsters (lane W's world/source/monsters.yml): spawn slots 1 HH Kreegan, 2 HH Hound, 3 HH Cinderling; placed rows by
# name. Group numbers are this map's own and the contract with lane W's Directive Lua (lanes/O.md Interfaces).
G_MESA = 1         # Beachhead: the Kreegan picket on the Gate Mesa (HesperData.beachhead_group)
G_PODS = 21        # the ten spawn pods: one group each, 21..30 (lane W counts them by monster row 10070..10079)
G_ASHJAW = 31      # Marked: Ashjaw (hidden by day)
G_KITES = 40       # Ashkite flocks over Glassfall

# Encounter areas: (population, zone, slot, purpose, [(cell, radius, markers)...]). Slot 1 Kreegan 2-4 a marker,
# slot 2 Hounds 3-5, slot 3 Cinderlings 5-10 (lane W maps.yml).
POPULATIONS = [
    ('pop:crater_squads', 'zone:fallen_pod', 1, 'Kreegan squads round the crater rim, guarding the pod.',
     [((54, 57), 1.5, 2), ((63, 60), 1.5, 1), ((60, 68.5), 1.5, 1)]),
    ('pop:compound_guard', 'zone:compound', 1, 'The compound garrison in the yard.',
     [((40, 58), 2, 2), ((45, 60), 1.5, 1)]),
    ('pop:kennel_pack', 'zone:compound', 2, 'Hounds loose in the kennel yard.', [((35, 61), 2, 2)]),
    ('pop:crucible_swarm', 'zone:compound', 3, 'Cinderlings round the crucible and its lava pool.',
     [((46, 52.5), 1.5, 1), ((40, 50), 1.5, 1)]),
    ('pop:hall_guard', 'zone:hall', 1, "The Hall of Sins' court and the foot of its stair.",
     [((66, 37), 1.5, 2), ((73, 35), 1.5, 1), ((62, 30), 1.5, 1)]),
    ('pop:derelict_squad', 'zone:derelict_ridge', 1, 'Kreegan stripping the hull.',
     [((34, 37), 1.5, 2), ((40, 33), 1.5, 1)]),
    ('pop:strike_squads', 'zone:meteor_field', 1, 'Squads out of the old drop pods.',
     [((86, 86), 2, 2), ((98, 96), 2, 2), ((82, 100), 2, 1)]),
    ('pop:gap_watch', 'zone:east_pass', 1, 'A watch where the east road meets the lava.', [((99, 49), 1.5, 2)]),
    ('pop:pass_watch', 'zone:north_pass', 1, 'A watch below the creep wall.', [((58, 26), 1.5, 2)]),
    ('pop:hounds_west', 'zone:reach', 2, 'A pack working the crater road.', [((57, 75), 2.5, 2)]),
    ('pop:hounds_north', 'zone:reach', 2, 'A pack on the north road below the bridge.', [((76, 57), 2, 2)]),
    ('pop:hounds_east', 'zone:reach', 2, 'A pack on the east road.', [((91, 52.5), 2.5, 2)]),
    ('pop:hounds_glass', 'zone:glassfall', 2, 'A pack on the Glassfall path.', [((42, 78), 2, 2)]),
    ('pop:hounds_ridge', 'zone:reach', 2, 'A pack on the ridge path.', [((50, 35), 2, 2)]),
    ('pop:cracks_south', 'zone:reach', 3, 'Cinderlings along the south crack.', [((69, 84), 1.5, 1), ((75, 94), 1.5, 1)]),
    ('pop:cracks_west', 'zone:reach', 3, 'Cinderlings along the crucible crack.', [((58, 41.5), 1.5, 1)]),
]

# Items lying about (loose loot of treasure level 6): (cell, radius, count).
ITEM_AREAS = [((36, 32.5), 1.5, 2, 'zone:derelict_ridge'), ((90, 98), 2, 2, 'zone:meteor_field'),
              ((47, 96), 2, 1, 'zone:glassfall'), ((60, 23), 1, 1, 'zone:north_pass')]

# The ten spawn pods (lane M's hh_spawn_pod as lane W's stationary monster row).
PODS = [(55, 59.5), (61.5, 66), (37, 62), (30, 88), (44, 99), (27, 41), (75, 31), (95, 55.5), (56, 28.5), (90, 95)]

# Spoils Cages (treasure level 6) in the field.
CHESTS = [((36.75, 34.75), 'zone:derelict_ridge'), ((40, 61.5), 'zone:compound'), ((57, 64.5), 'zone:fallen_pod'),
          ((33, 97), 'zone:glassfall'), ((69.5, 36.5), 'zone:hall'), ((99, 101), 'zone:meteor_field'),
          ((101, 48.5), 'zone:east_pass'), ((62.75, 26.5), 'zone:north_pass')]

# Meteor drop sites (open ash near routes) and imp vents (on the cracks' banks).
METEOR_SITES = [(64, 80), (84, 82), (96, 92), (86, 101), (50, 81), (90, 52), (62, 52), (26, 60), (44, 36), (100, 64)]
VENTS = [(62.5, 48.5), (52.5, 48.5), (69.5, 56.5), (75.5, 77.5), (68.5, 89.5), (90.5, 46.5)]
GAP_BOWL = (100.875, 46.125)


def nest_beds():
    # A spawning pod can rotate its 213-unit footprint toward the party. A vent's spent shell is 38 units high.
    beds = []
    for positions, levels, radius in [(PODS, [1312, 1312, 1184, 960, 1184, 1504, 1504, 1024, 1344, 960], 213),
                                      (VENTS, [1120, 1248, 1088, 1120, 1088, 1088], 165)]:
        for (x, y), level in zip(positions, levels):
            left, north = math.floor(x - radius/512), math.floor(y - radius/512)
            width, height = math.ceil(x + radius/512) - left + 1, math.ceil(y + radius/512) - north + 1
            beds.append({'at': [left, north], 'rows': [[level//32] * width for _ in range(height)]})
    # Grade the uphill shoulders of these four nests so the rounded terrain also supports their outer shells.
    for level, shoulders in [(1312, [(55, 58), (53, 59), (53, 60), (63, 66), (62, 68), (61, 68)]),
                             (1504, [(27, 39), (26, 39), (25, 41), (25, 40)]),
                             (1024, [(95, 54), (97, 55), (93, 55), (97, 56)])]:
        beds.extend({'at': [x, y], 'rows': [[level//32]]} for x, y in shoulders)
    return beds


def basalt_grades():
    # Each line is a short cross-section in world units, in the native 32-unit vertical steps.
    # On the north overlook separate plates descend at different angles from the gate terrace.
    rows = [(87, 62, [960, 1088, 1312, 1792]),
            (86, 63, [800, 1056, 1408, 1472, 2016]),
            (82, 64, [1344, 1120, 1216, 1088, 1472, 1632]),
            (81, 65, [1888, 1760, 1792, 1920, 1824, 1920]),
            # A low sloping shoulder beside the actual liquid, facing the stone arch from downstream.
            (73, 70, [480, 640, 832]), (73, 71, [480, 576, 736]),
            (72, 72, [448, 512, 608, 736]), (72, 73, [480, 544, 672, 800]),
            # Extend the downhill shoulder of Derelict Ridge so the cage sits above the ash.
            (38, 35, [1664]), (36, 36, [1536, 1664]),
            # A shallow landing along the crater rim keeps ash below the Fallen Pod cache's inner floor.
            (56, 64, [928, 928, 928]), (57, 65, [960])]
    return [{'at': [x, y], 'rows': [[value//32 for value in values]]} for x, y, values in rows]

# ---------------------------------------------------------------------------------------------------------------
def project():
    registry = yaml.safe_load((HERE.parents[1] / 'world/source/maps.yml').read_text())
    cinder = next(row for row in registry['maps'] if row['key'] == 'cinder')
    defaults = registry['defaults']
    return {
        'format': 0,
        'id': 'hh_cinder',
        'name': 'Cinder Reach',
        'world': 'hesper',
        'kind': 'outdoor',
        'profile': 'odm',
        'map_code': 'O1',
        'units': {'plan_grid': 512},
        'extent': {'terrain_cells': 128},
        'map_stats': {
            'id': cinder['id'],
            'continent': registry['continent']['id'],
            'encounter_chance': defaults['encounter_chance'],
            'treasure_level': defaults['treasure_level'],
            'trap_dice': defaults['trap'],
            'perception_difficulty': defaults['perception'],
            'lock_difficulty': defaults['lock'],
            'refill_days': cinder.get('refill_days', defaults['refill_days']),
            'music': cinder['music'],
            'environment': defaults['environment']['odm'].lower(),
            'slots': [{'monster': row['family'], 'tier': row['tier'], 'per_marker': row['count'],
                       'weight': row['weight']} for row in cinder['slots']],
        },
        'neighbours': [
            {'id': 'door:d01', 'to': 'hh_d01.blv', 'kind': 'door',
             'arrival_hint': 'Inside the crucible chimney, at the top of the warren.',
             'notes': 'D01 Imp Crucible (lane D).'},
            {'id': 'door:d02', 'to': 'hh_d02.blv', 'kind': 'door',
             'arrival_hint': 'Inside the kennel hall doors.', 'notes': 'D02 The Kennels (lane D).'},
            {'id': 'door:d03', 'to': 'hh_d03.blv', 'kind': 'door',
             'arrival_hint': "In the breach of the hull's flank.", 'notes': 'D03 The Derelict (lane D).'},
            {'id': 'door:d05', 'to': 'hh_d05.blv', 'kind': 'door',
             'arrival_hint': "Inside the ziggurat's south door, at the foot of the nave.",
             'notes': 'D05 Hall of Sins, Ward I (lane D).'},
        ],
        'qbits': {
            'ward1_broken': 120005,
        },
        'rules': {
            'respawn': 'entrance:gate_mesa',
            'town_portal_anchor': 'entrance:gate_mesa',
        },
        'notes': ('Cinder Reach, the landing region of Hesper (concept 2026-11-23, Region I). Lane O of the hive slice 1. '
                  'Map settings and spawn slots come from world/source/maps.yml.'),
    }


def plan():
    spaces = [
        {'id': 'zone:reach', 'name': 'Cinder Reach', 'kind': 'wild',
         'purpose': 'Charcoal cinders between basalt shelves, cut by lava fissures.'},
        {'id': 'zone:gate_mesa', 'name': 'Gate Mesa', 'kind': 'zone', 'part_of': 'zone:reach', 'floor': MESA_TOP,
         'purpose': 'The arrival: the Ancient gate ring on a basalt table. A Kreegan picket holds the ramp head '
                    '(Beachhead: kill them all).'},
        {'id': 'zone:fallen_pod', 'name': 'The Fallen Pod', 'kind': 'zone', 'part_of': 'zone:reach',
         'purpose': 'A meteor crater with a hive pod cracked open in it, glowing inside; two spawn pods.'},
        {'id': 'zone:compound', 'name': 'The Kennel Compound', 'kind': 'zone', 'part_of': 'zone:reach',
         'purpose': 'Kennels and the crucible chimney under one long horn palisade; doors to D01 and D02.'},
        {'id': 'zone:derelict_ridge', 'name': 'The Derelict Ridge', 'kind': 'zone', 'part_of': 'zone:reach',
         'purpose': "An Ancient ship's hull broken across a ridge; the breach leads into D03."},
        {'id': 'zone:hall', 'name': 'Hall of Sins', 'kind': 'zone', 'part_of': 'zone:reach',
         'purpose': 'A stepped basalt ziggurat with a red beam rising from it (Ward I); its door leads into D05.'},
        {'id': 'zone:glassfall', 'name': 'Glassfall', 'kind': 'zone', 'part_of': 'zone:reach',
         'purpose': 'The petrified forest of black glass spires; Ashkites over it.'},
        {'id': 'zone:meteor_field', 'name': 'The Strike Field', 'kind': 'zone', 'part_of': 'zone:reach',
         'purpose': 'South of the mesa: old drop-pod craters in the ash, a spawn pod and its squad.'},
        {'id': 'zone:north_pass', 'name': 'Creepmire Pass', 'kind': 'zone', 'part_of': 'zone:reach',
         'purpose': 'The canyon north to the Creepmire, sealed by a wall of living creep (closed in slice 1).'},
        {'id': 'zone:east_pass', 'name': 'Brimstone Gap', 'kind': 'zone', 'part_of': 'zone:reach',
         'purpose': 'The gap east to the Brimstone Shelf, flooded by the lava that pours through it (closed).'},
        {'id': 'lava:east', 'name': 'Lava from the Brimstone Gap', 'kind': 'water'},
        {'id': 'lava:west', 'name': 'The crucible crack', 'kind': 'water'},
        {'id': 'lava:south', 'name': 'The south crack', 'kind': 'water'},
        {'id': 'lava:gap', 'name': 'The lava lake in the Brimstone Gap', 'kind': 'water'},
        {'id': 'lava:south_edge', 'name': 'The lava below the south rim', 'kind': 'water'},
        {'id': 'junction:mesa_foot', 'name': 'Mesa foot', 'kind': 'junction', 'part_of': 'zone:reach'},
        {'id': 'junction:crater_south', 'name': 'Crater fork', 'kind': 'junction', 'part_of': 'zone:reach'},
        {'id': 'junction:east_fork', 'name': 'East fork', 'kind': 'junction', 'part_of': 'zone:reach'},
        {'id': 'junction:bridge_north', 'name': 'Rib bridge, north head', 'kind': 'junction', 'part_of': 'zone:reach'},
        {'id': 'junction:bridge_south', 'name': 'Rib bridge, south head', 'kind': 'junction', 'part_of': 'zone:reach'},
        {'id': 'junction:arch_east', 'name': 'Arch, east head', 'kind': 'junction', 'part_of': 'zone:reach'},
        {'id': 'junction:arch_west', 'name': 'Arch, west head', 'kind': 'junction', 'part_of': 'zone:reach'},
        {'id': 'junction:hall_court', 'name': 'Hall court', 'kind': 'junction', 'part_of': 'zone:hall'},
        {'id': 'junction:compound_gate', 'name': 'Compound gate', 'kind': 'junction', 'part_of': 'zone:compound'},
        {'id': 'junction:compound_north', 'name': 'Compound, north gap', 'kind': 'junction', 'part_of': 'zone:compound'},
        {'id': 'junction:glass_fork', 'name': 'Glassfall fork', 'kind': 'junction', 'part_of': 'zone:reach'},
        {'id': 'edge:north_end', 'name': 'North edge', 'kind': 'road', 'part_of': 'zone:north_pass',
         'purpose': 'Where the pass road runs on to the Creepmire beyond the creep wall.'},
        {'id': 'edge:east_end', 'name': 'East end', 'kind': 'road', 'part_of': 'zone:east_pass',
         'purpose': 'Where the east road meets the lava in the Brimstone Gap.'},
    ]
    by_id = {sp['id']: sp for sp in spaces}
    for name in FISSURES:
        if 'lava:' + name not in by_id:
            spaces.append({'id': 'lava:' + name, 'name': name.replace('_', ' ').title(), 'kind': 'water'})
    for pop, zone, slot, purpose, circles in POPULATIONS:
        by_id[zone].setdefault('population', []).append(
            {'id': pop, 'slot': slot, 'groups': sum(c[2] for c in circles), 'notes': purpose})
    links = [
        {'id': 'link:mesa_ramp', 'from': 'zone:gate_mesa', 'to': 'junction:mesa_foot', 'kind': 'ramp'},
        {'id': 'link:west_road', 'from': 'junction:mesa_foot', 'to': 'junction:arch_east', 'kind': 'road'},
        {'id': 'link:rock_arch', 'from': 'junction:arch_east', 'to': 'junction:arch_west', 'kind': 'bridge',
         'crosses': ['lava:south'], 'purpose': 'The natural rock arch over the south crack.'},
        {'id': 'link:crater_road', 'from': 'junction:arch_west', 'to': 'junction:crater_south', 'kind': 'road'},
        {'id': 'link:compound_road', 'from': 'junction:crater_south', 'to': 'junction:glass_fork', 'kind': 'road'},
        {'id': 'link:compound_lane', 'from': 'junction:glass_fork', 'to': 'junction:compound_gate', 'kind': 'road'},
        {'id': 'link:glass_path', 'from': 'junction:glass_fork', 'to': 'zone:glassfall', 'kind': 'path'},
        {'id': 'link:north_road', 'from': 'junction:mesa_foot', 'to': 'junction:east_fork', 'kind': 'road'},
        {'id': 'link:bridge_road', 'from': 'junction:east_fork', 'to': 'junction:bridge_south', 'kind': 'road'},
        {'id': 'link:rib_bridge', 'from': 'junction:bridge_south', 'to': 'junction:bridge_north', 'kind': 'bridge',
         'crosses': ['lava:east'], 'purpose': 'A Kreegan bridge of ribs over the lava.'},
        {'id': 'link:hall_road', 'from': 'junction:bridge_north', 'to': 'junction:hall_court', 'kind': 'road'},
        {'id': 'link:pass_road', 'from': 'junction:hall_court', 'to': 'edge:north_end', 'kind': 'road'},
        {'id': 'link:east_road', 'from': 'junction:east_fork', 'to': 'edge:east_end', 'kind': 'road'},
        {'id': 'link:yard', 'from': 'junction:compound_gate', 'to': 'junction:compound_north', 'kind': 'open',
         'purpose': 'Across the compound yard to the gap between the palisade and the crack.'},
        {'id': 'link:derelict_path', 'from': 'junction:compound_north', 'to': 'zone:derelict_ridge', 'kind': 'path'},
        {'id': 'link:ridge_path', 'from': 'zone:derelict_ridge', 'to': 'junction:hall_court', 'kind': 'path'},
    ]
    entrances = [
        {'id': 'entrance:gate_mesa', 'space': 'zone:gate_mesa', 'kind': 'arrival', 'facing': 'w',
         'how': 'Out of the Ancient gate ring, facing the ramp and the reach below.'},
        {'id': 'entrance:d01', 'space': 'zone:compound', 'kind': 'both', 'neighbour': 'door:d01', 'facing': 's',
         'how': "The furnace mouth at the crucible chimney's foot."},
        {'id': 'entrance:d02', 'space': 'zone:compound', 'kind': 'both', 'neighbour': 'door:d02', 'facing': 's',
         'how': 'The jaw doors of the kennel hall.'},
        {'id': 'entrance:d03', 'space': 'zone:derelict_ridge', 'kind': 'both', 'neighbour': 'door:d03', 'facing': 's',
         'how': "A breach torn in the hull's flank."},
        {'id': 'entrance:d05', 'space': 'zone:hall', 'kind': 'both', 'neighbour': 'door:d05', 'facing': 's',
         'how': "The ziggurat's south door, at the foot of the stair."},
    ]
    landmarks = [
        {'id': 'landmark:gate_ring', 'space': 'zone:gate_mesa', 'what': 'The Ancient gate ring, cold blue light.'},
        {'id': 'landmark:fallen_pod', 'space': 'zone:fallen_pod', 'what': 'The crashed hive pod in its crater.'},
        {'id': 'landmark:crucible', 'space': 'zone:compound', 'what': 'The crucible chimney, smoking over the palisade.'},
        {'id': 'landmark:derelict', 'space': 'zone:derelict_ridge', 'what': 'The broken Ancient hull on the ridge.'},
        {'id': 'landmark:hall_beam', 'space': 'zone:hall', 'what': 'The red beam over the ziggurat, seen from everywhere.'},
        {'id': 'landmark:rock_arch', 'space': 'zone:reach', 'what': 'The natural rock arch over the south crack.'},
    ]
    goals = [
        {'id': 'goal:beachhead', 'space': 'zone:gate_mesa', 'kind': 'kill', 'what': 'Every Kreegan on the Gate Mesa.'},
        {'id': 'goal:pods', 'space': 'zone:reach', 'kind': 'kill', 'what': 'All 10 spawn pods (Burn the Pods: Cinder Reach).'},
        {'id': 'goal:ashjaw', 'space': 'zone:reach', 'kind': 'kill', 'what': 'Ashjaw, the alpha hound that hunts the reach at night.'},
    ]
    return {
        'format': 0,
        'level': 'L3',
        'pitch': ('The landing zone of Hesper. Charcoal ash and cinders on broken basalt shelves, a petrified forest '
                  'of black glass and molten rock in branching cracks. A crashed hive pod smoulders in its crater. The Kreegan have built '
                  'their first outposts round it: kennels, a crucible chimney and a palisade of horn. The party steps out '
                  'of the Ancient gate on the Gate Mesa, clears it, and burns the reach out: three small dungeons, the '
                  'Hall of Sins with Ward I, and ten spawn pods.'),
        'purpose': 'Hesper slice 1: the outdoor region of the vertical slice (Region I).',
        'mood': 'Ash grey with ember: oxblood overcast, ash falling, light from the lava below.',
        'datum': 'sea_level',
        'spaces': spaces,
        'links': links,
        'entrances': entrances,
        'landmarks': landmarks,
        'goals': goals,
    }


def sketch():
    s = {'format': 0, 'grid': 512,
         'notes': 'Written by maps/cinder/gen.py. Broken basalt terraces surround a lava network at 416.'}
    # Give the repeating wall finishes one phase across the native bay, sill, frame and vault pieces.
    s['decoration_feet'] = json.loads((HERE / 'ground_contacts.json').read_text())
    s['decoration_feet']['hh_glassfall_scoria'] = s['decoration_feet']['hh_hot_scoria']
    s['wall_tiles'] = {name: [256, 256] for name in
                       ('hh_chitpan', 'hh_bone', 'hh_basblk', 'hh_basraw', 'hh_alloywl', 'hh_wariron', 'hh_fleshwl')}
    s['wall_tiles'].update({'hh_alloytr': [256, 64], 'hh_chitgir': [256, 64], 'hh_horn': [128, 256]})
    s['frame'] = {
        'playable': [19, 19, 90, 90],
        'rim': [
            {'side': 'north', 'span': [0, 50], 'form': 'ridge', 'height': [2600, 3800], 'floor': 1700, 'crest': 10,
             'roughness': 140},
            {'side': 'north', 'span': [50, 66], 'form': 'level', 'height': 1600, 'meet': 6,
             'notes': 'The Creepmire pass: the canyon floor runs on north.'},
            {'side': 'north', 'span': [66, 128], 'form': 'ridge', 'height': [2600, 3800], 'floor': 1700, 'crest': 10,
             'roughness': 140},
            {'side': 'east', 'span': [0, 32], 'form': 'ridge', 'height': [2600, 3600], 'floor': 1600, 'crest': 10,
             'roughness': 140},
            {'side': 'east', 'span': [32, 46], 'form': 'level', 'height': 448, 'meet': 3,
             'notes': 'The Brimstone Gap: lava fills it from wall to wall.'},
            {'side': 'east', 'span': [46, 128], 'form': 'ridge', 'height': [2600, 3600], 'floor': 1600, 'crest': 10,
             'roughness': 140},
            {'side': 'south', 'span': [0, 62], 'form': 'ridge', 'height': [2400, 3400], 'floor': 1500, 'crest': 10,
             'roughness': 140},
            {'side': 'south', 'span': [62, 74], 'form': 'level', 'height': 448, 'meet': 3,
             'notes': 'The south crack runs out under the rim.'},
            {'side': 'south', 'span': [74, 128], 'form': 'ridge', 'height': [2400, 3400], 'floor': 1500, 'crest': 10,
             'roughness': 140},
            {'side': 'west', 'form': 'ridge', 'height': [2600, 3600], 'floor': 1700, 'crest': 10, 'roughness': 140},
        ],
        'edge': {'height': 2400, 'east': 448, 'south': 1600},
    }

    ridges = []
    # the cracks: channels under the lava
    for line, w in FISSURES.values():
        ridges.append({'line': P(line), 'height': CRACK_FLOOR, 'width': w, 'slope': 1,
                       'notes': 'A lava crack: its floor under the lava.'})
    # the mesa ramp: from the top's west edge down to the plain
    ridges.append({'line': P([(81, 66), (78, 66), (75, 66)]), 'height': [MESA_TOP, 1600, 1180], 'width': 3, 'slope': 2,
                   'notes': 'The ramp down from the Gate Mesa.'})
    # the Derelict Ridge
    ridges.append({'line': P([(20, 41), (26, 36), (32, 32), (40, 29), (48, 27)]), 'height': [1900, 2150, 2300, 2150, 1800],
                   'width': 3, 'slope': 5, 'notes': 'The Derelict Ridge.'})
    # the crater rim
    ridges.append({'line': ring(CRATER, CRATER_R, 16), 'closed': True, 'height': 1440, 'width': 2, 'slope': 3,
                   'notes': "The Fallen Pod's crater rim."})

    terraces = [{'polygon': P(polygon), 'height': height, 'slope': slope, 'notes': name}
                for name, polygon, height, slope in SHELVES] + [
        {'polygon': P(MESA), 'height': MESA_TOP, 'slope': 0, 'notes': 'The Gate Mesa: a basalt table, sheer all round.'},
        {'polygon': P([(61, 24), (75, 24), (77, 38), (60, 39)]), 'height': 1504, 'slope': 4,
         'notes': "The Hall of Sins' basalt rise."},
        {'polygon': P([(33, 52), (47, 52), (47, 62), (33, 62)]), 'height': 1184, 'slope': 2,
         'notes': "The compound's yard, levelled by the Kreegan."},
    ]
    points = [
        {'at': list(CRATER), 'h': 640, 'notes': "The crater's floor, where the pod lies."},
    ]
    s['heights'] = {
        'grid': {'step': 4, 'unit': 32, 'rows': height_grid(), 'notes': 'Written by gen.py from base_height().'},
        'points': points,
        'ridges': ridges,
        'terraces': terraces,
        'nodes': basalt_grades() + nest_beds(),
    }

    s['tile_sets'] = {'water': 'lavtyl'}
    s['water'] = {
        'bodies': [
            {'id': 'lava:gap', 'kind': 'lake', 'level': LAVA,
             'polygon': P([(103, 33), (128, 31), (128, 47), (103, 45)])},
            {'id': 'lava:south_edge', 'kind': 'lake', 'level': LAVA,
             'polygon': P([(64, 110), (72, 110), (73, 128), (63, 128)])},
        ],
        'rivers': [{'id': 'lava:' + name,
                    'line': P(line[2:] if name == 'east' else line[:-1] if name == 'south' else line),
                    'width_cells': width, 'level': LAVA} for name, (line, width) in FISSURES.items()],
    }

    s['roads'] = [
        {'link': 'link:mesa_ramp', 'line': [[83, 66], [78, 66], [75.5, 66]], 'width': 'road', 'surface': 'pebbles'},
        {'link': 'link:west_road', 'line': [[75.5, 66], [77.5, 67], [77.5, 68.5]], 'width': 'road', 'surface': 'pebbles'},
        {'link': 'link:rock_arch', 'line': [[77.5, 68.5], [67, 68.5]], 'width': 'road', 'bridge': True},
        {'link': 'link:crater_road', 'line': [[67, 68.5], [66, 70.5], [63, 71]], 'width': 'road', 'surface': 'pebbles'},
        {'link': 'link:compound_road', 'line': [[63, 71], [56, 72], [50, 69.5]], 'width': 'road', 'surface': 'pebbles'},
        {'link': 'link:compound_lane', 'line': [[50, 69.5], [46, 66.5], [45.5, 64]], 'width': 'road', 'surface': 'pebbles'},
        {'link': 'link:glass_path', 'line': [[50, 69.5], [45, 75], [40, 82], [37, 90]], 'width': 'lane', 'surface': 'dirt'},
        {'link': 'link:north_road', 'line': [[75.5, 66], [77, 61], [78.5, 55], [79, 52]], 'width': 'road',
         'surface': 'pebbles'},
        {'link': 'link:bridge_road', 'line': [[79, 52], [80, 49]], 'width': 'road', 'surface': 'pebbles'},
        {'link': 'link:rib_bridge', 'line': [[80, 49], [80, 40.5]], 'width': 'road', 'bridge': True},
        {'link': 'link:hall_road', 'line': [[80, 40.5], [77, 38], [72, 37.5], [68, 36.5]], 'width': 'road',
         'surface': 'pebbles'},
        {'link': 'link:pass_road', 'line': [[68, 36.5], [63, 36], [61, 31], [59.5, 25], [58, 19], [58, 0]],
         'width': 'road', 'surface': 'pebbles'},
        {'link': 'link:east_road', 'line': [[79, 52], [86, 50.5], [93, 49], [99, 47], [101, 46]], 'width': 'road',
         'surface': 'pebbles'},
        {'link': 'link:derelict_path', 'line': [[33, 50], [32, 44], [33, 37.5]], 'width': 'lane', 'surface': 'dirt'},
        {'link': 'link:ridge_path', 'line': [[36, 34], [44, 32], [52, 33], [58, 35], [63, 36], [68, 36.5]], 'width': 'lane',
         'surface': 'dirt'},
    ]

    s['districts'] = [
        {'space': 'zone:reach', 'polygon': [[0, 0], [128, 0], [128, 128], [0, 128]], 'rest': True},
        {'space': 'zone:gate_mesa', 'polygon': P(MESA)},
        {'space': 'zone:fallen_pod', 'polygon': [[int(round(a)), int(round(b))] for a, b in ring(CRATER, CRATER_R + 1.5, 10)]},
        {'space': 'zone:compound', 'polygon': P(COMPOUND)},
        {'space': 'zone:derelict_ridge', 'polygon': P([(20, 26), (44, 24), (46, 33), (24, 44)])},
        {'space': 'zone:hall', 'polygon': P([(61, 24), (75, 24), (77, 38), (60, 39)])},
        {'space': 'zone:glassfall', 'polygon': P([(20, 72), (46, 72), (56, 84), (56, 104), (40, 108), (20, 108)])},
        {'space': 'zone:meteor_field', 'polygon': P([(76, 78), (108, 78), (108, 108), (76, 108)])},
        {'space': 'zone:north_pass', 'polygon': P([(52, 19), (64, 19), (63, 26), (54, 26)])},
        {'space': 'zone:east_pass', 'polygon': P([(100, 33), (109, 33), (109, 47), (100, 47)])},
    ]

    s['points'] = [
        {'id': 'entrance:gate_mesa', 'at': list(ARRIVAL), 'facing': 'w'},
        {'id': 'junction:mesa_foot', 'at': [75, 66]},
        {'id': 'junction:arch_east', 'at': [77, 68]},
        {'id': 'junction:arch_west', 'at': [67, 68]},
        {'id': 'junction:crater_south', 'at': [63, 71]},
        {'id': 'junction:glass_fork', 'at': [50, 69]},
        {'id': 'junction:compound_gate', 'at': [45, 64]},
        {'id': 'junction:compound_north', 'at': [33, 50]},
        {'id': 'entrance:d01', 'at': [42, 55], 'facing': 's'},
        {'id': 'entrance:d02', 'at': [36, 58], 'facing': 's'},
        {'id': 'entrance:d03', 'at': [32, 34], 'facing': 's'},
        {'id': 'entrance:d05', 'at': [68, 35], 'facing': 's'},
        {'id': 'landmark:gate_ring', 'at': [89, 65]},
        {'id': 'landmark:fallen_pod', 'at': [58, 63]},
        {'id': 'landmark:crucible', 'at': [43, 53]},
        {'id': 'landmark:derelict', 'at': [31, 30]},
        {'id': 'landmark:hall_beam', 'at': [68, 30]},
        {'id': 'landmark:rock_arch', 'at': [72, 68]},
        {'id': 'junction:east_fork', 'at': [79, 52]},
        {'id': 'junction:bridge_south', 'at': [80, 49]},
        {'id': 'junction:bridge_north', 'at': [80, 41]},
        {'id': 'junction:hall_court', 'at': [68, 36]},
        {'id': 'edge:north_end', 'at': [58, 19]},
        {'id': 'edge:east_end', 'at': [103, 44]},
    ]

    # Lava has the native water slot, leaving both land slots for basalt and Glassfall obsidian.
    s['ground'] = [
        {'material': 'gstyl', 'polygon': P([(22, 74), (44, 73), (54, 84), (53, 102), (39, 105), (23, 105)]),
         'notes': 'The melted black glass sheets under the Glassfall spires.'},
        {'material': 'volcanic', 'polygon': P(MESA), 'notes': "The mesa's basalt top."},
        {'material': 'volcanic', 'polygon': P([(65, 66), (69, 66), (71, 68), (69, 71), (65, 71), (64, 69)]),
         'notes': 'Basalt surfaces out of the ash under the west foot of the natural arch.'},
        {'material': 'volcanic', 'polygon': P([(74, 66), (77, 66), (79, 68), (78, 71), (74, 70)]),
         'notes': 'The same outcrop meets the eastern foot and fades into ash on the bank.'},
        {'material': 'volcanic', 'polygon': P([(61, 24), (75, 24), (77, 38), (60, 39)]), 'notes': "The Hall's rise."},
        {'material': 'volcanic', 'line': P([(20, 41), (26, 36), (32, 32), (40, 29), (48, 27)]), 'width': 4,
         'notes': 'The Derelict Ridge crest.'},
        *[{'material': 'volcanic', 'polygon': P(polygon), 'notes': name} for name, polygon, _, _ in SHELVES],
        {'material': 'volcanic', 'steeper_than': 104, 'polygon': [[0, 0], [128, 0], [128, 128], [0, 128]],
         'notes': 'Basalt on every steep face.'},
    ]

    s['areas'] = areas()
    s['scatter'] = scatter()
    s['structures'] = structures() + placed_decorations()
    s['actors'] = actors()
    s['events'] = events()
    s['views'] = views()
    return s


def structures():
    out = []
    # the natural rock arch over the south crack
    out.append({'id': 'thing:rock_arch', 'kind': 'bridge', 'line': [[75, 68.5], [68, 68.5]], 'width': 512,
                'arches': {'count': 1, 'spans': [2816], 'form': 'round'}, 'title': 'Rock arch',
                'textures': {'deck': 'hh_basraw', 'side': 'hh_basraw', 'pier': 'hh_basraw'},
                'notes': 'A natural arch of basalt over the south crack.'})
    # the Kreegan rib bridge over the east lava
    out.append({'id': 'thing:rib_bridge', 'kind': 'bridge', 'line': [[80, 49.5], [80, 41]], 'width': 448, 'raise': 24,
                'arches': {'count': 3, 'form': 'round'}, 'kerb': 96, 'title': 'Rib bridge',
                'textures': {'deck': 'hh_chitfl', 'side': 'hh_bone', 'pier': 'hh_bone'},
                'notes': 'The Kreegan bridge of ribs.'})
    # Studio puts a lintel above a wall gate. The separate south runs leave full party clearance under the rib arch.
    walls = [('west', COMPOUND[0], COMPOUND[1]), ('south_west', (31.125, 64), (44.5, 64)),
             ('south_east', (46.5, 64), (48.875, 64)), ('east', COMPOUND[2], COMPOUND[3])]
    for side, a, b in walls:
        out.append({'id': 'thing:palisade_' + side, 'kind': 'wall', 'line': P([a, b]), 'height': 192,
                    'thickness': 128, 'title': 'Horn palisade', 'textures': {'wall': 'hh_chitpan', 'top': 'hh_horn'}})
    # the crucible (D01): a furnace mouth at the chimney's foot
    out.append({'id': 'thing:crucible_mouth', 'kind': 'doorway', 'at': [43, 53.6], 'facing': 's', 'width': 192,
                'height': 288, 'depth': 384, 'hood': 96, 'title': 'Enter the Imp Crucible',
                'textures': {'wall': 'hh_wariron', 'door': {'texture': 'hh_grate', 'fit': True, 'size': [128, 128]},
                             'top': 'hh_wariron'},
                'into': {'map': 'hh_d01.blv'},
                'notes': "The furnace mouth at the foot of lane M's crucible chimney."})
    # the kennel hall (D02)
    out.append({'id': 'thing:kennel_hall', 'kind': 'building', 'at': [33.5, 53], 'size': [6, 4], 'facing': 's',
                'title': 'Enter the Kennels', 'textures': TX_CHITIN, 'into': {'map': 'hh_d02.blv'},
                'door': {'part': 'hall', 'wall': 's', 'frame': {'step': 16, 'texture': 'hh_bone'}},
                'parts': [{'id': 'hall', 'at': [0, 0], 'size': [3072, 2048], 'wall_height': 512, 'roof': 'vault',
                           'windows': 'none', 'walls': entrance_bays(3072, 256)}],
                'notes': 'A long low hall of chitin under a ribbed vault; jaw doors to D02.'})
    # the Hall of Sins (D05): a stepped basalt ziggurat with a red beam
    hs = HALL_SIZE * 512
    out.append({'id': 'thing:hall_of_sins', 'kind': 'building', 'at': list(HALL), 'size': [HALL_SIZE, HALL_SIZE],
                'facing': 's', 'title': 'Enter the Hall of Sins', 'textures': TX_BASALT,
                'into': {'map': 'hh_d05.blv'},
                'door': {'part': 'base', 'wall': 's', 'frame': {'steps': 2, 'step': 16, 'texture': 'hh_basraw'}},
                'parts': [{'id': 'base', 'at': [0, 0], 'size': [hs, hs], 'wall_height': 512,
                           'windows': 'none', 'walls': entrance_bays(hs, 256),
                           'steps': [[384, 384], [384, 384], [384, 384], [384, 384]], 'roof': 'flat',
                           'stair': {'wall': 'e'}}],
                'notes': 'Ward I. The door in the south wall leads into D05; a stair climbs the east face.'})
    out.append({'id': 'thing:hall_beam', 'kind': 'building', 'at': [HALL[0] + HALL_SIZE / 2 - 0.25,
                                                                     HALL[1] + HALL_SIZE / 2 - 0.25],
                'size': [0.5, 0.5], 'door': 'none', 'title': 'The red beam',
                'textures': dict.fromkeys(TX_BASALT, 'hh_wardray'),
                'parts': [{'id': 'beam', 'shape': 'round', 'at': [128, 128], 'radius': 96, 'sides': 8,
                           'bottom': 2048, 'wall_height': 4096, 'roof': 'flat'}],
                'notes': "Ward I's beam: hidden on load once Ward I is broken (QBit 120005)."})
    # the Derelict: an Ancient hull broken in two across the ridge
    out.append({'id': 'thing:derelict_fore', 'kind': 'building', 'at': [27, 28], 'size': [8, 3], 'facing': 's',
                'turn': -30, 'foundation': 416, 'title': 'Enter the Derelict', 'textures': TX_ALLOY, 'into': {'map': 'hh_d03.blv'},
                'parts': [{'id': 'hull', 'at': [0, 0], 'size': [4096, 1536], 'wall_height': 640, 'roof': 'vault',
                           'windows': 'none', 'walls': entrance_bays(4096, 192)}],
                'door': {'part': 'hull', 'wall': 's', 'sill': 96},
                'notes': 'The fore hull across the ridge; the breach in its south flank leads into D03.'})
    out.append({'id': 'thing:derelict_aft', 'kind': 'building', 'at': [37, 26.5], 'size': [5, 3], 'facing': 's',
                'turn': -15, 'foundation': 288, 'door': 'none', 'title': 'The Derelict', 'textures': TX_ALLOY,
                'parts': [{'id': 'hull', 'at': [0, 0], 'size': [2560, 1536], 'wall_height': 512, 'roof': 'vault',
                           'windows': 'none'}],
                'notes': 'The aft section, broken off down the ridge.'})
    # the creep wall across the north pass
    out.append({'id': 'thing:creep_wall', 'kind': 'wall', 'line': [[53, 22], [63, 22]], 'height': 768,
                'thickness': 256, 'title': 'Living creep', 'textures': {'wall': 'hh_fleshwl', 'top': 'hh_skin'},
                'effects': [{'text': 'Living creep seals the pass to the Creepmire.'}],
                'notes': 'The Creepmire pass, closed in slice 1.'})
    return out


def lua_near(cell, radius):
    """A Lua expression: the party stands within `radius` map units of the cell (on the plan)."""
    x, y = cell_to_map(cell)
    return (f"(function() local px, py = evt.GetPartyPosition(); "
            f"return (px - {x}) ^ 2 + (py - {y}) ^ 2 < {radius * radius} end)()")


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


def actors():
    out = []
    picket = [('Kreegan Drudge', (85.5, 67), 2), ('Kreegan Trooper', (87, 66), 1), ('Kreegan Drudge', (82, 67), 2),
              ('Kreegan Trooper', (83.5, 71), 2), ('Kreegan Overseer', (84, 65.5), 1)]
    for i, (monster, at, count) in enumerate(picket, 1):
        out.append({'id': f'mesa_picket_{i}', 'monster': monster, 'at': list(at), 'count': count, 'spread': 1,
                    'group': G_MESA, 'hostile': True, 'notes': 'Beachhead: the picket on the Gate Mesa.'})
    for i, at in enumerate(PODS):
        out.append({'id': f'pod_{i + 1}', 'monster': str(10070 + i), 'at': list(at), 'count': 1, 'spread': 0,
                    'group': G_PODS + i, 'hostile': True, 'notes': f'Spawn pod {i + 1} of 10 (Burn the Pods).'})
    for i, (at, count) in enumerate([((30, 80), 4), ((42, 92), 4), ((27, 99), 3)], 1):
        out.append({'id': f'ashkites_{i}', 'monster': 'Ashkite', 'at': list(at), 'count': count, 'spread': 2,
                    'group': G_KITES, 'hostile': True, 'notes': 'A flock over the glass forest.'})
    for i, at in enumerate([(91, 53), (76, 57), (50, 35)], 1):
        out.append({'id': f'cerberus_{i}', 'monster': 'Cerberus', 'at': list(at), 'count': 1, 'spread': 0,
                    'hostile': True, 'notes': 'The alpha of a road pack (one per pack, monsters.yml).'})
    out.append({'id': 'ashjaw', 'monster': 'Ashjaw', 'at': [87, 51], 'count': 1, 'spread': 0, 'group': G_ASHJAW,
                'hostile': True, 'hidden': True, 'notes': 'Marked: Ashjaw. Shown at dusk, hidden at dawn.'})
    return out


def scatter():
    out = []

    glass = P([(21, 73), (45, 73), (54, 84), (54, 103), (40, 107), (21, 107)])
    # Keep the calibrated ground footprints when the fitted models replace the old single cylinders.
    out.append({'id': 'scatter:glassfall', 'kinds': {'hh_glass_spire': 1}, 'count': 120, 'spacing': 1.4, 'close_share': 0.1,
                'close_spacing': 1, 'support_radius': 65, 'edge_thin': {'width': 3, 'keep': 0.33}, 'polygon': glass,
                'notes': 'Glassfall: an even stand of black glass spires (0.10 a cell; OUTDOOR_REBUILD_PROCEDURE "Tree spacing").'})
    out.append({'id': 'scatter:glass_shards', 'decoration': 'hh_glass_shards', 'count': 45, 'clusters': 12, 'polygon': glass,
                'spacing_group': 'glass', 'support_radius': 36, 'notes': 'Shards fallen from the spires.'})
    out.append({'id': 'scatter:glass_strays', 'decoration': 'hh_glass_spire', 'count': 14, 'spacing': 2.5,
                'support_radius': 65,
                'polygon': P([(21, 60), (34, 66), (52, 70), (66, 82), (66, 106), (56, 108), (21, 108)]),
                'notes': 'Lone spires round the forest.'})
    out.append({'id': 'scatter:bones', 'kinds': {'hh_beast_skull': 1}, 'count': 34, 'spacing': 3, 'support_radius': 44,
                'polygon': P([(20, 20), (108, 20), (108, 108), (20, 108)]),
                'notes': "Bone litter of the planet's eaten beasts, over the whole reach."})
    out.append({'id': 'scatter:strike_pods', 'decoration': 'hh_crashed_pod', 'count': 3, 'spacing': 6, 'support_radius': 110,
                'polygon': P([(80, 82), (104, 82), (104, 104), (80, 104)]), 'notes': 'Old drop pods in the strike field.'})
    # The native spire's roots reach 1,448 units to the side. Place paired standards outside the nave and east stair.
    for side, ends in [('south', [(63.25, 36), (72.75, 36)]), ('west', [(60.5, 30.5), (60.5, 24)]),
                       ('north', [(64.25, 23), (71.75, 23)]), ('east', [(75.75, 30.5), (75.75, 25)])]:
        out.append({'id': 'scatter:hall_horns_' + side, 'decoration': 'hh_horn_spire', 'count': 2, 'line': P(ends)})
    out.append({'id': 'scatter:pass_creep', 'decoration': 'hh_membrane_banner', 'count': 4,
                'line': [[54, 23], [62, 23]], 'notes': 'Membrane hung along the creep wall.'})
    return out


def placed_decorations():
    """Single landmark decorations (structures of kind decoration)."""
    out = []

    out.append({'id': 'thing:gate_ring_model', 'kind': 'decoration', 'at': list(GATE), 'decoration': 'hh_gate_ring', 'turn': 90,
                'title': 'The Ancient Gate', 'notes': "Lane M's gate ring, facing west over the reach."})
    out.append({'id': 'thing:fallen_pod', 'kind': 'decoration', 'at': list(CRATER), 'decoration': 'hh_crashed_pod',
                'title': 'The Fallen Pod', 'notes': 'The hive pod cracked open in its crater.'})
    out.append({'id': 'thing:crucible_model', 'kind': 'decoration', 'at': [43, 52.5], 'decoration': 'hh_crucible_chimney',
                'title': 'Crucible Chimney'})
    out.append({'id': 'thing:compound_arch', 'kind': 'decoration', 'at': [45.5, 64], 'decoration': 'hh_rib_arch',
                'title': 'Rib gate'})
    out.append({'id': 'thing:gap_bowl', 'kind': 'decoration', 'at': list(GAP_BOWL), 'decoration': 'hh_horn_fire_bowl',
                'title': 'Brimstone Gap', 'effects': [{'text': 'The lava has taken the road east to the Brimstone Shelf.'}]})
    for i, at in enumerate([(84, 64), (84, 67), (66.5, 34.5), (69.5, 34.5), (44, 65.5), (46, 65.5)], 1):
        out.append({'id': f'thing:fire_bowl_{i}', 'kind': 'decoration', 'at': list(at), 'decoration': 'hh_horn_fire_bowl',
                    'title': 'Horn fire bowl'})
    for i, at in enumerate([(34, 60), (37.5, 60), (41, 59), (44.5, 59)], 1):
        out.append({'id': f'thing:kennel_{i}', 'kind': 'decoration', 'at': list(at), 'decoration': 'hh_bone_kennel',
                    'title': 'Bone kennel'})
    panels = [(x + 0.5, 64.13, 0) for x in range(31, 49) if abs(x + 0.5 - 45.5) > 1]
    panels += [(x, y + 0.5, turn) for x, turn in ((30.87, 90), (49.13, -90)) for y in range(51, 64)]
    for i, (x, y, turn) in enumerate(panels, 1):
        out.append({'id': f'thing:palisade_panel_{i}', 'kind': 'decoration', 'at': [x, y],
                    'decoration': 'hh_horn_palisade', 'turn': turn, 'raise': -4, 'title': 'Horn palisade'})
    for i, at in enumerate(((31, 51), (31, 64), (49, 64), (49, 52.5)), 1):
        out.append({'id': f'thing:palisade_spire_{i}', 'kind': 'decoration', 'at': list(at),
                    'decoration': 'hh_horn_spire', 'title': 'Horn watchtower'})
    for i, at in enumerate(VENTS, 1):
        out.append({'id': f'thing:vent_{i}', 'kind': 'decoration', 'at': list(at), 'decoration': 'hh_imp_vent',
                    'title': 'Imp vent',
                    'condition': {'not': {'map_var': f'vent{i}_dead'}},
                    'effects': [{'set_sprite': {'of': f'thing:vent_{i}', 'to': 'hh_imp_vent_dead'}},
                                {'set': {'var': {'map_var': f'vent{i}_dead'}, 'value': 1}},
                                {'text': 'You smash the vent. It goes cold.'}],
                    'notes': 'Spits a Cinderling swarm when the party comes close (evt:vent_N); smashed by a click.'})
    for i, (at, _zone) in enumerate(CHESTS, 1):
        out.append({'id': f'thing:pod_chest_{i}', 'kind': 'decoration', 'at': list(at), 'decoration': 'hh_spoils_cage',
                    'title': 'Hive cache', 'chest': {'level': 6, 'random_items': 3}})
    # Jagged erupted glass punctuates the crests. Hot fragments by the water emit real native light and embers.
    outcrops = [(78.1, 63.5, 26), (77.7, 64.3, 143), (73.6, 63.2, 280), (68.7, 61.4, 61),
                (65.6, 60.4, 110), (63.9, 60.7, 250), (61.6, 52.2, 198), (60.6, 52.4, 75),
                (54.1, 49.7, 68), (52.4, 68.3, 140), (51.1, 67.8, 340), (45.7, 69.8, 126),
                (40.3, 70.1, 273), (39.4, 70.2, 54), (66.8, 72.6, 221), (67.8, 72.4, 97),
                (78.8, 78.1, 193), (89.6, 76.9, 70), (57.9, 80.8, 120), (57.2, 81.4, 207)]
    glassfall_fissure = (36.1, 84.8, 105)
    hot = [(75.8, 61.4, 93), (68.6, 57.7, 219), (65.5, 62.8, 81), (59.6, 54.6, 357),
           (74.7, 70.5, 60), (69.8, 74.0, 183), (65.1, 76.1, 276), (56.8, 76.5, 25),
           (81.7, 44.7, 95), (53.1, 46.6, 192), (57.2, 85.7, 203), (74.5, 78.8, 47),
           glassfall_fissure, (35.7, 88.2, 235), (33.6, 91.8, 30), (41.3, 87.7, 143),
           (34.2, 30.9, 32), (35.7, 28.3, 190), (37.9, 30.4, 56), (35.1, 26.6, 148), (38.0, 25.7, 10)]
    talus = [(83.4, 64.9, 44), (86.5, 64.0, 155), (87.5, 63.1, 91), (89.3, 62.9, 8),
             (74.3, 72.9, 220), (74.7, 70.7, 175), (35.8, 85.4, 210), (35.2, 89.6, 45)]
    for kind, sites in [('hh_glass_shards', outcrops), ('hh_hot_scoria', hot), ('hh_basalt_talus', talus)]:
        for i, (x, y, turn) in enumerate(sites):
            decoration = 'hh_glassfall_scoria' if kind == 'hh_hot_scoria' and (x, y, turn) == glassfall_fissure else kind
            out.append({'id': f'thing:{kind}_{i}', 'kind': 'decoration', 'at': [x, y],
                        'decoration': decoration, 'turn': (turn+180) % 360 - 180,
                        'title': {'hh_hot_scoria': 'Hot scoria', 'hh_basalt_talus': 'Fractured basalt',
                                  'hh_glass_shards': 'Black glass'}[kind]})
    return out


def events():
    out = [
        {'id': 'evt:arrival', 'trigger': 'load', 'condition': {'qbit': 'ward1_broken'},
         'effects': [{'hide': 'thing:hall_beam'}],
         'notes': "Ward I broken (D05): the Hall's red beam is gone."},
    ]
    # Meteor drops: every 150 s of play until the pods burn, at the site nearest the party between 1400 and 5000 units
    sites = ', '.join('{%d, %d, %d}' % (*cell_to_map(c), ground_z(c)) for c in METEOR_SITES)
    out.append({'id': 'evt:meteor', 'trigger': 'timer', 'every': 150,
                'condition': {'lua': 'not Hesper.podsBurned()'},
                'lua': '\n'.join([
                    f'local sites = {{{sites}}}',
                    'local px, py, pz = evt.GetPartyPosition()',
                    'local best, bestD = nil, 1e18',
                    'for _, s in ipairs(sites) do',
                    '  local d = (s[1] - px) ^ 2 + (s[2] - py) ^ 2',
                    '  if d > 1400 ^ 2 and d < 5000 ^ 2 and d < bestD then best, bestD = s, d end',
                    'end',
                    'if best == nil then return end',
                    'local x, y, z = best[1], best[2], best[3]',
                    'evt.SpawnWorldEffect("openyamm:fx/impact/armageddon", x, y, z)',
                    'evt.CameraShake(0.6, 1.2, x, y, z, 1500, 6000)',
                    'evt.SummonMonsters(1, 1, 3, x, y, z + 64, 71, 0)',
                ]),
                'notes': 'A burning pod hits, shakes the ground and releases a squad until the pods burn.'})
    for i, c in enumerate(PODS, 1):
        group = 60 + i
        out.append({'id': f'evt:hatch_{i}', 'trigger': 'timer', 'every': 40,
                    'condition': {'lua': f'not Hesper.podDestroyed({i}) and {lua_near(c, 2500)} '
                                         f'and evt.CheckMonstersKilled(1, {group}, 0, true)'},
                    'effects': [{'summon': {'slot': 1, 'at': [*cell_to_map(c), ground_z(c) + 32],
                                            'count': 2, 'group': group}}]})
    for i, c in enumerate(VENTS, 1):
        group = 50 + i
        out.append({'id': f'evt:vent_{i}', 'trigger': 'timer', 'every': 4,
                    'condition': {'all': [{'not': {'map_var': f'vent{i}_dead'}},
                                          {'lua': f'not Hesper.podsBurned() and {lua_near(c, 1400)} '
                                                  f'and evt.CheckMonstersKilled(1, {group}, 0, true)'}]},
                    'effects': [{'summon': {'slot': 3, 'at': [*cell_to_map(c), ground_z(c) + 32],
                                            'count': 6, 'group': group}}],
                    'notes': f'Vent {i} replaces its fallen swarm until smashed or the region is purged.'})
    out.append({'id': 'evt:ashjaw_dusk', 'trigger': 'daily', 'hour': 21, 'effects': [{'show_actors': G_ASHJAW}],
                'notes': 'Ashjaw hunts the reach at night.'})
    out.append({'id': 'evt:ashjaw_dawn', 'trigger': 'daily', 'hour': 5, 'effects': [{'hide_actors': G_ASHJAW}]})
    out.append({'id': 'evt:ashjaw_load', 'trigger': 'load',
                'condition': {'lua': '(function() local h = (evt.CurrentGameMinutes() // 60) % 24; '
                                     'return h >= 21 or h < 5 end)()'},
                'effects': [{'show_actors': G_ASHJAW}], 'notes': 'Entering the map at night: Ashjaw is out.'})
    return out


def views():
    return [
        {'id': 'entrance:gate_mesa', 'at': list(ARRIVAL), 'height': 200, 'yaw': 270,
         'purpose': 'Arrival: the ramp, the reach, the beam on the north horizon.'},
        {'id': 'landmark:fallen_pod', 'at': [63, 71], 'height': 200, 'look': list(CRATER),
         'purpose': 'The crater from the crater fork.'},
        {'id': 'landmark:crucible', 'at': [50, 69], 'height': 200, 'look': [42, 54],
         'purpose': 'The palisade and the crucible from the road.'},
        {'id': 'landmark:hall_beam', 'at': [72, 40], 'height': 200, 'look': [68, 30],
         'purpose': 'The Hall of Sins from the hall road.'},
        {'id': 'landmark:derelict', 'at': [34, 40], 'height': 200, 'look': [31, 31],
         'purpose': 'The Derelict from the path.'},
        {'id': 'landmark:rock_arch', 'at': [72, 76], 'height': 200, 'look': [72, 68],
         'purpose': 'The rock arch over the south crack.'},
    ]


def atmosphere():
    return {
        'format': 0,
        'sky': 'hh_cinder',
        'ash': 100,
        'fog_tint': [69, 27, 23],
    }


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
    print('wrote project.yml plan.yml sketch.yml atmosphere.yml')
