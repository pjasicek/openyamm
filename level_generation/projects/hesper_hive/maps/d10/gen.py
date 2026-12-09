#!/usr/bin/env python3
"""D10 Storm Spire (hh_d10.blv, map 9220, Ward III): writes rooms.yml, objects.yml, wiring.yml of this Studio project.

Lane V-D1 from lane K3b's plan (PLAN.md, plan.py: outlines, floors, links) and the paintings concept/map2/art/d10_a-d.
A square spiral of ramps round one tall room, the Coil Well, with the built conductor coil at its centre. DECISIONS
H-68: the coil is an Ancient machine the Kreegan took over, so the base and turn 1 are Ancient (D03's alloy, cold blue
light), turn 2 the graft (alloy giving way to flesh) and turn 3 and the crown Kreegan (MM6 Hive pattern, kit.py).

Each half-turn ramp is one path room whose floor climbs 256 along each corner leg and runs level along the middle
stretch, which faces the well through a balcony window (sill 160, the H-55 jump test) and the storm through slits in
the outer wall (sky panels, `open_sky`). Generated files: change this script, then run it, `oymap fmt`, `oymap
validate`.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from common import ROOM_AMBIENT, ngon, rect, surf, dump, q  # noqa: E402
from kit import (CHITIN, GIRDER, CALM, FLESH, SKIN, BONE, HORN, BASALT, DRESSED, FLOOR, OBSIDIAN, GRATE, IRIS,  # noqa
                 ICHOR, TAR, FLESH_FLOOR, door_spans, hive_bays, rib_vault, dome_ribs, horn, IVORY, VEINED, EMBER)
import vdl  # noqa: E402

RIB_DECOS = []      # lane V-DL: curved bone decorations rooms() places (objects.yml)
from map2_rows import row, standins_used  # noqa: E402

# Ancient (D03's art). TODO(V-T): the Ancient overgrown variants replace GRAFT/ALLOY where the flesh reaches them.
ALLOY = surf('hh_alloywl', 256, 256)
DECK = surf('hh_alloyfl', 256, 256)
TRIM = surf('hh_alloytr', 256, 64)
LAMP = surf('hh_alloylt', 256, 256)
IRON = surf('hh_wariron', 256, 256)
HATCH = surf('hh_hatch', 256, 256, fit=True)
GRAFT = surf('hh_graft', 512, 256)
# V-T's Ancient overgrown variants (alloy a third covered by flesh; the deck with flesh along the seams).
ALOVG = surf('hh_alovgwl', 256, 256)
ALOVG_FL = surf('hh_alovgfl', 256, 256)
ALWIN = surf('hh_alwin', 256, 64)
# V-T's coil trim: alloy rails round a green-white crackling band (glowing class).
COILTR = surf('hh_coiltr', 256, 64)
# The storm through the slits and over the crown (atmosphere.yml open_sky draws the sky on these faces).
SKY = {'texture': 'hh_glascl', 'size': [256, 256], 'sky': True}   # a texture no wall uses: never phase-joined

# The Ward III bit: directives.yml qbits.ward3; Hesper.wardBroken(3) sets it, completes Ground the Storm and checks
# the Crown (lane V-W). The re-entry event reads it.
WARD3_BIT = 120071

WELL = rect(-768, -768, 768, 768)
SOUTH = [(-1056, -352), (-1056, -1056), (1056, -1056), (1056, -352)]   # half-turn west -> south -> east
NORTH = [(1056, 352), (1056, 1056), (-1056, 1056), (-1056, 352)]       # half-turn east -> north -> west
LAND_W = rect(-1312, -320, -800, 320)
LAND_E = rect(800, -320, 1312, 320)
CROWN = [[-768, -768], [768, -768], [768, 352], [1312, 352], [1312, 1792], [800, 2400], [-800, 2400],
         [-1312, 1792], [-1312, 352], [-768, 352]]
HATCH_ROOM = [[-2368, -448], [-1344, -448], [-1344, 448], [-1920, 448], [-2368, 0]]
RELAY_C = (1994, 0)
RELAY = ngon(RELAY_C, 704, 8)
# The relay's vault top and the ribs under it stay under the Coolant Tank above (ichor 1504, catwalk 1536): at 1600
# they rose 64 through the catwalk, an invisible wall mid-bridge (Discord 2026-12-04, save6).
RELAY_VAULT = 1440
POOL_C = (-1984, -96)
STRIKES = [(-480, -480), (480, -480), (-820, 800), (820, 800), (-640, 1280), (640, 1280), (-720, 2000),
           (720, 2000)]
TURRETS_CROWN = [(-1120, 560), (1120, 560), (-1120, 1600), (1120, 1600)]
BALCONY_RINGS = [(1700, -200), (1900, 250)]
RAMP_H = 512
# Each ramp: key, name, path, floor at its start, theme kind.
RAMPS = [('r1a', 'Alloy Ramp South', SOUTH, 0, 'ancient'), ('r1b', 'Alloy Ramp North', NORTH, 512, 'ancient'),
         ('r2a', 'Grafted Ramp South', SOUTH, 1024, 'graft'), ('r2b', 'Grafted Ramp North', NORTH, 1536, 'graft'),
         ('r3a', 'Chitin Ramp South', SOUTH, 2048, 'hive'), ('r3b', 'Chitin Ramp North', NORTH, 2560, 'hive'),
         ('r4a', 'Crown Ramp', SOUTH, 3072, 'hive')]
# The path room's walls (the built outline): 0 first leg outer, 1 outer middle, 2 second leg outer, 3 far end, 4 second
# leg inner, 5 inner middle (onto the well), 6 first leg inner, 7 near end.
OUTER_MID, INNER_MID = 1, 5
LEG_WALLS = (0, 2, 4, 6)
END_WALLS = (3, 7)
# Lengths of the built path room's walls (mitred band 512 wide round a 2112 x 704 centre line).
WALL_LEN = {0: 960, 1: 2624, 2: 960, 3: 512, 4: 448, 5: 1600, 6: 448, 7: 512}
LANDINGS = [('w0', 'Base Landing', LAND_W, 0, 640, 'ancient'), ('e1', 'Relay Landing', LAND_E, 512, 960, 'ancient'),
            ('w1', 'Bulkhead Landing', LAND_W, 1024, 1472, 'graft'),
            ('e2', 'Seized Landing', LAND_E, 1536, 1984, 'graft'), ('w2', 'Hive Landing', LAND_W, 2048, 2496, 'hive'),
            ('e3', 'Storm Landing', LAND_E, 2560, 3008, 'hive'), ('w3', 'Horn Landing', LAND_W, 3072, 3520, 'hive'),
            ('e4', 'Crown Landing', LAND_E, 3584, 4032, 'hive')]


def cog(key, table='decorations'):
    """A number of the built map (ids.lock.yml keeps it once given)."""
    import yaml
    path = os.path.join(HERE, 'ids.lock.yml')
    lock = (yaml.safe_load(open(path)) if os.path.exists(path) else None) or {}
    return (lock.get(table) or {}).get(key, 0)


def room(key, name, floor, ceiling, theme, outline=None, **details):
    r = {'id': 'room:' + key, 'name': name}
    if outline is not None:
        r['outline'] = outline
    r.update({'floor': floor, 'ceiling': ceiling, 'theme': 'theme:' + theme})
    r.update(details)
    return r


def op(a, b, width, height=256, **details):
    return {'id': f'open:{a}_{b}', 'from': 'room:' + a, 'to': 'room:' + b, 'width': width, 'height': height,
            **details}


def _edges(poly):
    for i in range(len(poly)):
        yield i, poly[i], poly[(i + 1) % len(poly)]


def _free(lo, hi, taken, margin=0.0):
    return all(hi + margin <= a or lo - margin >= b for a, b in taken)


# The ramps' look by kind: wall surfaces along the outer middle stretch (by turns), the slit frames, the foot, the
# frieze, the parapet under the balcony window, and the leg strips.
RAMP_LOOK = {
    'ancient': dict(foot=TRIM, band=ALWIN, frieze=TRIM, wall=ALLOY, strip=IRON, rib=HORN, strip2=DECK),
    'graft': dict(foot=TRIM, band=GIRDER, frieze=GIRDER, wall=ALOVG, strip=GRAFT, rib=BONE, strip2=CALM),
    'hive': dict(foot=GIRDER, band=GIRDER, frieze=GIRDER, wall=CHITIN, strip=CALM, rib=BONE, strip2=FLESH),
}


def ramp_walls(kind, slit=64, window=True):
    """Panels of a half-turn ramp's middle stretch (tiling rule, MAP2_PLAN.md), which stands 256 over the room's
    floor and is 512 high, in whole courses: a 64 trim foot, a 64 band, a 64 trim (the parapet's top at 192), one
    256 course of the theme's wall, a 64 frieze. The balcony window fills the 256 course over the middle 1024 of the
    inner wall (sill 192, H-55); the slits are sky panels one course high every 512 from the outer wall's middle.
    The course is cut into pieces round them, each carrying the wall's own phase (u counted from the wall's far end,
    as the Studio lays a wall), so the pattern runs on across every slit and jamb. The climbing legs keep the plain
    theme wall, two whole courses high."""
    look = RAMP_LOOK[kind]
    mid, row = 256, 256
    walls = []
    for wall in (OUTER_MID, INNER_MID):
        ln = WALL_LEN[wall]
        panels = [{'offset': 0, 'length': ln, 'bottom': mid, 'height': 64, 'surface': look['foot']},
                  {'offset': 0, 'length': ln, 'bottom': mid + 64, 'height': 64, 'surface': look['band']},
                  {'offset': 0, 'length': ln, 'bottom': mid + 128, 'height': 64, 'surface': look['foot']},
                  {'offset': 0, 'length': ln, 'bottom': mid + 448, 'height': 64, 'surface': look['frieze']}]
        if wall == OUTER_MID:
            holes = [(ln / 2 + 512 * k - slit / 2, ln / 2 + 512 * k + slit / 2) for k in (-2, -1, 0, 1, 2)]
            for lo, hi in holes:
                panels.append({'offset': q(lo), 'length': q(hi) - q(lo), 'bottom': mid + 192, 'height': row,
                               'surface': SKY})
            x = 0
            for lo, hi in [(q(a), q(b)) for a, b in holes] + [(ln, ln)]:
                if lo > x:
                    surface = dict(look['wall'])
                    surface['offset'] = [(ln - lo) % surface['size'][0], 0]
                    panels.append({'offset': x, 'length': lo - x, 'bottom': mid + 192, 'height': row,
                                   'surface': surface})
                x = hi
        else:
            # The inner wall: the balcony window (sill 160, H-55; 256 high) over the middle 1024; 64 courses
            # below it with a 32 trim under the sill, a 32 trim and the frieze over it. The well's courses are laid
            # so that every window's foot falls on one of their lines (theme:well).
            # (slid 32 so it runs on from the course under it: the hive's courses are all one girder)
            panels[2] = {'offset': 0, 'length': ln, 'bottom': mid + 128, 'height': 32,
                         'surface': {**look['foot'], 'offset': [0, 32]}}
            panels.append({'offset': 0, 'length': ln, 'bottom': mid + 416, 'height': 32, 'surface': look['foot']})
            x = 0
            for lo, hi in ([(q((ln - 1024) / 2), q((ln + 1024) / 2))] if window else []) + [(ln, ln)]:
                if lo > x:
                    surface = dict(look['wall'])
                    surface['offset'] = [(ln - lo) % surface['size'][0], 0]
                    panels.append({'offset': x, 'length': lo - x, 'bottom': mid + 160, 'height': row,
                                   'surface': surface})
                x = hi
        walls.append({'wall': wall, 'panels': panels})
    # The climbing legs: whole-height strips from the wall's start, a 256 strip of the second material and a 128 rib
    # by turns (each a whole tile wide; the run ends on the corner), the theme wall between them. Each strip edge is
    # a corner of the floor and ceiling faces too (at most 20 a face), so few strips.
    for wall in (0, 2, 4, 6):
        if wall in (0, 2):
            out = [{'offset': 256, 'length': 256, 'surface': look['strip']},
                   {'offset': 512, 'length': 128, 'surface': look['rib']},
                   {'offset': 704, 'length': 256, 'surface': look['strip2']}]
        else:
            out = [{'offset': 128, 'length': 256, 'surface': look['strip']}]
        walls.append({'wall': wall, 'panels': out})
    return walls


def ramp_beams(path, z0, surface):
    """Ribs across the middle stretch's ceiling (hive), 96 under it."""
    (x0, y0), (x1, y1) = path[1], path[2]
    beams = []
    c = z0 + 256 + RAMP_H                  # beams' heights are absolute (as kit.rib_vault's)
    for t in (-768, -256, 256, 768):
        if y0 == y1:          # an east-west stretch: ribs run north-south across it
            beams.append({'path': [[t, y0 - 254], [t, y0 + 254]], 'width': 48, 'depth': 40, 'bottom': c - 96,
                          'surface': surface})
    return beams


