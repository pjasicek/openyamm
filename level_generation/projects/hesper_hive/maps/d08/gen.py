#!/usr/bin/env python3
"""D08 The Hellforge (hh_d08.blv, map 9218): writes rooms.yml, objects.yml, wiring.yml of this Studio project.

Built by lane V-D1 from lane K3b's plan (PLAN.md, plan.py: outlines, floors, ceilings, links) and the map-2 paintings
(concept/map2/art/d08_a_smelting_floor, d08_b_anvil_hall, d08_c_capacitor_bay), in the Hive pattern of maps/kit.py:
chitin plates and girders as the structure, red flesh only as framed infill, basalt at the foot, the forge's own
scorched iron (`hh_wariron`) for machine bays, belts and the capacitor bays' dado. Generated files: change this
script, then run it, `oymap fmt` and `oymap validate`.

The fight (DECISIONS H-74): the Forgemaster has no shield; every living capacitor column (groups 41-44, one in each
bay at the four ends of the forge) heals him. The heal, its green arcs and his greeting are lane V-W's
(world/behaviors/forgemaster.lua, Hesper.forgeHeal); this map counts the columns' deaths, sends the Lancers while the
party is in the Anvil Hall and opens the vault.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from common import ROOM_AMBIENT, opening_finishes, exit_frame, ngon, rect, surf, dump, q  # noqa: E402
from kit import (CHITIN, GIRDER, CALM, FLESH, SKIN, BONE, HORN, BASALT, DRESSED, FLOOR, OBSIDIAN, CRUST,  # noqa
                 GRATE, ICHOR, TAR, LAVA, JAW, door_spans, hive_bays, rib_vault, dome_ribs, ngon_piers, horn, arch,
                 IVORY, VEINED, EMBER)
import vdl  # noqa: E402

RIB_DECOS = []      # lane V-DL: curved bone decorations form() places (objects.yml)
from map2_rows import row, standins_used  # noqa: E402

IRON = surf('hh_wariron', 256, 256)
IRON_FIT = surf('hh_wariron', 256, 256, fit=True)
# Lane V-T's coil trim: alloy rails round a green-white energy band (glowing), here at half size: 32 high a course.
COIL_HALF = {**surf('hh_coiltr', 256, 64), 'scale': 0.5}

BAYS = {'n': (4473, -1248), 'w': (-4057, -4512), 'e': (4057, -4512), 's': (-3872, -9977)}
BAY_FLOOR = {'n': 0, 'w': -384, 'e': -384, 's': -1152}
BAY_ROOM = {'n': 'bay_n', 'w': 'bay_w', 'e': 'bay_e', 's': 'bay_s'}
COLUMN_GROUP = {'n': 41, 'w': 42, 'e': 43, 's': 44}
# Where each bay's door is (the side whose outward normal points at it): the trench runs from the plinth to it.
BAY_FLOOR = {'n': 0, 'w': -384, 'e': -384, 's': -1152}   # the bay rooms' floors (rooms())
BAY_DOOR_ANGLE = {'n': 180.0, 'w': 0.0, 'e': 180.0, 's': 90.0}
ANVIL = [[-1024, -11008], [1024, -11008], [1408, -10624], [1408, -9120], [1024, -8736], [-1024, -8736],
         [-1408, -9120], [-1408, -10624]]
# The Anvil Hall's four cable trenches (sunken 32, grate over a green glow), one per column, from the wall sockets
# into the dais: the west pair are the West and South columns', the east pair the North and East columns'.
ANVIL_TRENCH = {'w': rect(-1407, -10176, -769, -10080), 's': rect(-1407, -10496, -769, -10400),
                'n': rect(769, -10176, 1407, -10080), 'e': rect(769, -10496, 1407, -10400)}
SMELT_HAMMERS = [(-832, -3800), (832, -3800), (-832, -5200), (832, -5200)]
ANVIL_HAMMERS = [(-1000, -9400), (1000, -9400)]
CRUCIBLES = [(-464, -4500), (464, -4500)]
# The belts keep a corridor 384 wide (y -1440 ... -1056) clear between the side doors and the middle aisle.
BELTS = [rect(-960, -1024, -416, -912), rect(416, -1024, 960, -912),
         rect(-960, -1568, -416, -1456), rect(416, -1568, 960, -1456)]
FM_GROUP = 40
LANCER_GROUP = 46


def cog(key):
    """A decoration's number in the built map (ids.lock.yml keeps it once given): the cog the Lua hooks take."""
    import yaml
    path = os.path.join(HERE, 'ids.lock.yml')
    if not os.path.exists(path):
        return 0
    lock = yaml.safe_load(open(path)) or {}
    return (lock.get('decorations') or {}).get(key, 0)


def room(key, name, outline, floor, ceiling, theme, **details):
    return {'id': 'room:' + key, 'name': name, 'outline': outline, 'floor': floor, 'ceiling': ceiling,
            'theme': 'theme:' + theme, **details}


def op(a, b, width, height=256, **details):
    return {'id': f'open:{a}_{b}', 'from': 'room:' + a, 'to': 'room:' + b, 'width': width, 'height': height,
            **details}


def edge(poly, i):
    p0, p1 = poly[i], poly[(i + 1) % len(poly)]
    ln = math.dist(p0, p1)
    return p0, (p1[0] - p0[0]) / ln, (p1[1] - p0[1]) / ln, ln


def wall_entry(r, i):
    walls = r.setdefault('walls', [])
    w = next((w for w in walls if w['wall'] == i), None)
    if w is None:
        w = {'wall': i, 'panels': []}
        walls.append(w)
    w.setdefault('panels', [])
    return w['panels']


def free(lo, hi, taken, margin=0):
    return all(hi + margin <= a or lo - margin >= b for a, b in taken)


def stripes(r, spans, panels=(CALM, IRON), gap=256, width=256, skip=()):
    """Full-height strips on every wall of a sloped room (a ramp's walls take no panel bottoms): chitin between
    calm flesh and iron strips by turns, clear of the openings (lanes KD2: ramps, not steps). Strips and gaps are
    whole 256 tiles from the wall's start, so every plated run ends on a tile line."""
    for i in range(len(r['outline'])):
        if i in skip:
            continue
        p0, ux, uy, ln = edge(r['outline'], i)
        taken = [(a, b) for e, a, b, _, _ in spans.get(r['id'], []) if e == i]
        # The seam pass fits a whole number of tiles to each wall from its start (a tile of ln / n): strips and gaps
        # are one such tile each, so every run of plates ends on a tile line.
        n = max(1, round(ln / 256))
        tile = ln / n
        width, gap = tile, 0.0
        x, k = tile, 0
        out = wall_entry(r, i)
        while x + width <= ln - tile + 1:
            if free(x, x + width, taken, 16):
                out.append({'offset': q(x), 'length': q(x + width) - q(x), 'surface': panels[k % len(panels)]})
                k += 1
            x += width + gap


def frieze(r, i, spans, z, height=64, surface=GIRDER):
    p0, ux, uy, ln = edge(r['outline'], i)
    cuts = sorted((lo, hi) for e, lo, hi, b, t in spans.get(r['id'], []) if e == i and t >= z - 16)
    panels = wall_entry(r, i)
    x = 0.0
    for lo, hi in cuts + [(ln, ln)]:
        if lo - x >= 16:
            panels.append({'offset': q(x), 'length': q(lo) - q(x), 'bottom': z, 'height': height, 'surface': surface})
        x = max(x, hi)


def arch_ribs(r, ys, half, edge_half, c, apex, top_scale, width=72, depth=56, spring=128, surface=BONE):
    """Bone ribs across an east-west span at each y: from the walls (x = +-half) up to the raised level's edge
    (+-edge_half, at the room's ceiling c) and up its leaning sides to the flat top (apex), then across it."""
    top_half = edge_half * top_scale
    pad = 10
    beams = r.setdefault('beams', [])
    for y in ys:
        for sgn in (-1, 1):
            beams.append({'path': [[q(sgn * (half - 4)), y], [q(sgn * edge_half), y]], 'width': width, 'depth': depth,
                          'bottom': c - spring, 'bottom_end': c - depth - pad, 'surface': surface})
            beams.append({'path': [[q(sgn * edge_half), y], [q(sgn * top_half), y]], 'width': width,
                          'depth': depth, 'bottom': c - depth - pad, 'bottom_end': apex - depth - pad,
                          'surface': surface})
        beams.append({'path': [[q(-top_half), y], [q(top_half), y]], 'width': width, 'depth': depth,
                      'bottom': apex - depth - pad, 'surface': surface})


def anvil_block(at, foot=0):
    """An anvil (painting d08_a/b): a flared chitin-and-iron block on a narrow waist, 96 high."""
    x, y = at
    return [{'at': [x, y], 'size': [224, 144], 'top_size': [128, 96], 'base': foot, 'rise': 48, 'surface': IRON,
             'top_surface': IRON},
            {'at': [x, y], 'size': [128, 96], 'top_size': [256, 160], 'base': foot + 48, 'rise': 48,
             'surface': CHITIN, 'top_surface': IRON, 'end_surface': CHITIN}]


def column_plinth(c, foot=0):
    """The capacitor column's three-step grate plinth (painting d08_c), 384, 256, 128 square, 32 a step; the risers
    are glowing coil trim (whole 128 courses), so the plinth glows round the column's foot."""
    out = []
    for k, size in enumerate((384, 256, 128)):
        out.append({'at': list(c), 'size': [size, size], 'base': foot + 32 * k, 'rise': 32, 'surface': COIL_HALF,
                    'top_surface': GRATE})
    return out


# Weapon racks (built, not the stock locker model): (room, x, y, axis the rack runs along, inward sign).
RACKS = [('armoury', 2350, -4000, 'y', 1), ('armoury', 2350, -5000, 'y', 1), ('armoury', 3538, -4000, 'y', -1),
         ('armoury', 3538, -5000, 'y', -1), ('armoury', 2944, -3662, 'x', -1), ('quench', -2960, -4370, 'x', 0),
         ('quench', -2960, -4890, 'x', 0), ('vault', 1330, -11424, 'y', -1)]


