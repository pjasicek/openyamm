#!/usr/bin/env python3
"""D04 Spawning Pits (hh_d04.blv, map 9214): writes rooms.yml, objects.yml, wiring.yml of this Studio project.

Built by lane KD from lane K3's plan (PLAN.md, plan.py: outlines, floors, ceilings, links) and lane K2's paintings
(concept/kreegfall_art/d04: the Descent, the Spawning Hall, the Brood Nest). The look is the MM6 Hive pattern of
maps/kit.py: chitin plates and waisted piers as the structure, calm flesh only in framed panels, basalt at the foot,
bone ribs over raised vaults. Generated files: change this script, then run it, `oymap fmt` and `oymap validate`.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from common import ROOM_AMBIENT, opening_finishes, exit_frame, ngon, rect, surf, dump, q  # noqa: E402
import kit  # noqa: E402
from kit import (CHITIN, GIRDER, CALM, FLESH, SKIN, BONE, BASALT, DRESSED, FLOOR, OBSIDIAN, CRUST, IRIS,  # noqa: E402
                 ICHOR, door_spans, rib_vault, dome_ribs, ngon_piers, ngon_side_index, horn, arch)

PIT_C = (0, 3583)
PIT = ngon(PIT_C, 960, 12)
NEST_C = (0, 6597)
NEST = ngon(NEST_C, 1280, 16)
POOL = ngon(NEST_C, 640, 12)
HALL_PITS = [(-448, 1440), (448, 1440), (-448, 2112), (448, 2112)]
CLUSTERS = [[q(NEST_C[0] + 960 * math.cos(math.radians(a))), q(NEST_C[1] + 960 * math.sin(math.radians(a)))]
            for a in (0, 60, 120, 180, 240, 300)]
TUSKS = [[q(NEST_C[0] + 760 * math.cos(math.radians(a))), q(NEST_C[1] + 760 * math.sin(math.radians(a)))]
         for a in range(15, 360, 30)]
PIT_BEDS = [(-280, 3272), (300, 3292), (-300, 3912)]
STAIR_NICHES = [('w', 250), ('w', 650), ('e', 250), ('e', 650)]


def stair_floor(y):
    """The Descent's ramp: 0 at its south end (y 32), -256 at its north end (y 1056)."""
    return -256 * (y - 32) / 1024


def cog(key):
    """A decoration's number in the built map (ids.lock.yml keeps it once given): the cog the Lua hooks take."""
    import yaml
    lock = yaml.safe_load(open(os.path.join(HERE, 'ids.lock.yml'))) or {}
    return (lock.get('decorations') or {})[key]


def room(key, name, outline, floor, ceiling, theme, **details):
    return {'id': 'room:' + key, 'name': name, 'outline': outline, 'floor': floor, 'ceiling': ceiling,
            'theme': 'theme:' + theme, **details}


def op(a, b, width, height=256, **details):
    return {'id': f'open:{a}_{b}', 'from': 'room:' + a, 'to': 'room:' + b, 'width': width, 'height': height,
            **details}


def pool_rim():
    """The Brood Nest pool's rim: a 12-sided parapet just outside the pool with a 192 gap east and west."""
    r = 664
    corners = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(15, 360, 30)]
    xe = r * math.cos(math.radians(15))
    north = [[xe, 96]] + [c for c in corners if c[1] > 0] + [[-xe, 96]]
    south = [[-xe, -96]] + [c for c in corners if c[1] < 0] + [[xe, -96]]
    south = [south[0]] + sorted(south[1:-1], key=lambda c: math.atan2(c[1], c[0]) % (2 * math.pi)) + [south[-1]]
    north = [north[0]] + sorted(north[1:-1], key=lambda c: math.atan2(c[1], c[0])) + [north[-1]]
    path = []
    for part in (north, south):
        path.append({'path': [[q(NEST_C[0] + x), q(NEST_C[1] + y)] for x, y in part], 'height': 64,
                     'thickness': 48, 'surface': CHITIN})
    return path


def pit_out(c):
    """+1 when the pit's way out faces east (toward the hall's middle walkway), -1 west."""
    return 1 if c[0] < 0 else -1


def pit_rim(c, r=252):
    """The rim, open on the side facing the hall's middle (lane SP, 2026-11-27): the Brood that hatch in the pit
    climb out by the pit's flight (pit_flight) instead of staying shut in below a rim 128 over the pit floor."""
    pts = ngon(c, r, 8)
    gap = 5 if pit_out(c) > 0 else 1        # the side whose outward normal points east (5) or west (1)
    path = [pts[(gap + 1 + k) % 8] for k in range(8)]
    return {'path': path, 'height': 32, 'thickness': 32, 'surface': CHITIN}


def pit_flight(c):
    """Three risers of 32 from the pit's ichor floor (-352) up to the hall's floor, through the rim's gap."""
    d = pit_out(c)
    return {'from': [c[0] + d * 100, c[1]], 'to': [c[0] + d * 226, c[1]], 'to_height': -256, 'width': 128,
            'steps': 3, 'sides': {'height': 32, 'thickness': 16, 'surface': BONE}}