COIL_R = 334            # an octagon whose sides are one tile (256) wide


def coil_well():
    """The coil (painting d10_a): an octagonal column (sides one tile wide) at the well's centre: Ancient courses (a
    glowing 128 band, a 256 alloy drum, a deck platter 64 thick) up to 2,048, chitin courses with horn struts above
    (the Kreegan graft). Every drum is whole courses of its texture."""
    col = ngon((0, 0), COIL_R, 8)
    # Each side of the column is one tile wide: its picture starts at the side's corner (the Studio's own laying),
    # not on the world grid (`seam: False` keeps lane KT's pass off these drums).
    own = lambda sf: {**sf, 'seam': False}  # noqa: E731
    plats = [{'outline': ngon((0, 0), 512, 16), 'rise': 64, 'surface': COILTR, 'top_surface': DECK}]
    beams = []
    z, k = 64, 0
    # VD3 (look pass): the glowing band two courses (128) high, so the green leads as in d10_a.
    while z + 448 <= 2048:
        plats.append({'outline': col, 'base': z, 'rise': 128, 'surface': own(COILTR), 'top_surface': TRIM})
        # V-DL (LOOK_BACKLOG #5): dark gunmetal iron drums (painting d10_a), not pale alloy.
        plats.append({'outline': col, 'base': z + 128, 'rise': 256, 'surface': own(IRON), 'top_surface': IRON})
        plats.append({'outline': ngon((0, 0), 448, 8, flat=90 + 22.5 * (k % 2)), 'base': z + 384, 'rise': 64,
                      'surface': COILTR, 'top_surface': DECK, 'bottom_surface': IRON})
        z += 448
        k += 1
    while z + 384 <= 3568:
        plats.append({'outline': col, 'base': z, 'rise': 128, 'surface': own(COILTR), 'top_surface': CHITIN})
        # (chitin and bone drums by turns: the Kreegan's graft, and no material over 45 % of the well)
        plats.append({'outline': col, 'base': z + 128, 'rise': 256, 'surface': own(ALOVG if k % 2 else IVORY),
                      'top_surface': CHITIN})
        k += 1
        z += 384
    if z < 3568:
        plats.append({'outline': col, 'base': z, 'rise': 3568 - z, 'surface': GIRDER, 'top_surface': CHITIN})
    # V-DL: curved ivory horn struts growing out of the upper drums, leaning out and up (paint-over d10_coil_well).
    for h in (2400, 2880, 3280):
        for a in (45, 135, 225, 315):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            RIB_DECOS.append(vdl.tusk(f'coil_strut_{h}_{a}', 'room:well', [q((COIL_R + 24) * ca), q((COIL_R + 24) * sa)],
                                      320, a + 180, base=h - 280))
    return plats, beams