def rack(key, x, y, axis, inward):
    """A forge rack: an iron board (or a free-standing frame) with green-edged bone blades and a blaster bar."""
    out = []
    long_, deep = (288, 24) if axis == 'x' else (24, 288)
    nx, ny = (0, inward) if axis == 'x' else (inward, 0)
    out.append({'id': f'platform:rack_{key}', 'at': [x + nx * 12, y + ny * 12],
                'size': [long_, deep] if inward else ([long_, 48] if axis == 'x' else [48, long_]),
                'base': 48, 'rise': 320, 'surface': IRON, 'top_surface': CHITIN, 'end_surface': CHITIN})
    for side in ((1,) if inward else (1, -1)):
        d = (36 if inward else 40) * side
        for k in range(4):
            t = -108 + 72 * k
            px, py = (x + t, y + ny * d + (0 if inward else d)) if axis == 'x' else (x + nx * d, y + t)
            if not inward:
                px, py = x + t, y + d
            out.append({'at': [q(px), q(py)], 'size': [20, 12] if axis == 'x' else [12, 20],
                        'top_size': [4, 4], 'base': 96, 'rise': 224, 'surface': BONE, 'top_surface': BONE})
    return out


def rooms():
    rs = [
        room('gate', 'Gate of Horns', rect(-448, -704, 448, 0), 0, 512, 'forge_gate',
             notes='Arrival; the exit to the Shelf is the north wall (the horn gate in the cliff).'),
        room('ore_hall', 'Ore Hall', rect(-1280, -1632, 1280, -736), 0, 640, 'works',
             platforms=[{'outline': b, 'rise': 48, 'surface': IRON, 'top_surface': GRATE,
                         'notes': 'A conveyor belt (static: the engine has no moving belts).'} for b in BELTS] +
                       [{'outline': rect(x - 96, -1616, x + 96, -1424), 'rise': 64, 'surface': HORN,
                         'top_surface': OBSIDIAN, 'notes': 'A turret plinth.'} for x in (-1100, 1100)]),
        room('bellows', 'The Bellows', rect(-2752, -1632, -1312, -864), 0, 512, 'works'),
        room('soot', 'Soot Cache', rect(-3392, -1504, -2784, -1024), 0, 288, 'works', notes='Secret.'),
        room('bellows_ramp', 'Bellows Ramp', rect(-2720, -3616, -2400, -1664), 0, 320, 'works',
             slope={'to': -384, 'toward': 's'}, ceiling_slope={'to': -64, 'toward': 's'}, bands=[]),
        room('ore_store', 'Ore Store', rect(1312, -1632, 2752, -864), 0, 448, 'works'),
        room('conduit_n', 'North Conduit Run', rect(2784, -1376, 3968, -1120), 0, 320, 'capacitor',
             levels=[{'id': 'level:conduit_trench', 'outline': rect(2992, -1368, 3760, -1288), 'floor': -32,
                      'surface': GRATE, 'edge': IRON}]),
        room('bay_n', 'North Capacitor Bay', ngon(BAYS['n'], 512, 8), 0, 576, 'capacitor'),
        room('ore_chute', 'Ore Chute', rect(2400, -3616, 2720, -1664), 0, 320, 'works',
             slope={'to': -384, 'toward': 's'}, ceiling_slope={'to': -64, 'toward': 's'}, bands=[]),
        room('slag_ramp', 'Slag Ramp', rect(-256, -3136, 256, -1664), 0, 384, 'foundry',
             slope={'to': -384, 'toward': 's'}, ceiling_slope={'to': 0, 'toward': 's'},
             bands=[]),
        room('smelting', 'The Smelting Floor', rect(-1152, -5888, 1152, -3168), -384, 768, 'foundry',
             # Lane FN (2026-11-28): sunken pools here are 32 deep (were 64): a monster that falls in climbs out
             # (tests/floor_traps.py).
             levels=[{'id': 'level:channel_w', 'outline': rect(-640, -5632, -288, -3424), 'floor': -416,
                      'surface': LAVA, 'edge': CRUST},
                     {'id': 'level:channel_e', 'outline': rect(288, -5632, 640, -3424), 'floor': -416,
                      'surface': LAVA, 'edge': CRUST}],
             platforms=[{'id': 'platform:walkway', 'outline': rect(-256, -5887, 256, -3169), 'rise': 32,
                         'surface': CHITIN, 'top_surface': FLOOR, 'notes': 'The raised chitin walkway.'}],
             notes='Painting d08_a: the walkway between two molten channels, hammers, crucibles on chains.'),
        room('conveyor_w', 'West Conveyor', rect(-2304, -4704, -1184, -4320), -384, -64, 'works',
             platforms=[{'outline': rect(-2144, -4400, -1344, -4336), 'rise': 48, 'surface': IRON,
                         'top_surface': GRATE}]),
        room('quench', 'Quench Pools', rect(-3552, -5376, -2336, -3648), -384, 384, 'quench',
             levels=[{'id': f'level:trough_{k + 1}', 'outline': o, 'floor': -416, 'surface': ICHOR, 'edge': IRON}
                     for k, o in enumerate((rect(-3328, -4224, -2592, -3968), rect(-3328, -4768, -2592, -4512),
                                            rect(-3328, -5248, -2592, -5056)))],
             platforms=[{'at': [-3424, -3776], 'size': [192, 192], 'rise': 96, 'surface': IRON, 'top_surface': IRON,
                         'notes': 'The quench plinth (the Endurance cask).'}]),
        room('bay_w', 'West Capacitor Bay', ngon(BAYS['w'], 512, 8), -384, 192, 'capacitor',
             notes='Painting d08_c: the column on its grate plinth arcing to two horn electrodes.'),
        room('drain', 'Quench Drain', rect(-3456, -6848, -3072, -5408), -384, -64, 'slag',
             slope={'to': -1152, 'toward': 's'}, ceiling_slope={'to': -832, 'toward': 's'}, bands=[]),
        room('conveyor_e', 'East Conveyor', rect(1184, -4704, 2304, -4320), -384, -64, 'works',
             platforms=[{'outline': rect(1344, -4400, 2144, -4336), 'rise': 48, 'surface': IRON,
                         'top_surface': GRATE}]),
        room('armoury', 'The Armoury', rect(2336, -5376, 3552, -3648), -384, 384, 'armoury'),
        room('bay_e', 'East Capacitor Bay', ngon(BAYS['e'], 512, 8), -384, 192, 'capacitor'),
        room('hall_stair', 'Hall Stair', rect(-256, -7360, 256, -5920), -384, -64, 'foundry',
             slope={'to': -768, 'toward': 's'}, ceiling_slope={'to': -448, 'toward': 's'},
             bands=[]),
        room('yard', 'Arming Yard', rect(-1536, -8704, 1536, -7392), -768, 512, 'yard'),
        room('range', 'Proving Range', rect(1568, -8384, 3360, -7584), -768, -384, 'armoury',
             platforms=[{'at': [3150, -8240], 'size': [192, 192], 'rise': 64, 'surface': HORN,
                         'top_surface': OBSIDIAN, 'notes': 'The turret plinth.'}]),
        room('reject', 'Reject Bin', rect(3392, -8256, 3968, -7712), -768, -480, 'armoury', notes='Secret.'),
        room('slag_stair', 'Slag Stair', rect(-3040, -8384, -1568, -8000), -768, -448, 'slag',
             slope={'to': -1152, 'toward': 'w'}, ceiling_slope={'to': -832, 'toward': 'w'}, bands=[]),
        room('slag_pits', 'Slag Pits', rect(-4672, -9472, -3072, -6880), -1152, 128, 'slag',
             levels=[{'id': 'level:slag_1', 'outline': rect(-4416, -9216, -3840, -8576), 'floor': -1184,
                      'surface': LAVA, 'edge': CRUST},
                     {'id': 'level:slag_2', 'outline': rect(-3904, -7872, -3328, -7104), 'floor': -1184,
                      'surface': LAVA, 'edge': CRUST},
                     {'id': 'level:ledge', 'outline': rect(-4671, -7520, -4224, -6881), 'floor': -960,
                      'surface': CRUST, 'edge': BASALT}],
             flights=[{'from': [-4448, -7800], 'to': [-4448, -7520], 'width': 192,
                       'sides': {'height': 32, 'thickness': 16, 'surface': DRESSED}}]),
        room('bay_s', 'South Capacitor Bay', ngon(BAYS['s'], 512, 8), -1152, -576, 'capacitor'),
        room('cistern', 'Coolant Cistern', rect(-5952, -8576, -4704, -7424), -1152, -384, 'cistern',
             levels=[{'id': 'level:black_pool', 'outline': ngon((-5328, -8000), 384, 12), 'floor': -1184,
                      'surface': TAR, 'edge': DRESSED}]),
        room('anvil', 'The Anvil Hall', ANVIL, -768, 896, 'anvil',
             levels=[{'id': f'level:cable_{k}', 'outline': o, 'floor': -800, 'surface': GRATE, 'edge': IRON}
                     for k, o in ANVIL_TRENCH.items()],
             platforms=[{'outline': rect(-768, -10624, 768, -10048), 'rise': 64, 'surface': CHITIN,
                         'top_surface': OBSIDIAN, 'notes': 'The dais, first step.'},
                        {'outline': rect(-512, -10624, 512, -10304), 'base': 64, 'rise': 64, 'surface': CHITIN,
                         'top_surface': OBSIDIAN, 'notes': 'The dais, second step (the great anvil).'}] +
                       [{'outline': rect(x - 96, -10716, x + 96, -10524), 'rise': 64, 'surface': HORN,
                         'top_surface': OBSIDIAN, 'notes': 'A turret plinth.'} for x in (-1150, 1150)],
             ceiling_levels=[{'outline': rect(-1024, -10624, 1024, -9120), 'ceiling': 1280, 'top_scale': [0.3, 1],
                             'edge': CALM}],
             notes='Painting d08_b: the Forgemaster at his anvil, the green trenches, the Great Forge behind.'),
        room('vault', 'Forge Vault', rect(576, -11808, 1344, -11040), -768, -384, 'armoury'),
    ]
    by = {r['id']: r for r in rs}
    # Horn arch over the exit (four tusks, two each side) in the Gate of Horns.
    for x in (-250, -150, 150, 250):
        by['room:gate'].setdefault('platforms', []).extend(horn([x, -56], height=280 if abs(x) == 150 else 220,
                                                                 base=64))
    sm = by['room:smelting']
    for x, y in SMELT_HAMMERS:
        sm['platforms'].extend(anvil_block((x, y)))
    # Horn tusks along the walkway's edges (painting d08_a), every 448.
    for y in range(-3948, -5700, -448):
        for x in (-232, 232):
            # V-DL (#7): curved ivory tusks leaning out over the channels, not striped cones (the first pair, at the
            # door, filled the painting camera's view).
            RIB_DECOS.append(vdl.tusk(f'walk_tusk_{"w" if x < 0 else "e"}{-y}', 'room:smelting', [x, y], 168,
                                      0 if x < 0 else 180, base=32))
    anv = by['room:anvil']
    for x, y in ANVIL_HAMMERS:
        anv['platforms'].extend(anvil_block((x, y)))
    anv['platforms'].extend(anvil_block((0, -10480), foot=128))
    for k, (rm, x, y, axis, inward) in enumerate(RACKS):
        by['room:' + rm].setdefault('platforms', []).extend(rack(k + 1, x, y, axis, inward))
    # The capacitor plinths.
    for k, c in BAYS.items():
        by['room:' + BAY_ROOM[k]].setdefault('platforms', []).extend(column_plinth(c))
    ops = [
        arch(op('gate', 'ore_hall', 320, 320), 96),
        op('ore_hall', 'bellows', 288, 320),
        op('bellows', 'soot', 192, 224),
        op('bellows', 'bellows_ramp', 256, 288),
        op('bellows_ramp', 'quench', 256, 288),
        op('ore_hall', 'ore_store', 288, 320),
        op('ore_store', 'conduit_n', 224, 256),
        op('conduit_n', 'bay_n', 224, 256),
        op('ore_store', 'ore_chute', 256, 288),
        op('ore_chute', 'armoury', 256, 288),
        arch(op('ore_hall', 'slag_ramp', 384, 288), 64),
        arch(op('slag_ramp', 'smelting', 384, 320), 0) if False else op('slag_ramp', 'smelting', 384, 320),
        op('smelting', 'conveyor_w', 288, 256),
        op('conveyor_w', 'quench', 288, 256),
        op('quench', 'bay_w', 224, 256),
        op('quench', 'drain', 256, 288),
        op('smelting', 'conveyor_e', 288, 256),
        op('conveyor_e', 'armoury', 288, 256),
        op('armoury', 'bay_e', 224, 256),
        op('smelting', 'hall_stair', 384, 288),
        op('hall_stair', 'yard', 384, 288),
        op('yard', 'range', 288, 320),
        op('range', 'reject', 192, 224),
        op('yard', 'slag_stair', 288, 288),
        op('slag_stair', 'slag_pits', 288, 288),
        op('drain', 'slag_pits', 256, 288),
        op('slag_pits', 'bay_s', 224, 256),
        op('slag_pits', 'cistern', 256, 288),
        op('yard', 'anvil', 512, 384),
        op('anvil', 'vault', 320, 288, along=0.89),
    ]
    by_op = {o['id']: o for o in ops}
    # The vault's shutter sits east of the Great Forge on the anvil's south wall (x 640 ... 960).
    by_op['open:anvil_vault']['along'] = 0.5
    themes = [
        {'id': 'theme:forge_gate', 'wall': DRESSED, 'floor': OBSIDIAN, 'ceiling': CHITIN,
         'bands': [{'height': 128, 'surface': BASALT}], 'reveal': HORN,
         'door': JAW},
        {'id': 'theme:works', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': IRON,
         'bands': [{'height': 96, 'surface': BASALT}], 'reveal': GIRDER,
         'door': IRON_FIT},
        {'id': 'theme:foundry', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': CALM,
         'bands': [{'height': 128, 'surface': DRESSED}], 'reveal': GIRDER, 'door': IRON_FIT},
        {'id': 'theme:quench', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': IRON,
         'bands': [{'height': 128, 'surface': DRESSED}], 'reveal': GIRDER, 'door': IRON_FIT},
        {'id': 'theme:capacitor', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': CALM,
         'bands': [{'height': 128, 'surface': IRON}], 'reveal': GIRDER, 'door': IRON_FIT},
        {'id': 'theme:armoury', 'wall': IRON, 'floor': OBSIDIAN, 'ceiling': CHITIN,
         'bands': [{'height': 96, 'surface': DRESSED}], 'reveal': GIRDER, 'door': IRON_FIT},
        {'id': 'theme:yard', 'wall': DRESSED, 'floor': FLOOR, 'ceiling': BASALT,
         'bands': [{'height': 128, 'surface': BASALT}], 'reveal': HORN, 'door': JAW},
        {'id': 'theme:slag', 'wall': DRESSED, 'floor': CRUST, 'ceiling': BASALT,
         'bands': [{'height': 160, 'surface': CRUST}, {'height': 704, 'surface': BASALT},
                   {'height': 768, 'surface': GIRDER}], 'reveal': DRESSED, 'door': IRON_FIT},
        {'id': 'theme:cistern', 'wall': DRESSED, 'floor': FLOOR, 'ceiling': CALM,
         'bands': [{'height': 64, 'surface': GIRDER}], 'reveal': GIRDER, 'door': IRON_FIT},
        {'id': 'theme:anvil', 'wall': CHITIN, 'floor': OBSIDIAN, 'ceiling': CALM,
         'bands': [{'height': 128, 'surface': DRESSED}], 'reveal': HORN, 'door': JAW},
    ]
    opening_finishes(rs, themes, ops, FLOOR, 32)
    exit_frame(by['room:gate'], 'north', DRESSED, {**GIRDER, 'offset': [16, 24]}, width=192, jamb_width=16)
    form(rs, ops)
    for r in rs:
        r.setdefault('ambient', ROOM_AMBIENT)
    # Darker corners where the light is a glow of its own (lava, the coil, the trench), lighter none.
    for key, amb in (('smelting', 14), ('anvil', 13), ('slag_pits', 14), ('bay_n', 19), ('bay_w', 19),
                     ('bay_e', 19), ('bay_s', 19), ('cistern', 17), ('vault', 17), ('yard', 17), ('armoury', 17)):
        by['room:' + key]['ambient'] = amb
    return {'format': 0, 'themes': themes, 'defaults': {'theme': 'theme:works', 'ambient': ROOM_AMBIENT},
            'rooms': rs, 'openings': ops}


