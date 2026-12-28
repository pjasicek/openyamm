#!/usr/bin/env python3
"""D12 The Forsaken Palace (hh_d12.blv, map 9222): writes rooms.yml, objects.yml, wiring.yml of this Studio project.

Lane V-D2 from lane K3b's plan (PLAN.md, plan.py: outlines, floors, ceilings, links) and the paintings
concept/map2/art/d12_a (the Court of Horns), d12_b (the Bridge of Fangs), d12_c (Lord Mraal's Pit), in KD's Hive kit
(maps/kit.py): black chitin as the structure, gilded bone pilasters and ribs, red membrane banners framed in girders,
polished obsidian floors, basalt at the foot. Generated files: change this script, then run it, `oymap fmt` and
`oymap validate`.

The three duels (PLAN.md "The boss"): the lords stand hidden before their thrones; each step onto the duelling star
(when no duel runs) shuts the Great Doors and reveals the next lord (Ssekh, Mraal, Xith); a lord's death opens the
doors again; the third opens the treasury screen. The court is a closed room during a duel: its lava "arches" are
lava wall panels in the court's own walls behind bone bars (no niche sectors), so a blink has nowhere to land but
the court's floor and the dais (lanes/V-D2.md, the engine check).

The star's inlay is twelve thin gilt-bone rays (long and short by turns) round a plain middle (the trigger plate).
TODO(V-W): the rows Noble A-C, Ssekh, Mraal, Xith, Lancer C, Harrower A (maps/map2_rows.py stand-ins until then).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from common import hive_button, button_light  # noqa: E402
from common import ROOM_AMBIENT, opening_finishes, exit_frame, ngon, rect, surf, dump, q  # noqa: E402
from kit import (CHITIN, GIRDER, CALM, FLESH, SKIN, BONE, HORN, BASALT, DRESSED, FLOOR, OBSIDIAN, CRUST, TAR,  # noqa
                 LAVA, JAW, IRIS, IVORY, VEINED, door_spans, hive_bays, rib_vault, horn, arch)
import vdl  # noqa: E402
from map2_rows import row, standins_used  # noqa: E402

GILT = surf('hh_bonegld', 256, 256)
# Lane V-DL (LOOK_BACKLOG #1): the gilt bone's busy diagonal weave read as gold-striped planks on every rib, bar and
# pilaster; the palace's bone is smooth ivory now (V-T's hh_ivory, the gilt family's colour). GILT stays for the door.
BONE_GILT = GILT
GILT = IVORY
RIB_DECOS = []      # the curved rib decorations form() hangs under the vaults (objects.yml)
MIRROR = surf('hh_obsgilt', 256, 256)      # V-T's polished obsidian with gilt lines (the court's mirror floor)          # V-T's gilded bone (hh_bonegilt)
SKY = {'texture': 'hh_chitpan', 'size': [256, 256], 'sky': True}
CIRCLE_C = (0, 4640)
THRONES = {'ssekh': (-704, 5840), 'xith': (0, 5880), 'mraal': (704, 5840)}  # a walk behind them to the treasury
LORDS = [('ssekh', 131, 'HH Lady Ssekh', 'Lady Ssekh'), ('mraal', 132, 'HH Lord Mraal', 'Lord Mraal'),
         ('xith', 133, 'HH Lord Xith', 'Lord Xith')]
# H-106: what a lord leaves in the corpse (MM8's carried item): Mraal the Adrenaline Gland, Xith the Kinetic Coil.
LORD_CARRIES = {'mraal': 11413, 'xith': 11412}
DEPOSED_BIT = 120042                         # d12_cleared (PLAN.md "Directive hooks"; V-W's directives.yml)
POOL_C = (-1024, 4096)
OCULUS_C = (2912, 5616)
PIT = rect(128, 3648, 1504, 4544)
# The pit's bone railing round the ledge's inner edge, open at the two flights' heads.
# Lane DZ (H-109): the openings 208 wide (were 176), so a Cerberus (radius 79) passes the posts at a ramp's head.
RAILS = ([[112, 3632], [112, 4560], [152, 4560]], [[360, 4560], [1520, 4560], [1520, 3632], [1480, 3632]],
         [[1272, 3632], [112, 3632]])
WINDOWS = [352, 928, 1504, 2080]            # the court's lava arches, offsets along its east and west walls


def cog(key):
    """A decoration's number in the built map (ids.lock.yml keeps it once given): the cog the Lua hooks take."""
    import yaml
    path = os.path.join(HERE, 'ids.lock.yml')
    lock = (yaml.safe_load(open(path)) or {}) if os.path.exists(path) else {}
    # A new decoration has no number until the first `oymap fmt` locks it: run gen.py again after it.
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
    return w.setdefault('panels', [])


def free(lo, hi, taken, margin=0):
    return all(hi + margin <= a or lo - margin >= b for a, b in taken)


def stripes(r, spans, panels=(CALM, GILT), gap=48, width=128, skip=()):
    """Full-height strips on every wall of a stair (stair risers count as wall, so the walls carry the mix)."""
    for i in range(len(r['outline'])):
        if i in skip:
            continue
        p0, ux, uy, ln = edge(r['outline'], i)
        taken = [(a, b) for e, a, b, _, _ in spans.get(r['id'], []) if e == i]
        x, k = float(gap), 0
        out = wall_entry(r, i)
        while x + width <= ln - gap:
            if free(x, x + width, taken, 16):
                out.append({'offset': q(x), 'length': width, 'surface': panels[k % len(panels)]})
                k += 1
            x += width + gap


def triangle(a, b, c):
    """A counter-clockwise triangle of whole-unit corners."""
    pts = [[q(p[0]), q(p[1])] for p in (a, b, c)]
    area = (pts[1][0] - pts[0][0]) * (pts[2][1] - pts[0][1]) - (pts[2][0] - pts[0][0]) * (pts[1][1] - pts[0][1])
    return pts if area > 0 else [pts[0], pts[2], pts[1]]


# Lane DZ (H-109): bodies wider than a 32-deep tread (the pit's hounds, the lords) stop on the pit's and the dais's
# flights, so each flight is an invisible walking ramp over steps that are drawn and touch nothing (lane ST's outdoor
# ramps; the engine walks an invisible sloped floor as a support ramp, but solid steps under it stop the walker at the
# first riser). The steps rise 1 for 1 and the party walks up at most 0.9 (oymap validate; the engine walks up to 45
# degrees), so each ramp rises 0.9: 2 over the last nosing, up to 37 over the lowest tread, reaching the lower floor in
# front of the first riser.
RAMP_SLOPE = 0.9


def drawn_flight(x0, x1, foot_y, head_y, rise, riser, tread, sides):
    """The steps of a flight of 32 x 32 from `foot_y` to `head_y` (the upper floor's edge), `rise` over the lower floor,
    `x0`..`x1` across, as platforms that are drawn and touch nothing (each step a block from the floor; the top one,
    past the ramp's end, stays solid and joins it to the upper floor), and its two side walls (`sides['thickness']` thick, their tops raking `sides['height']` over the nosings; `sides['solid']`
    whether they block)."""
    sign = 1 if head_y > foot_y else -1
    out = []
    steps = rise // 32
    for k in range(1, steps + 1):
        a, b = foot_y + sign * 32 * (k - 1), foot_y + sign * 32 * k
        step = {'outline': rect(x0, min(a, b), x1, max(a, b)), 'rise': 32 * k, 'surface': riser, 'top_surface': tread,
                'notes': f'Step {k}.' if k == steps else f'Step {k} (drawn; the ramp carries the walk).'}
        if k < steps:
            step['solid'] = False
        out.append(step)
    lo, hi = min(foot_y, head_y), max(foot_y, head_y)
    h, t = sides['height'], sides['thickness']
    for sx0 in (x0 - t, x1):
        side = {'outline': rect(sx0, lo, sx0 + t, hi), 'rise': h,
                'top_slope': {'to': rise + h, 'toward': 'n' if sign > 0 else 's'}, 'surface': sides['surface'],
                'notes': "The flight's side wall."}
        if not sides['solid']:
            side['solid'] = False
        out.append(side)
    return out


def flight_ramp(x0, x1, foot_y, head_y, rise, notes):
    """An invisible walking ramp over a flight of 32-deep treads from `foot_y` to `head_y` (the upper floor's edge),
    `rise` above the lower floor, `x0`..`x1` across (the flight and its side walls)."""
    sign = 1 if head_y > foot_y else -1
    high_y = head_y - sign * 32
    low_y = high_y - sign * round((rise + 2) / RAMP_SLOPE)
    return {'outline': rect(x0, min(low_y, high_y), x1, max(low_y, high_y)), 'rise': 0,
            'top_slope': {'to': rise + 2, 'toward': 'n' if sign > 0 else 's'}, 'visible': False, 'notes': notes}