def rooms():
    rs = []
    # ---- the base (0): Ancient
    rs.append(room('hatch', 'Causeway Hatch', 0, 768, 'ancient', HATCH_ROOM, ambient=20,
                   notes='Arrival; the exit is the Ancient pressure hatch in the angled west wall.'))
    for key, name, outline, floor, ceiling, kind in LANDINGS:
        rs.append(room(key, name, floor, ceiling, kind, outline))
    plats, beams = coil_well()
    # VD3: ambient is darkness (KD2): 20 -> 28 darkens the pale alloy so the coil's green leads.
    rs.append(room('well', 'The Coil Well', 0, 3584, 'well', WELL, ambient=31,
                   levels=[{'id': 'level:grate_' + k, 'outline': rect(x - 96, y - 96, x + 96, y + 96), 'floor': -16,
                            'surface': GRATE, 'edge': TRIM}
                           for k, (x, y) in (('n', (0, 640)), ('s', (0, -640)), ('e', (640, 0)), ('w', (-640, 0)))],
                   platforms=plats, beams=beams,
                   notes='Painting d10_a: one room from the floor to the crown; the coil at its centre.'))
    rs.append(room('gallery', 'Machine Gallery', 0, 448, 'gallery', path=[list(p) for p in NORTH], width=512, ambient=20,
                   walls=[{'wall': OUTER_MID, 'panels': [{'offset': o, 'length': 256, 'bottom': 192, 'height': 256,
                                                          'surface': ALLOY if k % 2 else ALOVG}
                                                         for k, o in enumerate((256, 768, 1600, 2112))]},
                          # The outer leg walls: alloy and overgrown alloy plates by turns in alloy-trim jambs.
                          *[{'wall': w, 'panels': [pn for k, lo in enumerate((64, 384, 704)) for pn in (
                              {'offset': lo, 'length': 256 if lo < 704 else 232, 'bottom': 192, 'height': 256,
                               'surface': ALOVG if (k + w // 2) % 2 else ALLOY},
                              {'offset': lo - 24, 'length': 24, 'bottom': 192, 'height': 256, 'surface': TRIM})]}
                            for w in (0, 2)],
                          # The inner wall between and beside the three well arches: overgrown alloy panels in
                          # alloy-trim jambs under a trim course (the arches' apexes stay under it).
                          {'wall': INNER_MID, 'panels': [
                              {'offset': 0, 'length': 1600, 'bottom': 384, 'height': 64, 'surface': TRIM},
                              *[pn for lo in (64, 1280) for pn in (
                                  {'offset': lo, 'length': 256, 'bottom': 192, 'height': 192, 'surface': CALM},
                                  {'offset': lo - 24, 'length': 24, 'bottom': 192, 'height': 192, 'surface': DECK},
                                  {'offset': lo + 256, 'length': 24, 'bottom': 192, 'height': 192, 'surface': DECK})]]}],
                   notes='Under the first north ramp: machine bays outside, three arches into the well inside.'))
    caps = [{'outline': rect(x, y, x + 256, y + 128), 'rise': 384, 'surface': IRON, 'top_surface': TRIM,
             'end_surface': ALLOY} for x in (-640, -128, 384) for y in (1480, 1760)]
    rs.append(room('bank', 'Capacitor Bank', 0, 896, 'ancient', rect(-896, 1344, 896, 2240), platforms=caps))
    rs.append(room('grounding', 'Grounding Room', 0, 448, 'ancient', LAND_E,
                   levels=[{'id': 'level:bus', 'outline': rect(832, -96, 1280, 96), 'floor': -16, 'surface': TRIM,
                            'edge': IRON}]))
    rs.append(room('crawl', 'Maintenance Crawl', 0, 320, 'ancient', rect(1344, -256, 1856, 256),
                   notes='Secret.'))
    rs.append(room('relay', 'Relay Room', 512, 1280, 'ancient', RELAY,
                   ceiling_levels=[{'ceiling': RELAY_VAULT, 'top_scale': 0.45, 'surface': ALLOY}],
                   platforms=[{'outline': ngon(RELAY_C, 256, 8), 'rise': 16, 'surface': TRIM, 'top_surface': DECK}],
                   notes='Painting d10_b: the purest Ancient room; the console on the east side.'))
    # ---- turn 2 side rooms: the graft
    rs.append(room('breach', 'The Flesh Breach', 1024, 1792, 'graft', rect(-2496, -640, -1344, 512),
                   # Lane FN (2026-11-28): sunken pools here are 32 deep (were 64): a monster that falls in climbs out
                   # (tests/floor_traps.py).
                   levels=[{'id': 'level:black_pool', 'outline': ngon(POOL_C, 320, 12), 'floor': 992, 'surface': TAR,
                            'edge': FLESH}],
                   platforms=[{'outline': [[-2400, 200], [-2150, 260], [-2180, 420], [-2440, 380]], 'rise': 48, 'surface': IRON, 'top_surface': IRON},
                              {'outline': [[-1700, -560], [-1450, -520], [-1480, -360], [-1720, -400]], 'rise': 64,
                               'surface': IRON, 'top_surface': IRON}],
                   notes='Where the hive broke through the hull: torn plates, flesh through the west wall, the pool.'))
    rs.append(room('coolant', 'Coolant Tank', 1536, 2304, 'graft', rect(1344, -640, 2496, 640),
                   levels=[{'id': 'level:ichor_n', 'outline': rect(1600, 96, 2368, 512), 'floor': 1504,
                            'surface': ICHOR, 'edge': ALLOY},
                           {'id': 'level:ichor_s', 'outline': rect(1600, -512, 2368, -96), 'floor': 1504,
                            'surface': ICHOR, 'edge': ALLOY}],
                   notes='The Ancient coolant tank the Kreegan filled with ichor; the catwalk is the floor between.'))
    # ---- turn 3 side rooms: Kreegan
    rs.append(room('loft', 'Lancer Barracks', 2048, 2816, 'hive', rect(-2624, -512, -1344, 640)))
    rs.append(room('balcony', 'Storm Balcony', 2560, 3328, 'crown', rect(1344, -448, 2240, 448), ambient=22,
                   platforms=[p for x, y in ((2176, -384), (2176, 384), (1408, -384), (1408, 384))
                              for p in horn([x, y], height=512, base=64)],
                   notes='Open to the storm; four lightning rods on the rim.'))
    rs.append(room('vestry', "Conductor's Vestry", 3072, 3712, 'hive', rect(-2368, -448, -1344, 448)))
    rs.append(room('cache', 'Lightning Cache', 3072, 3392, 'hive', rect(-2880, -256, -2400, 256), notes='Secret.'))
    # ---- the crown
    crown_plats = [
        # The coil's tip: a pedestal as wide as the cage's ring (two courses), so the cage stands, never floats.
        {'outline': ngon((0, 0), 512, 8), 'rise': 64, 'surface': DRESSED, 'top_surface': DRESSED},
        {'outline': ngon((0, 0), 512, 8), 'base': 64, 'rise': 64, 'surface': COILTR, 'top_surface': DRESSED},
        {'id': 'platform:beam3', 'outline': ngon((0, 0), 18, 6), 'base': 420, 'rise': 1000 - 420 - 8,
         'solid': False, 'surface': surf('hh_wardray', 128, 256), 'top_surface': surf('hh_wardray', 128, 256)},
        {'outline': rect(-384, 1664, 384, 2176), 'rise': 64, 'surface': DRESSED, 'top_surface': DRESSED},
        {'outline': rect(-256, 1792, 256, 2176), 'base': 64, 'rise': 64, 'surface': CHITIN, 'top_surface': DRESSED},
    ]
    crown_plats += [{'outline': rect(x - 96, y - 96, x + 96, y + 96), 'rise': 96, 'surface': CHITIN,
                     'top_surface': DRESSED, 'end_surface': BONE} for x, y in TURRETS_CROWN]
    # Horn spines on the rim (painting d10_d) and two great horns flanking the dais.
    rim = [(-1250, 1000), (1250, 1000), (-1250, 1350), (1250, 1350), (-1000, 2150), (1000, 2150), (-600, -700),
           (600, -700), (-700, -700), (700, -700)]
    # V-DL (#14): curved ivory tusks leaning out over the rim and two great lyre horns at the dais.
    for x, y in rim:
        RIB_DECOS.append(vdl.tusk(f'crown_rim_{x}_{y}'.replace('-', 'm'), 'room:crown', [x, y], 340,
                                  math.degrees(math.atan2(y - 700, x)) + 180))
    for sx, x in ((-1, -460), (1, 460)):
        RIB_DECOS.append(vdl.tusk(f'crown_dais_{"w" if sx < 0 else "e"}', 'room:crown', [x, 2050], 620,
                                  180 if sx < 0 else 0, model='hh_vdl_horn'))
    # The four lightning circles nearest the coil glow green, flush in the floor (painting d10_d).
    for cx, cy in STRIKES[:4]:
        for k in range(16):
            a0, a1 = math.radians(22.5 * k), math.radians(22.5 * (k + 1))
            pts = [(cx + rr * math.cos(a), cy + rr * math.sin(a)) for rr, a in ((172, a0), (212, a0), (212, a1),
                                                                                 (172, a1))]
            crown_plats.append({'outline': [[q(p[0]), q(p[1])] for p in pts], 'rise': 2, 'surface': COILTR,
                                'top_surface': COILTR, 'notes': 'A glowing lightning circle.'})
    # VD3 (look pass): ambient is darkness (KD2), 31 its maximum; the Ward light 800 -> 560 darkens the cage.
    rs.append(room('crown', 'The Storm Crown', 3584, 4608, 'crown', CROWN, platforms=crown_plats, ambient=31,
                   notes='Painting d10_d: open to the storm; Ward Heart III on the coil tip, the Conductor\'s dais.'))
    # ---- the ramps
    for key, name, path, z0, kind in RAMPS:
        pts = [[path[0][0], path[0][1], z0], [path[1][0], path[1][1], z0 + 256], [path[2][0], path[2][1], z0 + 256],
               [path[3][0], path[3][1], z0 + 512]]
        r = room(key, name, z0, z0 + RAMP_H, kind + '_ramp', path=pts, width=512,
                 walls=ramp_walls(kind, slit=128 if key == 'r4a' else 64, window=key != 'r4a'))
        if kind == 'hive':
            # V-DL (LOOK_BACKLOG #10): curved ivory ribs over the middle stretch (paint-over d10_chitin_ramp), not
            # straight gold-weave beams; short curved tusks on the inner parapet leaning over the walkway.
            ym = path[1][1]
            for t in (-768, -384, 0, 384, 768):
                RIB_DECOS.append(vdl.rib(f'{key}_rib_{t}'.replace('-', 'm'), 'room:' + key, (t, ym), 'y', 216,
                                         vdl.flat_profile(z0 + 768), z0 + 256, target=z0 + 256 + 200))
            y = -826 if path is SOUTH else 826
            for x in (-704, -352, 0, 352, 704):
                # (round 3: short, leaning out over the well, not into the walkway at the camera)
                RIB_DECOS.append(vdl.tusk(f'{key}_tusk_{x}'.replace('-', 'm'), 'room:' + key, [x, y], 160,
                                          270 if path is SOUTH else 90))
        rs.append(r)

    by = {r['id']: r for r in rs}
    ops = [
        op('hatch', 'w0', 320, 320),
        op('w0', 'well', 384, 352, shape='arch', apex=416),
        op('w0', 'gallery', 448, 320),
        op('w0', 'r1a', 448, 320),
        op('gallery', 'bank', 320, 288),
        op('gallery', 'grounding', 448, 320),
        op('grounding', 'well', 384, 320, shape='arch', apex=384),
        op('grounding', 'crawl', 192, 224),
        op('r1a', 'e1', 448, 352),
        op('e1', 'relay', 320, 352),
        op('e1', 'r1b', 448, 352),
        op('r1b', 'w1', 448, 352),
        op('w1', 'breach', 320, 320),
        op('w1', 'r2a', 448, 352),
        op('r2a', 'e2', 448, 352),
        op('e2', 'coolant', 320, 320),
        op('e2', 'r2b', 448, 352),
        op('r2b', 'w2', 448, 352),
        op('w2', 'loft', 320, 352),
        op('w2', 'r3a', 448, 352),
        op('r3a', 'e3', 448, 352),
        op('e3', 'balcony', 320, 352),
        op('e3', 'r3b', 448, 352),
        op('r3b', 'w3', 448, 352),
        op('w3', 'vestry', 320, 320),
        op('vestry', 'cache', 192, 224),
        op('w3', 'r4a', 448, 352),
        op('r4a', 'e4', 448, 352),
        op('e4', 'crown', 384, 352, shape='arch', apex=432, from_wall=3, to_wall=1),
    ]
    # The gallery's three arches into the well (along 0.33, 0.5, 0.67 of their shared stretch).
    for k, along in enumerate((0.3, 0.5, 0.7)):
        ops.append({'id': f'open:gallery_well_{k + 1}', 'from': 'room:gallery', 'to': 'room:well', 'width': 256,
                    'height': 288, 'along': along, 'shape': 'arch', 'apex': 352, 'from_wall': INNER_MID,
                    'to_wall': 'north'})
    # Balcony windows of the ramps and the landings' turret windows into the well (sill 160 above their floors).
    for key, name, path, z0, kind in RAMPS:
        if key == 'r4a':
            continue
        ops.append(op(key, 'well', 1024, 256, sill=160, from_wall=INNER_MID,
                      to_wall='south' if path is SOUTH else 'north'))
    for key, name, outline, floor, ceiling, kind in LANDINGS[1:]:
        if key == 'e4':
            continue
        ops.append(op(key, 'well', 512, 256, sill=160))
    themes = [
        {'id': 'theme:ancient', 'wall': ALLOY, 'floor': DECK, 'ceiling': ALLOY,
         'bands': [{'height': 128, 'surface': BASALT}, {'height': 64, 'surface': ALWIN}], 'reveal': TRIM,
         'door': HATCH},
        # The machine gallery: iron machine bays over the rock foot and the blue window band, alloy plates between.
        {'id': 'theme:gallery', 'wall': IRON, 'floor': DECK, 'ceiling': ALLOY,
         'bands': [{'height': 128, 'surface': BASALT}, {'height': 64, 'surface': ALWIN}], 'reveal': TRIM,
         'door': HATCH},
        {'id': 'theme:ancient_ramp', 'wall': ALLOY, 'floor': DECK, 'ceiling': ALLOY, 'reveal': TRIM, 'door': HATCH},
        {'id': 'theme:graft', 'wall': CALM, 'floor': ALOVG_FL, 'ceiling': SKIN,
         'bands': [{'height': 64, 'surface': TRIM}, {'height': 256, 'surface': ALOVG}], 'reveal': GIRDER,
         'door': HATCH},
        {'id': 'theme:graft_ramp', 'wall': ALOVG, 'floor': ALOVG_FL, 'ceiling': SKIN, 'reveal': GIRDER, 'door': HATCH},
        {'id': 'theme:hive', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': CHITIN,
         'bands': [{'height': 128, 'surface': DRESSED}, {'height': 64, 'surface': GIRDER}], 'reveal': GIRDER,
         'door': IRIS},
        {'id': 'theme:hive_ramp', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': CHITIN, 'reveal': GIRDER, 'door': IRIS},
        {'id': 'theme:crown', 'wall': SKY, 'floor': EMBER, 'ceiling': SKY,
         'bands': [{'height': 160, 'surface': CHITIN}, {'height': 32, 'surface': GIRDER}], 'reveal': HORN,
         'door': IRIS},
        # The well by height: every window's foot lies 160 over a multiple of 256 (ramps' middles and landings), so
        # the courses are laid on those lines (a wall piece under a window counts its picture from the window's
        # foot): a 160 iron foot, Ancient alloy to 1,184, the overgrown alloy and the graft to 2,208, calm flesh, and
        # chitin above, whose picture is slid 160 down to the same lines.
        # V-DL (#5): the lower 1,024 iron and overgrown alloy (whole 256 courses), not one pale alloy band.
        {'id': 'theme:well', 'wall': {**CHITIN, 'offset': [0, 160]}, 'floor': DECK, 'ceiling': CHITIN,
         'bands': [{'height': 160, 'surface': IRON}, {'height': 512, 'surface': IRON}, {'height': 512, 'surface': ALOVG},
                   {'height': 256, 'surface': ALOVG}, {'height': 768, 'surface': GRAFT},
                   {'height': 256, 'surface': CALM}, {'height': 256, 'surface': FLESH},
                   {'height': 512, 'surface': DRESSED}],    # (V-DL: two dressed courses: chitin had 49 %)
         'reveal': TRIM, 'door': HATCH},
    ]
    form(rs, ops)
    return {'format': 0, 'themes': themes, 'defaults': {'theme': 'theme:ancient', 'ambient': ROOM_AMBIENT},
            'rooms': rs, 'openings': ops}


def form(rs, ops):
    by = {r['id']: r for r in rs}
    outline_rooms = [r for r in rs if 'outline' in r]
    ids = {r['id'] for r in outline_rooms}
    spans = door_spans(outline_rooms, [o for o in ops if o['from'] in ids and o['to'] in ids])
    # The gallery (a path room) opens into the bank's south wall: door_spans sees outline rooms only.
    spans['room:bank'].append((0, 736, 1056, 0, 288))
    # Ancient side rooms (painting d10_b): machine bays and lamp panels framed in the glowing trim, alloy piers.
    # Iron machine bays and V-T's overgrown alloy by turns over the rock foot and the blue window band (192), alloy
    # piers on rock bases: no material over 45 % of a room's walls (map 1's cap).
    anc = dict(panel=IRON, panel_alt=ALOVG, band=192, frame=24, frame_surface=TRIM, frieze_surface=TRIM,
               pier_surface=ALLOY, flank=TRIM, pier_base=BASALT, split=True)
    hive_bays(by['room:hatch'], spans, bay=352, skip=(3,), **anc)
    hive_bays(by['room:bank'], spans, bay=384, **anc)
    hive_bays(by['room:relay'], spans, bay=600, piers=False, **{**anc, 'panel': DECK, 'panel_alt': IRON})
    hive_bays(by['room:crawl'], spans, bay=512, piers=False, panels=False, **anc)   # 320 high: frieze only
    hive_bays(by['room:grounding'], spans, bay=640, piers=False, skip=(2,), **anc)
    # Paint-over 05 (relay room): a tall blue lamp panel, one whole picture, high on each diagonal wall.
    relay = by['room:relay']
    for i, p0, p1 in _edges(relay['outline']):
        normal = math.degrees(math.atan2(-(p1[0] - p0[0]), p1[1] - p0[1])) % 360
        if round(normal) % 90 == 0:
            continue                                  # the straight sides carry the door, the console, the bays
        ln = math.dist(p0, p1)
        wall = next((w for w in relay['walls'] if w['wall'] == i), None)
        if wall is None:
            wall = {'wall': i, 'panels': []}
            relay['walls'].append(wall)
        lo = q((ln - 256) / 2)
        wall['surface'] = ALOVG          # the diagonals in V-T's overgrown alloy round their lamps (45 % cap)
        # Bays on this side give way to the lamp (it sits whole on its own grid, framed in trim).
        wall['panels'] = [pn for pn in wall['panels'] if pn['offset'] + pn['length'] <= lo - 24 or
                          pn['offset'] >= lo + 256 + 24]
        wall['panels'] += [{'offset': lo, 'length': 256, 'bottom': 352, 'height': 256, 'surface': LAMP},
                           {'offset': lo - 24, 'length': 24, 'bottom': 352, 'height': 256, 'surface': TRIM},
                           {'offset': lo + 256, 'length': 24, 'bottom': 352, 'height': 256, 'surface': TRIM}]
    ribs = dome_ribs(RELAY_C, 704, 8, 1280, RELAY_VAULT, 0.45, surface=IRON, width=48, depth=40, spring=96, crown=False)
    for k, beam in enumerate(ribs):
        # The two pieces of each rib meet in one plane: different surfaces there, never a phase step.
        beam['surface'] = {**(IRON if k % 2 == 0 else DECK), 'uneven': True}
    by['room:relay']['beams'] = ribs
    # The well's top (above its bands, 2,976): framed calm-flesh and membrane bays with bone ribs between them, clear
    # of the upper windows (the ramps' windows are added to the spans by hand: door_spans sees outline rooms only).
    well = by['room:well']
    for key, name, path, z0, kind in RAMPS:
        if key != 'r4a':
            edge = 0 if path is SOUTH else 2
            spans['room:well'].append((edge, 256, 1280, z0 + 256 + 160, z0 + 256 + 416))
    hive_bays(well, spans, bay=384, band=2976, frieze=64, piers=False, panel=CALM, panel_alt=VEINED, split=True)
    holes = spans['room:well']
    for i, p0, p1 in _edges(WELL):
        ln = math.dist(p0, p1)
        ux, uy = (p1[0] - p0[0]) / ln, (p1[1] - p0[1]) / ln
        nx, ny = -uy, ux
        for t in (384, 768, 1152):
            if any(e == i and lo - 40 < t < hi + 40 and top > 2976 for e, lo, hi, b, top in holes):
                continue
            well['platforms'].append({'at': [q(p0[0] + ux * t + nx * 12), q(p0[1] + uy * t + ny * 12)],
                                      'size': [48, 24], 'base': 2976, 'rise': 3520 - 2976,
                                      'facing': round(math.degrees(math.atan2(uy, ux)) % 180, 2),
                                      'surface': {**BONE, 'seam': False, 'uneven': True}, 'top_surface': {**BONE, 'seam': False, 'uneven': True},
                                      'end_surface': {**BONE, 'seam': False, 'uneven': True}})
    # The graft and the hive on the kit's hive_bays (lane KT snaps its tiling): the graft's chitin piers and girder
    # frames hold graft and membrane panels over the overgrown alloy band; the hive's calm and busy flesh in chitin.
    gr = dict(panel=GRAFT, panel_alt=VEINED, band=320, pier_surface=CHITIN, flank=BONE, pier_base=ALOVG, split=True)
    hive_bays(by['room:breach'], spans, bay=384, **gr)
    hive_bays(by['room:coolant'], spans, bay=384, **gr)
    hv = dict(panel=CALM, panel_alt=FLESH, band=192, pier_surface=CHITIN, flank=BONE, pier_base=DRESSED, split=True)
    hive_bays(by['room:loft'], spans, bay=384, **hv)
    hive_bays(by['room:vestry'], spans, bay=352, **hv)
    hive_bays(by['room:cache'], spans, bay=256, piers=False, panels=False, **hv)
    rib_vault(by['room:loft'], 192, [-2400, -2000, -1600], axis='x', gap=128, scale=0.3, width=56, spring=96)
    rib_vault(by['room:vestry'], 160, [-2176, -1856, -1536], axis='x', gap=96, scale=0.3, width=56, spring=96)
    # Landings: their south and north walls are almost all ramp mouth; the inner (window) and outer walls take a
    # frieze (the Ancient ones the local bays without piers, the others the kit's frieze only).
    for key, name, outline, floor, ceiling, kind in LANDINGS:
        r = by['room:' + key]
        if kind == 'ancient':
            hive_bays(r, spans, bay=640, piers=False, skip=(0, 2), **anc)
        else:
            # (the graft landings are 448 high over a 320 band: no room for a framed panel, the frieze only)
            look = gr if kind == 'graft' else hv
            hive_bays(r, spans, bay=640, piers=False, skip=(0, 2), panels=kind != 'graft',
                      **{**look, 'split': True})
        # A landing is mostly two ramp mouths and a window: its walls take three materials, the ramp-mouth walls
        # (south and north) one, the outer wall another, the inner (window) wall the theme's (map 1's 45 % cap).
        if kind != 'graft':
            outer = 3 if outline is LAND_W else 1
            mouth, out = (IRON, ALOVG) if kind == 'ancient' else (CALM, VEINED)
            for i, surface in ((0, mouth), (2, mouth), (outer, out)):
                wall = next((w for w in r.setdefault('walls', []) if w['wall'] == i), None)
                if wall is None:
                    wall = {'wall': i}
                    r['walls'].append(wall)
                wall['surface'] = surface
    # The crown: horn spines (rooms() placed them); the balcony's rim parapet is its bands.


def objects():
    ff = 'hh_horn_fire_bowl'
    bowls = [('hatch_n', 'hatch', [-1440, 360]), ('hatch_s', 'hatch', [-1440, -360]),
             ('w2', 'w2', [-1240, 250]), ('loft_1', 'loft', [-2540, -430]), ('loft_2', 'loft', [-2540, 560]),
             ('loft_3', 'loft', [-1430, -430]), ('loft_4', 'loft', [-1430, 560]),
             ('e3', 'e3', [1240, -250]), ('w3_n', 'w3', [-1240, 250]), ('w3_s', 'w3', [-1240, -250]),
             ('vestry_1', 'vestry', [-2290, 370]), ('vestry_2', 'vestry', [-1420, -370]),
             ('e4_n', 'e4', [1240, 250]), ('e4_s', 'e4', [1240, -250]),
             ('crown_3', 'crown', [-1150, 1800]), ('crown_4', 'crown', [1150, 1800]),
             ('r3a_w', 'r3a', [-1240, -1240]), ('r3a_e', 'r3a', [1240, -1240]),
             ('r3b_e', 'r3b', [1240, 1240]), ('r3b_w', 'r3b', [-1240, 1240])]
    decorations = [{'id': f'deco:fire_{k}', 'room': 'room:' + rm, 'at': at, 'decoration': ff} for k, rm, at in bowls]
    decorations += [
        {'id': 'deco:console', 'room': 'room:relay', 'at': [2520, 0], 'decoration': 'hh_ancient_console',
         'facing': 180},
        {'id': 'deco:pool_black', 'room': 'room:breach', 'at': [-1984, 260], 'decoration': 'hh_ichor_pool'},
        # V-DL (#14): V-T's cage graded darker (aged ivory, dark red; hh_dungeon_vdl/scripts/regrade.py).
        {'id': 'deco:cage', 'room': 'room:crown', 'at': [0, 0],
         'decoration': vdl.other('hh_vdl_ward_cage', 'hh_vdl_ward_cage', 560,
                                 collision_model='worlds/hesper/models/collision/hh_ward_cage.gltf'), 'notes': 'Its base disc sinks into the pedestal of the coil tip; the ribs rise out of it (at 128 it floated).'},
        {'id': 'deco:heart', 'room': 'room:crown', 'at': [0, 0], 'decoration': 'hh_ward_heart', 'height': 400,
         'inside': 'deco:cage', 'hangs': True},
    ]
    casks = [('crawl', 'room:crawl', [1780, 180], 'intellect'), ('relay', 'room:relay', [1500, -380], 'accuracy'),
             ('vestry', 'room:vestry', [-2280, -370], 'personality'), ('cache', 'room:cache', [-2800, -170], 'speed')]
    for key, rm, at, stat in casks:
        decorations.append({'id': f'deco:cask_{key}', 'room': rm, 'at': at, 'decoration': f'hh_ichor_cask_{stat}'})

    blue, green, ember = [90, 150, 255], [170, 255, 140], [255, 110, 40]
    lights = [
        {'id': 'light:hatch_lamp', 'room': 'room:hatch', 'at': [-2000, 300], 'height': 420, 'radius': 500,
         'color': blue, 'pulse': {'intensity': [0.3, 1.0], 'frequency': 2.3}},
        {'id': 'light:w0_lamp', 'room': 'room:w0', 'at': [-1280, 0], 'height': 300, 'radius': 500, 'color': blue},
        {'id': 'light:grounding', 'room': 'room:grounding', 'at': [1056, 0], 'height': 24, 'radius': 420,
         'color': blue},
        {'id': 'light:crawl', 'room': 'room:crawl', 'at': [1600, 0], 'height': 260, 'radius': 360, 'color': blue},
        {'id': 'light:console', 'room': 'room:relay', 'at': [2450, 0], 'height': 160, 'radius': 700, 'color': blue},
        {'id': 'light:bulkhead', 'room': 'room:w1', 'at': [-1056, -260], 'height': 260, 'radius': 360, 'color': blue},
        {'id': 'light:pool', 'room': 'room:breach', 'at': list(POOL_C), 'height': -40, 'radius': 800,
         'color': [120, 200, 60], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.15}},
        {'id': 'light:breach_sac_1', 'room': 'room:breach', 'at': [-2420, -560], 'height': 500, 'radius': 450,
         'color': [255, 90, 80]},
        {'id': 'light:breach_sac_2', 'room': 'room:breach', 'at': [-1440, 420], 'height': 500, 'radius': 450,
         'color': [255, 90, 80]},
        {'id': 'light:ichor_n', 'room': 'room:coolant', 'at': [1984, 300], 'height': -40, 'radius': 900,
         'color': [235, 52, 36], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.2}},
        {'id': 'light:ichor_s', 'room': 'room:coolant', 'at': [1984, -300], 'height': -40, 'radius': 900,
         'color': [235, 52, 36], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.23}},
        {'id': 'light:vestry_spark', 'room': 'room:vestry', 'at': [-1856, 0], 'height': 200, 'radius': 300,
         'color': green, 'pulse': {'intensity': [0.5, 1.0], 'frequency': 1.3}},
        {'id': 'light:cache_spark', 'room': 'room:cache', 'at': [-2640, 0], 'height': 200, 'radius': 300,
         'color': green, 'pulse': {'intensity': [0.5, 1.0], 'frequency': 1.1}},
        {'id': 'light:ward3', 'room': 'room:crown', 'at': [0, 0], 'height': 420, 'radius': 560,
         'color': [255, 40, 30], 'pulse': {'intensity': [0.5, 0.9], 'frequency': 0.3}},
        {'id': 'light:coil_tip', 'room': 'room:crown', 'at': [0, 0], 'height': 120, 'radius': 900, 'color': green,
         'pulse': {'intensity': [0.6, 1.0], 'frequency': 1.0}},
    ]
    # Ember glow pooled at the hive rooms' braziers and the Kreegan ramps' corners (lane V-D1 round 1: the hive
    # half read too dark against d10_c).
    for k, (rm, at, h, r) in enumerate((('loft', [-2400, 300], 200, 800), ('loft', [-1600, -300], 200, 800),
                                         ('vestry', [-2100, 0], 220, 800), ('w3', [-1100, 0], 220, 600),
                                         ('w2', [-1100, 200], 220, 600), ('e3', [1100, -200], 220, 600),
                                         ('e4', [1100, 0], 220, 600))):
        lights.append({'id': f'light:ember_{k + 1}', 'room': 'room:' + rm, 'at': at, 'height': h, 'radius': r,
                       'color': ember, 'pulse': {'intensity': [0.75, 1.0], 'frequency': round(0.3 + 0.04 * k, 2)}})
    for key in ('r3a', 'r3b', 'r4a'):
        y = -1056 if key != 'r3b' else 1056
        for k, x in enumerate((-1056, 1056)):
            lights.append({'id': f'light:corner_{key}_{k + 1}', 'room': 'room:' + key, 'at': [x, y],
                           'height': 256 + 200, 'radius': 700, 'color': ember})
    # The relay room's four lamp panels on its diagonals (paint-over 05: the room reads cold blue, not mauve).
    for k, a in enumerate((45, 135, 225, 315)):
        x = RELAY_C[0] + 560 * math.cos(math.radians(a))
        y = RELAY_C[1] + 560 * math.sin(math.radians(a))
        lights.append({'id': f'light:relay_lamp_{k + 1}', 'room': 'room:relay', 'at': [q(x), q(y)], 'height': 480,
                       'radius': 380, 'color': blue})
    # Ancient lamp panels (cold blue) in the base rooms.
    for k, (rm, at, h) in enumerate((('bank', [-800, 1500], 400), ('bank', [800, 1500], 400),
                                     ('bank', [-800, 2100], 400), ('hatch', [-1440, 0], 420),
                                     ('bank', [800, 2100], 400), ('bank', [0, 1800], 500))):
        lights.append({'id': f'light:lamp_{k + 1}', 'room': 'room:' + rm, 'at': at, 'height': h, 'radius': 560,
                       'color': blue})
    for k, x in enumerate((-640, 0, 640)):
        lights.append({'id': f'light:gallery_{k + 1}', 'room': 'room:gallery', 'at': [x, 1250], 'height': 260,
                       'radius': 420, 'color': blue,
                       **({'pulse': {'intensity': [0.2, 1.0], 'frequency': 3.1}} if k == 1 else {})})
    # The coil (the well's only light), green-white, out of step; they go out with Ward III.
    for k, h in enumerate((400, 1200, 2000, 2800, 3400)):
        lights.append({'id': f'light:coil_{k + 1}', 'room': 'room:well', 'at': [0, -520 if k % 2 else 520],
                       'height': h, 'radius': 1400, 'color': green,
                       'pulse': {'intensity': [0.6, 1.0], 'frequency': round(0.9 + 0.1 * k, 2)}})
    lights.append({'id': 'light:well_grates', 'room': 'room:well', 'at': [0, 0], 'height': 24, 'radius': 900,
                   'color': green, 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.7}})
    # The turrets' coils on the landings and the crown; the slits' faint storm light on the ramps.
    turret_rooms = [('e1', [1100, 0]), ('e2', [1100, 0]), ('w2', [-1100, 0]), ('e3', [1100, 0])]
    for k, (rm, at) in enumerate(turret_rooms):
        lights.append({'id': f'light:turret_{rm}', 'room': 'room:' + rm, 'at': at, 'height': 260, 'radius': 360,
                       'color': green, 'pulse': {'intensity': [0.6, 1.0], 'frequency': 1.2 + 0.1 * k}})
    for k, (x, y) in enumerate(TURRETS_CROWN):
        lights.append({'id': f'light:turret_c{k + 1}', 'room': 'room:crown', 'at': [x, y], 'height': 300,
                       'radius': 220, 'color': green, 'pulse': {'intensity': [0.6, 1.0], 'frequency': 1.3}})
    for key, name, path, z0, kind in RAMPS:
        y = -1240 if path is SOUTH else 1240
        for k, x in enumerate((-700, 300)):
            lights.append({'id': f'light:slit_{key}_{k + 1}', 'room': 'room:' + key, 'at': [x, y],
                           'height': 256 + 240, 'radius': 360, 'color': [170, 210, 255] if kind == 'ancient' else green,
                           'pulse': {'intensity': [0.4, 1.0], 'frequency': round(0.7 + 0.13 * k, 2)}})
    for k, (x, y) in enumerate(((1460, -330), (1460, 330), (2120, -330), (2120, 330))):
        lights.append({'id': f'light:rod_{k + 1}', 'room': 'room:balcony', 'at': [x, y], 'height': 500,
                       'radius': 320, 'color': green, 'pulse': {'intensity': [0.3, 1.0], 'frequency': 1.7}})
    for k, (rm, at) in enumerate((('r2a', [-700, -1100]), ('r2a', [700, -1100]), ('r2b', [700, 1100]),
                                  ('r2b', [-700, 1100]))):
        lights.append({'id': f'light:sac_{k + 1}', 'room': 'room:' + rm, 'at': at, 'height': 256 + 300,
                       'radius': 400, 'color': [255, 90, 80]})
    for k, (x, y) in enumerate(STRIKES):
        lights.append({'id': f'light:ring_{k + 1}', 'room': 'room:crown', 'at': [x, y], 'height': 64, 'radius': 360,
                       'color': green, 'on': False})
    for k, (x, y) in enumerate(BALCONY_RINGS):
        lights.append({'id': f'light:bring_{k + 1}', 'room': 'room:balcony', 'at': [x, y], 'height': 64,
                       'radius': 300, 'color': green, 'on': False})

    lancer = lambda t: row(f'HH Lancer {t}')  # noqa: E731
    monsters = [
        {'id': 'monster:hatch_1', 'room': 'room:hatch', 'at': [-1480, -200], 'monster': row('HH Kreegan II A'),
         'group': 40, 'hostile': True, 'facing': 'w'},
        {'id': 'monster:hatch_2', 'room': 'room:hatch', 'at': [-1480, 200], 'monster': row('HH Kreegan II A'),
         'group': 40, 'hostile': True, 'facing': 'w'},
        {'id': 'monster:warden_1', 'room': 'room:bank', 'at': [-360, 2110], 'monster': row('HH Machine II C'),
         'group': 41, 'hostile': True, 'facing': 's', 'immobile': True},
        {'id': 'monster:warden_2', 'room': 'room:bank', 'at': [360, 2110], 'monster': row('HH Machine II C'),
         'group': 41, 'hostile': True, 'facing': 's', 'immobile': True},
        {'id': 'monster:sentinel_1', 'room': 'room:relay', 'at': [2400, -330], 'monster': row('HH Machine II B'),
         'group': 42, 'hostile': True, 'facing': 'w'},
        {'id': 'monster:sentinel_2', 'room': 'room:relay', 'at': [2400, 330], 'monster': row('HH Machine II B'),
         'group': 42, 'hostile': True, 'facing': 'w'},
        {'id': 'monster:overseer_coolant', 'room': 'room:coolant', 'at': [2000, -580], 'monster': row('HH Kreegan II B'),
         'group': 43, 'hostile': True, 'facing': 'w'},
        {'id': 'monster:overseer_loft', 'room': 'room:loft', 'at': [-2400, 60], 'monster': row('HH Kreegan II B'),
         'group': 44, 'hostile': True, 'facing': 'e'},
        {'id': 'monster:balcony_1', 'room': 'room:balcony', 'at': [1900, -150], 'monster': lancer('B'), 'group': 45,
         'hostile': True, 'facing': 'w'},
        {'id': 'monster:balcony_2', 'room': 'room:balcony', 'at': [1900, 150], 'monster': lancer('B'), 'group': 45,
         'hostile': True, 'facing': 'w'},
        {'id': 'monster:vestry_1', 'room': 'room:vestry', 'at': [-2000, -200], 'monster': lancer('C'), 'group': 46,
         'hostile': True, 'facing': 'e'},
        {'id': 'monster:vestry_2', 'room': 'room:vestry', 'at': [-2000, 200], 'monster': lancer('C'), 'group': 46,
         'hostile': True, 'facing': 'e'},
        {'id': 'monster:dais_1', 'room': 'room:crown', 'at': [-480, 1600], 'monster': lancer('C'), 'group': 92,
         'hostile': True, 'facing': 's', 'leash': 900},
        {'id': 'monster:dais_2', 'room': 'room:crown', 'at': [480, 1600], 'monster': lancer('C'), 'group': 92,
         'hostile': True, 'facing': 's', 'leash': 900},
        {'id': 'monster:conductor', 'room': 'room:crown', 'at': [0, 1984], 'monster': row('HH Conductor'),
         'name': 'The Conductor', 'group': 90, 'hostile': True, 'facing': 's', 'leash': 900,
         'carries': 11408,  # H-106: the Converter, in his corpse
         'notes': 'Ward III (Ward-grade shield) until Hesper.wardBroken(3); leashed to his dais (KD2\'s Tyrant).'},
    ]
    turrets = [('e1', [1150, 0], 'w'), ('e2', [1150, 0], 'w'), ('w2', [-1150, 0], 'e'), ('e3', [1150, 0], 'w')]
    for rm, at, facing in turrets:
        monsters.append({'id': f'monster:turret_{rm}', 'room': 'room:' + rm, 'at': at,
                         'monster': row('HH Lightning Turret B'), 'group': 91, 'hostile': True, 'facing': facing,
                         'immobile': True})
    for k, (x, y) in enumerate(TURRETS_CROWN):
        monsters.append({'id': f'monster:turret_c{k + 1}', 'room': 'room:crown', 'at': [x, y],
                         'monster': row('HH Lightning Turret B'), 'group': 91, 'hostile': True,
                         'facing': 'e' if x < 0 else 'w', 'immobile': True})
    spawns = [
        {'id': 'spawn:w0', 'room': 'room:w0', 'at': [-1056, -150], 'slot': 3},
        {'id': 'spawn:well', 'room': 'room:well', 'at': [-480, -480], 'slot': 1},
        {'id': 'spawn:gallery_w', 'room': 'room:gallery', 'at': [-600, 1056], 'slot': 3},
        {'id': 'spawn:gallery_e', 'room': 'room:gallery', 'at': [600, 1056], 'slot': 3},
        {'id': 'spawn:bank', 'room': 'room:bank', 'at': [0, 1500], 'slot': 3},
        {'id': 'spawn:grounding', 'room': 'room:grounding', 'at': [1056, 200], 'slot': 3},
        {'id': 'spawn:r1a', 'room': 'room:r1a', 'at': [900, -1100], 'slot': 1},
        {'id': 'spawn:e1', 'room': 'room:e1', 'at': [1000, 200], 'slot': 2},
        {'id': 'spawn:r1b', 'room': 'room:r1b', 'at': [0, 1056], 'slot': 3},
        {'id': 'spawn:w1', 'room': 'room:w1', 'at': [-1150, 200], 'slot': 2},
        {'id': 'spawn:breach_1', 'room': 'room:breach', 'at': [-1700, 200], 'slot': 1},
        {'id': 'spawn:breach_2', 'room': 'room:breach', 'at': [-2300, -400], 'slot': 2},
        {'id': 'spawn:r2a', 'room': 'room:r2a', 'at': [0, -1056], 'slot': 1},
        {'id': 'spawn:e2', 'room': 'room:e2', 'at': [1000, 200], 'slot': 2},
        {'id': 'spawn:coolant', 'room': 'room:coolant', 'at': [1480, 300], 'slot': 1},
        {'id': 'spawn:r2b', 'room': 'room:r2b', 'at': [0, 1056], 'slot': 2},
        {'id': 'spawn:w2', 'room': 'room:w2', 'at': [-1000, -200], 'slot': 1},
        {'id': 'spawn:loft_1', 'room': 'room:loft', 'at': [-1900, -250], 'slot': 1},
        {'id': 'spawn:loft_2', 'room': 'room:loft', 'at': [-1900, 380], 'slot': 1},
        {'id': 'spawn:r3a', 'room': 'room:r3a', 'at': [0, -1056], 'slot': 2},
        {'id': 'spawn:e3', 'room': 'room:e3', 'at': [1000, 200], 'slot': 1},
        {'id': 'spawn:r3b', 'room': 'room:r3b', 'at': [0, 1056], 'slot': 1},
        {'id': 'spawn:w3', 'room': 'room:w3', 'at': [-1000, -150], 'slot': 2},
        {'id': 'spawn:r4a', 'room': 'room:r4a', 'at': [400, -1056], 'slot': 1},
    ]
    chests = [
        {'id': 'chest:bank', 'room': 'room:bank', 'at': [800, 2150], 'decoration': 'hh_breach_cache', 'facing': 180,
         'treasure_level': 6, 'random_items': 3, 'gold': 2000},
        {'id': 'chest:crawl', 'room': 'room:crawl', 'at': [1780, -170], 'decoration': 'hh_breach_cache',
         'facing': 180, 'treasure_level': 6, 'random_items': 3, 'gold': 3000},
        {'id': 'chest:breach', 'room': 'room:breach', 'at': [-2400, -560], 'decoration': 'hh_hoard_gizzard',
         'facing': 0, 'treasure_level': 6, 'random_items': 2, 'gold': 2500},
        {'id': 'chest:coolant', 'room': 'room:coolant', 'at': [2432, 0], 'decoration': 'hh_spoils_cage',
         'facing': 180, 'treasure_level': 6, 'random_items': 2, 'gold': 2500},
        {'id': 'chest:loft', 'room': 'room:loft', 'at': [-2540, 60], 'decoration': 'hh_war_coffer', 'facing': 0,
         'treasure_level': 6, 'random_items': 3, 'gold': 3000},
        {'id': 'chest:vestry', 'room': 'room:vestry', 'at': [-1430, 370], 'decoration': 'hh_war_coffer',
         'facing': 180, 'treasure_level': 6, 'random_items': 3, 'gold': 3000},
        {'id': 'chest:cache', 'room': 'room:cache', 'at': [-2800, 170], 'decoration': 'hh_hoard_gizzard',
         'facing': 0, 'treasure_level': 6, 'random_items': 3, 'gold': 5000},
    ]
    doors = [
        {'id': 'door:bank', 'opening': 'open:gallery_bank', 'kind': 'slide_up', 'surface': HATCH, 'speed': 160},
        {'id': 'door:bulkhead', 'opening': 'open:w1_r2a', 'kind': 'slide_down', 'surface': HATCH, 'speed': 96},
        {'id': 'door:vestry', 'opening': 'open:w3_vestry', 'kind': 'slide_up', 'leaves': 2, 'surface': IRIS,
         'speed': 160},
        {'id': 'door:crawl', 'opening': 'open:grounding_crawl', 'secret': True, 'surface': IRON, 'tile': True},
        {'id': 'door:cache', 'opening': 'open:vestry_cache', 'secret': True, 'surface': CHITIN, 'tile': True},
    ]
    plates = [
        {'id': 'plate:crown_ramp', 'room': 'room:r4a', 'outline': rect(-1248, -560, -864, -420)},
        {'id': 'plate:crown_enter', 'room': 'room:e4', 'outline': rect(832, -256, 1024, 256)},
        {'id': 'plate:rod', 'room': 'room:crown', 'outline': rect(-128, -704, 128, -512), 'surface': GRATE},
    ]
    for k, c in enumerate(STRIKES):
        plates.append({'id': f'plate:ring_{k + 1}', 'room': 'room:crown', 'outline': ngon(c, 160, 8),
                       'surface': GRATE})
    for k, c in enumerate(BALCONY_RINGS):
        plates.append({'id': f'plate:bring_{k + 1}', 'room': 'room:balcony', 'outline': ngon(c, 128, 8),
                       'surface': GRATE})
    # Lane TY (objects.yml edit, carried into the generator by lane BT): the Heart's name, what it does and the
    # Conductor's group it wards.
    destructibles = [{'id': 'destructible:heart3', 'of': 'deco:heart', 'hp': 1200, 'material': 'glass',
                      'on_destroyed': 'evt:ward3_broken', 'title': 'Ward Heart III',
                      'description': 'While it burns, the Conductor cannot be harmed.', 'wards': {'group': 90}}]
    sounds = [{'id': 'sound:ward3', 'room': 'room:crown', 'at': [0, 0], 'height': 300,
               'sound': 'hesper/hh_amb_ward.wav', 'radius': 4200, 'inner_radius': 700, 'volume': 0.6},
              # The storm outside the spire, loudest at the hatch (lane V-AU).
              {'id': 'sound:hatch', 'room': 'room:hatch', 'at': [-1900, 0], 'height': 300,
               'sound': 'hesper/hh_amb_thunder.wav', 'radius': 2500, 'inner_radius': 600, 'volume': 0.5}]
    return {'format': 0, 'start': {'room': 'room:hatch', 'at': [-1700, 0], 'facing': 'e'},
            'doors': doors, 'lights': lights, 'monsters': monsters, 'spawns': spawns, 'chests': chests,
            'decorations': decorations, 'plates': plates, 'destructibles': destructibles, 'sounds': sounds,
            'exits': [{'id': 'exit:hatch', 'room': 'room:hatch', 'wall': 3, 'size': [192, 256], 'surface': HATCH,
                       'to': 'exit:vharakesh'}]}, casks, chests