def bay_form(r, c, spans):
    """A capacitor bay (painting d08_c): chitin piers at the side middles, a raised ribbed dome, the iron dado,
    framed panels of calm flesh above it on the sides without the door, and two horn electrodes."""
    poly = r['outline']
    floor = r['floor']
    h = r['ceiling'] - floor
    door = {i for i, *_ in spans.get(r['id'], [])}
    # No pier on the door's side: a pier at that side's middle stands in the doorway.
    # (ngon_piers counts sides from the normal at 90 degrees, the outline's edge i faces 135 + 45 i: side i + 1.)
    ngon_piers(r, c, 512, 8, pier=(112, 48), frieze=64, pier_surface=CHITIN, flank=BONE,
               skip={(i + 1) % 8 for i in door})
    # The octagon's sides are 392 long: the dado and the plates take their own scale (two whole repeats a side), the
    # flesh panels run the whole side between the girder strips (no plated run ends mid-tile).
    r['bands'] = []
    for i in range(8):
        p0, ux, uy, ln = edge(poly, i)
        scale = round(ln / 512, 5)
        panels = wall_entry(r, i)
        cuts = sorted((lo, hi) for e, lo, hi, b, t in spans.get(r['id'], []) if e == i)
        x = 0.0
        for lo, hi in cuts + [(ln, ln)]:
            if lo - x >= 16:
                panels.append({'offset': q(x), 'length': q(lo) - q(x), 'bottom': 0, 'height': 128,
                               'surface': {**IRON, 'scale': scale, 'offset': [q(x / scale) % 256, 0]}})
            x = max(x, hi)
        if i not in door:
            panels += [{'offset': 0, 'length': q(ln), 'bottom': 128, 'height': 24, 'surface': GIRDER},
                       {'offset': 0, 'length': q(ln), 'bottom': 152, 'height': h - 152 - 112,
                        'surface': CALM if i % 2 else FLESH},
                       {'offset': 0, 'length': q(ln), 'bottom': h - 112, 'height': 24, 'surface': GIRDER}]
        r.setdefault('walls', [])
        w = next(w for w in r['walls'] if w['wall'] == i)
        w['surface'] = {**CHITIN, 'scale': scale}
        frieze(r, i, spans, h - 64, 64)
    apex = r['ceiling'] + 256
    r.setdefault('ceiling_levels', []).append({'ceiling': apex, 'top_scale': 0.35, 'edge': CALM})
    r['beams'] = r.get('beams', []) + dome_ribs(c, 512, 8, r['ceiling'], apex, 0.35, spring=96, width=64, depth=48,
                                                count=8, start_angle=112.5, crown=True)
    # Horn electrodes (paint-over 07): a chitin bracket on the wall and a horn reaching out toward the column, on the
    # two sides square to the door's axis; a green cable trench from the plinth to the door.
    ax = math.radians(BAY_DOOR_ANGLE[r['id'][9]])
    beams = r.setdefault('beams', [])
    for side in (1, -1):
        a = ax + side * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        pt = lambda d: [q(c[0] + d * ca), q(c[1] + d * sa)]  # noqa: E731
        r.setdefault('platforms', []).append({'at': pt(440), 'size': [80, 80], 'base': 256, 'rise': 128,
                                              'surface': CHITIN, 'top_surface': CHITIN})
        beams += [{'path': [pt(466), pt(340)], 'width': 72, 'depth': 64, 'bottom': floor + 288,
                   'bottom_end': floor + 280, 'surface': HORN},
                  {'path': [pt(340), pt(262)], 'width': 36, 'depth': 32, 'bottom': floor + 292,
                   'bottom_end': floor + 316, 'surface': HORN}]
    # The arcs (painting d08_c): a glowing coil-trim strand a side (one piece: a joint steps the trim's phase), from
    # inside the column at its arc socket (z + 420 over the plinth) to each horn's tip; parts of one mount, hidden when
    # the column dies (evt.Beam drew nothing in the indoor tour captures).
    kk = r['id'][9]
    mount = f'platform:arcs_{kk}'
    r['platforms'].append({'id': mount, 'at': [q(c[0]), q(c[1])], 'size': [48, 48], 'base': 504, 'rise': 24,
                           'surface': COIL_HALF, 'top_surface': COIL_HALF,
                           'notes': 'Inside the column model: the arc strands are its parts.'})
    for side in (1, -1):
        a = ax + side * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        pt = lambda d: [q(c[0] + d * ca), q(c[1] + d * sa)]  # noqa: E731
        beams.append({'part_of': mount, 'path': [pt(40), pt(258)], 'width': 12, 'depth': 12, 'bottom': floor + 508,
                      'bottom_end': floor + 318, 'surface': COIL_HALF})
    ca, sa = math.cos(ax), math.sin(ax)
    x0, y0 = c[0] + 196 * ca, c[1] + 196 * sa
    x1, y1 = c[0] + 452 * ca, c[1] + 452 * sa
    hw = 64
    if abs(ca) > 0.5:
        outline = rect(q(min(x0, x1)), q(c[1] - hw), q(max(x0, x1)), q(c[1] + hw))
    else:
        outline = rect(q(c[0] - hw), q(min(y0, y1)), q(c[0] + hw), q(max(y0, y1)))
    r.setdefault('levels', []).append({'id': 'level:trench_' + r['id'][9], 'outline': outline, 'floor': floor - 32,
                                       'surface': GRATE, 'edge': COIL_HALF})