def rooms():
    rs = [
        room('canal', 'Birth Canal', rect(-384, -640, 384, 0), 0, 384, 'hive', ambient=20,
             notes='Arrival; the exit to Kreegfall is the south door.'),
        room('stair', 'The Descent', rect(-224, 32, 224, 1056), -256, 384, 'descent_wall',
             platforms=[{'id': 'platform:ramp', 'outline': rect(-223, 33, 160, 1055), 'rise': 256,
                         'top_slope': {'to': 0, 'toward': 'n'}, 'surface': CHITIN, 'top_surface': FLOOR},
                        {'outline': rect(176, 33, 223, 1055), 'rise': 240, 'top_slope': {'to': 0, 'toward': 'n'},
                         'surface': CHITIN, 'top_surface': CRUST, 'notes': 'The glowing trough (painting d04_a).'},
                        {'outline': rect(160, 33, 176, 1055), 'rise': 272, 'top_slope': {'to': 16, 'toward': 'n'},
                         'surface': CHITIN, 'top_surface': CHITIN, 'notes': 'The trough\'s kerb.'}],
             notes='Painting d04_a: a ramp down between egg niches in both walls, the iris at its foot.'),
        room('gallery', 'Spawning Hall', rect(-896, 1088, 896, 2624), -256, 448, 'hall',
             levels=[{'outline': ngon(c, 240, 8), 'floor': -352, 'surface': ICHOR, 'edge': CHITIN}
                     for c in HALL_PITS] +
                    [{'id': 'level:gallery', 'outline': rect(-896, 2368, 896, 2624), 'floor': -96, 'edge': FLESH,
                      'surface': FLOOR}],
             flights=[{'from': [-760, 2180], 'to': [-760, 2368], 'to_height': -96, 'width': 160,
                       'sides': {'height': 32, 'thickness': 16, 'surface': BONE}}] +
                     [pit_flight(c) for c in HALL_PITS],
             parapets=[pit_rim(c) for c in HALL_PITS] +
                      [{'path': [[-664, 2384], [864, 2384]], 'height': 32, 'thickness': 24, 'surface': CHITIN}],
             notes='Painting d04_b: four egg pits in ichor, a rear gallery and the horned iris to the Lesser Pit.'),
        room('cells', 'Hatching Cells', rect(-1824, 1216, -928, 1984), -256, 128, 'nest',
             notes='Low nest room; the Egg Vault behind its west wall.'),
        room('niche_w', 'Nest niche', rect(-1760, 960, -1472, 1184), -224, 32, 'niche'),
        room('niche_e', 'Nest niche', rect(-1280, 960, -992, 1184), -224, 32, 'niche'),
        room('vault', 'Egg Vault', rect(-2560, 1344, -1856, 1856), -256, 160, 'nest', notes='Secret.'),
        room('slime_stair', 'Slime Stair', rect(-1888, 2016, -1504, 3303), -512, 128, 'descent',
             slope={'to': -256, 'toward': 's', 'steps': 8}),
        room('ledge_w', 'Brood Ledge', rect(-1888, 3335, -959, 3831), -512, -64, 'hive'),
        room('run', 'Feeding Run', rect(928, 1216, 1824, 1984), -256, 128, 'nest',
             platforms=[{'outline': rect(1344, 1344, 1696, 1472), 'rise': 48, 'surface': BONE,
                         'top_surface': surf('hh_fleshfl', 256, 256), 'notes': 'Feeding trough.'}]),
        room('ramp', 'Crawler Ramp', rect(1504, 2016, 1888, 3303), -512, 128, 'descent',
             slope={'to': -256, 'toward': 's'}),
        room('den', 'Crawler Den', rect(959, 3335, 1888, 3831), -512, -64, 'nest'),
        room('lesser_pit', 'The Lesser Pit', PIT, -768, 448, 'pit', ambient=13,
             levels=[{'outline': clip_x(PIT, -480, 'lt'), 'floor': -512, 'edge': BASALT},
                     {'outline': clip_x(PIT, 480, 'gt'), 'floor': -512, 'edge': BASALT}] +
                    [{'outline': rect(x - 140, y - 140, x + 140, y + 140), 'floor': -800, 'surface': ICHOR,
                      'edge': CHITIN} for x, y in PIT_BEDS],
             flights=[{'from': [-300, 3112], 'to': [-600, 3372], 'to_height': -512, 'width': 160},
                      {'from': [300, 3112], 'to': [600, 3372], 'to_height': -512, 'width': 160}],
             platforms=[{'id': 'platform:catwalk', 'outline': rect(-128, 2657, 128, 4509), 'base': 640, 'rise': 32,
                         'surface': BONE, 'top_surface': FLOOR, 'bottom_surface': BONE,
                         'notes': 'The bone catwalk 672 over the pit floor.'}],
             notes='The catwalk over the egg beds; terraces either side climb from the pit floor.'),
        room('bridge', 'Bone Bridge', rect(-448, 4542, 448, 5310), -480, 384, 'pit', ambient=12,
             floor_surfaces=None,
             platforms=[{'id': 'platform:bridge', 'outline': rect(-128, 4543, 128, 5309), 'base': 352, 'rise': 32,
                         'surface': BONE, 'top_surface': FLOOR, 'bottom_surface': BONE},
                        {'id': 'platform:landing', 'outline': rect(-447, 5120, -129, 5309), 'base': 352, 'rise': 32,
                         'surface': BONE, 'top_surface': FLOOR, 'bottom_surface': BONE,
                         'notes': 'The way out of the channel: the flight up the west wall to the bridge.'}],
             flights=[{'from': [-376, 4590], 'to': [-376, 5120], 'to_height': -96, 'width': 128,
                       'sides': {'height': 32, 'thickness': 16, 'surface': BONE}}],
             notes='An acid ichor channel under the bone bridge.'),
        room('mother_pit', 'The Brood Nest', NEST, -96, 896, 'nest_dome',
             ceiling_levels=[{'ceiling': 1280, 'top_scale': 0.35}],
             # Lane FN (2026-11-28): sunken pools here are 32 deep (were 64): a monster that falls in climbs out
             # (tests/floor_traps.py).
             levels=[{'outline': POOL, 'floor': -128, 'surface': ICHOR, 'edge': CHITIN}],
             parapets=pool_rim(),
             notes='Painting d04_c: the raised-rim pool, the tusk ring, the six clutches and the rear dais.'),
        room('hoard', 'Brood Hoard', rect(-288, 7884, 288, 8460), 0, 384, 'hive'),
    ]
    by = {r['id']: r for r in rs}
    by['room:bridge'].pop('floor_surfaces')
    by['room:bridge']['theme'] = 'theme:channel'
    # The Brood Nest's rear dais: two steps up to the Hoard's door (top 0), cut to the dome's north sides.
    by['room:mother_pit'].setdefault('platforms', []).extend([
        {'outline': [[-384, 7480], [384, 7480], [384, 7790], [250, 7848], [-250, 7848], [-384, 7790]], 'rise': 48,
         'surface': CHITIN, 'top_surface': OBSIDIAN},
        {'outline': [[-320, 7560], [320, 7560], [320, 7818], [250, 7850], [-250, 7850], [-320, 7818]], 'base': 48,
         'rise': 48, 'surface': CHITIN, 'top_surface': OBSIDIAN}])
    for x, y in TUSKS:
        by['room:mother_pit']['platforms'].extend(horn([x, y], height=300, base=80))
    # The Descent's egg niches (painting d04_a): shallow alcoves with a membrane back, a raised sill.
    for side, y in STAIR_NICHES:
        x0, x1 = (-352, -256) if side == 'w' else (256, 352)
        f = q(stair_floor(y)) + 8
        rs.append(room(f'egg_{side}{y}', 'Egg niche', rect(x0, y - 96, x1, y + 96), f, f + 320, 'egg',
                       walls=[{'wall': w, 'panels': [{'offset': 0, 'length': 96, 'bottom': 64, 'height': 256,
                                                      'surface': BONE}]} for w in (0, 2)] +
                       [{'wall': 3 if side == 'w' else 1,
                         'panels': [{'offset': 0, 'length': 192, 'bottom': 240, 'height': 80, 'surface': GIRDER}]}]))
    ops = [
        arch(op('canal', 'stair', 256, 256)),
        op('stair', 'gallery', 256, 256),
        arch(op('gallery', 'cells', 224, 224)),
        arch(op('gallery', 'run', 224, 224)),
        op('cells', 'niche_w', 160, 192),
        op('cells', 'niche_e', 224, 192),
        op('cells', 'vault', 192, 224),
        op('cells', 'slime_stair', 224, 224),
        arch(op('slime_stair', 'ledge_w', 224, 224)),
        arch(op('ledge_w', 'lesser_pit', 256, 224)),
        op('run', 'ramp', 224, 224),
        arch(op('ramp', 'den', 224, 224)),
        arch(op('den', 'lesser_pit', 256, 224)),
        op('gallery', 'lesser_pit', 224, 224, sill=160),
        arch(op('lesser_pit', 'bridge', 224, 224, sill=384)),
        arch(op('bridge', 'mother_pit', 256, 256)),
        op('mother_pit', 'hoard', 224, 256),
    ]
    for side, y in STAIR_NICHES:
        ops.append({'id': f'open:egg_{side}{y}', 'from': 'room:stair', 'to': f'room:egg_{side}{y}', 'width': 160,
                    'height': 160, 'shape': 'gable', 'apex': 256})
    themes = [
        {'id': 'theme:hive', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': CALM,
         'bands': [{'height': 128, 'surface': BASALT}], 'reveal': GIRDER, 'door': IRIS},
        {'id': 'theme:hall', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': FLESH,
         'bands': [{'height': 128, 'surface': BASALT}], 'reveal': GIRDER, 'door': IRIS},
        {'id': 'theme:descent', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': FLESH, 'reveal': GIRDER, 'door': IRIS},
        {'id': 'theme:nest', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': SKIN,
         'bands': [{'height': 128, 'surface': DRESSED}], 'reveal': GIRDER, 'door': IRIS},
        {'id': 'theme:niche', 'wall': CALM, 'floor': surf('hh_fleshfl', 256, 256), 'ceiling': CHITIN,
         'bands': [{'height': 96, 'surface': BASALT}], 'reveal': GIRDER, 'door': IRIS},
        {'id': 'theme:egg', 'wall': SKIN, 'floor': FLOOR, 'ceiling': CHITIN, 'reveal': BONE, 'door': IRIS,
         'bands': [{'height': 64, 'surface': BASALT}]},
        # The Descent's own walls: basalt up to the egg niches' sills (the ramp hides most of it at the south end).
        {'id': 'theme:descent_wall', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': FLESH, 'reveal': GIRDER, 'door': IRIS,
         'bands': [{'height': 256, 'surface': BASALT}]},
        {'id': 'theme:pit', 'wall': CHITIN, 'floor': BASALT, 'ceiling': CALM,
         'bands': [{'height': 256, 'surface': BASALT}], 'reveal': GIRDER, 'door': IRIS},
        {'id': 'theme:channel', 'wall': CHITIN, 'floor': ICHOR, 'ceiling': FLESH,
         'bands': [{'height': 96, 'surface': BASALT}], 'reveal': GIRDER, 'door': IRIS},
        {'id': 'theme:nest_dome', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': FLESH,
         'bands': [{'height': 128, 'surface': BASALT}], 'reveal': GIRDER, 'door': IRIS},
    ]
    opening_finishes(rs, themes, ops, FLOOR, 32)
    exit_frame(by['room:canal'], 'south', DRESSED, {**GIRDER, 'offset': [16, 24]}, width=256, jamb_width=16)
    form(rs, ops)
    return {'format': 0, 'themes': themes, 'defaults': {'theme': 'theme:hive', 'ambient': ROOM_AMBIENT},
            'rooms': rs, 'openings': ops}


def clip_x(poly, x, side):
    """The part of a convex polygon west (lt) or east (gt) of the line x."""
    out = []
    keep = (lambda p: p[0] <= x) if side == 'lt' else (lambda p: p[0] >= x)
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if keep(a):
            out.append([a[0], a[1]])
        if keep(a) != keep(b):
            t = (x - a[0]) / (b[0] - a[0])
            out.append([q(x), q(a[1] + t * (b[1] - a[1]))])
    return out


def hive_bays(room, spans, **kw):
    """kit.hive_bays with this map's fuller flesh panels (texture share: chitin under about 45 %)."""
    floor = room.get('floor', 0)
    top = room['ceiling'] - floor - kw.get('frieze', 64)
    kw.setdefault('panel_inset', 12)
    kw.setdefault('panel_top', top - kw.get('frame', 24) - 16)
    # Lane KD2: basalt at the foot (the themes' 128 band and the piers' lower blocks) and panels cut round openings
    # rather than dropped, so chitin stays under about 45 % of a room's walls.
    kw.setdefault('band', 128)
    kw.setdefault('pier_base', BASALT)
    kw.setdefault('split', True)
    return kit.hive_bays(room, spans, **kw)


def form(rs, ops):
    """The Hive pattern (maps/kit.py) on every room, the raised rib vaults and the domes' ribs."""
    by = {r['id']: r for r in rs}
    spans = door_spans(rs, ops)
    exit_span = (0, 384 - 128 - 16, 384 + 128 + 16, 0, 272)            # the canal's south exit door (edge 0)
    spans['room:canal'].append(exit_span)
    # Canal: piers and flesh bays, a low vault with ribs on its piers.
    piers = hive_bays(by['room:canal'], spans, bay=320)
    rib_vault(by['room:canal'], 128, [-320], axis='y', gap=96, scale=0.35)
    # The Descent: chitin walls with flesh strips between the niches, bone arches over the ramp.
    hive_bays(by['room:stair'], spans, bay=200, panel=FLESH, piers=False, panels=False, frieze=48, skip=(0, 2))
    hive_bays(by['room:stair'], spans, bay=448, panel=CALM, piers=False, frieze=48, band=256, skip=(1, 3),
              min_length=100)
    # Flesh panels between the egg niches (offsets along each wall from its start corner), framed by girder strips.
    stair_walls = {1: [(16, 122), (314, 522), (714, 1008)], 3: [(16, 310), (502, 710), (902, 1008)]}
    for wall in by['room:stair']['walls']:
        for lo, hi in stair_walls.get(wall['wall'], []):
            wall['panels'] += [{'offset': lo, 'length': hi - lo, 'bottom': 270, 'height': 24, 'surface': GIRDER},
                               {'offset': lo, 'length': hi - lo, 'bottom': 294, 'height': 258, 'surface': FLESH},
                               {'offset': lo, 'length': hi - lo, 'bottom': 552, 'height': 24, 'surface': GIRDER}]
    # Above each egg niche's gable a smaller framed flesh panel (the niches' chitin surround stays under it).
    for side, y in STAIR_NICHES:
        apex = q(stair_floor(y)) + 8 + 256 + 256
        lo = y - 32 - 96 if side == 'e' else 1056 - y - 96
        for wall in by['room:stair']['walls']:
            if wall['wall'] == (1 if side == 'e' else 3) and 552 - (apex + 40) >= 64:
                wall['panels'] += [{'offset': lo, 'length': 192, 'bottom': apex + 16, 'height': 24, 'surface': GIRDER},
                                   {'offset': lo, 'length': 192, 'bottom': apex + 40, 'height': 552 - apex - 40,
                                    'surface': CALM}]
    by['room:stair']['beams'] = [
        {'path': [[-222, y], [222, y]], 'width': 48, 'depth': 40, 'bottom': 320, 'surface': BONE}
        for y in (120, 450, 850)]
    # Spawning Hall: the painting's room (four pits, rear gallery, rib vault).
    piers = hive_bays(by['room:gallery'], spans, bay=384, pier=(112, 48), skip=(2,), panel=FLESH)
    # The north wall rises behind the rear gallery (its floor 160 up): flesh bays above it, no piers.
    hive_bays(by['room:gallery'], spans, bay=448, skip=(0, 1, 3), piers=False, band=224, frieze=64, panel=FLESH)
    rib_vault(by['room:gallery'], 288, [1280, 1664, 2048, 2432], axis='y', gap=160, scale=0.3, width=64,
              spring=128)
    for key in ('cells', 'run', 'den', 'ledge_w', 'vault', 'hoard'):
        hive_bays(by['room:' + key], spans, bay=320, frieze=48, panel=FLESH if key in ('cells', 'den') else CALM,
                  pier_base=DRESSED if by['room:' + key]['theme'] == 'theme:nest' else BASALT)
    for key in ('niche_w', 'niche_e'):
        hive_bays(by['room:' + key], spans, bay=160, frieze=32, piers=False, panel=SKIN, band=96)
    for key in ('slime_stair', 'ramp'):
        r = by['room:' + key]
        hive_bays(r, spans, bay=256, panel=CALM, panel_alt=FLESH, pier=(48, 40), panel_inset=8)
        # Bone ribs across the sloping runs, springing from the walls (they follow the floor down).
        x0, x1 = r['outline'][0][0], r['outline'][1][0]
        y0, y1 = r['outline'][0][1], r['outline'][2][1]
        f0, f1 = -256, -512                                  # both fall toward the north (slope 'to' -256 at s)
        for y in range(y0 + 192, y1 - 96, 320):
            f = f0 + (f1 - f0) * (y - y0) / (y1 - y0)
            r.setdefault('beams', []).append({'path': [[x0 + 2, y], [x1 - 2, y]], 'width': 48, 'depth': 40,
                                              'bottom': q(f + 300), 'surface': BONE})
    # The Lesser Pit: basalt below (the terraces' height), flesh bays above, a ring of piers on the terraces' level.
    pit = by['room:lesser_pit']
    hive_bays(pit, spans, bay=497, piers=False, band=256, frieze=96, panel=CALM, panel_top=1080)
    pit['ceiling_levels'] = [{'ceiling': 640, 'top_scale': 0.4}]
    pit['beams'] = dome_ribs(PIT_C, 960, 12, 448, 640, 0.4, spring=96, crown=False)
    # Bone Bridge: chitin walls over the channel, flesh bays.
    hive_bays(by['room:bridge'], spans, bay=384, band=96, piers=False, frieze=64)
    # Brood Nest: a ribbed dome (painting d04_c), piers between the sides, flesh in each side's bay.
    nest = by['room:mother_pit']
    door_sides = {ngon_side_index(16, 270), ngon_side_index(16, 90)}
    ngon_piers(nest, NEST_C, 1280, 16, pier=(120, 48), frieze=96, skip=door_sides)
    hive_bays(nest, spans, bay=497, piers=False, band=128, frieze=96, panel=FLESH)
    nest['beams'] = dome_ribs(NEST_C, 1280, 16, 896, 1280, 0.35, spring=120, crown=False)


def objects():
    ff = 'hh_horn_fire_bowl'
    decorations = [
        {'id': 'deco:fire_exit_w', 'room': 'room:canal', 'at': [-200, -560], 'decoration': ff},
        {'id': 'deco:fire_exit_e', 'room': 'room:canal', 'at': [200, -560], 'decoration': ff},
        {'id': 'deco:fire_canal_nw', 'room': 'room:canal', 'at': [-300, -90], 'decoration': ff},
        {'id': 'deco:fire_canal_ne', 'room': 'room:canal', 'at': [300, -90], 'decoration': ff},
        {'id': 'deco:fire_cells', 'room': 'room:cells', 'at': [-1000, 1900], 'decoration': ff},
        {'id': 'deco:fire_ledge', 'room': 'room:ledge_w', 'at': [-1040, 3420], 'decoration': ff},
        {'id': 'deco:fire_terrace_w', 'room': 'room:lesser_pit', 'at': [-780, 3300], 'decoration': ff},
        {'id': 'deco:fire_terrace_w2', 'room': 'room:lesser_pit', 'at': [-780, 3870], 'decoration': ff},
        {'id': 'deco:fire_terrace_e', 'room': 'room:lesser_pit', 'at': [780, 3300], 'decoration': ff},
        {'id': 'deco:fire_terrace_e2', 'room': 'room:lesser_pit', 'at': [780, 3870], 'decoration': ff},
        {'id': 'deco:fire_den', 'room': 'room:den', 'at': [1800, 3420], 'decoration': ff},
        {'id': 'deco:fire_iris_w', 'room': 'room:gallery', 'at': [-230, 2540], 'decoration': ff},
        {'id': 'deco:fire_iris_e', 'room': 'room:gallery', 'at': [230, 2540], 'decoration': ff},
        {'id': 'deco:fire_vault', 'room': 'room:vault', 'at': [-2460, 1760], 'decoration': ff},
        {'id': 'deco:fire_run', 'room': 'room:run', 'at': [1720, 1880], 'decoration': ff},
        {'id': 'deco:fire_dais_w', 'room': 'room:mother_pit', 'at': [-280, 7600], 'decoration': ff},
        {'id': 'deco:fire_dais_e', 'room': 'room:mother_pit', 'at': [280, 7600], 'decoration': ff},
        {'id': 'deco:fire_hoard', 'room': 'room:hoard', 'at': [-200, 8380], 'decoration': ff},
        # Ichor casks (lane K6's model; the drink hook is Hesper.drinkCask, wiring below).
        {'id': 'deco:cask_vault', 'room': 'room:vault', 'at': [-2470, 1430],
         'decoration': 'hh_ichor_cask_personality'},
        {'id': 'deco:cask_ledge', 'room': 'room:ledge_w', 'at': [-1800, 3740],
         'decoration': 'hh_ichor_cask_endurance'},
        {'id': 'deco:carcass', 'room': 'room:run', 'at': [1520, 1408], 'decoration': 'hh_beast_skull',
         'facing': 200},
    ]
    lights = [
        {'id': 'light:pit_bed_' + str(k + 1), 'room': 'room:lesser_pit', 'at': list(p), 'height': 20, 'radius': 1000,
         'color': [255, 84, 36], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.3 + 0.05 * k}}
        for k, p in enumerate(PIT_BEDS)]
    for k, c in enumerate(HALL_PITS):
        lights.append({'id': f'light:hall_pit_{k + 1}', 'room': 'room:gallery', 'at': list(c), 'height': 30,
                       'radius': 600, 'color': [255, 110, 50], 'pulse': {'intensity': [0.6, 1.0],
                                                                        'frequency': 0.28 + 0.04 * k}})
    for side, y in STAIR_NICHES:
        x = -304 if side == 'w' else 304
        lights.append({'id': f'light:egg_{side}{y}', 'room': f'room:egg_{side}{y}', 'at': [x, y], 'height': 120,
                       'radius': 320, 'color': [255, 90, 50], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.4}})
    lights += [
        {'id': 'light:trough_s', 'room': 'room:stair', 'at': [200, 300], 'height': 210, 'radius': 520,
         'color': [255, 80, 30], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.33}},
        {'id': 'light:trough_n', 'room': 'room:stair', 'at': [200, 800], 'height': 90, 'radius': 520,
         'color': [255, 80, 30], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.29}},
        {'id': 'light:cells_nw', 'room': 'room:cells', 'at': [-1616, 1260], 'height': 80, 'radius': 450,
         'color': [190, 255, 80]},
        {'id': 'light:cells_ne', 'room': 'room:cells', 'at': [-1136, 1260], 'height': 80, 'radius': 450,
         'color': [190, 255, 80]},
        {'id': 'light:den', 'room': 'room:den', 'at': [1500, 3600], 'height': 60, 'radius': 500,
         'color': [190, 255, 80]},
        {'id': 'light:channel_s', 'room': 'room:bridge', 'at': [-300, 4750], 'height': 20, 'radius': 700,
         'color': [255, 90, 40], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.35}},
        {'id': 'light:channel_n', 'room': 'room:bridge', 'at': [300, 5100], 'height': 20, 'radius': 700,
         'color': [255, 90, 40], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.31}},
        {'id': 'light:pool', 'room': 'room:mother_pit', 'at': list(NEST_C), 'height': 40, 'radius': 1400,
         'color': [255, 80, 40], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.25}},
        {'id': 'light:pool_dim', 'room': 'room:mother_pit', 'at': list(NEST_C), 'height': 40, 'radius': 900,
         'color': [200, 50, 24], 'on': False},
    ]
    for k, c in enumerate(CLUSTERS):
        lights.append({'id': f'light:cluster_{k + 1}', 'room': 'room:mother_pit', 'at': c, 'height': 90,
                       'radius': 450, 'color': [190, 255, 80]})
    monsters = []
    for k, c in enumerate(HALL_PITS):
        monsters.append({'id': f'monster:hall_cluster_{k + 1}', 'room': 'room:gallery', 'at': list(c),
                         'monster': EGG, 'group': 31 + k, 'hostile': True})
    for k, c in enumerate(PIT_BEDS):
        monsters.append({'id': f'monster:pit_cluster_{k + 1}', 'room': 'room:lesser_pit', 'at': list(c),
                         'monster': EGG, 'group': 35 + k, 'hostile': True, 'floor_height': -800})
    for k in range(3):
        monsters.append({'id': f'monster:den_crawler_{k + 1}', 'room': 'room:den', 'at': [1250 + 200 * k, 3560],
                         'monster': 'HH Crawler B', 'group': 38, 'hostile': True, 'facing': 'w'})
    for k, c in enumerate(CLUSTERS):
        monsters.append({'id': f'monster:nest_cluster_{k + 1}', 'room': 'room:mother_pit', 'at': c,
                         'monster': EGG, 'group': 41 + k, 'hostile': True})
    monsters.append({'id': 'monster:mother', 'room': 'room:mother_pit', 'at': list(NEST_C), 'monster': BOSS,
                     'name': 'The Brood Mother', 'group': 40, 'hostile': True, 'leash': 900, 'facing': 's',
                     'carries': 11401})  # H-106: the Chitin Graft, in her corpse (D05's carries none)
    spawns = [
        {'id': 'spawn:canal', 'room': 'room:canal', 'offset': [0, 100], 'slot': 1},
        {'id': 'spawn:hall_w', 'room': 'room:gallery', 'at': [-600, 1780], 'slot': 1},
        {'id': 'spawn:hall_e', 'room': 'room:gallery', 'at': [600, 1780], 'slot': 1},
        {'id': 'spawn:cells_brood', 'room': 'room:cells', 'offset': [-150, 0], 'slot': 1},
        {'id': 'spawn:cells_crawl', 'room': 'room:cells', 'offset': [200, 100], 'slot': 2},
        {'id': 'spawn:ledge', 'room': 'room:ledge_w', 'offset': [0, 0], 'slot': 2},
        {'id': 'spawn:run_a', 'room': 'room:run', 'offset': [-200, -150], 'slot': 2},
        {'id': 'spawn:run_b', 'room': 'room:run', 'offset': [224, 242], 'slot': 2},   # SP: clear of the trough's solid
    ]
    chests = [
        {'id': 'chest:niche', 'room': 'room:niche_w', 'at': [-1714, 1012], 'decoration': 'hh_hoard_gizzard',
         'facing': 270, 'treasure_level': 5, 'random_items': 2},
        {'id': 'chest:vault', 'room': 'room:vault', 'at': [-2470, 1600], 'decoration': 'hh_hoard_gizzard',
         'facing': 0, 'treasure_level': 6, 'random_items': 3, 'gold': 2000},
        {'id': 'chest:den', 'room': 'room:den', 'at': [1790, 3740], 'decoration': 'hh_hoard_gizzard',
         'facing': 180, 'treasure_level': 5, 'random_items': 2},
        {'id': 'chest:pit', 'room': 'room:lesser_pit', 'at': [300, 3912], 'decoration': 'hh_hoard_gizzard',
         'facing': 90, 'treasure_level': 5, 'random_items': 2},
        {'id': 'chest:hoard', 'room': 'room:hoard', 'at': [0, 8340], 'decoration': 'hh_war_coffer', 'facing': 270,
         'treasure_level': 6, 'random_items': 4, 'gold': 6000},
    ]
    doors = [
        {'id': 'door:hall_iris', 'opening': 'open:stair_gallery', 'kind': 'slide_up', 'leaves': 2, 'surface': IRIS,
         'speed': 160},
        {'id': 'door:pit_iris', 'opening': 'open:gallery_lesser_pit', 'kind': 'slide_up', 'leaves': 2,
         'surface': IRIS, 'speed': 160},
        {'id': 'door:vault', 'opening': 'open:cells_vault', 'secret': True, 'surface': CHITIN, 'tile': True},
        {'id': 'door:hoard', 'opening': 'open:mother_pit_hoard', 'kind': 'slide_up', 'leaves': 2,
         'surface': surf('hh_jawdoor', 256, 256, fit=True), 'speed': 96},
    ]
    return {'format': 0, 'start': {'room': 'room:canal', 'offset': [0, -160], 'facing': 'n'},
            'doors': doors, 'lights': lights, 'monsters': monsters, 'spawns': spawns, 'chests': chests,
            'decorations': decorations,
            # Floor plates for the step events (a step event on a whole room with low blocks in it is refused by the
            # Studio build today: TRIGGER_roomtop_* nodes; lanes/KD.md).
            'plates': [{'id': 'plate:hall', 'room': 'room:gallery', 'outline': rect(-224, 1104, 224, 1260)},
                       {'id': 'plate:nest', 'room': 'room:mother_pit', 'outline': rect(-240, 5480, 240, 5660)},
                       {'id': 'plate:acid_w', 'room': 'room:bridge', 'outline': rect(-296, 4558, -144, 5294)},
                       {'id': 'plate:acid_e', 'room': 'room:bridge', 'outline': rect(144, 4558, 432, 5294)}],
            'sounds': [{'id': 'sound:nest', 'room': 'room:mother_pit', 'at': list(NEST_C), 'height': 160,
                        'sound': 'hesper/hh_amb_kennel.wav', 'radius': 3000, 'inner_radius': 800,
                        'volume': 0.5}],
            'exits': [{'id': 'exit:door', 'room': 'room:canal', 'wall': 'south', 'size': [256, 256],
                       'surface': surf('hh_jawdoor', 256, 256, fit=True), 'to': 'exit:kreegfall'}]}