def wiring(casks, chests):
    dead = lambda g: {'kills': {'group': g}}  # noqa: E731
    turret_ids = [f'monster:turret_{k}' for k in ('e1', 'e2', 'w2', 'e3')] + \
        [f'monster:turret_c{k + 1}' for k in range(4)]
    kill_turrets = '\n'.join(f'evt.KillMapActor(ActorIndex("{t}"))' for t in turret_ids)
    coil_lights = [f'light:coil_{k}' for k in range(5, 0, -1)]
    beam_down = [{'hide': 'platform:beam3'},
                 {'lights_off': ['light:ward3', 'light:coil_tip', 'light:well_grates'] + coil_lights +
                  [f'light:turret_{k}' for k in ('e1', 'e2', 'w2', 'e3')] +
                  [f'light:turret_c{k + 1}' for k in range(4)]}]
    # The strike rings: odd and even rings flare by turns every 6 s (their lights on), and the lightning hits the
    # flared ones 2 s later (Air 60 to the party on one, as D06's acid plates: each ring's step and leave events
    # keep the ring the party stands on). The balcony's two rings by turns every 8 s (Air 40).
    ring_cogs = [cog(f'light:ring_{k + 1}', 'lights') for k in range(8)]
    bring_cogs = [cog(f'light:bring_{k + 1}', 'lights') for k in range(2)]
    hit_lua = (
        'local armed = evt.GetMapVar("hh_armed", 0)\n'
        'if armed > 0 then\n'
        '    armed = armed + 1\n'
        '    if armed >= 3 then\n'
        '        local set = evt.GetMapVar("hh_set", 0)\n'
        '        local x, y, z = evt.GetPartyPosition()\n'
        f'        local centres = {{{", ".join("{" + str(a) + ", " + str(b) + "}" for a, b in STRIKES)}}}\n'
        '        local on = 0\n'
        '        for r = 1, 8 do\n'
        '            local c = centres[r]\n'
        '            if (x - c[1]) ^ 2 + (y - c[2]) ^ 2 < 160 * 160 and z < 3700 and z > 3500 then on = r end\n'
        '        end\n'
        f'        local lights = {{{", ".join(str(c) for c in ring_cogs)}}}\n'
        '        for r = 1, 8 do evt.SetLight(lights[r], false) end\n'
        '        if on > 0 and on % 2 == set % 2 then evt.DamagePlayer(Players.All, const.Damage.Air, 60) end\n'
        '        armed = 0\n'
        '    end\n'
        '    evt.SetMapVar("hh_armed", armed)\n'
        'end\n'
        'local barmed = evt.GetMapVar("hh_barmed", 0)\n'
        'if barmed > 0 then\n'
        '    barmed = barmed + 1\n'
        '    if barmed >= 3 then\n'
        '        local bset = evt.GetMapVar("hh_bset", 0)\n'
        f'        local blights = {{{", ".join(str(c) for c in bring_cogs)}}}\n'
        '        evt.SetLight(blights[1], false)\n'
        '        evt.SetLight(blights[2], false)\n'
        '        local x, y, z = evt.GetPartyPosition()\n'
        f'        local bc = {{{", ".join("{" + str(a) + ", " + str(b) + "}" for a, b in BALCONY_RINGS)}}}\n'
        '        local c = bc[bset]\n'
        '        if (x - c[1]) ^ 2 + (y - c[2]) ^ 2 < 128 * 128 and z > 2500 and z < 2700 then evt.DamagePlayer(Players.All, const.Damage.Air, 40) end\n'
        '        barmed = 0\n'
        '    end\n'
        '    evt.SetMapVar("hh_barmed", barmed)\n'
        'end\n')
    odd = [f'light:ring_{k}' for k in (1, 3, 5, 7)]
    even = [f'light:ring_{k}' for k in (2, 4, 6, 8)]
    ev = [
        {'id': 'evt:arrive', 'preset': 'text', 'trigger': 'load', 'once': True,
         'text': 'The Storm Spire. The whole rock hums, and far above, the storm is being drawn down into it.'},
        {'id': 'evt:exit', 'preset': 'exit', 'source': 'exit:hatch', 'title': 'Vharakesh'},
        {'id': 'evt:bank_door', 'preset': 'door', 'source': 'door:bank', 'title': 'Ancient hatch'},
        {'id': 'evt:vestry_door', 'preset': 'door', 'source': 'door:vestry', 'title': 'Iris'},
        {'id': 'evt:crawl_door', 'preset': 'door', 'source': 'door:crawl', 'title': 'Machine panel'},
        {'id': 'evt:cache_door', 'preset': 'door', 'source': 'door:cache', 'title': 'Chitin plate'},
        {'id': 'evt:bulkhead', 'preset': 'door', 'source': 'door:bulkhead', 'title': 'Graft Bulkhead',
         'condition': {'map_var': 'bulkhead_open'}, 'action': 'open',
         'locked_text': 'The bulkhead is sealed. Its lock glows blue, waiting for a signal from below: the console '
                        'in the Relay Room.'},
        {'id': 'evt:console', 'preset': 'script', 'source': 'deco:console', 'title': 'Relay console',
         'condition': {'not': {'map_var': 'bulkhead_open'}}, 'opens': ['door:bulkhead'],
         'effects': [{'set': {'var': {'map_var': 'bulkhead_open'}, 'value': 1}},
                     {'lights_off': 'light:bulkhead'}],
         'text': 'The console wakes. Far above, a bulkhead unseals.',
         'locked_text': 'The console\'s screen shows the bulkhead above: open.'},
        {'id': 'evt:discharge', 'preset': 'script', 'trigger': 'timer', 'every': 20,
         'condition': {'not': {'map_var': 'ward_down'}},
         'effects': [{'shake': {'strength': 0.15, 'seconds': 1}}],
         'notes': 'A discharge up the coil while the Ward stands (the coil lights pulse on their own).'},
        {'id': 'evt:crown_ramp', 'preset': 'script', 'trigger': 'step', 'source': 'plate:crown_ramp', 'once': True,
         'effects': [{'text': 'Above, the storm is being drawn into the spire.'}]},
        {'id': 'evt:crown_enter', 'preset': 'script', 'trigger': 'step', 'source': 'plate:crown_enter',
         'once': True,
         'effects': [{'set': {'var': {'map_var': 'in_crown'}, 'value': 1}},
                     {'text': 'The Conductor lifts his staff. Lightning comes down the coil to meet it. Behind him, '
                              'in a cage of ribs on the coil\'s tip, the third Ward Heart burns. While it burns, '
                              'nothing can harm him.'}]},
        {'id': 'evt:strike', 'preset': 'script', 'trigger': 'timer', 'every': 6,
         'condition': {'all': [{'map_var': 'in_crown'}, {'not': {'map_var': 'ward_down'}}]},
         'effects': [{'lights_on': odd + even}],
         'lua': ('local set = 1 - evt.GetMapVar("hh_set", 0)\n'
                 'evt.SetMapVar("hh_set", set)\n'
                 f'local lights = {{{", ".join(str(c) for c in ring_cogs)}}}\n'
                 'for r = 1, 8 do if r % 2 ~= set then evt.SetLight(lights[r], false) end end\n'
                 'evt.SetMapVar("hh_armed", 1)'),
         'notes': 'The flare: every light on, then the other set off again (odd and even rings by turns).'},
        {'id': 'evt:strike_hit', 'preset': 'script', 'trigger': 'timer', 'every': 1, 'lua': hit_lua,
         'notes': 'Two seconds after a flare the lightning hits the flared rings.'},
        {'id': 'evt:balcony_strike', 'preset': 'script', 'trigger': 'timer', 'every': 8,
         'condition': {'not': {'map_var': 'ward_down'}},
         'effects': [{'lights_on': ['light:bring_1', 'light:bring_2']}],
         'lua': ('local set = 3 - evt.GetMapVar("hh_bset", 2)\n'
                 'evt.SetMapVar("hh_bset", set)\n'
                 f'local blights = {{{", ".join(str(c) for c in bring_cogs)}}}\n'
                 'evt.SetLight(blights[3 - set], false)\n'
                 'evt.SetMapVar("hh_barmed", 1)')},
        {'id': 'evt:ward3_broken', 'preset': 'script', 'trigger': 'call',
         'condition': {'not': {'map_var': 'ward_down'}},
         'effects': [{'lua': 'Hesper.wardBroken(3)'},
                     {'set': {'var': {'map_var': 'ward_down'}, 'value': 1}},
                     {'lua': kill_turrets},
                     # Lane VO: no text; the Lantern's Ground the Storm (or Break the Crown) line after the cinematic.
                     {'cinematic': {'id': 'cinematic:ward3_falls', 'then': 'evt:beam3_down'}}]},
        {'id': 'evt:beam3_down', 'preset': 'script', 'trigger': 'call', 'effects': beam_down},
        {'id': 'evt:ward3_spent', 'preset': 'script', 'trigger': 'load', 'condition': {'qbit': WARD3_BIT},
         'effects': [{'destroy': 'destructible:heart3'}, {'set': {'var': {'map_var': 'ward_down'}, 'value': 1}},
                     {'lua': kill_turrets},
                     *beam_down]},
        {'id': 'evt:conductor_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': dead(90),
         'effects': [{'set': {'var': {'map_var': 'in_crown'}, 'value': 0}}],   # lane VO: the Lantern speaks
         'notes': "The Conductor's kill hook (lane V-W) pays the Storm Coil and sets d10_cleared 120040."},
        {'id': 'evt:grounding_rod', 'preset': 'script', 'trigger': 'step', 'source': 'plate:rod',
         'condition': {'map_var': 'ward_down'},
         'effects': [{'text': 'The dead coil carries you down in one long fall of light.'},
                     {'teleport': {'to': [-1056, 0, 0], 'direction': 0}}],
         'else_effects': [{'text': 'The rod crackles with the Ward\'s current. It will not carry you yet.'}]},
        # The Coolant Tank's ichor burns (10 Fire every 2 s while the party stands in it); Kreegan are immune.
        {'id': 'evt:ichor', 'preset': 'script', 'trigger': 'timer', 'every': 2,
         'lua': ('local x, y, z = evt.GetPartyPosition()\n'
                 'if x > 1600 and x < 2368 and y > -512 and y < 512 and (y > 96 or y < -96) and z < 1530 then\n'
                 '    evt.DamagePlayer(Players.All, const.Damage.Fire, 10)\n'
                 'end\n')},
        {'id': 'evt:black_pool', 'preset': 'script', 'source': 'deco:pool_black',
         'effects': [{'lua': f"Hesper.drinkFont('black_pool', {cog('deco:pool_black')}, 2, 47)"}],
         'notes': 'Hive Sight for 2 hours and a wave from slot 2, once a day.'},
    ]
    for c in chests:
        key = c['id'].split(':')[1]
        ev.append({'id': f'evt:chest_{key}', 'preset': 'chest', 'source': c['id'], 'title': 'Chest'})
    for key, _, _, stat in casks:
        ev.append({'id': f'evt:cask_{key}', 'preset': 'script', 'source': f'deco:cask_{key}',
                   'effects': [{'lua': f"Hesper.drinkCask('{stat}', {cog('deco:cask_' + key)})"}]})
    for k in range(8):
        ev.append({'id': f'evt:ring_on_{k + 1}', 'preset': 'script', 'trigger': 'step', 'source': f'plate:ring_{k + 1}',
                   'lua': f'evt.SetMapVar("hh_on_ring", {k + 1})'})
    for k in range(2):
        ev.append({'id': f'evt:bring_on_{k + 1}', 'preset': 'script', 'trigger': 'step',
                   'source': f'plate:bring_{k + 1}', 'lua': f'evt.SetMapVar("hh_on_bring", {k + 1})'})
    shots = [
        {'at': [700, -500, 3700], 'look_at': [0, 0, 4000], 'seconds': 0.75, 'fov': 74},
        {'at': [900, -900, 3660], 'look_at': [0, 0, 4600], 'seconds': 1.5, 'easing': 'smooth',
         'keys': [{'at': [500, -700, 3700], 'look_at': [0, 0, 4300], 'seconds': 1.5}]},
        {'party': True, 'seconds': 0.4},
    ]
    return {'format': 0, 'variables': ['in_crown', 'ward_down', 'bulkhead_open'], 'events': ev,
            'cinematics': [{'id': 'cinematic:ward3_falls', 'shots': shots,
                            'cues': [{'at': 0.42, 'event': 'evt:beam3_down'},
                                     {'at': 0.44, 'shake': 0.8, 'seconds': 1.0}]}]}


if __name__ == '__main__':
    rooms_data = rooms()
    objs, casks, chests = objects()
    objs['decorations'] += [d for d in RIB_DECOS if d]
    vdl.save('d10')
    dump(os.path.join(HERE, 'rooms.yml'), rooms_data)
    dump(os.path.join(HERE, 'objects.yml'), objs)
    dump(os.path.join(HERE, 'wiring.yml'), wiring(casks, chests))
    used = standins_used()
    print('wrote rooms.yml objects.yml wiring.yml' + (f'; stand-ins: {used}' if used else '; no stand-ins'))