def form(rs, ops):
    by = {r['id']: r for r in rs}
    spans = door_spans(rs, ops)
    spans['room:gate'].append((2, 448 - 128, 448 + 128, 0, 288))     # the exit, north wall (edge 2)
    hive = dict(pier_surface=CHITIN, flank=BONE, pier_base=DRESSED, split=True)
    # Gate of Horns: dressed basalt with chitin piers and calm panels, a low ribbed vault.
    hive_bays(by['room:gate'], spans, bay=320, band=128, frieze=64, panel=CALM, **hive)
    rib_vault(by['room:gate'], 128, [-300, -100, 100, 300], axis='x', gap=96, scale=0.35, width=56, spring=96,
              edge=CHITIN)
    # The works: chitin bays framing iron machine panels and calm flesh by turns, iron ceiling with girder beams.
    for key, bay in (('ore_hall', 384), ('bellows', 360), ('ore_store', 360), ('soot', 300)):
        r = by['room:' + key]
        low = key == 'soot'
        hive_bays(r, spans, bay=bay, band=64 if low else 96, frieze=48 if low else 64, panel=CALM, panel_alt=IRON,
                  **hive)
        xs = [p[0] for p in r['outline']]
        ys = [p[1] for p in r['outline']]
        beams = r.setdefault('beams', [])
        for k in range(1, 4):
            x = q(min(xs) + (max(xs) - min(xs)) * k / 4)
            beams.append({'path': [[x, min(ys) + 2], [x, max(ys) - 2]], 'width': 64, 'depth': 48,
                          'bottom': r['ceiling'] - 48, 'surface': GIRDER})
    # The bellows: two membrane bags on chitin frames, breathing into iron pipes down into the floor.
    bel = by['room:bellows']
    for x in (-2380, -1700):
        bel.setdefault('platforms', []).extend([
            {'at': [x, -1000], 'size': [320, 160], 'rise': 32, 'surface': CHITIN, 'top_surface': CHITIN},
            {'at': [x, -1000], 'size': [288, 144], 'top_size': [192, 112], 'base': 32, 'rise': 224, 'surface': SKIN,
             'top_surface': CHITIN, 'end_surface': SKIN},
            {'at': [x, -1000], 'size': [224, 160], 'base': 256, 'rise': 24, 'surface': CHITIN,
             'top_surface': CHITIN},
            {'at': [x, -1120], 'size': [48, 48], 'rise': 200, 'surface': IRON, 'top_surface': IRON}])
    # The conveyors and ramps: strips (a ramp's walls take no panel bottoms).
    for key in ('conveyor_w', 'conveyor_e'):
        hive_bays(by['room:' + key], spans, bay=320, band=96, frieze=48, panel=IRON, panel_alt=CALM, **hive)
    for key in ('bellows_ramp', 'ore_chute', 'slag_ramp', 'hall_stair'):
        stripes(by['room:' + key], spans, panels=(CALM, IRON, BONE))
    for key in ('drain', 'slag_stair'):
        stripes(by['room:' + key], spans, panels=(BASALT, CRUST, CHITIN))
    # The ore chute's dry trough on the west wall (raking iron).
    by['room:ore_chute']['beams'] = [{'path': [[2440, -1700], [2440, -3580]], 'width': 64, 'depth': 40,
                                      'bottom': 160, 'bottom_end': -224, 'surface': IRON}]
    # Ribs across every ramp, following its ceiling down.
    for key, (y0, y1, x0, x1, c0, c1) in {'slag_ramp': (-1664, -3136, -254, 254, 384, 0),
                                          'hall_stair': (-5920, -7360, -254, 254, -64, -448),
                                          'bellows_ramp': (-1664, -3616, -2718, -2402, 320, -64),
                                          'ore_chute': (-1664, -3616, 2402, 2718, 320, -64)}.items():
        r = by['room:' + key]
        r.setdefault('beams', [])
        for t in (0.25, 0.5, 0.75):
            y = q(y0 + (y1 - y0) * t)
            c = c0 + (c1 - c0) * t
            r['beams'].append({'path': [[x0, y], [x1, y]], 'width': 48, 'depth': 40, 'bottom': q(c - 72),
                               'surface': BONE})

    # The Smelting Floor (painting d08_a): chitin piers and girder-framed calm panels on the long walls with horn
    # tusks on the piers, a raised ribbed vault of bone over the walkway, girder crossbeams carrying the chains.
    sm = by['room:smelting']
    hive_bays(sm, spans, bay=448, band=128, frieze=96, panel=CALM, panel_alt=VEINED, **hive)
    apex = 768 + 320
    sm.setdefault('ceiling_levels', []).append({'outline': rect(-1024, -5760, 1024, -3296), 'ceiling': apex,
                                                'top_scale': [0.3, 1], 'edge': CALM})
    # V-DL (LOOK_BACKLOG #1, #11): curved ivory ribs under the raised vault (paint-over d08_smelting).
    prof = vdl.vault_profile(768, apex - 768, 1152, 128, 0.3)
    for y in (-3400, -3848, -4296, -4744, -5192, -5640):
        RIB_DECOS.append(vdl.rib(f'rib_smelting_{-y}', 'room:smelting', (0, y), 'x', 1112, prof, sm['floor'],
                                 target=300))
    for x in (-832, 832):
        sm.setdefault('beams', []).append({'path': [[x, -3200], [x, -5856]], 'width': 96, 'depth': 64,
                                           'bottom': 768 - 160, 'surface': GIRDER})
    for k, (x, y) in enumerate(CRUCIBLES[:1]):
        # V-DL (#11): one crucible tipped and pouring, the other upright (the two pours read as a pair of posts).
        sgn = -1 if x < 0 else 1
        # VD3 (look pass): a thin stream from the tipped lip (about 600 over the floor) down to the channel's rim
        # (a platform cannot start below its room's floor), not a full-height lava pillar beside the crucible.
        sm['platforms'].append({'id': f'platform:pour_{k + 1}', 'at': [x + sgn * 96, y], 'size': [24, 40],
                                'base': 0, 'rise': 600, 'solid': False,
                                'surface': {**LAVA, 'flow': 'down'}, 'top_surface': {**LAVA, 'flow': 'down'},
                                'notes': 'The pour: molten metal from the tipped crucible down into its channel.'})
    for x, y in CRUCIBLES:
        # The crucibles' chains: thin iron bars from the girder down to the crucible's rim.
        for dx in (-80, 80):
            sm['platforms'].append({'at': [x + dx, y], 'size': [16, 16], 'base': 680, 'rise': 300, 'surface': IRON,
                                    'top_surface': IRON})
    # Green capacitor lanterns on the four corner piers and fire baskets hung on chains (paint-over 04).
    for x, y in ((-1060, -3260), (1060, -3260), (-1060, -5800), (1060, -5800)):
        sm['platforms'] += [
            {'at': [x, y], 'size': [112, 112], 'top_size': [64, 64], 'rise': 400, 'surface': CHITIN,
             'top_surface': CHITIN, 'end_surface': BONE},
            # V-DL (#11): green glowing lantern glass (the coil trim's energy band), not a grey grate.
            {'at': [x, y], 'size': [96, 96], 'base': 400, 'rise': 192, 'surface': COIL_HALF, 'top_surface': CHITIN},
            {'at': [x, y], 'size': [128, 128], 'top_size': [16, 16], 'base': 592, 'rise': 128, 'surface': CHITIN,
             'top_surface': CHITIN}]
    for x, y in ((-700, -3560), (700, -3560), (-700, -5480), (700, -5480)):
        sm['platforms'] += [
            {'at': [x, y], 'size': [96, 96], 'top_size': [160, 160], 'base': 520, 'rise': 64, 'surface': IRON,
             'top_surface': CRUST},
            {'at': [x, y], 'size': [16, 16], 'base': 584, 'rise': 640 - 8, 'surface': IRON, 'top_surface': IRON}]
    # Horn tusks on the piers (the painting's bone spurs).
    # Quench Pools: chitin bays with calm panels, iron ceiling.
    hive_bays(by['room:quench'], spans, bay=384, band=128, frieze=64, panel=CALM, panel_alt=IRON, **hive)
    # Armoury: iron walls with chitin piers and calm panels by turns (the racks stand in front).
    hive_bays(by['room:armoury'], spans, bay=384, band=96, frieze=64, panel=CALM, panel_alt=CHITIN, **hive)
    rg = by['room:range']
    for y in (-7700, -8260):
        rg.setdefault('platforms', []).extend(horn([3280, y], height=200, base=64, surface=BONE))
        rg['platforms'].append({'at': [3280, y], 'size': [120, 24], 'base': 150, 'rise': 28, 'surface': BONE,
                                'top_surface': BONE})
    for key in ('range', 'reject', 'vault'):
        hive_bays(by['room:' + key], spans, bay=320, band=96, frieze=48, panel=CALM, panel_alt=CHITIN, **hive)
    # The capacitor bays.
    for k, c in BAYS.items():
        bay_form(by['room:' + BAY_ROOM[k]], c, spans)
    cr = by['room:conduit_n']
    hive_bays(cr, spans, bay=296, band=128, frieze=48, panel=CALM, **hive)
    # The Arming Yard: dressed basalt with chitin piers, calm panels, a girder frieze; the gantry cradle.
    yd = by['room:yard']
    hive_bays(yd, spans, bay=448, band=128, frieze=64, panel=CALM, panel_alt=CHITIN, **hive)
    for x, y in ((-288, -7726), (288, -7726), (-288, -8174), (288, -8174)):
        yd.setdefault('platforms', []).append({'at': [x, y], 'size': [64, 64], 'rise': 704, 'surface': CHITIN,
                                               'top_surface': CHITIN, 'end_surface': BONE})
    yd.setdefault('beams', []).extend([
        {'path': [[-320, -7726], [320, -7726]], 'width': 64, 'depth': 64, 'bottom': -96, 'surface': GIRDER},
        {'path': [[-320, -8174], [320, -8174]], 'width': 64, 'depth': 64, 'bottom': -96, 'surface': GIRDER},
        {'path': [[-288, -7700], [-288, -8200]], 'width': 64, 'depth': 64, 'bottom': -96, 'surface': GIRDER},
        {'path': [[288, -7700], [288, -8200]], 'width': 64, 'depth': 64, 'bottom': -96, 'surface': GIRDER}])
    for x in (-1100, -600, 600, 1100):
        yd['beams'].append({'path': [[x, -7394], [x, -8702]], 'width': 72, 'depth': 56, 'bottom': 512 - 56,
                            'surface': GIRDER})
    # Slag Pits and the stairs: rough basalt over a glowing crust foot.
    # Coolant Cistern: dressed basalt with iron pipe panels and calm flesh, coolant pipes down into the pool.
    ci = by['room:cistern']
    hive_bays(ci, spans, bay=384, band=64, frieze=64, panel=IRON, panel_alt=CALM, **hive)
    for a in range(0, 360, 60):
        x = -5328 + 440 * math.cos(math.radians(a + 30))
        y = -8000 + 440 * math.sin(math.radians(a + 30))
        ci.setdefault('platforms', []).append({'at': [q(x), q(y)], 'size': [40, 40], 'base': 520, 'rise': 248,
                                               'surface': IRON, 'top_surface': IRON})
    # The Anvil Hall (painting d08_b): chitin bays with calm panels, horn tusks on the piers, bone ribs over the raised
    # ceiling, the Great Forge's lava fall behind an iron grille in the south wall.
    anv = by['room:anvil']
    hive_bays(anv, spans, bay=448, band=128, frieze=96, panel=VEINED, panel_alt=DRESSED, skip=(0,), **hive)
    prof = vdl.vault_profile(896, 1280 - 896, 1408, 384, 0.3)
    for y in (-9300, -9700, -10100, -10500):
        RIB_DECOS.append(vdl.rib(f'rib_anvil_{-y}', 'room:anvil', (0, y), 'x', 1368, prof, anv['floor']))
    forge = wall_entry(anv, 0)          # edge 0: the south wall, from (-1024, -11008) east
    # V-DL (#12): the forge mouth's head steps in (a round-topped grate, painting d08_b), framed in ivory.
    forge += [{'offset': 640, 'length': 768, 'bottom': 0, 'height': 640, 'surface': LAVA,
               'notes': 'The Great Forge: a lava fall behind its grille.'},
              {'offset': 768, 'length': 512, 'bottom': 640, 'height': 128, 'surface': LAVA},
              {'offset': 600, 'length': 40, 'bottom': 0, 'height': 640, 'surface': IVORY},
              {'offset': 1408, 'length': 40, 'bottom': 0, 'height': 640, 'surface': IVORY},
              {'offset': 600, 'length': 168, 'bottom': 640, 'height': 32, 'surface': IVORY},
              {'offset': 1280, 'length': 168, 'bottom': 640, 'height': 32, 'surface': IVORY},
              {'offset': 728, 'length': 40, 'bottom': 672, 'height': 96, 'surface': IVORY},
              {'offset': 1280, 'length': 40, 'bottom': 672, 'height': 96, 'surface': IVORY},
              {'offset': 728, 'length': 592, 'bottom': 768, 'height': 32, 'surface': IVORY},
              {'offset': 0, 'length': 512, 'bottom': 128, 'height': 24, 'surface': GIRDER},
              {'offset': 0, 'length': 512, 'bottom': 152, 'height': 600, 'surface': CALM},
              {'offset': 0, 'length': 512, 'bottom': 752, 'height': 24, 'surface': GIRDER}]
    # The grille's bars stand in front of the lava (solid: the party cannot walk into the forge).
    for k in range(9):
        x = -384 + 96 * k
        anv['platforms'].append({'at': [x, -10992], 'size': [24, 24], 'rise': 768 if abs(x) < 256 else 640,
                                 'surface': IRON, 'top_surface': IRON})
    for z in (192, 416):
        anv.setdefault('beams', []).append({'path': [[-390, -10992], [390, -10992]], 'width': 24, 'depth': 24,
                                            'bottom': -768 + z, 'surface': IRON})
    # Horns flanking the forge mouth (the painting's two great tusks).
    for x in (-480, 480):
        RIB_DECOS.append(vdl.tusk(f'forge_horn_{"w" if x < 0 else "e"}', 'room:anvil', [x * 1.15, -10900], 800,
                                  180 if x < 0 else 0, model='hh_vdl_horn'))