def star_rays():
    """The duelling star of painting d12_a: twelve thin gilt rays, long and short by turns, round the plain middle
    plate (the challenge's trigger) whose 12-gon they start just outside."""
    inner = ngon(CIRCLE_C, 360, 12)
    rays = []
    for k in range(12):
        a = math.radians(90.0 + 15.0 + 30.0 * k)           # the 12-gon's corners (common.ngon, flat=90)
        reach = 760 if k % 2 else 560
        ca, sa = math.cos(a), math.sin(a)
        base = (CIRCLE_C[0] + 372 * ca, CIRCLE_C[1] + 372 * sa)
        half = 40
        rays.append(triangle((base[0] - sa * half, base[1] + ca * half), (CIRCLE_C[0] + reach * ca,
                             CIRCLE_C[1] + reach * sa), (base[0] + sa * half, base[1] - ca * half)))
    return inner, rays


def star_ring(r0=816, r1=856, n=24):
    """V-DL: painting d12_a's thin gilt circle round the star, flush (2 high), in 24 trapezoids."""
    out = []
    for k in range(n):
        a0, a1 = math.radians(360.0 * k / n), math.radians(360.0 * (k + 1) / n)
        pts = [(CIRCLE_C[0] + r * math.cos(a), CIRCLE_C[1] + r * math.sin(a)) for r, a in
               ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
        out.append({'outline': [[q(p[0]), q(p[1])] for p in pts], 'rise': 2, 'surface': BONE_GILT,
                    'top_surface': BONE_GILT,
                    'notes': 'The star\'s ring.'})
    return out


def throne(c, tall):
    """A horn throne (painting d12_a): a two-step chitin seat, a tall chitin back with a red cushion set in front of
    it, gilt-bone arms and two great gilt horns curving up beside the back; on the dais (192)."""
    x, y = c
    back = 768 if tall else 576
    out = [{'outline': rect(x - 192, y - 128, x + 192, y + 128), 'base': 192, 'rise': 32, 'surface': GILT,
            'top_surface': OBSIDIAN},
           {'outline': rect(x - 96, y - 64, x + 96, y + 96), 'base': 224, 'rise': 64, 'surface': CHITIN,
            'top_surface': VEINED},
           # The back in two upright courses (a tapered block's slanted faces cannot keep the plates' phase).
           {'at': [x, y + 112], 'size': [256, 32], 'base': 288, 'rise': back // 2, 'surface': CHITIN,
            'end_surface': GILT, 'top_surface': GILT},
           {'at': [x, y + 112], 'size': [128, 32], 'base': 288 + back // 2, 'rise': back // 2, 'surface': CHITIN,
            'end_surface': GILT, 'top_surface': GILT},
           {'at': [x, y + 92], 'size': [128, 8], 'base': 320, 'rise': back - 96,
            'surface': VEINED, 'end_surface': VEINED, 'top_surface': VEINED, 'notes': 'The red cushion.'}]
    for sx in (-1, 1):
        out.append({'at': [x + sx * 112, y], 'size': [32, 160], 'base': 288, 'rise': 96, 'surface': IVORY,
                    'top_surface': IVORY, 'notes': 'An arm.'})
    # V-DL: the great horns and the crest are curved ivory decorations (throne_horns, objects.yml), not cones.
    return out


def throne_horns(key, c, tall):
    """Painting d12_a's two great ivory horns curving up and in beside each throne's back, and a horn crest on it."""
    x, y = c
    back = 768 if tall else 576
    out = []
    for sx, side in ((-1, 'w'), (1, 'e')):
        # Standing on the throne's base (dais 192 + 32), curving in toward the back's middle.
        # Leaning out first, the tip back over the throne (a lyre pair): facing toward the outside (vdl.tusk).
        out.append(vdl.tusk(f'throne_{key}_{side}', 'room:court', [x + sx * 160, y + 72], 960 if tall else 640,
                            180 if sx < 0 else 0, floor_height=192, base=32, model='hh_vdl_horn'))
    crest = vdl.other('hh_vdl_crest_224' if tall else 'hh_vdl_crest_176', 'hh_crown_spikes', 224 if tall else 176)
    out.append({'id': f'deco:throne_{key}_crest', 'room': 'room:court', 'at': [x, y + 112], 'decoration': crest,
                'facing': 270, 'floor_height': 192, 'height': 96 + back})
    return out


def rooms():
    inner, rays = star_rays()
    bridge_tusks = []      # V-DL: curved ivory tusk decorations along the deck's edges (objects.yml)
    rs = [
        room('portico', 'Palace Portico', rect(-768, -512, 768, 256), 0, 768, 'palace',
             notes='Arrival; the exit to Vharakesh is the south wall.'),
        # V-DL (LOOK_BACKLOG #4): the lava 96 under the deck (was 512, invisible from the bridge).
        room('bridge', 'Bridge of Fangs', rect(-768, 288, 768, 2336), -96, 768, 'chasm', ambient=31,
             levels=[{'id': 'level:bridge', 'outline': rect(-200, 288, 200, 2336), 'floor': 0, 'surface': IVORY,
                      'edge': GIRDER}],
             # Basalt flights out of the chasm at both ends of both sides, up to the bridge.
             flights=[{'from': [sx * 740, y], 'to': [sx * 200, y], 'to_height': 0, 'width': 128}
                      for sx in (-1, 1) for y in (360, 2200)],
             platforms=bridge_tusks,
             notes='Painting d12_b: one bridge of fused bone over a chasm of lava.'),
        room('petitions', 'Hall of Petitions', rect(-1280, 2368, 1280, 3648), 0, 896, 'palace',
             platforms=[{'outline': rect(-1180, 2500, -900, 2580), 'rise': 64, 'surface': GILT, 'top_surface': CHITIN,
                         'notes': "A petitioner's bench."}]),
        # steep_floor (lane DZ): the dais flight's side walls rake 1 for 1 (drawn_flight).
        room('court', 'The Court of Horns', rect(-1536, 3680, 1536, 6240), 0, 1536, 'court', ambient=24,
             steep_floor=True,
             levels=[{'id': 'level:dais', 'outline': rect(-1280, 5600, 1280, 6240), 'floor': 192,
                      'surface': OBSIDIAN, 'edge': CHITIN}],
             platforms=[flight_ramp(-384, 384, 5408, 5600, 192, "The dais flight's walking ramp (lane DZ).")]
             + drawn_flight(-384, 384, 5408, 5600, 192, CHITIN, OBSIDIAN,
                            {'height': 48, 'thickness': 24, 'surface': GILT, 'solid': True})
             + [p for c in THRONES.values() for p in throne(c, c == THRONES['xith'])]
             + [{'outline': ray, 'rise': 2, 'surface': BONE_GILT, 'top_surface': BONE_GILT,
                 'notes': 'A ray of the star (gilt, d12_a).'}
                for ray in rays]
             + star_ring(),
             ceiling_levels=[],
             notes='Painting d12_a: the duelling star on the mirror floor, the dais with three horn thrones.'),
        room('treasury', 'Treasury of the Court', rect(-768, 6272, 768, 7296), 192, 704, 'treasury',
             platforms=[{'outline': rect(x0, 7120, x0 + 384, 7280), 'rise': 160, 'surface': GIRDER,
                         'top_surface': GILT, 'notes': 'A chitin shelf of hoards.'} for x0 in (-704, 320)]),
        room('crown_vault', 'The Crown Vault', rect(-512, 7328, 512, 7840), 192, 512, 'treasury', notes='Secret.'),
        room('west_gallery', 'Gallery of Ancestors', rect(-2560, 2880, -1312, 3264), 0, 512, 'gallery'),
        room('banquet', 'Banquet Hall', rect(-4096, 2368, -2592, 3904), 0, 896, 'palace',
             platforms=[{'id': 'platform:table', 'outline': rect(-3424, 2720, -3264, 3552), 'rise': 80,
                         'surface': GILT, 'top_surface': BONE, 'notes': 'The bone feast table.'}]),
        room('seneschal', "Seneschal's Study", rect(-4096, 3936, -3072, 4832), 0, 576, 'gallery',
             platforms=[{'outline': rect(-3900, 4300, -3780, 4600), 'rise': 72, 'surface': CHITIN,
                         'top_surface': GILT, 'notes': "The Seneschal's desk."}]),
        room('ssekh_stair', 'Bower Stair', rect(-2976, 3936, -2592, 5024), 0, 896, 'wstair',
             slope={'to': 384, 'toward': 'n', 'steps': 12}),
        room('ssekh', "Lady Ssekh's Bower", rect(-3584, 5056, -2240, 6176), 384, 896, 'bower',
             levels=[{'id': 'level:basin', 'outline': ngon((-2700, 5800), 128, 8), 'floor': 352, 'surface': LAVA,
                      'edge': GILT}],
             platforms=[{'outline': rect(-3500, 5900, -3200, 6060), 'rise': 56, 'surface': GILT,
                         'top_surface': SKIN, 'notes': 'Her bone couch.'}]),
        room('venom', "Ssekh's Venom Closet", rect(-4128, 5376, -3616, 5888), 384, 704, 'bower', notes='Secret.'),
        room('east_gallery', 'Gallery of Conquests', rect(1312, 2880, 2560, 3264), 0, 512, 'gallery'),
        room('guard_hall', 'Hall of the Guard', rect(2592, 2368, 4096, 3904), 0, 896, 'palace'),
        room('chamberlain', "Chamberlain's Office", rect(3072, 3936, 4096, 4832), 0, 576, 'gallery',
             platforms=[{'outline': rect(3780, 4300, 3900, 4600), 'rise': 72, 'surface': CHITIN,
                         'top_surface': GILT, 'notes': "The Chamberlain's desk."}]),
        room('xith_stair', 'Observatory Stair', rect(2592, 3936, 2976, 5024), 0, 896, 'wstair',
             slope={'to': 384, 'toward': 'n', 'steps': 12}),
        room('xith', "Lord Xith's Observatory", rect(2240, 5056, 3584, 6176), 384, 1152, 'observatory',
             ceiling_levels=[{'outline': ngon(OCULUS_C, 400, 8), 'ceiling': 1536, 'surface': SKY,
                              'notes': 'The oculus open to the eclipse.'}],
             platforms=[{'outline': rect(3460, 5200, 3540, 5300), 'rise': 160, 'surface': GILT, 'top_surface': GILT,
                         'notes': 'A scorched target.'},
                        {'outline': rect(3460, 5900, 3540, 6000), 'rise': 160, 'surface': GILT, 'top_surface': GILT,
                         'notes': 'A scorched target.'}]),
        room('gunroom', "Xith's Gunroom", rect(3616, 5376, 4128, 5888), 384, 704, 'observatory', notes='Secret.'),
        room('w_down', 'Kitchen Stair', rect(-2560, 3328, -1856, 3872), 0, 448, 'under',
             slope={'to': -384, 'toward': 'e', 'steps': 12}, ceiling_slope={'to': 64, 'toward': 'e'}),
        room('cistern', 'Court Cistern', rect(-1824, 3328, -224, 4864), -384, -64, 'under',
             # Lane FN (2026-11-28): sunken pools here are 32 deep (were 64): a monster that falls in climbs out
             # (tests/floor_traps.py).
             levels=[{'id': 'level:black_pool', 'outline': ngon(POOL_C, 320, 12), 'floor': -416, 'surface': TAR,
                      'edge': GIRDER}],
             pillars=[{'outline': ngon(c, 96, 8)} for c in ((-1504, 3648), (-544, 3648), (-1504, 4544),
                                                             (-544, 4544))]),
        room('mraal_pit', "Lord Mraal's Pit", rect(-192, 3328, 1824, 4864), -384, -64, 'pit', steep_floor=True,
             levels=[{'id': 'level:pit', 'outline': PIT, 'floor': -768, 'surface': BASALT, 'edge': DRESSED}],
             platforms=[flight_ramp(176, 336, 4160, 4544, 384, "The north-west flight's walking ramp (lane DZ)."),
                        flight_ramp(1296, 1456, 4032, 3648, 384, "The south-east flight's walking ramp (lane DZ).")]
             + drawn_flight(192, 320, 4160, 4544, 384, BASALT, FLOOR, {'height': 32, 'thickness': 16, 'surface': GILT,
                                                                        'solid': False})
             + drawn_flight(1312, 1440, 4032, 3648, 384, BASALT, FLOOR, {'height': 32, 'thickness': 16, 'surface': GILT,
                                                                          'solid': False}),
             # V-DL: a bone railing (painting d12_c: a rail on posts), not 72-high solid parapets.
             beams=[{'path': [a, b], 'width': 20, 'depth': 20, 'bottom': -320, 'surface': GILT}
                    for p in RAILS for a, b in zip(p, p[1:])],
             notes='Painting d12_c: the fighting pit under the court, the ledge, bone railings, two flights.'),
        room('e_down', 'Guard Stair', rect(1856, 3328, 2560, 3872), 0, 448, 'under',
             slope={'to': -384, 'toward': 'w', 'steps': 12}, ceiling_slope={'to': 64, 'toward': 'w'}),
        room('oubliette', 'The Oubliette', rect(-1024, 4896, 1024, 6176), -384, -64, 'under'),
        room('mraal_den', "Mraal's Den", rect(0, 2560, 1280, 3296), -384, -64, 'pit'),
    ]
    by = {r['id']: r for r in rs}
    a = arch
    ops = [
        op('portico', 'bridge', 384, 384),
        a(op('bridge', 'petitions', 384, 384), 128),
        op('petitions', 'court', 512, 512),
        op('court', 'treasury', 384, 320),
        op('treasury', 'crown_vault', 192, 224),
        a(op('petitions', 'west_gallery', 256, 288), 64),
        op('west_gallery', 'banquet', 256, 256),
        op('banquet', 'seneschal', 256, 256),
        a(op('banquet', 'ssekh_stair', 256, 288), 64),
        a(op('ssekh_stair', 'ssekh', 256, 288), 64),
        op('ssekh', 'venom', 192, 224),
        a(op('petitions', 'east_gallery', 256, 288), 64),
        op('east_gallery', 'guard_hall', 256, 256),
        op('guard_hall', 'chamberlain', 256, 256),
        a(op('guard_hall', 'xith_stair', 256, 288), 64),
        a(op('xith_stair', 'xith', 256, 288), 64),
        op('xith', 'gunroom', 192, 224),
        op('banquet', 'w_down', 256, 256),
        op('w_down', 'cistern', 256, 256),
        a(op('cistern', 'mraal_pit', 256, 256), 0),
        op('mraal_pit', 'e_down', 256, 256),
        op('e_down', 'guard_hall', 256, 256),
        op('cistern', 'oubliette', 256, 256),
        op('mraal_pit', 'oubliette', 256, 256),
        op('mraal_pit', 'mraal_den', 256, 256),
    ]
    for o in ops:
        if o.get('apex') == o['height']:
            o.pop('shape'), o.pop('apex')
    themes = []

    def t(key, wall, floor, ceiling, bands, door=JAW, reveal=GILT):
        themes.append({'id': 'theme:' + key, 'wall': wall, 'floor': floor, 'ceiling': ceiling, 'reveal': reveal,
                       'door': door, 'bands': [{'height': h, 'surface': s} for h, s in bands]})
    t('palace', CHITIN, FLOOR, CHITIN, [(128, DRESSED)])
    t('court', CHITIN, OBSIDIAN, CHITIN, [(128, DRESSED)], reveal=IVORY)   # VD3: plain dark obsidian (d12_a's floor)
    # V-DL: chitin walls over one crust course at the lava line (no red membrane bays).
    t('chasm', CHITIN, LAVA, CHITIN, [(128, CRUST), (128, BASALT)], reveal=IVORY)
    t('gallery', CHITIN, FLOOR, CHITIN, [(96, DRESSED)], reveal=GIRDER)
    t('wstair', CHITIN, FLOOR, CHITIN, [(96, DRESSED)], reveal=GIRDER)
    t('treasury', CHITIN, OBSIDIAN, CHITIN, [(96, DRESSED)], reveal=IVORY)
    t('bower', VEINED, FLOOR, CALM, [(96, DRESSED)], door=IRIS, reveal=GIRDER)   # V-DL: was SKIN walls (chitin: ends)
    t('observatory', CHITIN, FLOOR, CHITIN, [(96, DRESSED)], reveal=GIRDER)
    t('under', BASALT, FLOOR, CHITIN, [(64, GIRDER)], door=IRIS, reveal=GIRDER)
    t('pit', CHITIN, FLOOR, CHITIN, [(128, BASALT)])
    opening_finishes(rs, themes, ops, FLOOR, 32)
    exit_frame(by['room:portico'], 'south', DRESSED, {**GIRDER, 'offset': [16, 24]}, width=256, jamb_width=16)
    form(rs, ops, rays, inner)
    return {'format': 0, 'themes': themes, 'defaults': {'theme': 'theme:palace', 'ambient': ROOM_AMBIENT},
            'rooms': rs, 'openings': ops}


def window_wall(r, i, spans, offsets):
    """Painting d12_a's glowing arches on edge i: a lava panel in a gilt frame behind two bone bars, with a red
    membrane banner framed in girders and a chitin pilaster between each pair."""
    p0, ux, uy, ln = edge(r['outline'], i)
    nx, ny = -uy, ux
    panels = wall_entry(r, i)
    facing = round(math.degrees(math.atan2(uy, ux)) % 180, 2)
    for c in offsets:
        panels += [{'offset': c - 112, 'length': 224, 'bottom': 160, 'height': 32, 'surface': GILT},
                   {'offset': c - 112, 'length': 32, 'bottom': 192, 'height': 672, 'surface': GILT},
                   {'offset': c + 80, 'length': 32, 'bottom': 192, 'height': 672, 'surface': GILT},
                   # V-DL: a stepped lancet head (painting d12_a's pointed windows): the lava narrows in three
                   # courses inside the ivory frame instead of ending square.
                   {'offset': c - 80, 'length': 160, 'bottom': 192, 'height': 544, 'surface': LAVA},
                   {'offset': c - 80, 'length': 32, 'bottom': 736, 'height': 64, 'surface': GILT},
                   {'offset': c - 48, 'length': 96, 'bottom': 736, 'height': 64, 'surface': LAVA},
                   {'offset': c + 48, 'length': 32, 'bottom': 736, 'height': 64, 'surface': GILT},
                   {'offset': c - 80, 'length': 64, 'bottom': 800, 'height': 64, 'surface': GILT},
                   {'offset': c - 16, 'length': 32, 'bottom': 800, 'height': 64, 'surface': LAVA},
                   {'offset': c + 16, 'length': 64, 'bottom': 800, 'height': 64, 'surface': GILT},
                   {'offset': c - 112, 'length': 224, 'bottom': 864, 'height': 64, 'surface': GILT},
                   {'offset': c - 64, 'length': 128, 'bottom': 928, 'height': 64, 'surface': GILT}]
        for d in (-40, 40):
            s = c + d
            r.setdefault('platforms', []).append(
                {'at': [q(p0[0] + ux * s + nx * 20), q(p0[1] + uy * s + ny * 20)], 'size': [16, 16], 'base': 192,
                 'rise': 544, 'surface': GILT, 'top_surface': GILT, 'notes': 'A bone bar of the arch.'})
    # Banners and pilasters between the arches.
    marks = [0] + offsets + [q(ln)]
    for k in range(len(marks) - 1):
        lo, hi = marks[k] + (128 if k else 32), marks[k + 1] - (128 if k + 1 < len(marks) - 1 else 32)
        mid = (lo + hi) / 2
        if hi - lo >= 200:
            # A red banner framed all round in girder (its sides a structural line against the chitin).
            panels += [{'offset': q(mid - 104), 'length': 208, 'bottom': 288, 'height': 24, 'surface': GIRDER},
                       {'offset': q(mid - 104), 'length': 16, 'bottom': 312, 'height': 640, 'surface': GIRDER},
                       {'offset': q(mid - 88), 'length': 176, 'bottom': 312, 'height': 640, 'surface': VEINED},
                       {'offset': q(mid + 88), 'length': 16, 'bottom': 312, 'height': 640, 'surface': GIRDER},
                       {'offset': q(mid - 104), 'length': 208, 'bottom': 952, 'height': 24, 'surface': GIRDER}]
    # A gilt course over the arches and a girder frieze under the ceiling.
    panels += [{'offset': 0, 'length': q(ln), 'bottom': 1056, 'height': 48, 'surface': GILT},
               {'offset': 0, 'length': q(ln), 'bottom': 1440, 'height': 96, 'surface': GIRDER}]


def vault_ribs(r, key, rise, at, axis, gap, margin=16):
    """rib_vault's vault without its beams, and a curved ivory rib decoration at each of `at` (lane V-DL)."""
    rib_vault(r, rise, at, axis=axis, gap=gap, scale=0.3, ribs=False)
    xs = [p[0] for p in r['outline']]
    ys = [p[1] for p in r['outline']]
    lo, hi = (min(xs), max(xs)) if axis == 'y' else (min(ys), max(ys))
    half = (hi - lo) / 2
    mid = (lo + hi) / 2
    prof = vdl.vault_profile(r['ceiling'], rise, half, gap, 0.3)
    for k, t in enumerate(at):
        c = (mid, t) if axis == 'y' else (t, mid)
        d = vdl.rib(f'rib_{key}_{k + 1}', r['id'], c, 'x' if axis == 'y' else 'y', half - 40, prof, r['floor'],
                    margin=margin)
        if d:
            RIB_DECOS.append(d)


def form(rs, ops, rays, inner):
    by = {r['id']: r for r in rs}
    spans = door_spans(rs, ops)
    spans['room:portico'].append((0, 768 - 144, 768 + 144, 0, 272))      # the exit, south wall (edge 0)
    gilt = dict(pier_surface=CHITIN, flank=GILT, pier_base=DRESSED, split=True)

    for key, bay in (('portico', 384), ('petitions', 384), ('banquet', 376), ('guard_hall', 376)):
        hive_bays(by['room:' + key], spans, bay=bay, band=128, frieze=64, panel=CALM, panel_alt=VEINED, **gilt)
    # V-DL (LOOK_BACKLOG #1): the vaults keep their shape; curved ivory rib decorations replace the straight beams.
    for key, rise, at, axis, gap in (('portico', 192, [-384, -128, 128], 'y', 128),
                                     ('petitions', 256, [-1024, -640, -256, 256, 640, 1024], 'x', 160),
                                     ('banquet', 256, [2560, 2944, 3328, 3712], 'y', 160),
                                     ('guard_hall', 256, [2560, 2944, 3328, 3712], 'y', 160)):
        vault_ribs(by['room:' + key], key, rise, at, axis, gap)

    # The bridge's chasm: basalt walls with chitin girder ribs and ember seams; bone ribs across overhead.
    br = by['room:bridge']
    hive_bays(br, spans, bay=512, band=128, frieze=64, panel=DRESSED, panel_alt=BASALT, pier_surface=GIRDER,
              flank=CHITIN, panel_top=640, split=True)
    for k, y in enumerate((640, 1152, 1664, 2176)):
        RIB_DECOS.append(vdl.rib(f'rib_bridge_{k + 1}', 'room:bridge', (0, y), 'x', 740, vdl.flat_profile(768), -96,
                                 target=240))

    # The Court of Horns (painting d12_a).
    ct = by['room:court']
    window_wall(ct, 1, spans, WINDOWS)
    window_wall(ct, 3, spans, WINDOWS)
    # V-DL (LOOK_BACKLOG #3): no bright panel behind the thrones; the back wall plain chitin between its piers.
    hive_bays(ct, spans, bay=512, band=128, frieze=96, panel=CALM, skip=(1, 2, 3), **gilt)
    hive_bays(ct, spans, bay=512, band=128, frieze=96, panel=DRESSED, skip=(0, 1, 3), **gilt)
    vault_ribs(ct, 'court', 384, [3936 + 384 * k for k in range(6)], 'y', 192)
    ct['ceiling_levels'].append({'outline': ngon(CIRCLE_C, 400, 12), 'ceiling': 2176, 'surface': SKIN,
                                 'notes': 'The membrane oculus over the star.'})
    ring = ngon(CIRCLE_C, 404, 12)
    ct.setdefault('beams', []).extend({'path': [ring[k], ring[(k + 1) % 12]], 'width': 48, 'depth': 40,
                                       'bottom': 1860, 'surface': GILT} for k in range(12))

    for key in ('seneschal', 'chamberlain'):
        hive_bays(by['room:' + key], spans, bay=320, band=96, frieze=48, panel=CALM, panel_alt=VEINED, **gilt)
    # The galleries are narrow (384): flat gilt pilasters on the walls instead of standing piers.
    for key in ('west_gallery', 'east_gallery'):
        hive_bays(by['room:' + key], spans, bay=320, band=96, frieze=48, panel=CALM, panel_alt=VEINED, piers=False,
                  split=True)
        r = by['room:' + key]
        for wall in r['walls']:
            p0, ux, uy, ln = edge(r['outline'], wall['wall'])
            n = max(1, round(ln / 320))
            for k in range(1, n):
                s = ln * k / n
                if all(not (p['offset'] < s + 24 and p['offset'] + p['length'] > s - 24) for p in wall['panels']
                       if p.get('bottom', 0) < 400):
                    wall['panels'].append({'offset': q(s - 24), 'length': 48, 'bottom': 96, 'height': 368,
                                           'surface': GILT})
    for key in ('ssekh_stair', 'xith_stair', 'w_down', 'e_down'):
        stripes(by['room:' + key], spans, panels=(CALM, GILT, CALM), gap=32, width=96)
    for key, ys in (('ssekh_stair', (4224, 4544, 4864)), ('xith_stair', (4224, 4544, 4864))):
        r = by['room:' + key]
        x0, x1 = r['outline'][0][0], r['outline'][1][0]
        r['beams'] = [{'path': [[x0 + 2, y], [x1 - 2, y]], 'width': 48, 'depth': 40, 'bottom': 800,
                       'surface': GILT} for y in ys]
    hive_bays(by['room:treasury'], spans, bay=384, band=96, frieze=48, panel=CALM, **gilt)
    hive_bays(by['room:crown_vault'], spans, bay=256, band=96, frieze=48, panel=CALM, **gilt)
    for key in ('ssekh', 'venom'):
        hive_bays(by['room:' + key], spans, bay=320, band=96, frieze=48, panel=CALM, panel_alt=FLESH,
                  pier_surface=GIRDER, flank=GILT, split=True)
    hive_bays(by['room:xith'], spans, bay=384, band=96, frieze=64, panel=CALM, panel_alt=VEINED, **gilt)
    hive_bays(by['room:gunroom'], spans, bay=256, band=96, frieze=48, panel=CALM, **gilt)
    xr = by['room:xith']
    xr['beams'] = []
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        r0, r1 = 400, 680
        xr['beams'].append({'path': [[q(OCULUS_C[0] + r1 * math.cos(a)), q(OCULUS_C[1] + r1 * math.sin(a))],
                                     [q(OCULUS_C[0] + r0 * math.cos(a)), q(OCULUS_C[1] + r0 * math.sin(a))]],
                            'width': 40, 'depth': 40, 'bottom': 1060, 'surface': IVORY})

    # Undercroft: basalt with chitin girders, membrane bays; Mraal's bone-railed pit.
    for key in ('cistern', 'oubliette'):
        hive_bays(by['room:' + key], spans, bay=384, band=64, frieze=48, panel=CALM, panel_alt=VEINED,
                  pier_surface=CHITIN, flank=GIRDER, pier_base=DRESSED, split=True)
    for key in ('mraal_pit', 'mraal_den'):
        hive_bays(by['room:' + key], spans, bay=336, band=128, frieze=48, panel=CALM, pier_surface=CHITIN,
                  flank=BASALT, split=True)
    pit = by['room:mraal_pit']
    pit['beams'] += [{'path': [[-188, y], [1820, y]], 'width': 32, 'depth': 24, 'bottom': -120, 'surface': GILT}
                     for y in (3712, 4096, 4480)]
    # Bone tusk posts along the railing (painting d12_c).
    for path in RAILS:
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            n = max(1, round(math.dist((x0, y0), (x1, y1)) / 256))
            for k in range(n + 1):
                x, y = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
                pit.setdefault('platforms', []).extend(horn([q(x), q(y)], height=128, base=28, surface=GILT))

    # The court's star: twelve gilt rays round the plate in its middle (plates of objects.yml use these outlines).


def objects():
    inner, rays = star_rays()
    ff = 'hh_horn_fire_bowl'
    bright = 'hh_fire_bowl_bright'
    # Lane DZ (H-109): banquet_2 and guard_3 stand beside the Bower and Observatory Stair doors (they stood before
    # them and held the Nobles' bodies back; tests/body_fit.py). Lane BZ (2026-11-28): the gallery bowls off the
    # wing doors, ledge_2 off the Guard Stair, and the stair bowls (they stood on the flights) up beside the
    # towers' doors (tests/deco_clearance.py).
    # The dais's two flank the head of its stair: between the thrones they shut the walk to the treasury.
    bowls = [('portico_s1', 'portico', [-400, -380], ff), ('portico_s2', 'portico', [400, -380], ff),
             ('portico_n1', 'portico', [-400, 150], ff), ('portico_n2', 'portico', [400, 150], ff),
             ('bridge_n', 'petitions', [-300, 2450], ff), ('bridge_n2', 'petitions', [300, 2450], ff),
             ('pet_1', 'petitions', [-1100, 2600], ff), ('pet_2', 'petitions', [1100, 2600], ff),
             ('pet_3', 'petitions', [-500, 3500], ff), ('pet_4', 'petitions', [500, 3500], ff),
             ('circle_1', 'court', [-900, 4300], bright), ('circle_2', 'court', [900, 4300], bright),
             ('circle_3', 'court', [-900, 5300], bright), ('circle_4', 'court', [900, 5300], bright),
             ('dais_w', 'court', [-480, 5665], bright), ('dais_e', 'court', [480, 5665], bright),
             ('treasury_1', 'treasury', [-600, 6400], ff), ('treasury_2', 'treasury', [600, 6400], ff),
             ('vault', 'crown_vault', [400, 7700], ff),
             ('wgal_1', 'west_gallery', [-2208, 2968], ff), ('wgal_2', 'west_gallery', [-1900, 3150], ff),
             ('banquet_1', 'banquet', [-3900, 2500], ff), ('banquet_2', 'banquet', [-3060, 3790], ff),
             ('senes_1', 'seneschal', [-3200, 4050], ff), ('senes_2', 'seneschal', [-3200, 4720], ff),
             ('bower_1', 'ssekh', [-3450, 5200], ff), ('bower_2', 'ssekh', [-2400, 6050], ff),
             ('venom', 'venom', [-3720, 5800], ff),
             ('egal_1', 'east_gallery', [2208, 2968], ff), ('egal_2', 'east_gallery', [1900, 3150], ff),
             ('guard_1', 'guard_hall', [3130, 2490], ff), ('guard_2', 'guard_hall', [3950, 2500], ff),
             ('guard_3', 'guard_hall', [3060, 3790], ff), ('guard_4', 'guard_hall', [3950, 3780], ff),
             ('cham_1', 'chamberlain', [3200, 4050], ff), ('cham_2', 'chamberlain', [3200, 4720], ff),
             ('xith_1', 'xith', [2380, 5200], ff), ('xith_2', 'xith', [2380, 6050], ff),
             ('cistern', 'cistern', [-400, 3450], ff),
             ('ledge_1', 'mraal_pit', [-100, 3420], ff), ('ledge_2', 'mraal_pit', [1474, 3452], ff),
             ('ledge_3', 'mraal_pit', [-100, 4780], ff), ('ledge_4', 'mraal_pit', [1730, 4780], ff),
             ('oub_1', 'oubliette', [-900, 5000], ff), ('oub_2', 'oubliette', [900, 5000], ff),
             ('den_1', 'mraal_den', [150, 2700], ff), ('den_2', 'mraal_den', [1130, 2700], ff),
             ('ssekh_stair', 'ssekh', [-3100, 5150], ff), ('xith_stair', 'xith', [3100, 5150], ff)]
    decorations = [{'id': f'deco:fire_{k}', 'room': 'room:' + rm, 'at': at, 'decoration': d} for k, rm, at, d in bowls]
    # V-DL: the curved ribs (form()), the thrones' horns and crests, the bridge's fangs.
    decorations += [d for d in RIB_DECOS if d]
    for key, c in THRONES.items():
        decorations += throne_horns(key, c, c == THRONES['xith'])
    for k, y in enumerate(range(512, 2304, 256)):
        for sx, side in ((-1, 'w'), (1, 'e')):
            # Curving in over the deck's edge, long and short by turns (painting d12_b's fangs).
            decorations.append(vdl.tusk(f'fang_{side}{k + 1}', 'room:bridge', [sx * 176, y],
                                        256 if k % 2 else 176, 0 if sx > 0 else 180, floor_height=0))
    # The pit's brazier ring on the sand (painting d12_c). Lane DZ (H-109): the first and the last stood inside the two
    # flights' steps, under their ramps now; they stand on the sand beside them.
    for k in range(6):
        x = 280 + 220 * k
        y = 3780 if k % 2 else 4420
        x, y = {0: (440, 4440), 5: (1100, 3740)}.get(k, (x, y))
        decorations.append({'id': f'deco:fire_pit_{k + 1}', 'room': 'room:mraal_pit', 'at': [x, y],
                            'floor_height': -768, 'decoration': ff})
    # Trophies of eaten worlds: beast skulls against the banquet and guard halls' walls, clear of
    # their doors.
    for k, (rm, at, f) in enumerate((('banquet', [-3876, 2880], 0), ('banquet', [-2812, 2620], 180),
                                     ('guard_hall', [2812, 2620], 0), ('guard_hall', [3876, 2840], 180))):
        decorations.append({'id': f'deco:trophy_{k + 1}', 'room': 'room:' + rm, 'at': at,
                            'decoration': 'hh_beast_skull_large', 'facing': f})
    decorations += [{'id': 'deco:den_skull_1', 'room': 'room:mraal_den', 'at': [240, 3050],
                     'decoration': 'hh_beast_skull_large', 'facing': 315},
                    {'id': 'deco:pool_black', 'room': 'room:cistern', 'at': [-1450, 4100], 'decoration': 'hh_ichor_pool'}]
    casks = [('petitions', 'room:petitions', [-1000, 2480], 'personality'),
             ('vault', 'room:crown_vault', [-400, 7700], 'luck'),
             ('seneschal', 'room:seneschal', [-3950, 4720], 'intellect'),
             ('venom', 'room:venom', [-4000, 5500], 'speed')]
    for key, rm, at, stat in casks:
        decorations.append({'id': f'deco:cask_{key}', 'room': rm, 'at': at, 'decoration': f'hh_ichor_cask_{stat}'})

    def light(key, rm, at, h, r, color, pulse=None, on=True, fh=None):
        out = {'id': 'light:' + key, 'room': 'room:' + rm, 'at': at, 'height': h, 'radius': r, 'color': color}
        if pulse:
            out['pulse'] = {'intensity': [pulse[0], 1.0], 'frequency': pulse[1]}
        if not on:
            out['on'] = False
        if fh is not None:
            out['floor_height'] = fh
        return out
    lights = []
    for k, (x, y) in enumerate(((-480, 800), (480, 1300), (-480, 1900), (480, 600))):
        lights.append(light(f'lava_{k + 1}', 'bridge', [x, y], 32, 560, [255, 100, 30], (0.7, 0.2 + 0.03 * k)))
    for side, x in (('w', -1400), ('e', 1400)):
        for k, off in enumerate(WINDOWS):
            y = 6240 - off if side == 'w' else 3680 + off
            lights.append(light(f'arch_{side}{k + 1}', 'court', [x, y], 420, 520, [255, 90, 30],
                                (0.7, 0.25 + 0.02 * k)))
    lights += [light('star', 'court', list(CIRCLE_C), 60, 900, [255, 170, 70], (0.8, 0.3))]
    lights += [light(f'throne_{k}', 'court', [x, y - 120], 260, 420, [255, 110, 50], (0.75, 0.4), fh=192)
               for k, (x, y) in THRONES.items()]
    # A warm light high in front of each throne, so the gilt horns and the red back read against the dark wall.
    lights += [light(f'throne_top_{k}', 'court', [x, y - 200], 620, 520, [255, 150, 70], fh=192)
               for k, (x, y) in THRONES.items()]
    lights += [light(f'cell_{k + 1}', 'oubliette', [x, 5900], 180, 500, [255, 80, 40], (0.7, 0.3 + 0.05 * k))
               for k, x in enumerate((-700, 0, 700))]
    lights += [light('cistern_fire', 'cistern', [-400, 3450], 200, 600, [255, 110, 40], (0.75, 0.5))]
    lights += [light('oculus', 'court', list(CIRCLE_C), 1500, 900, [255, 60, 40], (0.6, 0.15)),
               light('dais_w', 'court', [-1000, 5900], 300, 600, [255, 130, 50], fh=192),
               light('dais_e', 'court', [1000, 5900], 300, 600, [255, 130, 50], fh=192)]
    # The braziers flare while a lord fights (off between duels).
    for k, (x, y) in enumerate(((-900, 4300), (900, 4300), (-900, 5300), (900, 5300))):
        lights.append(light(f'flare_{k + 1}', 'court', [x, y], 260, 900, [255, 150, 60], (0.75, 1.1), on=False))
    lights += [light('pool', 'cistern', list(POOL_C), 120, 800, [120, 200, 60], (0.6, 0.15), fh=-416),
               light('basin', 'ssekh', [-2700, 5800], 80, 450, [255, 100, 30], (0.7, 0.3)),
               light('coil_1', 'xith', [3500, 5400], 200, 300, [255, 160, 80], (0.8, 0.5)),
               light('coil_2', 'xith', [3500, 5800], 200, 300, [255, 160, 80], (0.8, 0.55)),
               light('gun_coil', 'gunroom', [3870, 5630], 180, 350, [255, 160, 80], (0.8, 0.5)),
               light('eclipse', 'xith', list(OCULUS_C), 900, 1000, [255, 80, 55]),
               light('pit_glow', 'mraal_pit', [816, 4096], 60, 900, [255, 90, 40], (0.7, 0.2), fh=-768),
               light('treasure', 'treasury', [0, 7100], 300, 600, [255, 170, 80], (0.8, 0.4))]

    monsters = [
        {'id': 'monster:fiend', 'room': 'room:bridge', 'at': [0, 900], 'monster': row('HH Pit Lord II B'),
         'group': 130, 'hostile': True, 'facing': 's', 'leash': 700},
        {'id': 'monster:tyrant', 'room': 'room:bridge', 'at': [0, 1800], 'monster': row('HH Pit Lord II C'),
         'group': 130, 'hostile': True, 'facing': 's', 'leash': 700},
        {'id': 'monster:herald_w', 'room': 'room:petitions', 'at': [-500, 3350], 'monster': row('HH Noble C'),
         'group': 135, 'hostile': True, 'facing': 's'},
        {'id': 'monster:herald_e', 'room': 'room:petitions', 'at': [500, 3350], 'monster': row('HH Noble C'),
         'group': 135, 'hostile': True, 'facing': 's'},
        {'id': 'monster:seneschal', 'room': 'room:seneschal', 'at': [-3600, 4450], 'monster': row('HH Noble C'),
         'name': 'The Seneschal', 'group': 136, 'hostile': True, 'facing': 'e'},
        {'id': 'monster:chamberlain', 'room': 'room:chamberlain', 'at': [3600, 4450], 'monster': row('HH Noble C'),
         'name': 'The Chamberlain', 'group': 138, 'hostile': True, 'facing': 'w'},
        {'id': 'monster:guard_lord', 'room': 'room:guard_hall', 'at': [3344, 3300], 'monster': row('HH Pit Lord II A'),
         'group': 141, 'hostile': True, 'facing': 's'},
        {'id': 'monster:overseer', 'room': 'room:banquet', 'at': [-3700, 3200], 'monster': row('HH Kreegan II C'),
         'group': 141, 'hostile': True, 'facing': 'e'},
    ]
    for k, (x, y) in enumerate(((-3400, 4150), (-3400, 4700))):
        monsters.append({'id': f'monster:senes_guard_{k + 1}', 'room': 'room:seneschal', 'at': [x, y],
                         'monster': row('HH Noble A'), 'group': 136, 'hostile': True, 'facing': 'e'})
    for k, (x, y) in enumerate(((3400, 4150), (3400, 4700))):
        monsters.append({'id': f'monster:cham_guard_{k + 1}', 'room': 'room:chamberlain', 'at': [x, y],
                         'monster': row('HH Lancer C'), 'group': 138, 'hostile': True, 'facing': 'w'})
    for k, (x, y) in enumerate(((-3100, 5400), (-2700, 5500), (-3000, 5800))):
        monsters.append({'id': f'monster:duellist_{k + 1}', 'room': 'room:ssekh', 'at': [x, y],
                         'monster': row('HH Noble B'), 'group': 137, 'hostile': True, 'facing': 's'})
    for k, (x, y) in enumerate(((2600, 5300), (2600, 5700), (2600, 6000))):
        monsters.append({'id': f'monster:rifle_{k + 1}', 'room': 'room:xith', 'at': [x, y],
                         'monster': row('HH Noble B'), 'group': 139, 'hostile': True, 'facing': 'e'})
    beasts = [('HH Hound II C', [524, 3942]), ('HH Hound II C', [1100, 4300]), ('HH Hound II B', [400, 4300]),
              ('HH Hound II B', [800, 3800]), ('HH Hound II B', [1200, 3900]), ('HH Hound II B', [900, 4400])]
    for k, (m, at) in enumerate(beasts):
        monsters.append({'id': f'monster:beast_{k + 1}', 'room': 'room:mraal_pit', 'at': at, 'floor_height': -768,
                         'monster': row(m), 'group': 134, 'hostile': True, 'facing': 'w'})
    monsters.append({'id': 'monster:den_cerberus', 'room': 'room:mraal_den', 'at': [640, 2800],
                     'monster': row('HH Hound II C'), 'group': 134, 'hostile': True, 'facing': 'n'})
    for k, x in enumerate((-500, 0, 500)):
        monsters.append({'id': f'monster:jailer_{k + 1}', 'room': 'room:oubliette', 'at': [x, 5500],
                         'monster': row('HH Harrower A'), 'group': 140, 'hostile': True, 'facing': 's'})
    # The three lords, hidden before their thrones until the star's challenge reveals each in turn.
    for key, group, m, name in LORDS:
        x, y = THRONES[key]
        monsters.append({'id': f'monster:{key}', 'room': 'room:court', 'at': [x, y - 200], 'floor_height': 192,
                         'monster': row(m), 'name': name, 'group': group, 'hostile': True, 'hidden': True,
                         'facing': 's', 'leash': 1400})
        if key in LORD_CARRIES:
            monsters[-1]['carries'] = LORD_CARRIES[key]
    spawns = [
        {'id': 'spawn:portico', 'room': 'room:portico', 'at': [0, 0], 'slot': 2},
        {'id': 'spawn:petitions', 'room': 'room:petitions', 'at': [0, 2900], 'slot': 2},
        {'id': 'spawn:wgal', 'room': 'room:west_gallery', 'at': [-1936, 3072], 'slot': 1},
        {'id': 'spawn:banquet_1', 'room': 'room:banquet', 'at': [-3580, 2560], 'slot': 1},
        {'id': 'spawn:banquet_2', 'room': 'room:banquet', 'at': [-2900, 3300], 'slot': 1},
        {'id': 'spawn:egal', 'room': 'room:east_gallery', 'at': [1984, 3072], 'slot': 1},
        {'id': 'spawn:guard', 'room': 'room:guard_hall', 'at': [3344, 2800], 'slot': 3},
        {'id': 'spawn:cistern', 'room': 'room:cistern', 'at': [-1000, 3600], 'slot': 2},
        {'id': 'spawn:oubliette', 'room': 'room:oubliette', 'at': [0, 5900], 'slot': 2},
        {'id': 'spawn:bower', 'room': 'room:ssekh', 'at': [-2600, 5300], 'slot': 1},
        {'id': 'spawn:xith', 'room': 'room:xith', 'at': [3200, 6000], 'slot': 1},
        {'id': 'spawn:treasury', 'room': 'room:treasury', 'at': [0, 6800], 'slot': 3},
        {'id': 'spawn:den', 'room': 'room:mraal_den', 'at': [900, 2900], 'slot': 2},
        {'id': 'spawn:kitchen', 'room': 'room:banquet', 'at': [-3100, 3050], 'slot': 2},
    ]
    wc, gz, sc, bc = 'hh_war_coffer', 'hh_hoard_gizzard', 'hh_spoils_cage', 'hh_breach_cache'
    chests = [
        {'id': 'chest:treasury_w', 'room': 'room:treasury', 'at': [-500, 7000], 'decoration': wc, 'facing': 0,
         'treasure_level': 6, 'random_items': 4, 'gold': 8000},
        {'id': 'chest:treasury_e', 'room': 'room:treasury', 'at': [500, 7000], 'decoration': wc, 'facing': 180,
         'treasure_level': 6, 'random_items': 4, 'gold': 8000},
        {'id': 'chest:treasury_cage', 'room': 'room:treasury', 'at': [-400, 6900], 'decoration': sc, 'facing': 270,
         'treasure_level': 6, 'random_items': 3},
        {'id': 'chest:vault_cache', 'room': 'room:crown_vault', 'at': [0, 7720], 'decoration': bc, 'facing': 270,
         'treasure_level': 6, 'random_items': 3, 'gold': 6000},
        {'id': 'chest:vault_gizzard', 'room': 'room:crown_vault', 'at': [380, 7450], 'decoration': gz, 'facing': 180,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:banquet', 'room': 'room:banquet', 'at': [-3950, 3750], 'decoration': gz, 'facing': 0,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:seneschal', 'room': 'room:seneschal', 'at': [-3950, 4050], 'decoration': wc, 'facing': 0,
         'treasure_level': 6, 'random_items': 3},
        {'id': 'chest:bower', 'room': 'room:ssekh', 'at': [-3450, 6050], 'decoration': gz, 'facing': 0,
         'treasure_level': 6, 'random_items': 3},
        {'id': 'chest:venom', 'room': 'room:venom', 'at': [-3750, 5500], 'decoration': bc, 'facing': 0,
         'treasure_level': 6, 'random_items': 3},
        {'id': 'chest:guard', 'room': 'room:guard_hall', 'at': [3950, 3200], 'decoration': wc, 'facing': 180,
         'treasure_level': 6, 'random_items': 3},
        {'id': 'chest:chamberlain', 'room': 'room:chamberlain', 'at': [3950, 4720], 'decoration': gz, 'facing': 180,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:xith', 'room': 'room:xith', 'at': [3450, 6050], 'decoration': bc, 'facing': 180,
         'treasure_level': 6, 'random_items': 3},
        {'id': 'chest:gunroom', 'room': 'room:gunroom', 'at': [3990, 5630], 'decoration': gz, 'facing': 180,
         'treasure_level': 6, 'random_items': 3, 'gold': 4000},
        {'id': 'chest:oubliette', 'room': 'room:oubliette', 'at': [0, 6050], 'decoration': sc, 'facing': 270,
         'treasure_level': 6, 'random_items': 3},
        {'id': 'chest:den', 'room': 'room:mraal_den', 'at': [1130, 3150], 'decoration': gz, 'facing': 180,
         'treasure_level': 6, 'random_items': 3, 'gold': 4000},
    ]
    doors = [
        {'id': 'door:portico', 'opening': 'open:portico_bridge', 'kind': 'slide_up', 'leaves': 2, 'surface': JAW,
         'speed': 160},
        {'id': 'door:great', 'opening': 'open:petitions_court', 'kind': 'slide_up', 'surface': JAW, 'speed': 160},
        {'id': 'door:screen', 'opening': 'open:court_treasury', 'kind': 'slide_down', 'surface': HORN, 'speed': 96,
         'tile': True},
        {'id': 'door:banquet', 'opening': 'open:west_gallery_banquet', 'kind': 'slide_up', 'surface': JAW},
        {'id': 'door:seneschal', 'opening': 'open:banquet_seneschal', 'kind': 'slide_up', 'surface': JAW},
        {'id': 'door:guard', 'opening': 'open:east_gallery_guard_hall', 'kind': 'slide_up', 'surface': JAW},
        {'id': 'door:chamberlain', 'opening': 'open:guard_hall_chamberlain', 'kind': 'slide_up', 'surface': JAW},
        {'id': 'door:kitchen', 'opening': 'open:banquet_w_down', 'kind': 'slide_up', 'surface': JAW},
        {'id': 'door:guard_stair', 'opening': 'open:e_down_guard_hall', 'kind': 'slide_up', 'surface': JAW},
        {'id': 'door:oubliette_w', 'opening': 'open:cistern_oubliette', 'kind': 'slide_up', 'surface': IRIS},
        {'id': 'door:oubliette_e', 'opening': 'open:mraal_pit_oubliette', 'kind': 'slide_up', 'surface': JAW},
        {'id': 'door:den', 'opening': 'open:mraal_pit_mraal_den', 'kind': 'slide_up', 'surface': JAW},
        {'id': 'door:vault', 'opening': 'open:treasury_crown_vault', 'secret': True, 'surface': GILT, 'tile': True},
        {'id': 'door:venom', 'opening': 'open:ssekh_venom', 'secret': True, 'surface': SKIN, 'tile': True},
        {'id': 'door:gunroom', 'opening': 'open:xith_gunroom', 'secret': True, 'surface': CHITIN, 'tile': True},
    ]
    plates = [{'id': 'plate:circle', 'room': 'room:court', 'outline': inner, 'surface': OBSIDIAN}]  # VD3: plain middle
    plates += [{'id': 'plate:ledge', 'room': 'room:mraal_pit', 'outline': rect(-160, 4000, -32, 4192)},
               {'id': 'plate:court', 'room': 'room:court', 'outline': rect(-192, 3696, 192, 3760)}]
    switches = [
        hive_button(id='switch:court_w', room='room:seneschal', wall='west', along=0.5, height=170),
        hive_button(id='switch:court_e', room='room:chamberlain', wall='east', along=0.5, height=170),
    ]
    # Lane BT: the Hive buttons' lights (the buttons' middles are (-4096, 4384) and (4096, 4384)).
    lights += [button_light('switch:court_w', 'room:seneschal', [-4048, 4384], 170),
               button_light('switch:court_e', 'room:chamberlain', [4048, 4384], 170)]
    floors = [{'id': 'floor:chasm', 'of': 'room:bridge', 'kind': 'lava'},
              {'id': 'floor:basin', 'of': 'level:basin', 'kind': 'lava'}]
    return {'format': 0, 'start': {'room': 'room:portico', 'at': [0, -300], 'facing': 'n'},
            'doors': doors, 'lights': lights, 'monsters': monsters, 'spawns': spawns, 'chests': chests,
            'decorations': decorations, 'plates': plates, 'switches': switches, 'floors': floors,
            'exits': [{'id': 'exit:door', 'room': 'room:portico', 'wall': 'south', 'size': [256, 256],
                       'surface': JAW, 'to': 'exit:vharakesh'}]}, casks, chests


def wiring(casks, chests):
    mv = lambda n: {'map_var': n}  # noqa: E731
    flares = [f'light:flare_{k + 1}' for k in range(4)]
    challenge = (
        'if IsAtLeast(MapVar("stage"), 2) then\n'
        '    evt.SetMonGroupBit(133, MonsterBits.Invisible, 0)\n'
        '    evt.StatusText("Lord Xith rises last, rifle in hand. \'You have killed my peers. Now entertain me.\'")\n'
        'elseif IsAtLeast(MapVar("stage"), 1) then\n'
        '    evt.SetMonGroupBit(132, MonsterBits.Invisible, 0)\n'
        '    evt.StatusText("Lord Mraal drops from his throne and the dais cracks. He does not speak.")\n'
        'else\n'
        '    evt.SetMonGroupBit(131, MonsterBits.Invisible, 0)\n'
        '    evt.StatusText("Lady Ssekh uncoils from her throne. \'A little blood first, I think.\'")\n'
        'end')
    lever_text = (
        'if IsAtLeast(MapVar("lever_w"), 1) and IsAtLeast(MapVar("lever_e"), 1) then\n'
        '    evt.StatusText("Far off, a bolt of the Great Doors draws back. (2 of 2)")\n'
        'else\n'
        '    evt.StatusText("Far off, a bolt of the Great Doors draws back. (1 of 2)")\n'
        'end')
    ev = [
        {'id': 'evt:arrive', 'preset': 'text', 'trigger': 'load', 'once': True,
         'text': 'The Forsaken Palace. The court still sits, though the kingdom it ruled was eaten long ago.'},
        {'id': 'evt:exit', 'preset': 'exit', 'source': 'exit:door', 'title': 'Vharakesh'},
        {'id': 'evt:portico_door', 'preset': 'door', 'source': 'door:portico', 'title': 'Horn doors'},
        {'id': 'evt:bridge', 'preset': 'script', 'trigger': 'step', 'source': 'level:bridge', 'once': True,
         'effects': [{'text': 'At the far end of the bridge the Pit Tyrant lowers his horns.'}]},
        {'id': 'evt:lever_w', 'preset': 'switch', 'source': 'switch:court_w', 'title': 'Bolt button', 'once': True,
         'sets': mv('lever_w'), 'effects': [{'lua': lever_text}]},
        {'id': 'evt:lever_e', 'preset': 'switch', 'source': 'switch:court_e', 'title': 'Bolt button', 'once': True,
         'sets': mv('lever_e'), 'effects': [{'lua': lever_text}]},
        {'id': 'evt:doors', 'preset': 'door', 'source': 'door:great', 'title': 'The Great Doors',
         'condition': {'all': [mv('lever_w'), mv('lever_e'), {'not': mv('duel')}]}, 'action': 'open',
         'locked_text': "The Great Doors are bolted from within the palace. Two buttons draw the bolts, one in "
                        "the Seneschal's Study and one in the Chamberlain's Office; and none turns while a lord "
                        'fights.'},
        {'id': 'evt:doors_open', 'preset': 'script', 'trigger': 'timer', 'every': 1, 'once': True,
         'condition': {'all': [mv('lever_w'), mv('lever_e')]}, 'opens': ['door:great'],
         'effects': [{'text': 'The Great Doors of the court swing open. Three thrones wait on the dais, and none is '
                              'empty for long.'}]},
        {'id': 'evt:court_text', 'preset': 'script', 'trigger': 'step', 'source': 'plate:court', 'once': True,
         'effects': [{'text': 'A star of gilt bone is set in the mirror floor. Whoever stands on it challenges the '
                              'court.'}]},
        # The challenge: the first step onto the star while no duel runs and a lord is left.
        {'id': 'evt:circle', 'preset': 'script', 'trigger': 'step', 'source': 'plate:circle',
         'condition': {'all': [{'not': mv('duel')}, {'not': mv('deposed')}, mv('lever_w'), mv('lever_e')]},
         'closes': ['door:great'],
         'effects': [{'set': {'var': mv('duel'), 'value': 1}}, {'lights_on': flares},
                     {'shake': {'strength': 0.3, 'seconds': 0.6}}, {'lua': challenge}]},
    ]
    for k, (key, group, _, name) in enumerate(LORDS):
        effects = [{'set': {'var': mv('duel'), 'value': 0}}, {'add': {'var': mv('stage'), 'value': 1}},
                   {'lights_off': flares}, {'shake': {'strength': 0.4, 'seconds': 1.0}}]
        if k < 2:
            ev.append({'id': f'evt:lord_{k + 1}_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2,
                       'once': True, 'condition': {'kills': {'group': group}}, 'opens': ['door:great'],
                       'effects': effects})   # lane VO: no text; the Lantern's Ssekh / Mraal line
        else:
            ev.append({'id': 'evt:court_deposed', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
                       'condition': {'all': [{'kills': {'group': g}} for _, g, _, _ in LORDS]},
                       'opens': ['door:great', 'door:screen'],
                       'effects': effects + [{'set': {'var': mv('deposed'), 'value': 1}},
                                             {'shake': {'strength': 0.6, 'seconds': 1.2}}],   # lane VO
                       'notes': "V-W's kill hooks pay each lord's arms and complete Depose the Court (d12_cleared)."})
    ev += [
        {'id': 'evt:treasury', 'preset': 'door', 'source': 'door:screen', 'title': 'Horn screen',
         'condition': mv('deposed'), 'action': 'open',
         'locked_text': 'A screen of horn behind the thrones. It does not move while the court sits.'},
        {'id': 'evt:court_spent', 'preset': 'script', 'trigger': 'load', 'condition': {'qbit': DEPOSED_BIT},
         'opens': ['door:great', 'door:screen'],
         'effects': [{'set': {'var': mv('deposed'), 'value': 1}}, {'set': {'var': mv('stage'), 'value': 3}},
                     {'set': {'var': mv('lever_w'), 'value': 1}}, {'set': {'var': mv('lever_e'), 'value': 1}}]},
        {'id': 'evt:pit_wake', 'preset': 'script', 'trigger': 'step', 'source': 'plate:ledge', 'once': True,
         'effects': [{'text': "Chains rattle in the pit below. Lord Mraal's beasts lift their heads."}]},
        {'id': 'evt:black_pool', 'preset': 'script', 'source': 'deco:pool_black',
         'effects': [{'lua': f"Hesper.drinkFont('black_pool', {cog('deco:pool_black')}, 2, 142)"}],
         'notes': 'K10 hook: Hive Sight for 2 hours and a wave of 6-8 Kreegan (slot 2), once a day.'},
    ]
    for d, title in (('banquet', 'Jaw door'), ('seneschal', 'Jaw door'), ('guard', 'Jaw door'),
                     ('chamberlain', 'Jaw door'), ('kitchen', 'Jaw door'), ('guard_stair', 'Jaw door'),
                     ('oubliette_w', 'Iris'), ('oubliette_e', 'Jaw door'), ('den', 'Jaw door'),
                     ('vault', 'Gilt-bone leaf'), ('venom', 'Membrane leaf'), ('gunroom', 'Chitin leaf')):
        ev.append({'id': f'evt:door_{d}', 'preset': 'door', 'source': f'door:{d}', 'title': title})
    for c in chests:
        key = c['id'].split(':')[1]
        ev.append({'id': f'evt:chest_{key}', 'preset': 'chest', 'source': c['id'], 'title': 'Chest'})
    for key, _, _, stat in casks:
        ev.append({'id': f'evt:cask_{key}', 'preset': 'script', 'source': f'deco:cask_{key}',
                   'effects': [{'lua': f"Hesper.drinkCask('{stat}', {cog('deco:cask_' + key)})"}],
                   'notes': 'Lane K10 owns the cask hook (+4 to the drinker, once).'})
    return {'format': 0, 'variables': ['lever_w', 'lever_e', 'duel', 'stage', 'deposed'], 'events': ev}


if __name__ == '__main__':
    rooms_data = rooms()
    objs, casks, chests = objects()
    dump(os.path.join(HERE, 'rooms.yml'), rooms_data)
    dump(os.path.join(HERE, 'objects.yml'), objs)
    dump(os.path.join(HERE, 'wiring.yml'), wiring(casks, chests))
    dump(os.path.join(HERE, 'atmosphere.yml'), {'format': 0, 'open_sky': {'mode': 'open', 'sky_texture': 'hh_crown'},
                                               'notes': "Lord Xith's Observatory is open to the eclipse (its oculus "
                                                        "ceiling has `sky`); every other room keeps its roof."})
    vdl.save('d12')
    used = standins_used()
    print('wrote rooms.yml objects.yml wiring.yml atmosphere.yml' +
          (f'; stand-ins: {used}' if used else ''))