def wiring():
    alive = lambda g: {'not': {'kills': {'group': g}}}  # noqa: E731
    ev = [
        {'id': 'evt:arrive', 'preset': 'text', 'trigger': 'load', 'once': True,
         'text': 'The Spawning Pits. Something below breathes in time with the eggs.'},
        {'id': 'evt:exit', 'preset': 'exit', 'source': 'exit:door', 'title': 'Kreegfall'},
        {'id': 'evt:hall_iris', 'preset': 'door', 'source': 'door:hall_iris', 'title': 'Iris'},
        {'id': 'evt:pit_iris', 'preset': 'door', 'source': 'door:pit_iris', 'title': 'Horned iris'},
        {'id': 'evt:vault_door', 'preset': 'door', 'source': 'door:vault', 'title': 'Membrane'},
        {'id': 'evt:hoard_door', 'preset': 'door', 'source': 'door:hoard', 'title': 'Chitin seal',
         'condition': {'kills': {'group': 40}}, 'action': 'open',
         'locked_text': 'Living chitin. It will not open while the Brood Mother lives.'},
        {'id': 'evt:nest_enter', 'preset': 'script', 'trigger': 'step', 'source': 'plate:nest', 'once': True,
         'effects': [{'set': {'var': {'map_var': 'in_pit'}, 'value': 1}},
                     {'text': 'The Brood Mother lifts her head from the pool. Six clutches stir round her.'}]},
        {'id': 'evt:mother_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': {'kills': {'group': 40}}, 'opens': ['door:hoard'],
         'effects': [{'lights_off': 'light:pool'}, {'lights_on': 'light:pool_dim'},
                     {'set': {'var': {'map_var': 'in_pit'}, 'value': 0}},
                     {'text': 'The Brood Mother is dead. The seal over her hoard sags open.'}],
         'notes': 'Crack the Clutch completes by itself on her death (lane W/K10 kill hook).'},
        # The Bone Bridge's channel burns: in it, 10 Body damage every 2 s.
        {'id': 'evt:acid_on', 'preset': 'script', 'trigger': 'step', 'source': 'plate:acid_w',
         'sources': ['plate:acid_e'],
         'effects': [{'set': {'var': {'map_var': 'on_acid'}, 'value': 1}},
                     {'text': 'The ichor burns!'}]},
        {'id': 'evt:acid_off', 'preset': 'script', 'trigger': 'step', 'source': 'platform:bridge',
         'effects': [{'set': {'var': {'map_var': 'on_acid'}, 'value': 0}}]},
        {'id': 'evt:acid_out', 'preset': 'script', 'trigger': 'step', 'source': 'platform:landing',
         'effects': [{'set': {'var': {'map_var': 'on_acid'}, 'value': 0}}]},
        {'id': 'evt:acid', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'condition': {'map_var': 'on_acid'},
         'effects': [{'lua': 'local _, _, z = evt.GetPartyPosition()\n'
                             'if z > -440 then SetValue(MapVar("on_acid"), 0) return end\n'
                             'evt.DamagePlayer(Players.All, const.Damage.Body, 10)'}],
         'notes': 'The burn ends once the party is out of the channel (above it); the bridge and the landing also '
                  'clear it by their step events.'},
    ]
    ev.append({'id': 'evt:hall_enter', 'preset': 'script', 'trigger': 'step', 'source': 'plate:hall', 'once': True,
               'effects': [{'set': {'var': {'map_var': 'in_hall'}, 'value': 1}}]})
    ev.append({'id': 'evt:catwalk_enter', 'preset': 'script', 'trigger': 'step', 'source': 'platform:catwalk',
               'once': True, 'effects': [{'set': {'var': {'map_var': 'on_catwalk'}, 'value': 1}}]})
    for k, c in enumerate(HALL_PITS):
        ev.append({'id': f'evt:gallery_hatch_{k + 1}', 'preset': 'script', 'trigger': 'timer', 'every': 1,
                   'once': True, 'condition': {'all': [{'map_var': 'in_hall'}, alive(31 + k)]},
                   'effects': [{'summon': {'slot': 1, 'at': [c[0], c[1] + 300 if c[1] < 2000 else c[1] - 300, -256],
                                           'count': 2, 'group': 47}}]})
    for k, c in enumerate(PIT_BEDS):
        ev.append({'id': f'evt:pit_hatch_{k + 1}', 'preset': 'script', 'trigger': 'timer', 'every': 1,
                   'once': True, 'condition': {'all': [{'map_var': 'on_catwalk'}, alive(35 + k)]},
                   'effects': [{'summon': {'slot': 1, 'at': [c[0], c[1] - 200, -768], 'count': 3, 'group': 47}}]})
    for k, c in enumerate(CLUSTERS):
        g = 41 + k
        toward = [q(c[0] + (NEST_C[0] - c[0]) * 0.12), q(c[1] + (NEST_C[1] - c[1]) * 0.12), -96]
        ev.append({'id': f'evt:clutch_{k + 1}', 'preset': 'script', 'trigger': 'timer', 'every': 12,
                   'condition': {'all': [{'map_var': 'in_pit'}, alive(g), alive(40)]},
                   'effects': [{'summon': {'slot': 1, 'at': toward, 'count': 2, 'group': 47}}],
                   'notes': 'A living clutch hatches two Brood every 12 s while the Mother lives.'})
        ev.append({'id': f'evt:cluster_{k + 1}_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2,
                   'once': True, 'condition': {'kills': {'group': g}},
                   'effects': [{'lights_off': f'light:cluster_{k + 1}'}]})
    for c in ('niche', 'vault', 'den', 'pit', 'hoard'):
        ev.append({'id': f'evt:chest_{c}', 'preset': 'chest', 'source': f'chest:{c}', 'title': 'Chest'})
    for key, stat in (('vault', 'personality'), ('ledge', 'endurance')):
        ev.append({'id': f'evt:cask_{key}', 'preset': 'script', 'source': f'deco:cask_{key}',
                   'effects': [{'lua': f"Hesper.drinkCask('{stat}', {cog('deco:cask_' + key)})"}],
                   'notes': 'Lane K10 owns the cask hook (+4 to the drinker, once).'})
    return {'format': 0, 'variables': ['in_pit', 'on_acid', 'in_hall', 'on_catwalk'], 'events': ev}


EGG = 'HH Egg Cluster A'                # world/source/monsters.yml (lane KD stand-in rows; K7 delivers the models)
BOSS = 'HH Brood Mother'

if __name__ == '__main__':
    dump(os.path.join(HERE, 'rooms.yml'), rooms())
    dump(os.path.join(HERE, 'objects.yml'), objects())
    dump(os.path.join(HERE, 'wiring.yml'), wiring())
    print('wrote rooms.yml objects.yml wiring.yml')