def objects():
    ff = 'hh_horn_fire_bowl'
    # Lane BZ (2026-11-28): bowls and ore heaps off doorways, the racks, the slag chest and the conduit (its bowl
    # now in the bay beyond, the conduit 256 wide); tests/deco_clearance.py.
    bowls = [('gate_w', 'gate', [-330, -110]), ('gate_e', 'gate', [330, -110]),
             ('ore_1', 'ore_hall', [-1200, -900]), ('ore_2', 'ore_hall', [1200, -900]),
             ('ore_3', 'ore_hall', [-300, -1560]), ('ore_4', 'ore_hall', [300, -1560]),
             ('store_1', 'ore_store', [1400, -950]), ('store_2', 'ore_store', [2650, -1550]),
             ('armoury_1', 'armoury', [2482, -3750]), ('armoury_2', 'armoury', [3402, -5240]),
             ('yard_1', 'yard', [-1430, -7500]), ('yard_2', 'yard', [1430, -7500]),
             ('yard_3', 'yard', [-1430, -8600]), ('yard_4', 'yard', [1430, -8600]),
             ('anvil_1', 'anvil', [-1250, -9200]), ('anvil_2', 'anvil', [1250, -9200]),
             ('soot', 'soot', [-3300, -1100]), ('armoury_mid', 'armoury', [2944, -4512]),
             ('yard_5', 'yard', [-1450, -8050]), ('yard_6', 'yard', [1226, -8170]),
             ('cistern_1', 'cistern', [-5850, -7520]), ('cistern_2', 'cistern', [-5850, -8480]),
             ('vault', 'vault', [1250, -11140]), ('bellows', 'bellows', [-2050, -950]),
             ('range', 'range', [1680, -8280]), ('conduit', 'bay_n', [4100, -1400]),
             ('bay_n', 'bay_n', [4100, -1020]), ('bay_w', 'bay_w', [-3700, -4290]), ('bay_e', 'bay_e', [3700, -4290]),
             ('bay_s', 'bay_s', [-4100, -9620]), ('yard_7', 'yard', [-700, -7480]), ('yard_8', 'yard', [700, -7480]),
             ('slag', 'slag_pits', [-3200, -7224]), ('armoury_n', 'armoury', [2500, -5280])]
    decorations = [{'id': f'deco:fire_{k}', 'room': 'room:' + rm, 'at': at, 'decoration': ff} for k, rm, at in bowls]
    # Weapon racks (the Armoury's forge-locked racks; the Range's misfires; the vault's own rack).
    # Star-iron ore on the belts and in the store (glowing scoria).
    for k, (rm, at, fh) in enumerate((('ore_hall', [-800, -968], 48), ('ore_hall', [-560, -1512], 48),
                                       ('ore_hall', [700, -968], 48), ('ore_hall', [760, -1512], 48),
                                       ('ore_store', [1780, -1500], 0), ('ore_store', [2300, -1000], 0),
                                       ('ore_store', [2180, -1450], 0), ('conveyor_e', [1700, -4368], -336))):
        d = {'id': f'deco:ore_{k + 1}', 'room': 'room:' + rm, 'at': at, 'decoration': 'hh_hot_scoria'}
        if fh:
            d['floor_height'] = fh
        decorations.append(d)
    decorations += [
        {'id': 'deco:pool_black', 'room': 'room:cistern', 'at': [-5328, -8000], 'decoration': 'hh_pool_black'},
        {'id': 'deco:scoria_slag', 'room': 'room:slag_pits', 'at': [-3468, -9212], 'decoration': 'hh_hot_scoria'},
        {'id': 'deco:vent_bellows', 'room': 'room:bellows', 'at': [-2050, -1500], 'decoration': 'hh_imp_vent'},
    ]
    casks = [('soot', 'room:soot', [-3300, -1420], 'speed', None),
             ('quench', 'room:quench', [-3424, -3776], 'endurance', -288),
             ('armoury', 'room:armoury', [3400, -3760], 'might', None),
             ('reject', 'room:reject', [3880, -8160], 'accuracy', None)]
    for key, rm, at, stat, fh in casks:
        d = {'id': f'deco:cask_{key}', 'room': rm, 'at': at, 'decoration': f'hh_ichor_cask_{stat}'}
        if fh is not None:
            d['floor_height'] = fh
        decorations.append(d)

    green = [140, 255, 120]
    lights = [
        {'id': 'light:gate_glow', 'room': 'room:gate', 'at': [0, -600], 'height': 120, 'radius': 500,
         'color': [255, 110, 40], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.3}},
        {'id': 'light:ore_glow_w', 'room': 'room:ore_hall', 'at': [-760, -1220], 'height': 120, 'radius': 400,
         'color': [255, 140, 60]},
        {'id': 'light:ore_glow_e', 'room': 'room:ore_hall', 'at': [760, -1220], 'height': 120, 'radius': 400,
         'color': [255, 140, 60]},
        {'id': 'light:bellows_grate_1', 'room': 'room:bellows', 'at': [-2380, -1400], 'height': 24, 'radius': 450,
         'color': [255, 120, 40], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.5}},
        {'id': 'light:bellows_grate_2', 'room': 'room:bellows', 'at': [-1700, -1400], 'height': 24, 'radius': 450,
         'color': [255, 120, 40], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.45}},
        {'id': 'light:soot', 'room': 'room:soot', 'at': [-3088, -1264], 'height': 24, 'radius': 350,
         'color': [255, 120, 40]},
        {'id': 'light:bellows_ramp_1', 'room': 'room:bellows_ramp', 'at': [-2440, -2200], 'height': 120,
         'radius': 300, 'color': [255, 110, 40]},
        {'id': 'light:bellows_ramp_2', 'room': 'room:bellows_ramp', 'at': [-2440, -3100], 'height': 120,
         'radius': 300, 'color': [255, 110, 40]},
        {'id': 'light:conduit_1', 'room': 'room:conduit_n', 'at': [3150, -1328], 'height': 8, 'radius': 300,
         'color': green, 'pulse': {'intensity': [0.6, 1.0], 'frequency': 1.6}},
        {'id': 'light:conduit_2', 'room': 'room:conduit_n', 'at': [3600, -1328], 'height': 8, 'radius': 300,
         'color': green, 'pulse': {'intensity': [0.6, 1.0], 'frequency': 1.5}},
        {'id': 'light:slag_ramp', 'room': 'room:slag_ramp', 'at': [0, -2900], 'height': 40, 'radius': 400,
         'color': [255, 100, 30]},
        {'id': 'light:quench_drain_1', 'room': 'room:drain', 'at': [-3400, -5800], 'height': 40, 'radius': 300,
         'color': [255, 70, 40]},
        {'id': 'light:quench_drain_2', 'room': 'room:drain', 'at': [-3400, -6500], 'height': 40, 'radius': 300,
         'color': [255, 70, 40]},
        {'id': 'light:hall_stair_1', 'room': 'room:hall_stair', 'at': [-220, -6300], 'height': 24, 'radius': 300,
         'color': [255, 100, 30]},
        {'id': 'light:hall_stair_2', 'room': 'room:hall_stair', 'at': [220, -7000], 'height': 24, 'radius': 300,
         'color': [255, 100, 30]},
        {'id': 'light:gantry', 'room': 'room:yard', 'at': [0, -7950], 'height': 600, 'radius': 800,
         'color': [255, 100, 40]},
        {'id': 'light:range_1', 'room': 'room:range', 'at': [1800, -7650], 'height': 280, 'radius': 400,
         'color': green},
        {'id': 'light:range_2', 'room': 'room:range', 'at': [2900, -8320], 'height': 280, 'radius': 400,
         'color': green},
        {'id': 'light:reject', 'room': 'room:reject', 'at': [3700, -7984], 'height': 200, 'radius': 300,
         'color': green},
        {'id': 'light:slag_stair', 'room': 'room:slag_stair', 'at': [-2300, -8192], 'height': 24, 'radius': 400,
         'color': [255, 100, 30]},
        {'id': 'light:pool', 'room': 'room:cistern', 'at': [-5328, -8000], 'height': 52, 'radius': 900,
         'color': [120, 200, 60], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.15}},
        {'id': 'light:forge', 'room': 'room:anvil', 'at': [0, -10850], 'height': 320, 'radius': 1400,
         'color': [255, 100, 30], 'pulse': {'intensity': [0.75, 1.0], 'frequency': 0.25}},
        {'id': 'light:forge_embers', 'room': 'room:anvil', 'at': [0, -10850], 'height': 160, 'radius': 400,
         'color': [200, 60, 20], 'on': False},
        {'id': 'light:vault_1', 'room': 'room:vault', 'at': [700, -11700], 'height': 250, 'radius': 400,
         'color': green},
        {'id': 'light:vault_2', 'room': 'room:vault', 'at': [1220, -11150], 'height': 250, 'radius': 400,
         'color': green},
    ]
    # Ember glow pooled round the fire bowls of the rooms the bowls alone leave grey (CALIBRATION round 3: a light
    # only where a source is seen).
    for k, rm, at in bowls:
        if rm in ('armoury', 'yard', 'cistern', 'vault', 'bellows', 'range'):
            lights.append({'id': f'light:bowl_{k}', 'room': 'room:' + rm, 'at': at, 'height': 96, 'radius': 650,
                           'color': [255, 70, 25], 'pulse': {'intensity': [0.75, 1.0], 'frequency': 0.35}})
    # The Smelting Floor: the channels' glow, the four corner lanterns, the crucible pours (lit while pouring).
    for k, (x, y) in enumerate(((-464, -3700), (464, -4300), (-464, -5000), (464, -5500))):
        lights.append({'id': f'light:channel_{k + 1}', 'room': 'room:smelting', 'at': [x, y], 'height': 36,
                       'radius': 800, 'color': [255, 110, 30], 'pulse': {'intensity': [0.7, 1.0],
                                                                        'frequency': 0.2 + 0.03 * k}})
    for k, (x, y) in enumerate(((-1060, -3260), (1060, -3260), (-1060, -5800), (1060, -5800))):
        lights.append({'id': f'light:lantern_{k + 1}', 'room': 'room:smelting', 'at': [x, y], 'height': 496,
                       'radius': 400, 'color': green, 'pulse': {'intensity': [0.8, 1.0], 'frequency': 1.2 + 0.1 * k}})
    for k, (x, y) in enumerate(((-700, -3560), (700, -3560), (-700, -5480), (700, -5480))):
        lights.append({'id': f'light:basket_{k + 1}', 'room': 'room:smelting', 'at': [x, y], 'height': 640,
                       'radius': 650, 'color': [255, 120, 40], 'pulse': {'intensity': [0.75, 1.0],
                                                                        'frequency': 0.4 + 0.05 * k}})
    for k, (x, y) in enumerate(CRUCIBLES[:1]):
        lights.append({'id': f'light:pour_{k + 1}', 'room': 'room:smelting', 'at': [x, y], 'height': 200,
                       'radius': 560, 'color': [255, 150, 50], 'pulse': {'intensity': [0.8, 1.0], 'frequency': 0.6}})
    for k, (x, y) in enumerate(((-2960, -4096), (-2960, -4640), (-2960, -5152))):
        lights.append({'id': f'light:trough_{k + 1}', 'room': 'room:quench', 'at': [x, y], 'height': 24,
                       'radius': 650, 'color': [255, 70, 40], 'pulse': {'intensity': [0.7, 1.0],
                                                                       'frequency': 0.15 + 0.02 * k}})
    for k, (x, y) in enumerate(((-4000, -8900), (-3616, -7488))):
        lights.append({'id': f'light:slag_{k + 1}', 'room': 'room:slag_pits', 'at': [x, y], 'height': 24,
                       'radius': 1200, 'color': [255, 80, 20], 'pulse': {'intensity': [0.7, 1.0],
                                                                        'frequency': 0.2}})
    for k, (x, y) in enumerate(((2560, -4000), (3330, -4000), (2560, -5000), (3330, -5000))):
        lights.append({'id': f'light:armoury_lantern_{k + 1}', 'room': 'room:armoury', 'at': [x, y], 'height': 280,
                       'radius': 400, 'color': green})
    # Each column's own light (out when it dies) and its trench light in the Anvil Hall.
    for k, c in BAYS.items():
        lights.append({'id': f'light:column_{k}', 'room': 'room:' + BAY_ROOM[k], 'at': list(c), 'height': 360,
                       'radius': 520, 'color': [90, 255, 70], 'pulse': {'intensity': [0.45, 0.75], 'frequency': 1.6}})
        ta = math.radians(BAY_DOOR_ANGLE[k])
        lights.append({'id': f'light:trench_{k}', 'room': 'room:' + BAY_ROOM[k],
                       'at': [q(c[0] + 330 * math.cos(ta)), q(c[1] + 330 * math.sin(ta))], 'height': 4,
                       'radius': 380, 'color': [90, 255, 70], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 1.6}})
        lights.append({'id': f'light:plinth_{k}', 'room': 'room:' + BAY_ROOM[k], 'at': [c[0] + 1, c[1] - 1],
                       'height': 110, 'radius': 240, 'color': [90, 255, 70], 'pulse': {'intensity': [0.7, 1.0],
                                                                                    'frequency': 1.3}})
        t = ANVIL_TRENCH[k]
        ty = q((t[0][1] + t[2][1]) / 2)
        # Two glows along each trench (its wall socket and its dais end), low over the grate (paint-over 11).
        for end, x in (('a', t[0][0] + 140), ('b', t[1][0] - 140)):
            lights.append({'id': f'light:cable_{k}{end}', 'room': 'room:anvil', 'at': [q(x), ty], 'height': 12,
                           'radius': 640, 'color': [90, 255, 70],
                           'pulse': {'intensity': [0.75, 1.0], 'frequency': 1.4}})

    lancer = lambda t: row('HH Lancer ' + t)  # noqa: E731
    turret = row('HH Siege Turret A')
    fm = row('HH Forgemaster')
    monsters = [
        {'id': 'monster:gate_1', 'room': 'room:gate', 'at': [-200, -520], 'monster': row('HH Kreegan II B'),
         'group': 50, 'hostile': True, 'facing': 'n'},
        {'id': 'monster:gate_2', 'room': 'room:gate', 'at': [200, -520], 'monster': row('HH Kreegan II B'),
         'group': 50, 'hostile': True, 'facing': 'n'},
        {'id': 'monster:turret_ore_w', 'room': 'room:ore_hall', 'at': [-1100, -1520], 'monster': turret,
         'group': 51, 'hostile': True, 'facing': 'n', 'floor_height': 64},
        {'id': 'monster:turret_ore_e', 'room': 'room:ore_hall', 'at': [1100, -1520], 'monster': turret,
         'group': 51, 'hostile': True, 'facing': 'n', 'floor_height': 64},
        {'id': 'monster:magog_1', 'room': 'room:quench', 'at': [-2500, -4380], 'monster': row('HH Pyre-Gog II B'),
         'group': 52, 'hostile': True, 'facing': 'e'},
        {'id': 'monster:magog_2', 'room': 'room:quench', 'at': [-2500, -4900], 'monster': row('HH Pyre-Gog II B'),
         'group': 52, 'hostile': True, 'facing': 'e'},
        {'id': 'monster:bay_n_guard', 'room': 'room:bay_n', 'at': [4248, -1000], 'monster': lancer('B'),
         'group': 58, 'hostile': True, 'facing': 'w'},
        {'id': 'monster:bulwark', 'room': 'room:yard', 'at': [0, -7950], 'monster': row('HH Bulwark C'),
         'group': 45, 'hostile': True, 'facing': 'n'},
        {'id': 'monster:hellmaw_1', 'room': 'room:yard', 'at': [1350, -7800], 'monster': row('HH Hound II A'),
         'group': 54, 'hostile': True, 'facing': 'w'},
        {'id': 'monster:hellmaw_2', 'room': 'room:yard', 'at': [1350, -8300], 'monster': row('HH Hound II A'),
         'group': 54, 'hostile': True, 'facing': 'w'},
        {'id': 'monster:turret_range', 'room': 'room:range', 'at': [3150, -8240], 'monster': turret,
         'group': 55, 'hostile': True, 'facing': 'w', 'floor_height': -704},
        {'id': 'monster:crown_lancer_1', 'room': 'room:range', 'at': [2600, -7800], 'monster': lancer('C'),
         'group': 55, 'hostile': True, 'facing': 'w'},
        {'id': 'monster:crown_lancer_2', 'room': 'room:range', 'at': [2600, -8150], 'monster': lancer('C'),
         'group': 55, 'hostile': True, 'facing': 'w'},
        {'id': 'monster:zealot_1', 'room': 'room:slag_pits', 'at': [-4550, -7100], 'monster': row('HH Pyre-Gog II C'),
         'group': 56, 'hostile': True, 'facing': 'e', 'floor_height': -960},
        {'id': 'monster:zealot_2', 'room': 'room:slag_pits', 'at': [-4350, -7300], 'monster': row('HH Pyre-Gog II C'),
         'group': 56, 'hostile': True, 'facing': 'e', 'floor_height': -960},
        {'id': 'monster:forgemaster', 'room': 'room:anvil', 'at': [0, -10300], 'monster': fm,
         'name': 'The Forgemaster', 'group': FM_GROUP, 'hostile': True, 'facing': 'n', 'leash': 900,
         'floor_height': -704, 'carries': 11400,  # H-106: the Ember Lattice, in his corpse
         'notes': 'Leashed to his dais (the Tyrant lesson); healed by the living capacitor columns (H-74).'},
        {'id': 'monster:turret_anvil_w', 'room': 'room:anvil', 'at': [-1150, -10620], 'monster': turret,
         'group': 57, 'hostile': True, 'facing': 'n', 'floor_height': -704},
        {'id': 'monster:turret_anvil_e', 'room': 'room:anvil', 'at': [1150, -10620], 'monster': turret,
         'group': 57, 'hostile': True, 'facing': 'n', 'floor_height': -704},
    ]
    for k, (x, y) in enumerate(((2600, -4100), (2900, -4800), (3200, -4300))):
        monsters.append({'id': f'monster:heavy_lancer_{k + 1}', 'room': 'room:armoury', 'at': [x, y],
                         'monster': lancer('B'), 'group': 53, 'hostile': True, 'facing': 'w'})
    for k, c in BAYS.items():
        monsters.append({'id': f'monster:column_{k}', 'room': 'room:' + BAY_ROOM[k], 'at': list(c),
                         'monster': row('HH Capacitor Column A'), 'group': COLUMN_GROUP[k], 'hostile': True,
                         'floor_height': BAY_FLOOR[k] + 96, 'immobile': True})
    spawns = [
        {'id': 'spawn:ore_hall', 'room': 'room:ore_hall', 'at': [0, -1300], 'slot': 1},
        {'id': 'spawn:bellows', 'room': 'room:bellows', 'at': [-2050, -1250], 'slot': 3},
        {'id': 'spawn:bellows_ramp', 'room': 'room:bellows_ramp', 'at': [-2560, -2700], 'slot': 3},
        {'id': 'spawn:ore_store', 'room': 'room:ore_store', 'at': [2030, -1250], 'slot': 1},
        {'id': 'spawn:conduit', 'room': 'room:conduit_n', 'at': [3400, -1200], 'slot': 2},
        {'id': 'spawn:ore_chute', 'room': 'room:ore_chute', 'at': [2560, -2700], 'slot': 1},
        {'id': 'spawn:smelt_n', 'room': 'room:smelting', 'at': [-850, -3500], 'slot': 2},
        {'id': 'spawn:smelt_s', 'room': 'room:smelting', 'at': [850, -5600], 'slot': 2},
        {'id': 'spawn:smelt_mid', 'room': 'room:smelting', 'at': [-900, -4500], 'slot': 1},
        {'id': 'spawn:channel', 'room': 'room:smelting', 'at': [464, -4000], 'slot': 3},
        {'id': 'spawn:conveyor_w', 'room': 'room:conveyor_w', 'at': [-1744, -4560], 'slot': 3},
        {'id': 'spawn:quench', 'room': 'room:quench', 'at': [-2900, -4400], 'slot': 1},
        {'id': 'spawn:bay_w', 'room': 'room:bay_w', 'at': [-3824, -4208], 'slot': 2},
        {'id': 'spawn:conveyor_e', 'room': 'room:conveyor_e', 'at': [1744, -4560], 'slot': 2},
        {'id': 'spawn:bay_e', 'room': 'room:bay_e', 'at': [4300, -4250], 'slot': 1},
        {'id': 'spawn:yard', 'room': 'room:yard', 'at': [-900, -8100], 'slot': 2},
        {'id': 'spawn:slag', 'room': 'room:slag_pits', 'at': [-3500, -8300], 'slot': 3},
        {'id': 'spawn:bay_s', 'room': 'room:bay_s', 'at': [-3600, -9800], 'slot': 1},
        {'id': 'spawn:cistern', 'room': 'room:cistern', 'at': [-4900, -7600], 'slot': 1},
    ]
    gz, wc, sc = 'hh_hoard_gizzard', 'hh_war_coffer', 'hh_spoils_cage'
    chests = [
        {'id': 'chest:soot', 'room': 'room:soot', 'at': [-3000, -1420], 'decoration': gz, 'facing': 90,
         'treasure_level': 6, 'random_items': 3, 'gold': 3000},
        {'id': 'chest:ore_store', 'room': 'room:ore_store', 'at': [2600, -950], 'decoration': gz, 'facing': 180,
         'treasure_level': 6, 'random_items': 2},
        # H-95 (lane KL): one guaranteed Blaster Cannon (11202) among the armoury's racks.
        {'id': 'chest:armoury', 'room': 'room:armoury', 'at': [3000, -5250], 'decoration': wc, 'facing': 90,
         'treasure_level': 6, 'random_items': 4, 'items': [11202]},
        {'id': 'chest:reject', 'room': 'room:reject', 'at': [3880, -7800], 'decoration': gz, 'facing': 180,
         'treasure_level': 6, 'random_items': 3, 'gold': 4000},
        {'id': 'chest:slag', 'room': 'room:slag_pits', 'at': [-3200, -9350], 'decoration': sc, 'facing': 90,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:vault_coffer', 'room': 'room:vault', 'at': [960, -11700], 'decoration': wc, 'facing': 90,
         'treasure_level': 6, 'random_items': 4, 'gold': 10000},
        {'id': 'chest:vault_cage', 'room': 'room:vault', 'at': [700, -11200], 'decoration': sc, 'facing': 0,
         'treasure_level': 6, 'random_items': 2},
    ]
    doors = [
        {'id': 'door:conduit_n', 'opening': 'open:ore_store_conduit_n', 'kind': 'slide_up', 'surface': IRON_FIT,
         'speed': 160},
        {'id': 'door:bay_w', 'opening': 'open:quench_bay_w', 'kind': 'slide_up', 'surface': IRON_FIT, 'speed': 160,
         'state': 'open', 'notes': 'Starts open: the column glows out into the Quench Pools (painting d08_c framing).'},
        {'id': 'door:bay_e', 'opening': 'open:armoury_bay_e', 'kind': 'slide_up', 'surface': IRON_FIT,
         'speed': 160},
        {'id': 'door:bay_s', 'opening': 'open:slag_pits_bay_s', 'kind': 'slide_up', 'surface': IRON_FIT,
         'speed': 160},
        {'id': 'door:anvil', 'opening': 'open:yard_anvil', 'kind': 'slide_up', 'leaves': 2, 'surface': JAW,
         'speed': 192},
        {'id': 'door:vault', 'opening': 'open:anvil_vault', 'kind': 'slide_up', 'surface': IRON_FIT, 'speed': 96},
        {'id': 'door:soot', 'opening': 'open:bellows_soot', 'secret': True, 'surface': CHITIN, 'tile': True},
        {'id': 'door:reject', 'opening': 'open:range_reject', 'secret': True, 'surface': IRON, 'tile': True},
    ]
    movers = []
    # Drop hammers: iron rams that grow down onto their anvils and draw back (stretch movers).
    for k, (x, y) in enumerate(SMELT_HAMMERS + ANVIL_HAMMERS):
        rm = 'room:smelting' if k < 4 else 'room:anvil'
        top = 900 if k < 4 else 1100
        movers.append({'id': f'mover:hammer_{k + 1}', 'room': rm, 'at': [x, y], 'size': [176, 176],
                       'bottom': 400, 'height': top - 400, 'travel': [0, 0, -296], 'stretch': True, 'speed': 600,
                       'auto_return_seconds': 1.5, 'surface': IRON, 'top_surface': IRON})
    # V-DL (#11): the crucibles are horned black-iron cauldron decorations (hh_dungeon_vdl), the west one tipped
    # toward its pour; they hang on their chains over the channels (abs. 96-300).
    for k, (x, y) in enumerate(CRUCIBLES):
        tipped = k == 0
        name = vdl.other('hh_vdl_crucible_tip_296' if tipped else 'hh_vdl_crucible_224',
                         'hh_vdl_crucible_tip' if tipped else 'hh_vdl_crucible', 296 if tipped else 224)
        RIB_DECOS.append({'id': f'deco:crucible_{k + 1}', 'room': 'room:smelting', 'at': [x, y], 'decoration': name,
                          'floor_height': -416, 'height': 120 + 416 + (30 if tipped else 0), 'hangs': True,
                          'facing': 180 if x < 0 else 0})
    plates = [
        {'id': 'plate:bulwark', 'room': 'room:yard', 'outline': rect(-256, -7648, 256, -7424)},
        {'id': 'plate:anvil_enter', 'room': 'room:anvil', 'outline': rect(-256, -8960, 256, -8800)},
        {'id': 'plate:forge_lift', 'room': 'room:vault', 'outline': rect(832, -11744, 1088, -11488),
         'surface': GRATE},
    ]
    for k, (x, y) in enumerate(((-2380, -1400), (-1700, -1400))):
        plates.append({'id': f'plate:grate_{k + 1}', 'room': 'room:bellows', 'outline': rect(x - 128, y - 128,
                                                                                          x + 128, y + 128),
                       'surface': GRATE})
    destructibles = []
    # Lane V-AU's forge bed once it is in the root; the Crucible's furnace until then.
    audio = os.path.join(HERE, '..', '..', '..', '..', '..', 'output/hesper_hive/root/worlds/hesper/audio/hesper')
    bed = 'hh_amb_forge' if os.path.exists(os.path.join(audio, 'hh_amb_forge.wav')) else 'hh_amb_crucible'
    sounds = [{'id': 'sound:forge', 'room': 'room:anvil', 'at': [0, -10850], 'height': 200,
               'sound': f'hesper/{bed}.wav', 'radius': 3000, 'inner_radius': 800, 'volume': 0.5}]
    return {'format': 0, 'start': {'room': 'room:gate', 'at': [0, -220], 'facing': 's'},
            'doors': doors, 'movers': movers, 'lights': lights, 'monsters': monsters, 'spawns': spawns,
            'chests': chests, 'decorations': decorations, 'plates': plates, 'destructibles': destructibles,
            'sounds': sounds,
            'exits': [{'id': 'exit:door', 'room': 'room:gate', 'wall': 'north', 'size': [192, 256],
                       'surface': JAW, 'to': 'exit:vharakesh'}]}, casks, chests


def wiring(casks, chests):
    dead = lambda g: {'kills': {'group': g}}  # noqa: E731
    alive = lambda g: {'not': {'kills': {'group': g}}}  # noqa: E731
    ev = [
        {'id': 'evt:arrive', 'preset': 'text', 'trigger': 'load', 'once': True,
         'text': 'The Hellforge. The rock itself is hot, and somewhere below, hammers fall.'},
        {'id': 'evt:exit', 'preset': 'exit', 'source': 'exit:door', 'title': 'Vharakesh'},
        {'id': 'evt:conduit_door', 'preset': 'door', 'source': 'door:conduit_n', 'title': 'Iron door'},
        {'id': 'evt:bay_w_door', 'preset': 'door', 'source': 'door:bay_w', 'title': 'Iron door'},
        {'id': 'evt:bay_e_door', 'preset': 'door', 'source': 'door:bay_e', 'title': 'Iron door'},
        {'id': 'evt:bay_s_door', 'preset': 'door', 'source': 'door:bay_s', 'title': 'Iron door'},
        {'id': 'evt:anvil_door', 'preset': 'door', 'source': 'door:anvil', 'title': 'Jaw door'},
        {'id': 'evt:soot_door', 'preset': 'door', 'source': 'door:soot', 'title': 'Soot-black leaf'},
        {'id': 'evt:reject_door', 'preset': 'door', 'source': 'door:reject', 'title': 'Target board'},
        {'id': 'evt:vault', 'preset': 'door', 'source': 'door:vault', 'title': 'Iron shutter',
         'condition': dead(FM_GROUP), 'action': 'open',
         'locked_text': "A forge-locked shutter. The lock glows with the Forgemaster's mark."},
        {'id': 'evt:bulwark_wake', 'preset': 'script', 'trigger': 'step', 'source': 'plate:bulwark', 'once': True,
         'effects': [{'text': 'The gantry releases its machine.'}, {'lua': 'evt.WakeGroup(45)'}]},
        {'id': 'evt:hammers', 'preset': 'switch', 'trigger': 'timer', 'every': 5,
         'opens': [f'mover:hammer_{k + 1}' for k in range(6)]},
        {'id': 'evt:anvil_enter', 'preset': 'script', 'trigger': 'step', 'source': 'plate:anvil_enter',
         'condition': alive(FM_GROUP),
         'effects': [{'set': {'var': {'map_var': 'in_anvil'}, 'value': 1}}],
         'notes': "His greeting and the heal (H-74: 1 % per living column every 4 s, green arcs) are lane V-W's: "
                  'world/behaviors/forgemaster.lua and Hesper.forgeHeal (hesper_crown.lua).'},
    ]
    for k in BAYS:
        g = COLUMN_GROUP[k]
        # The arcs (painting d08_c), lane VD3: while the column lives, a crackling evt.Beam from its socket to each
        # horn tip, renewed every second (1.3 s each), over the glowing strands of form(); the column's death stops
        # them. The engine's arc beam is white-blue; the strands under it carry the green.
        cx, cy = BAYS[k]
        ax = math.radians(BAY_DOOR_ANGLE[k])
        fl = BAY_FLOOR[k]
        beams = []
        for n, side in enumerate((1, -1), 1):
            ca, sa = math.cos(ax + side * math.pi / 2), math.sin(ax + side * math.pi / 2)
            beams.append(f'evt.Beam("d08_arc_{k}_{n}", "openyamm:fx/arc_beam", {q(cx + 40 * ca)}, {q(cy + 40 * sa)}, '
                         f'{fl + 508}, {q(cx + 262 * ca)}, {q(cy + 262 * sa)}, {fl + 318}, 1.3)')
        ev.append({'id': f'evt:arcs_{k}', 'preset': 'script', 'trigger': 'timer', 'every': 1,
                   'condition': alive(g), 'effects': [{'lua': '\n'.join(beams)}]})
        ev.append({'id': f'evt:arm_{k}', 'preset': 'script', 'trigger': 'timer', 'every': 20,
                   'condition': {'all': [{'map_var': 'in_anvil'}, alive(FM_GROUP), alive(g)]},
                   'effects': [{'summon': {'slot': 2, 'at': [0, -8500, -768], 'count': 1, 'group': LANCER_GROUP}}],
                   'notes': 'The forge answers: each living column sends a Lancer through the jaw door.'})
        count = ('local n = 0\n'
                 'for _, dead in ipairs({IsAtLeast(MapVar("col_n"), 1), IsAtLeast(MapVar("col_w"), 1), '
                 'IsAtLeast(MapVar("col_e"), 1), IsAtLeast(MapVar("col_s"), 1)}) do\n'
                 '    if dead then n = n + 1 end\n'
                 'end\n'
                 'Hesper.say(tr("A capacitor column bursts. Far off, one of the Forgemaster\'s cables goes dark. '
                 '({count} of 4)", {count = n}))')
        ev.append({'id': f'evt:column_{k}_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
                   'condition': dead(g),
                   'effects': [{'set': {'var': {'map_var': f'col_{k}'}, 'value': 1}},
                               {'shake': {'strength': 0.6, 'seconds': 1}},
                               {'hide': f'platform:arcs_{k}'},
                               {'lua': f'evt.StopBeam("d08_arc_{k}_1")\nevt.StopBeam("d08_arc_{k}_2")'},
                               {'lights_off': [f'light:column_{k}', f'light:plinth_{k}', f'light:trench_{k}',
                                               f'light:cable_{k}a',
                                                f'light:cable_{k}b']},
                               {'lua': count}]})
    ev += [
        {'id': 'evt:forge_starved', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': {'all': [dead(41), dead(42), dead(43), dead(44)]},
         'effects': [{'text': 'The last cable goes dark. Nothing mends the Forgemaster now.'}]},
        {'id': 'evt:forgemaster_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': dead(FM_GROUP), 'opens': ['door:vault'],
         'effects': [{'set': {'var': {'map_var': 'in_anvil'}, 'value': 0}},
                     {'shake': {'strength': 0.9, 'seconds': 1.5}},
                     {'lights_off': 'light:forge'}, {'lights_on': 'light:forge_embers'}],   # lane VO: the Lantern
         'notes': "Lane V-W's kill hook completes Bank the Forge, sets d08_cleared and pays the Kreegan weapon."},
        {'id': 'evt:forge_lift', 'preset': 'script', 'trigger': 'step', 'source': 'plate:forge_lift',
         'condition': dead(FM_GROUP),
         'effects': [{'text': 'The forge lift carries you up through the rock to the Gate of Horns.'},
                     {'teleport': {'to': [0, -300, 0], 'direction': 90}}]},
        {'id': 'evt:black_pool', 'preset': 'script', 'source': 'deco:pool_black',
         'effects': [{'lua': f"Hesper.drinkFont('black_pool', {cog('deco:pool_black')}, 3, 49)"}],
         'notes': 'Hive Sight and a wave from the pool (slot 3, group 49), once a day.'},
    ]
    for k in range(5):
        ev.append({'id': f'evt:rack_{k + 1}', 'preset': 'text', 'source': f'platform:rack_{k + 1}', 'title': 'Rack',
                   'condition': dead(FM_GROUP), 'window': False,
                   'text': 'The forge-locks hang open; the best blade is already in your hands.',
                   'locked_text': 'The racks are sealed with forge-locks. Only the Forgemaster carries the key.'})
    for c in chests:
        key = c['id'].split(':')[1]
        ev.append({'id': f'evt:chest_{key}', 'preset': 'chest', 'source': c['id'], 'title': 'Chest'})
    for key, _, _, stat, _ in casks:
        ev.append({'id': f'evt:cask_{key}', 'preset': 'script', 'source': f'deco:cask_{key}',
                   'effects': [{'lua': f"Hesper.drinkCask('{stat}', {cog('deco:cask_' + key)})"}]})
    return {'format': 0, 'variables': ['in_anvil', 'col_n', 'col_w', 'col_e', 'col_s'], 'events': ev}


if __name__ == '__main__':
    rooms_data = rooms()
    objs, casks, chests = objects()
    objs['decorations'] += [d for d in RIB_DECOS if d]
    vdl.save('d08')
    dump(os.path.join(HERE, 'rooms.yml'), rooms_data)
    dump(os.path.join(HERE, 'objects.yml'), objs)
    dump(os.path.join(HERE, 'wiring.yml'), wiring(casks, chests))
    # The playtest's hit points come from the built tables (lane KB rescales monsters; never hard-code them).
    table = os.path.join(HERE, '..', '..', '..', '..', '..', 'output/hesper_hive/root/worlds/hesper/data_tables/'
                         'monster_data.txt')
    fm_hp = next(int(line.split('\t')[4]) for line in open(table) if line.startswith('10169\t'))
    hit = fm_hp // 4
    text = open(os.path.join(HERE, 'playtest.in.yml')).read()
    # The placed Forgemaster's actor index: `oymap fmt` orders objects.yml's monsters by id, and the build places them
    # in that order.
    fm_index = sorted(m['id'] for m in objs['monsters']).index('monster:forgemaster')
    text = (text.replace('{FM_INDEX}', str(fm_index)).replace('{FM_HP}', str(fm_hp))
            .replace('{FM_HIT}', str(hit)).replace('{FM_AFTER}', str(fm_hp - hit // 2)))
    with open(os.path.join(HERE, 'playtest.yml'), 'w') as f:
        f.write(text.replace('# Template: gen.py writes playtest.yml from it',
                             '# Generated by gen.py from playtest.in.yml'))
    used = standins_used()
    print('wrote rooms.yml objects.yml wiring.yml' + (f'; stand-ins: {used}' if used else ''))
