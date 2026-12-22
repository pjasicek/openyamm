#!/usr/bin/env python3
"""D07 Ossuary of the Eaten (hh_d07.blv, map 9217, Ward II): writes rooms.yml, objects.yml, wiring.yml of this Studio
project.

Built by a lane KD sub-agent from lane K3's plan (PLAN.md, plan.py: outlines, floors, ceilings, links) and lane K2's
paintings (concept/kreegfall_art/d07_v2: the skull hall, the ossuary nave, the Ward chamber), in the Hive pattern of
maps/kit.py: chitin plates and girders as the structure, bone as the fossil's ribs and niche frames, red flesh only
as framed infill, basalt at the foot. Generated files: change this script, then run it, `oymap fmt` and
`oymap validate`.

Floors over tar (DECISIONS H-53): the walkways are each room's own floor and the black tar lies in sunken levels
(256 deep in the Cathedral, the Vertebra Run and the Pelvis, 64 in the Atlas), so the bridges are floor strips
between tar pools (the Atlas's vertebra bridge floats over its lake). Flights lead out of every pool; the tar burns by
the party's place (../pools.py).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import pools  # noqa: E402
from common import hive_button, button_light  # noqa: E402
from common import ROOM_AMBIENT, opening_finishes, exit_frame, ngon, rect, surf, dump, q, wall_line  # noqa: E402
from kit import _grid_up as kit_grid_up, _grid_down as kit_grid_down  # noqa: E402
from kit import (CHITIN, GIRDER, CALM, FLESH, SKIN, BONE, HORN, BASALT, DRESSED, FLOOR, ICHOR, TAR, JAW,  # noqa
                 door_spans, hive_bays, rib_vault, dome_ribs, ngon_piers, ngon_side_index, horn, arch)

# The Ward II bit as K3 proposed it (PLAN.md "Directive hooks"). NOTE: lane W's directives.yml gives 120006 to Burn
# the Pods (its `done` bit); lane K10 must pick the real ward2 bit and this constant follows it.
WARD2_BIT = 120070                     # directives.yml qbits.ward2 (120006 is Burn the Pods' done bit)

PELVIS_C = (3585, -333)
PELVIS_LAMPS = []
NAVE_LAMPS = []                       # niche centres of the Ossuary Nave, filled by form()                     # lower-tier niche centres of the Pelvis, filled by form()
PELVIS = ngon(PELVIS_C, 1536, 16)
HEART = [3585, -333]
BRAIN_C = (-4031, 0)
POOL_C = (-1087, -5900)
TEETH = [(x, y) for x in (-1088, -832, -576, -320) for y in (-400, 400)]
UPPER_TEETH = [(x, y) for x in (-960, -704, -448) for y in (-400, 400)]
CATH_RIBS = [-1792, -1280, -768, -256, 256, 768, 1280]
# Cathedral tar channels (between the spine and the aisles), cut by the cross bridges x -1100..-844 and 500..756.
CHANNEL_X = [(-2287, -1100), (-844, 500), (756, 1521)]
CHANNEL_Y = {'n': (-4239, -3919), 's': (-4943, -4623)}
# Each channel piece's flight runs along it up to the nearest cross bridge: (start x, end x).
CHANNEL_FLIGHT = [(-1400, -1100), (-544, -844), (1056, 756)]


def cog(key):
    """A decoration's number in the built map (ids.lock.yml keeps it once given): the cog K10's Lua hooks take."""
    import yaml
    lock = yaml.safe_load(open(os.path.join(HERE, 'ids.lock.yml'))) or {}
    return (lock.get('decorations') or {})[key]


def room(key, name, outline, floor, ceiling, theme, **details):
    return {'id': 'room:' + key, 'name': name, 'outline': outline, 'floor': floor, 'ceiling': ceiling,
            'theme': 'theme:' + theme, **details}


def op(a, b, width, height=256, **details):
    return {'id': f'open:{a}_{b}', 'from': 'room:' + a, 'to': 'room:' + b, 'width': width, 'height': height,
            **details}


def clip(poly, axis, val, keep):
    """Sutherland-Hodgman: the part of a convex polygon with coordinate `axis` >= val ('ge') or <= val ('le')."""
    inside = (lambda p: p[axis] >= val - 1e-6) if keep == 'ge' else (lambda p: p[axis] <= val + 1e-6)
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if inside(a):
            out.append(list(a))
        if inside(a) != inside(b):
            t = (val - a[axis]) / (b[axis] - a[axis])
            p = [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]
            p[axis] = val
            out.append(p)
    return out


def tidy(poly):
    """Whole units, no repeated corners."""
    out = []
    for p in poly:
        p = [q(p[0]), q(p[1])]
        if not out or p != out[-1]:
            out.append(p)
    if out[0] == out[-1]:
        out.pop()
    return out


def pelvis_tar():
    """The Pelvis's tar pools (sunken levels at -1152) round the island: west and east C shapes from the south ledge
    round the island to the north ledge, and the pool between the two south bridges."""
    outer = ngon(PELVIS_C, 1512, 16)
    band = clip(clip(outer, 1, -1100, 'ge'), 1, 500, 'le')
    west = clip(band, 0, 3057, 'le')
    # The outer chain of the west part, from its top (y 500) round to its foot (y -1100).
    n = len(west)
    top = next(i for i, p in enumerate(west) if abs(p[0] - 3057) < 1e-6 and abs(p[1] - 500) < 1e-6)
    chain = []
    i = (top + 1) % n
    while not (abs(west[i][0] - 3057) < 1e-6):
        chain.append(west[i])
        i = (i + 1) % n
    w = [[3057, -1100], [3057, -560], [3090, -466], [3090, -200], [3223, 29], [3457, 162], [3457, 500]] + chain
    w = tidy(w)
    e = [[2 * PELVIS_C[0] - x, y] for x, y in reversed(w)]
    s = [[3313, -1100], [3857, -1100], [3857, -747], [3718, -828], [3452, -828], [3313, -747]]
    return {'w': w, 'e': tidy(e), 's': s}


def edge(poly, i):
    p0, p1 = poly[i], poly[(i + 1) % len(poly)]
    ln = math.dist(p0, p1)
    return p0, (p1[0] - p0[0]) / ln, (p1[1] - p0[1]) / ln, ln


def wall_surface(r, i, surface):
    """Edge i of room r in another base surface than its theme's wall."""
    wall_entry(r, i)
    next(w for w in r['walls'] if w['wall'] == i)['surface'] = surface


def stripes(r, spans, panels=(CALM, BONE), gap=48, width=128, skip=()):
    """Full-height strips on every wall of a sloped room (no panel bottoms there): chitin gaps between flesh and bone
    strips by turns, clear of the openings."""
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


def wall_entry(r, i):
    walls = r.setdefault('walls', [])
    w = next((w for w in walls if w['wall'] == i), None)
    if w is None:
        w = {'wall': i, 'panels': []}
        walls.append(w)
    return w['panels']


def free(lo, hi, taken, margin=0):
    return all(hi + margin <= a or lo - margin >= b for a, b in taken)


def niche_grid(r, i, spans, z0, tiers, tier_h, cell=256, post=48, frame=24, depth=32, backs=(FLESH, CALM),
               lo=None, hi=None, shelves=True, posts=True):
    """The ossuary wall of painting d07_b on edge i of room r: tiers of niches, each a flesh back in a bone frame on a
    girder sill, between chitin posts, with a bone shelf at each niche's foot. z0 is above the room's floor. Returns
    the niche centres [(x, y, z above floor, inward angle)]."""
    poly = r['outline']
    p0, ux, uy, ln = edge(poly, i)
    nx, ny = -uy, ux
    lo = 0 if lo is None else lo
    hi = ln if hi is None else hi
    taken = [(a, b) for e, a, b, _, _ in spans.get(r['id'], []) if e == i]
    n = max(1, round((hi - lo - post) / (cell + post)))
    w = (hi - lo - post * (n + 1)) / n
    cols = [(lo + post + k * (w + post), lo + post + k * (w + post) + w) for k in range(n)]
    cols = [(a, b) for a, b in cols if free(a - post / 2, b + post / 2, taken, 24)]
    panels = wall_entry(r, i)
    facing = round(math.degrees(math.atan2(uy, ux)) % 180, 2)
    centres = []
    top = z0 + tiers * tier_h
    for a, b in cols:
        g0, g1 = q(a - post / 2), q(b + post / 2)
        a, b = q(a), q(b)
        for t in range(tiers):
            base = z0 + t * tier_h
            panels.append({'offset': g0, 'length': g1 - g0, 'bottom': base, 'height': frame, 'surface': GIRDER})
            panels.append({'offset': a, 'length': frame, 'bottom': base + frame, 'height': tier_h - frame,
                           'surface': BONE})
            panels.append({'offset': b - frame, 'length': frame, 'bottom': base + frame, 'height': tier_h - frame,
                           'surface': BONE})
            panels.append({'offset': a + frame, 'length': b - a - 2 * frame, 'bottom': base + frame, 'height': frame,
                           'surface': BONE})
            panels.append({'offset': a + frame, 'length': b - a - 2 * frame, 'bottom': base + 2 * frame,
                           'height': tier_h - 3 * frame, 'surface': backs[t % len(backs)]})
            panels.append({'offset': a + frame, 'length': b - a - 2 * frame, 'bottom': base + tier_h - frame,
                           'height': frame, 'surface': BONE})
            s = (a + b) / 2
            cx, cy = p0[0] + ux * s + nx * (depth / 2 + 1), p0[1] + uy * s + ny * (depth / 2 + 1)
            if shelves and base + frame >= 48:
                r.setdefault('platforms', []).append(
                    {'at': [q(cx), q(cy)], 'size': [b - a - 2 * frame, depth], 'base': base + frame, 'rise': frame,
                     'facing': facing, 'surface': BONE, 'top_surface': BONE, 'end_surface': BONE})
            centres.append((p0[0] + ux * s + nx * 40, p0[1] + uy * s + ny * 40, base + tier_h / 2,
                            math.atan2(ny, nx)))
        panels.append({'offset': g0, 'length': g1 - g0, 'bottom': top, 'height': frame, 'surface': GIRDER})
    if posts:
        marks = set()
        for a, b in cols:
            marks.add(q(a - post / 2))
            marks.add(q(b + post / 2))
        for s in sorted(marks):
            if s - post / 2 < 8 or s + post / 2 > ln - 8 or not free(s - post / 2, s + post / 2, taken, 16):
                continue
            cx, cy = p0[0] + ux * s + nx * (depth / 2 + 9), p0[1] + uy * s + ny * (depth / 2 + 9)
            r.setdefault('platforms', []).append(
                {'at': [q(cx), q(cy)], 'size': [post, depth + 16], 'base': z0, 'rise': top + frame - z0,
                 'facing': facing, 'surface': CHITIN, 'end_surface': CHITIN, 'top_surface': CHITIN})
    return centres


def piers_at(r, i, offsets, spans, h0, h1, pier=(96, 40), surface=BONE, flank=CHITIN):
    """Waisted piers (kit.hive_bays' two stacked tapering blocks) against edge i at the given offsets, from h0 to h1
    above the room's floor (h0 > 0: standing on a level)."""
    p0, ux, uy, ln = edge(r['outline'], i)
    nx, ny = -uy, ux
    taken = [(a, b) for e, a, b, _, _ in spans.get(r['id'], []) if e == i]
    pw, pd = pier
    facing = round(math.degrees(math.atan2(uy, ux)) % 180, 2)
    mid = q(h0 + (h1 - h0) / 2)
    narrow = [q(pw * 0.55), pd]
    for s in offsets:
        if not free(s - pw / 2, s + pw / 2, taken, 24):
            continue
        cx, cy = p0[0] + ux * s + nx * (pd / 2 + 1), p0[1] + uy * s + ny * (pd / 2 + 1)
        r.setdefault('platforms', []).extend([
            {'at': [q(cx), q(cy)], 'size': [pw, pd], 'top_size': narrow, 'base': h0, 'rise': mid - h0,
             'facing': facing, 'surface': surface, 'end_surface': flank, 'top_surface': surface},
            {'at': [q(cx), q(cy)], 'size': narrow, 'top_size': [pw, pd], 'base': mid, 'rise': h1 - mid,
             'facing': facing, 'surface': surface, 'end_surface': flank, 'top_surface': surface}])


def bays_between(r, i, bounds, spans, bottom, top, panel=CALM, frame=24, inset=24, pier=96):
    """Girder-framed flesh panels on edge i between the given pier offsets (and the wall's ends)."""
    p0, ux, uy, ln = edge(r['outline'], i)
    taken = [(a, b) for e, a, b, _, _ in spans.get(r['id'], []) if e == i]
    marks = [0.0] + list(bounds) + [ln]
    panels = wall_entry(r, i)
    # Panel sides on the wall's plate grid (lane KT: the chitin between bays then ends on whole plates).
    step, org = wall_line(r['outline'], i)
    step = step or 128
    for k in range(len(marks) - 1):
        lo = marks[k] + (pier / 2 if k > 0 else 24) + inset
        hi = marks[k + 1] - (pier / 2 if k + 1 < len(marks) - 1 else 24) - inset
        lo, hi = kit_grid_up(lo, org, step), kit_grid_down(hi, org, step)
        if hi - lo < 96 or not free(lo, hi, taken, 16):
            continue
        lo, hi = q(lo), q(hi)
        panels.append({'offset': lo, 'length': hi - lo, 'bottom': bottom, 'height': frame, 'surface': GIRDER})
        panels.append({'offset': lo, 'length': hi - lo, 'bottom': bottom + frame, 'height': top - bottom - 2 * frame,
                       'surface': panel})
        panels.append({'offset': lo, 'length': hi - lo, 'bottom': top - frame, 'height': frame, 'surface': GIRDER})


def frieze(r, i, spans, z, height=64, surface=GIRDER):
    """A girder course along edge i at z above the floor, broken round openings that reach it."""
    p0, ux, uy, ln = edge(r['outline'], i)
    cuts = sorted((lo, hi) for e, lo, hi, b, t in spans.get(r['id'], []) if e == i and t >= z - 16)
    panels = wall_entry(r, i)
    x = 0.0
    for lo, hi in cuts + [(ln, ln)]:
        if lo - x >= 16:
            panels.append({'offset': q(x), 'length': q(lo) - q(x), 'bottom': z, 'height': height,
                           'surface': surface})
        x = max(x, hi)


def fang(at, base, length, width=56, surface=BONE):
    """A tooth hanging from `base + length` down to `base` (a block narrow at its foot)."""
    return {'at': at, 'size': [8, 8], 'top_size': [width, width], 'base': base, 'rise': length, 'surface': surface,
            'top_surface': surface}


def rooms():
    tar = pelvis_tar()
    rs = [
        room('jaws', 'The Jaws', rect(-1280, -512, 0, 512), 0, 448, 'fossil',
             notes='Arrival; the exit to Kreegfall is the east wall (the fossil\'s mouth). Two rows of teeth.'),
        room('tooth_store', 'Tooth Store', rect(-1024, -1088, -384, -544), 0, 320, 'ossuary'),
        room('palate', 'Palate Hall', rect(-3072, -768, -1312, 768), 0, 896, 'fossil',
             levels=[{'id': 'level:channel', 'outline': rect(-2368, -752, -2112, 432), 'floor': -64,
                      'surface': ICHOR, 'edge': CHITIN}],
             flights=[{'from': [-1450, -100], 'to': [-1450, 448], 'to_height': 320, 'width': 128,
                       'sides': {'height': 32, 'thickness': 16, 'surface': BONE}}],
             parapets=[{'path': [[-3056, 464], [-1530, 464]], 'height': 64, 'thickness': 24, 'surface': BONE}],
             platforms=[{'id': 'platform:gallery', 'outline': rect(-3071, 448, -1313, 767), 'rise': 320,
                         'surface': CHITIN, 'top_surface': FLOOR, 'end_surface': CHITIN,
                         'notes': 'The north gallery against the wall (the North Eye Socket opens off it).'},
                        {'id': 'platform:rib_bridge', 'outline': rect(-2368, -160, -2112, 160), 'rise': 24,
                         'surface': BONE, 'top_surface': BONE, 'end_surface': BONE,
                         'notes': 'The rib bridge over the ichor channel.'}],
             notes='Painting d07_a: the skull\'s face from inside (jaw door, eye pits), the gallery, the ichor channel.'),
        room('eye_n', 'North Eye Socket', rect(-2560, 800, -1824, 1440), 320, 704, 'fossil',
             ceiling_levels=[{'outline': rect(-2256, 1136, -2128, 1264), 'ceiling': 960, 'surface': FLESH,
                              'notes': 'The crack of red sky.'}]),
        room('eye_s', 'South Eye Socket', rect(-2560, -1440, -1824, -800), 320, 704, 'fossil', notes='Secret.'),
        room('brain', 'The Brain Case', ngon(BRAIN_C, 960, 12), 0, 640, 'ossuary',
             ceiling_levels=[{'ceiling': 1024, 'top_scale': 0.3}],
             notes='The Ossuary proper: niches of the skulls of eaten races round a dark dome.'),
        room('foramen', 'Foramen Stair', rect(-4255, -1983, -3807, -959), 0, 384, 'fossil',
             slope={'to': -384, 'toward': 's', 'steps': 12}),
        room('atlas', 'Atlas Bridge', rect(-4927, -3775, -3135, -2015), -704, 256, 'tar',
             levels=[{'id': 'level:atlas_tar', 'outline': rect(-4543, -3759, -3519, -2031), 'floor': -768,
                      'surface': TAR, 'edge': BASALT}],
             platforms=[{'id': 'platform:atlas_bridge', 'outline': rect(-4223, -3774, -3839, -2016), 'base': 352,
                         'rise': 32, 'surface': BONE, 'top_surface': FLOOR, 'bottom_surface': BONE,
                         'notes': 'The vertebra bridge over the first tar lake.'}] +
                       [{'at': [-4031, y], 'size': [512, 160], 'base': 384, 'rise': 24, 'surface': BONE,
                         'top_surface': BONE, 'bottom_surface': BONE, 'notes': 'A vertebra pad.'}
                        for y in (-2400, -2900, -3400)],
             flights=[{'from': [-4600, -3600], 'to': [-4223, -3600], 'to_height': -384, 'width': 128,
                       'sides': {'height': 32, 'thickness': 16, 'surface': BONE}},
                      {'from': [-3462, -3600], 'to': [-3839, -3600], 'to_height': -384, 'width': 128,
                       'sides': {'height': 32, 'thickness': 16, 'surface': BONE}},
                      {'from': [-4420, -2250], 'to': [-4543, -2250], 'to_height': -704, 'width': 128},
                      {'from': [-3642, -2250], 'to': [-3519, -2250], 'to_height': -704, 'width': 128}]),
        room('nest', 'Gloamer Nest', rect(-5727, -3327, -4959, -2463), -704, -320, 'tar'),
        room('nave', 'Ossuary Nave', rect(-4671, -4687, -2847, -3807), -384, 448, 'ossuary',
             # Lane FN (2026-11-28): sunken pools here are 32 deep (were 64): a monster that falls in climbs out
             # (tests/floor_traps.py).
             levels=[{'id': 'level:trough', 'outline': rect(-4543, -4495, -2975, -4367), 'floor': -416,
                      'surface': ICHOR, 'edge': BONE}],
             notes='Painting d07_b: three tiers of skull niches, the glowing trough, the jaw door on the axis.'),
        room('descent', 'Spinal Descent', rect(-2815, -4615, -2335, -4247), -384, 256, 'fossil',
             slope={'to': -640, 'toward': 'e', 'steps': 8}),
        room('cathedral', 'Rib Cathedral', rect(-2303, -5455, 1537, -3407), -640, 768, 'cathedral',
             levels=[{'id': f'level:tar_{side}{k + 1}', 'outline': rect(x0, y0, x1, y1), 'floor': -896,
                      'surface': TAR, 'edge': BASALT}
                     for side, (y0, y1) in CHANNEL_Y.items() for k, (x0, x1) in enumerate(CHANNEL_X)],
             flights=[{'from': [a, (y0 + y1) // 2], 'to': [b, (y0 + y1) // 2], 'to_height': -640, 'width': 128}
                      for (y0, y1) in CHANNEL_Y.values() for a, b in CHANNEL_FLIGHT],
             ceiling_levels=[{'ceiling': 1216, 'top_scale': [1, 0.2]}],
             notes='The spine and the aisles are the floor; the tar lies in the two channels between them.'),
        room('chapel_n1', 'Chapel of the Drowned', rect(-1471, -3375, -703, -2735), -640, -128, 'ossuary'),
        room('chapel_n2', 'Chapel of the Lever', rect(321, -3375, 1089, -2735), -640, -128, 'ossuary'),
        room('grotto', 'Black Pool Grotto', rect(-1599, -6255, -575, -5487), -640, -64, 'tar',
             levels=[{'id': 'level:black_pool', 'outline': ngon(POOL_C, 320, 12), 'floor': -704, 'surface': TAR,
                      'edge': CHITIN}],
             flights=[{'from': [-1087, -5700], 'to': [-1087, -5591], 'to_height': -640, 'width': 96}]),
        room('chapel_s2', 'Chapel of the Stone-Born', rect(321, -6127, 1089, -5487), -640, -128, 'ossuary'),
        room('gristle', 'Gristle Tunnel', rect(-3103, -3311, -1503, -3055), -704, -384, 'fossil',
             slope={'to': -640, 'toward': 'e'}),
        room('sternum', 'Sternum Gate', rect(1569, -4815, 2369, -4047), -640, -64, 'fossil'),
        room('tailbone', 'Tailbone Stair', rect(2401, -4655, 3169, -4207), -640, 0, 'fossil',
             slope={'to': -896, 'toward': 'e', 'steps': 8}),
        room('run', 'Vertebra Run', rect(3201, -4911, 3969, -1871), -896, -128, 'tar',
             levels=[{'id': 'level:run_w', 'outline': rect(3217, -4143, 3425, -1887), 'floor': -1152,
                      'surface': TAR, 'edge': BASALT},
                     {'id': 'level:run_e', 'outline': rect(3745, -4143, 3953, -1887), 'floor': -1152,
                      'surface': TAR, 'edge': BASALT}],
             flights=[{'from': [3321, -3800], 'to': [3321, -4143], 'to_height': -896, 'width': 128},
                      {'from': [3849, -3800], 'to': [3849, -4143], 'to_height': -896, 'width': 128}],
             platforms=[{'outline': rect(3433, y - 64, 3737, y + 64), 'rise': 16, 'surface': BONE,
                         'top_surface': BONE, 'notes': 'A vertebra of the bridge.'}
                        for y in (-3900, -3388, -2876, -2364)]),
        room('marrow', 'Marrow Cache', rect(4001, -4783, 4641, -4271), -896, -512, 'ossuary', notes='Secret.'),
        room('pelvis', 'Pelvis Lake', PELVIS, -896, 640, 'cathedral',
             levels=[{'id': f'level:tar_{k}', 'outline': o, 'floor': -1152, 'surface': TAR, 'edge': BASALT}
                     for k, o in tar.items()],
             flights=[{'from': [x, -850], 'to': [x, -1100], 'to_height': -896, 'width': 128} for x in (2900, 4270)] +
                     [{'from': [3585, -845], 'to': [3585, -1100], 'to_height': -896, 'width': 128}] +
                     [{'from': [x, 250], 'to': [x, 500], 'to_height': -896, 'width': 128} for x in (3300, 3870)],
             ceiling_levels=[{'ceiling': 1152, 'top_scale': 0.35},
                             {'outline': rect(3457, -461, 3713, -205), 'ceiling': 1536, 'surface': FLESH,
                              'notes': 'The crack the Ward\'s beam escapes through.'}],
             platforms=[{'outline': ngon(PELVIS_C, 352, 8), 'rise': 32, 'surface': CHITIN, 'top_surface': FLOOR,
                         'notes': 'The dais, first step.'},
                        {'outline': ngon(PELVIS_C, 224, 8), 'base': 32, 'rise': 32, 'surface': CHITIN,
                         'top_surface': FLOOR, 'notes': 'The dais, second step (the cage stands on it).'},
                        {'id': 'platform:beam2', 'outline': ngon(tuple(HEART), 18, 6), 'base': 364, 'rise': 2060,
                         'solid': False, 'surface': surf('hh_wardray', 128, 256),
                         'top_surface': surf('hh_wardray', 128, 256), 'notes': 'The Ward\'s beam.'},
                        # The Tyrant's throne (painting d07_c): two steps, a chitin back between two bone horns.
                        {'outline': rect(3329, 780, 3841, 940), 'rise': 32, 'surface': CHITIN, 'top_surface': FLOOR},
                        {'outline': rect(3425, 830, 3745, 940), 'base': 32, 'rise': 32, 'surface': CHITIN,
                         'top_surface': FLOOR},
                        {'at': [3585, 920], 'size': [224, 40], 'top_size': [96, 40], 'base': 64, 'rise': 384,
                         'surface': CHITIN, 'end_surface': BONE, 'top_surface': CHITIN}],
             notes='Painting d07_c: the caged Heart on its dais on the island, the throne, tar round both, bridges.'),
        room('tail_vault', 'Tail Vault', rect(3265, 1205, 3905, 1845), -896, -384, 'ossuary'),
    ]
    by = {r['id']: r for r in rs}
    for x, y in TEETH:
        by['room:jaws'].setdefault('platforms', []).extend(horn([x, y], height=300, base=88, surface=BONE))
    for x, y in UPPER_TEETH:
        by['room:jaws']['platforms'].append(fang([x, y], 300, 140, 64))
    for x in (3205, 3965):
        by['room:pelvis']['platforms'].extend(horn([x, 900], height=420, base=88, surface=BONE, foot=0))
    # Palate: the rib bridge's tusks and the jaw door's fangs (painting d07_a).
    pal = by['room:palate']
    for x, y in ((-2420, -150), (-2420, 150), (-2060, -150), (-2060, 150)):
        pal['platforms'].extend(horn([x, y], height=180, base=48, surface=BONE))
    for x, y in ((-3010, -230), (-3010, 230)):
        pal['platforms'].extend(horn([x, y], height=420, base=96, surface=BONE))
    for k, y in enumerate((-140, -84, -28, 28, 84, 140)):
        length = (100, 130, 150, 150, 130, 100)[k]
        pal['platforms'].append(fang([-3044, y], 352 - length, length - 4, 44))
    # The Tooth Store's trophies: pulled teeth stacked along its walls.
    for x, y, h in ((-960, -1020, 220), (-880, -1030, 180), (-450, -1020, 240), (-520, -1030, 170),
                    (-960, -640, 200), (-450, -640, 210)):
        by['room:tooth_store'].setdefault('platforms', []).extend(horn([x, y], height=h, base=56, surface=BONE))
    ops = [
        op('jaws', 'tooth_store', 224, 224),
        arch(op('jaws', 'palate', 384, 320), 96),
        op('palate', 'eye_n', 192, 224),
        op('palate', 'eye_s', 192, 224, along=0.83),
        op('palate', 'brain', 320, 352),
        arch(op('brain', 'foramen', 320, 288), 64),
        op('foramen', 'atlas', 320, 288),
        arch(op('atlas', 'nest', 224, 224), 64),
        op('atlas', 'nave', 320, 288),
        op('nave', 'descent', 320, 320),
        op('descent', 'cathedral', 320, 320),
        op('cathedral', 'chapel_n1', 256, 256, shape='gable', apex=384),
        op('cathedral', 'chapel_n2', 256, 256, shape='gable', apex=384),
        op('cathedral', 'grotto', 256, 256, shape='gable', apex=384),
        op('cathedral', 'chapel_s2', 256, 256, shape='gable', apex=384),
        op('chapel_n1', 'gristle', 224, 256),
        op('gristle', 'atlas', 224, 256),
        op('cathedral', 'sternum', 320, 352),
        op('sternum', 'tailbone', 320, 352),
        op('tailbone', 'run', 320, 384),
        op('run', 'marrow', 192, 224),
        arch(op('run', 'pelvis', 320, 384), 128),
        op('pelvis', 'tail_vault', 256, 320),
    ]
    themes = [
        {'id': 'theme:fossil', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': CHITIN,
         'bands': [{'height': 96, 'surface': BASALT}], 'reveal': BONE, 'door': JAW},
        {'id': 'theme:ossuary', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': CALM,
         'bands': [{'height': 64, 'surface': DRESSED}], 'reveal': BONE, 'door': JAW},
        {'id': 'theme:tar', 'wall': BASALT, 'floor': FLOOR, 'ceiling': BONE,
         'bands': [{'height': 96, 'surface': DRESSED}], 'reveal': GIRDER, 'door': JAW},
        {'id': 'theme:cathedral', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': CALM,
         'bands': [{'height': 128, 'surface': BASALT}], 'reveal': BONE, 'door': JAW},
    ]
    opening_finishes(rs, themes, ops, FLOOR, 32)
    exit_frame(by['room:jaws'], 'east', DRESSED, {**GIRDER, 'offset': [16, 24]}, width=256, jamb_width=16)
    form(rs, ops)
    return {'format': 0, 'themes': themes, 'defaults': {'theme': 'theme:fossil', 'ambient': ROOM_AMBIENT},
            'rooms': rs, 'openings': ops}


def form(rs, ops):
    by = {r['id']: r for r in rs}
    spans = door_spans(rs, ops)
    spans['room:jaws'].append((1, 512 - 144, 512 + 144, 0, 272))       # the exit, east wall (edge 1)
    # The palate's channel reaches the south wall: no pier or panel in it.
    spans['room:palate'].append((0, 704, 960, 0, 0))
    fossil = dict(pier_surface=BONE, flank=CHITIN)

    # The Jaws: bone ribs (piers) and flesh bays, a low palate vault with ribs over the teeth.
    hive_bays(by['room:jaws'], spans, bay=320, band=96, frieze=48, **fossil)
    rib_vault(by['room:jaws'], 128, [-1088, -832, -576, -320], axis='x', gap=96, scale=0.35, width=56, spring=96)

    # Palate Hall (painting d07_a): bone ribs on the long walls, flesh bays, the gallery wall above the gallery,
    # the six transverse ridges as a rib vault, and the skull face on the west wall.
    pal = by['room:palate']
    hive_bays(pal, spans, bay=352, band=96, frieze=64, skip=(2, 3), **fossil)
    hive_bays(pal, spans, bay=440, band=320 + 64, frieze=64, skip=(0, 1, 3), piers=False, panel=CALM)
    rib_vault(pal, 256, [-1536, -1792, -2048, -2304, -2560, -2816], axis='x', gap=160, scale=0.3, width=96,
              depth=64, spring=256)
    skull_face(pal, spans)

    for key in ('eye_n', 'eye_s'):
        hive_bays(by['room:' + key], spans, bay=300, band=64, frieze=48, panel=FLESH, **fossil)
    by['room:eye_n']['beams'] = [{'path': [[-2556, y], [-1828, y]], 'width': 48, 'depth': 40, 'bottom': 600,
                                  'surface': BONE} for y in (960, 1280)]
    for key in ('foramen', 'descent', 'tailbone'):
        stripes(by['room:' + key], spans)
    for i in (1, 3):
        wall_surface(by['room:descent'], i, BONE)       # the bone rings round the jaw door and the spine's mouth
    for key, (axis, at, lo, hi, c0, c1) in {
            'foramen': ('y', (-1100, -1400, -1700), -4253, -3809, 384, 0),
            'descent': ('x', (-2700, -2450), -4613, -4249, 256, 0),
            'tailbone': ('x', (2550, 2800, 3050), -4653, -4209, 0, -256)}.items():
        r = by['room:' + key]
        r['beams'] = []
        for v in at:
            # The ceiling over a stair stays level; a rib arch across it 96 under the ceiling.
            path = [[lo, v], [hi, v]] if axis == 'y' else [[v, lo], [v, hi]]
            r['beams'].append({'path': path, 'width': 48, 'depth': 40, 'bottom': r['ceiling'] - 96,
                               'surface': BONE})
    stripes(by['room:gristle'], spans, panels=(FLESH, BONE, CALM))
    hive_bays(by['room:sternum'], spans, bay=264, band=96, frieze=48, **fossil)
    by['room:sternum']['beams'] = [{'path': [[x, -4813], [x, -4049]], 'width': 56, 'depth': 40, 'bottom': -128,
                                    'surface': BONE} for x in (1769, 2169)]

    # Tooth Store and the chapels: niche walls of eaten races (two tiers) on the walls without doors' middles.
    for key in ('tooth_store', 'chapel_n1', 'chapel_n2', 'chapel_s2', 'marrow', 'tail_vault'):
        r = by['room:' + key]
        h = r['ceiling'] - r['floor']
        tier = q((h - 64 - 48 - 24) / 2)
        for i in range(4):
            niche_grid(r, i, spans, 64, 2, tier, cell=200, post=40)
        for i in range(4):
            frieze(r, i, spans, h - 40, 40)

    wall_surface(by['room:chapel_n1'], 3, BONE)

    # The Brain Case: the ossuary proper, niches on every side but the door sides, a ribbed dark dome.
    br = by['room:brain']
    doors = {ngon_side_index(12, 0), ngon_side_index(12, 270)}
    for i in range(12):
        if i in doors:
            continue
        niche_grid(br, i, spans, 64, 2, 232, cell=180, post=40)
    for i in range(12):
        frieze(br, i, spans, 640 - 64, 64)
    br['beams'] = dome_ribs(BRAIN_C, 960, 12, 640, 1024, 0.3, spring=96, crown=False)

    # The Ossuary Nave (painting d07_b): three tiers of niches on both long walls, ribs across a raised vault.
    nave = by['room:nave']
    for i in (0, 2):
        NAVE_LAMPS.extend(niche_grid(nave, i, spans, 64, 3, 224, cell=232, post=48))
    hive_bays(nave, spans, bay=300, band=64, frieze=64, skip=(0, 2), panel=CALM, pier_surface=CHITIN, flank=BONE)
    for i in (0, 2):
        frieze(nave, i, spans, 832 - 64, 64)
    rib_vault(nave, 256, [-4479, -4095, -3711, -3327, -2943], axis='x', gap=96, scale=0.3, width=72, depth=56,
              spring=64)

    # The Atlas, the Nest, the Run, the Grotto: basalt over tar with chitin girder bracing and flesh bays.
    for key, bay in (('atlas', 448), ('nest', 288), ('run', 384), ('grotto', 340)):
        hive_bays(by['room:' + key], spans, bay=bay, band=96, frieze=64, panel=CALM if key != 'grotto' else SKIN,
                  pier_surface=CHITIN, flank=BONE)
    run = by['room:run']
    wall_surface(run, 1, BONE)
    run['beams'] = []
    for y in (-3644, -3132, -2620, -2108):
        run['beams'] += [{'path': [[3203, y], [3585, y]], 'width': 56, 'depth': 48, 'bottom': -520, 'bottom_end': -300,
                          'surface': BONE},
                         {'path': [[3585, y], [3967, y]], 'width': 56, 'depth': 48, 'bottom': -300,
                          'bottom_end': -520, 'surface': BONE}]

    # The Rib Cathedral: bone ribs rise on both long walls to raking arches over the spine and a vault above.
    cath = by['room:cathedral']
    offs = [x + 2303 for x in CATH_RIBS]
    for i in (0, 2):
        o = offs if i == 0 else [3840 - s for s in offs]
        piers_at(cath, i, o, spans, 0, 800, pier=(112, 48))
        bays_between(cath, i, sorted(o), spans, 128, 1024, panel=FLESH if i == 0 else CALM, pier=112)
        frieze(cath, i, spans, 1408 - 96, 96)
    for i in (1, 3):
        hive_bays(cath, spans, bay=512, band=128, frieze=96, skip=tuple(k for k in range(4) if k != i), panel=CALM,
                  **fossil)
    beams = []
    for x in CATH_RIBS:
        beams += [{'path': [[x, -3409], [x, -4431]], 'width': 96, 'depth': 96, 'bottom': 160, 'bottom_end': 640,
                   'surface': BONE},
                  {'path': [[x, -5453], [x, -4431]], 'width': 96, 'depth': 96, 'bottom': 160, 'bottom_end': 640,
                   'surface': BONE}]
    cath['beams'] = beams
    # The vault's own ribs over each arch (kit.rib_vault's raking ribs without a second ceiling level).
    vault_ribs(cath, CATH_RIBS, 768, 1216, 0.2, -5455, -3407)

    # The Pelvis (painting d07_c): niches in two tiers with ember lamps along both ledges, chitin piers elsewhere,
    # a ribbed dome.
    pel = by['room:pelvis']
    south = {ngon_side_index(16, a) for a in (247.5, 270, 292.5)}
    north = {ngon_side_index(16, a) for a in (67.5, 90, 112.5)}
    for i in sorted(south | north):
        PELVIS_LAMPS.extend(c for c in niche_grid(pel, i, spans, 128, 2, 288, cell=200, post=48) if c[2] < 300)
    others = [k for k in range(16) if k not in south | north]
    ngon_piers(pel, PELVIS_C, 1536, 16, pier=(128, 56), frieze=96, skip=south | north, pier_surface=CHITIN,
               flank=BONE)
    for k, i in enumerate(others):
        if k % 2:
            wall_surface(pel, i, BONE)
        p0, ux, uy, ln = edge(pel['outline'], i)
        bays_between(pel, i, [ln / 2], spans, 128, 1152, panel=CALM, pier=128)
    for i in range(16):
        frieze(pel, i, spans, 1536 - 96, 96)
    pel['beams'] = dome_ribs(PELVIS_C, 1536, 16, 640, 1152, 0.35, spring=192, width=72, depth=56, crown=False)


def vault_ribs(r, xs, c, apex, scale, y0, y1, width=64, depth=48):
    """Bone ribs up both leaning sides of a whole-room hipped ceiling (`ceiling_levels: [{ceiling: apex,
    top_scale: [1, scale]}]`) at the given x positions, and across its flat top."""
    mid = (y0 + y1) / 2
    half = (y1 - y0) / 2
    top_half = half * scale
    pad = 10
    for x in xs:
        for sgn in (-1, 1):
            r['beams'].append({'path': [[x, q(mid + sgn * (half - 4))], [x, q(mid + sgn * (top_half + 4))]],
                               'width': width, 'depth': depth, 'bottom': c - depth - pad - 40,
                               'bottom_end': apex - depth - pad, 'surface': BONE})
        r['beams'].append({'path': [[x, q(mid - top_half)], [x, q(mid + top_half)]], 'width': width, 'depth': depth,
                           'bottom': apex - depth - pad, 'surface': BONE})


def skull_face(pal, spans):
    """The west wall of the Palate as the skull's face from inside (painting d07_a): chitin bracing at the ends, two
    eye pits of red membrane framed by bone brows and cheeks above the jaw door, a girder lintel over the door."""
    panels = wall_entry(pal, 3)                 # edge 3: from (-3072, 768) south to (-3072, -768)
    panels += [{'offset': 16, 'length': 128, 'bottom': 96, 'height': 704, 'surface': CHITIN},
               {'offset': 1392, 'length': 128, 'bottom': 96, 'height': 704, 'surface': CHITIN},
               {'offset': 156, 'length': 384, 'bottom': 448, 'height': 256, 'surface': FLESH,
                'notes': 'North eye pit.'},
               {'offset': 996, 'length': 384, 'bottom': 448, 'height': 256, 'surface': FLESH,
                'notes': 'South eye pit.'},
               {'offset': 592, 'length': 352, 'bottom': 352, 'height': 32, 'surface': GIRDER},
               # The bone mask: brow over both eyes, the bridge between them, under-eye bones, the jaw's cheeks.
               {'offset': 156, 'length': 1224, 'bottom': 704, 'height': 96, 'surface': BONE},
               {'offset': 540, 'length': 172, 'bottom': 384, 'height': 320, 'surface': BONE},
               {'offset': 824, 'length': 172, 'bottom': 384, 'height': 320, 'surface': BONE},
               {'offset': 760, 'length': 16, 'bottom': 432, 'height': 176, 'surface': BONE},
               {'offset': 712, 'length': 112, 'bottom': 608, 'height': 96, 'surface': BONE},
               {'offset': 712, 'length': 112, 'bottom': 384, 'height': 48, 'surface': BONE},
               {'offset': 156, 'length': 384, 'bottom': 384, 'height': 64, 'surface': BONE},
               {'offset': 996, 'length': 384, 'bottom': 384, 'height': 64, 'surface': BONE},
               {'offset': 400, 'length': 192, 'bottom': 96, 'height': 288, 'surface': BONE},
               {'offset': 944, 'length': 192, 'bottom': 96, 'height': 288, 'surface': BONE},
               {'offset': 712, 'length': 48, 'bottom': 432, 'height': 176, 'surface': BASALT,
                'notes': 'The nasal pits.'},
               {'offset': 776, 'length': 48, 'bottom': 432, 'height': 176, 'surface': BASALT}]
    beams = pal.setdefault('beams', [])
    for yc in (420, -420):
        # Brow above, cheek below, bone jambs either side of each eye.
        beams.append({'path': [[-3044, yc + 216], [-3044, yc - 216]], 'width': 56, 'depth': 48, 'bottom': 704,
                      'surface': BONE})
        beams.append({'path': [[-3044, yc + 200], [-3044, yc - 200]], 'width': 56, 'depth': 40, 'bottom': 408,
                      'surface': BONE})
        for y in (yc + 212, yc - 212):
            pal['platforms'].append({'at': [-3048, y], 'size': [48, 48], 'base': 448, 'rise': 256,
                                     'surface': BONE, 'top_surface': BONE})
    # The jaw: a bone arch over the door, cheek bones raking from under the eyes down to the jaw's corners.
    beams.append({'path': [[-3040, 200], [-3040, -200]], 'width': 64, 'depth': 56, 'bottom': 384, 'surface': BONE})
    for sgn in (1, -1):
        beams.append({'path': [[-3042, sgn * 560], [-3042, sgn * 232]], 'width': 60, 'depth': 48, 'bottom': 352,
                      'bottom_end': 300, 'surface': BONE})
        beams.append({'path': [[-3042, sgn * 232], [-3042, sgn * 176]], 'width': 60, 'depth': 48, 'bottom': 300,
                      'bottom_end': 96, 'surface': BONE})


def objects():
    ff = 'hh_horn_fire_bowl'
    # Lane BZ (2026-11-28): the atlas, jaw, spine and gallery bowls moved off their doorways and stair heads
    # (tests/deco_clearance.py).
    bowls = [('jaws_w', 'jaws', [-1180, -300]), ('jaws_e', 'jaws', [-1180, 300]),
             ('tooth', 'tooth_store', [-700, -1000]),
             ('brain_1', 'brain', [-3700, 330]), ('brain_2', 'brain', [-3700, -330]), ('brain_3', 'brain', [-4400, 0]),
             ('atlas_n', 'atlas', [-4132, -2338]), ('atlas_s', 'atlas', [-4072, -3492]),
             ('jaw_w', 'nave', [-3270, -4584]), ('jaw_e', 'nave', [-2990, -4174]),
             ('drowned', 'chapel_n1', [-800, -2830]), ('lever', 'chapel_n2', [990, -2830]),
             ('stone', 'chapel_s2', [990, -5580]),
             ('sternum_n', 'sternum', [1680, -4150]), ('sternum_s', 'sternum', [1680, -4712]),
             ('landing_w', 'run', [3300, -4800]), ('landing_e', 'run', [3870, -4800]),
             ('ledge_sw', 'pelvis', [3200, -1300]), ('ledge_se', 'pelvis', [3970, -1300]),
             ('ledge_nw', 'pelvis', [3150, 700]), ('ledge_ne', 'pelvis', [4020, 700]),
             ('vault', 'tail_vault', [3360, 1750])]
    decorations = [{'id': f'deco:fire_{k}', 'room': 'room:' + rm, 'at': at, 'decoration': ff} for k, rm, at in bowls]
    # Cathedral: fire bowls on the aisles in every second rib bay (lit bay, dark bay).
    for k, x in enumerate((-1536, -512, 512)):
        decorations.append({'id': f'deco:fire_aisle_n{k + 1}', 'room': 'room:cathedral', 'at': [x, -3500],
                            'decoration': ff})
        decorations.append({'id': f'deco:fire_aisle_s{k + 1}', 'room': 'room:cathedral', 'at': [x + 512, -5360],
                            'decoration': ff})
    # Lane BZ (2026-11-28): two aisle bowls stood before the chapel and grotto doorways (tests/deco_clearance.py).
    for bz in decorations:
        bz['at'] = {'deco:fire_aisle_n3': [448, -3516], 'deco:fire_aisle_s1': [-832, -5328]}.get(bz['id'], bz['at'])
    # The Atlas's vertebra pads and the Run's vertebrae carry braziers, by turns left and right.
    for k, y in enumerate((-2400, -2900, -3400)):
        decorations.append({'id': f'deco:fire_pad_{k + 1}', 'room': 'room:atlas',
                            'at': [-4240 if k % 2 == 0 else -3822, y], 'decoration': ff})
    for k, y in enumerate((-3900, -3388, -2876, -2364)):
        decorations.append({'id': f'deco:fire_vertebra_{k + 1}', 'room': 'room:run',
                            'at': [3470 if k % 2 == 0 else 3700, y], 'decoration': ff})
    # Cathedral: the spine's ends by the descent and the gate.
    decorations += [{'id': 'deco:fire_spine_w', 'room': 'room:cathedral', 'at': [-1952, -4344], 'decoration': ff},
                    {'id': 'deco:fire_spine_e', 'room': 'room:cathedral', 'at': [1182, -4344], 'decoration': ff}]
    # The palate's gallery bowls stand on the gallery (320).
    decorations += [{'id': 'deco:fire_gallery_w', 'room': 'room:palate', 'at': [-2800, 620], 'decoration': ff},
                    {'id': 'deco:fire_gallery_e', 'room': 'room:palate', 'at': [-1988, 556], 'decoration': ff}]
    decorations += [
        {'id': 'deco:skull_brain_n', 'room': 'room:brain', 'at': [-4031, 700], 'decoration': 'hh_beast_skull',
         'facing': 270},
        {'id': 'deco:skull_brain_w', 'room': 'room:brain', 'at': [-4720, 300], 'decoration': 'hh_beast_skull',
         'facing': 340},
        {'id': 'deco:skull_brain_sw', 'room': 'room:brain', 'at': [-4650, -420], 'decoration': 'hh_beast_skull',
         'facing': 20},
        {'id': 'deco:pool_black', 'room': 'room:grotto', 'at': [-1500, -5900], 'decoration': 'hh_ichor_pool'},
        # Lane BT (the user, 2026-11-27: "this prop blocks the boss ... suspend it"): the rib cage hangs over the
        # Heart, its bottom (400) above the party's heads and the Heart's top (384): the ledge sees and shoots the
        # Tyrant under it, and the Heart stays in melee reach in the Ward's beam, which rises through the cage.
        {'id': 'deco:cage', 'room': 'room:pelvis', 'at': HEART, 'decoration': 'hh_ward_cage', 'height': 400,
         'hangs': True},
        {'id': 'deco:heart', 'room': 'room:pelvis', 'at': HEART, 'decoration': 'hh_ward_heart', 'height': 256,
         'hangs': True},
    ]
    casks = [('eye_n', 'room:eye_n', [-2450, 1340], 'intellect'), ('brain', 'room:brain', [-4031, -500], 'personality'),
             ('stone', 'room:chapel_s2', [420, -6030], 'endurance'), ('marrow', 'room:marrow', [4540, -4680], 'luck')]
    for key, rm, at, stat in casks:
        decorations.append({'id': f'deco:cask_{key}', 'room': rm, 'at': at, 'decoration': f'hh_ichor_cask_{stat}'})
    lights = [
        {'id': 'light:eye_n', 'room': 'room:palate', 'at': [-2960, 348], 'height': 576, 'radius': 760,
         'color': [255, 40, 30], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.2}},
        {'id': 'light:eye_s', 'room': 'room:palate', 'at': [-2960, -348], 'height': 576, 'radius': 760,
         'color': [255, 40, 30], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.22}},
        {'id': 'light:channel', 'room': 'room:palate', 'at': [-2240, -300], 'height': 30, 'radius': 600,
         'color': [255, 60, 40], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.3}},
        {'id': 'light:sky_crack', 'room': 'room:eye_n', 'at': [-2192, 1200], 'height': 560, 'radius': 420,
         'color': [255, 60, 40]},
        {'id': 'light:pool', 'room': 'room:grotto', 'at': list(POOL_C), 'height': 30, 'radius': 800,
         'color': [120, 200, 60], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.15}},
        {'id': 'light:ward2', 'room': 'room:pelvis', 'at': HEART, 'height': 364, 'radius': 1600,
         'color': [255, 38, 21], 'pulse': {'intensity': [0.5, 0.9], 'frequency': 0.68}},
        {'id': 'light:ward2_run', 'room': 'room:run', 'at': [3585, -2000], 'height': 300, 'radius': 700,
         'color': [200, 30, 16], 'pulse': {'intensity': [0.5, 0.9], 'frequency': 0.68}},
    ]
    # The tar's dull red sheen under the bridges (Atlas, Cathedral channels, Run): low warm lights.
    for k, (rm, at, h) in enumerate((('atlas', [-4380, -2800], -740), ('atlas', [-3680, -3200], -740),
                                     ('run', [3321, -3300], -1120), ('run', [3849, -2500], -1120),
                                     ('cathedral', [-1700, -4079], -860), ('cathedral', [1100, -4079], -860),
                                     ('cathedral', [-300, -4783], -860))):
        lights.append({'id': f'light:tar_{k + 1}', 'room': 'room:' + rm, 'at': at, 'height': 40, 'radius': 700,
                       'color': [200, 40, 30], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.12 + 0.02 * k}})
    for k, (rm, at, h, r) in enumerate((('cathedral', [-1536, -4431], 420, 1100), ('cathedral', [0, -4431], 420, 1100),
                                         ('cathedral', [1280, -4431], 420, 1100), ('atlas', [-4031, -2900], 300, 900),
                                         ('jaws', [-1150, 0], 260, 480), ('run', [3585, -3300], 360, 900),
                                         ('run', [3585, -2400], 360, 800))):
        lights.append({'id': f'light:glow_{k + 1}', 'room': 'room:' + rm, 'at': at, 'height': h, 'radius': r,
                       'color': [220, 40, 24], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.2 + 0.03 * k}})
    for k, x in enumerate((-4300, -3700, -3100)):
        lights.append({'id': f'light:trough_{k + 1}', 'room': 'room:nave', 'at': [x, -4431], 'height': 30,
                       'radius': 600, 'color': [255, 60, 90], 'pulse': {'intensity': [0.6, 1.0],
                                                                       'frequency': 0.25 + 0.04 * k}})
    # An ember lamp on the shelf of every niche (paint-over 06 of painting d07_b).
    for k, (x, y, z, _) in enumerate(NAVE_LAMPS):
        lights.append({'id': f'light:nave_niche_{k + 1}', 'room': 'room:nave', 'at': [q(x), q(y)],
                       'height': q(z - 224 / 2 + 72), 'radius': 200, 'color': [255, 100, 40]})
    for k, (x, y, z, _) in enumerate(PELVIS_LAMPS):
        lights.append({'id': f'light:pelvis_lamp_{k + 1}', 'room': 'room:pelvis', 'at': [q(x), q(y)], 'height': q(z),
                       'radius': 240, 'color': [255, 110, 40]})
    for k, a in enumerate((252, 288, 72, 108)):
        x = PELVIS_C[0] + 1380 * math.cos(math.radians(a))
        y = PELVIS_C[1] + 1380 * math.sin(math.radians(a))
        lights.append({'id': f'light:pelvis_niche_{k + 1}', 'room': 'room:pelvis', 'at': [q(x), q(y)],
                       'height': 300, 'radius': 500, 'color': [255, 90, 40],
                       'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.3 + 0.03 * k}})
    monsters = [
        {'id': 'monster:pit_lord', 'room': 'room:sternum', 'at': [2100, -4431], 'monster': 'HH Pit Lord A',
         'group': 70, 'hostile': True, 'facing': 'w'},
        {'id': 'monster:tyrant', 'room': 'room:pelvis', 'at': [3585, 870], 'monster': 'HH Ossuary Tyrant',
         'name': 'The Ossuary Tyrant', 'group': 71, 'hostile': True, 'facing': 's', 'leash': 900,
         'carries': 11407,  # H-106: the first Hunter's Eye, in his corpse
         'notes': 'Lane KD2: leashed to his dais; with his Ward up (ossuary_tyrant.lua) he charged out to the bridge '
                  'and stood in the way, unkillable.'},
        # The Swollen (row 10119, H-63): a giant Bile Bloat drifting over the north tar channel of the cathedral.
        {'id': 'monster:swollen', 'room': 'room:cathedral', 'at': [-172, -4079], 'monster': 'HH The Swollen',
         'name': 'The Swollen', 'group': 75, 'hostile': True, 'above_floor': 384, 'leash': 1400, 'facing': 's'},
    ]
    for k in range(3):
        monsters.append({'id': f'monster:nest_{k + 1}', 'room': 'room:nest', 'at': [-5500 + 220 * k, -2700 - 150 * k],
                         'monster': 'HH Gloamer B', 'group': 73, 'hostile': True, 'facing': 'e'})
    spawns = [
        {'id': 'spawn:jaws', 'room': 'room:jaws', 'at': [-700, 0], 'slot': 2},
        {'id': 'spawn:palate_s', 'room': 'room:palate', 'at': [-1800, -400], 'slot': 2},
        {'id': 'spawn:palate_w', 'room': 'room:palate', 'at': [-2700, -100], 'slot': 2},
        {'id': 'spawn:eye_n', 'room': 'room:eye_n', 'at': [-2192, 1150], 'slot': 3},
        {'id': 'spawn:brain', 'room': 'room:brain', 'at': [-4200, 200], 'slot': 2},
        {'id': 'spawn:brain_bloat', 'room': 'room:brain', 'at': [-4300, -300], 'slot': 3},
        {'id': 'spawn:nave_w', 'room': 'room:nave', 'at': [-4200, -4150], 'slot': 2},
        {'id': 'spawn:nave_e', 'room': 'room:nave', 'at': [-3300, -4150], 'slot': 2},
        {'id': 'spawn:gristle', 'room': 'room:gristle', 'at': [-2300, -3183], 'slot': 1},
        {'id': 'spawn:aisle_n', 'room': 'room:cathedral', 'at': [0, -3660], 'slot': 2},
        {'id': 'spawn:aisle_s', 'room': 'room:cathedral', 'at': [-1000, -5200], 'slot': 2},
        {'id': 'spawn:cath_bloat_w', 'room': 'room:cathedral', 'at': [-1600, -3660], 'slot': 3},
        {'id': 'spawn:cath_bloat_e', 'room': 'room:cathedral', 'at': [1000, -5200], 'slot': 3},
        {'id': 'spawn:lever', 'room': 'room:chapel_n2', 'at': [705, -3000], 'slot': 2},
        {'id': 'spawn:grotto', 'room': 'room:grotto', 'at': [-800, -5650], 'slot': 1},
        {'id': 'spawn:stone', 'room': 'room:chapel_s2', 'at': [705, -5800], 'slot': 2},
        {'id': 'spawn:landing', 'room': 'room:run', 'at': [3585, -4600], 'slot': 1},
    ]
    gz = 'hh_hoard_gizzard'
    chests = [
        {'id': 'chest:tooth', 'room': 'room:tooth_store', 'at': [-960, -800], 'decoration': gz, 'facing': 0,
         'treasure_level': 5, 'random_items': 2},
        {'id': 'chest:eye_s', 'room': 'room:eye_s', 'at': [-2450, -1340], 'decoration': gz, 'facing': 90,
         'treasure_level': 6, 'random_items': 3, 'gold': 3000},
        {'id': 'chest:nest', 'room': 'room:nest', 'at': [-5640, -3240], 'decoration': gz, 'facing': 45,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:drowned', 'room': 'room:chapel_n1', 'at': [-1380, -2830], 'decoration': gz, 'facing': 270,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:stone', 'room': 'room:chapel_s2', 'at': [990, -6030], 'decoration': gz, 'facing': 90,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:marrow', 'room': 'room:marrow', 'at': [4540, -4380], 'decoration': gz, 'facing': 180,
         'treasure_level': 6, 'random_items': 3, 'gold': 4000},
        {'id': 'chest:vault_w', 'room': 'room:tail_vault', 'at': [3420, 1560], 'decoration': 'hh_war_coffer',
         'facing': 0, 'treasure_level': 6, 'random_items': 4, 'gold': 6000},
        {'id': 'chest:vault_e', 'room': 'room:tail_vault', 'at': [3750, 1560], 'decoration': 'hh_war_coffer',
         'facing': 180, 'treasure_level': 6, 'random_items': 4, 'gold': 6000},
    ]
    doors = [
        {'id': 'door:brain', 'opening': 'open:palate_brain', 'kind': 'slide_up', 'leaves': 2, 'surface': JAW,
         'speed': 160},
        {'id': 'door:nave_jaw', 'opening': 'open:nave_descent', 'kind': 'slide_up', 'leaves': 2, 'surface': JAW,
         'speed': 160},
        {'id': 'door:sternum', 'opening': 'open:cathedral_sternum', 'kind': 'slide_up', 'surface': BONE,
         'speed': 96},
        {'id': 'door:vault', 'opening': 'open:pelvis_tail_vault', 'kind': 'slide_up', 'leaves': 2, 'surface': JAW,
         'speed': 96},
        {'id': 'door:eye_s', 'opening': 'open:palate_eye_s', 'secret': True, 'surface': CHITIN, 'tile': True},
        {'id': 'door:marrow', 'opening': 'open:run_marrow', 'secret': True, 'surface': BASALT, 'tile': True},
    ]
    plates = [
        {'id': 'plate:spine', 'room': 'room:cathedral', 'outline': rect(-2240, -4560, -2080, -4300)},
        {'id': 'plate:run', 'room': 'room:run', 'outline': rect(3457, -4100, 3713, -3980)},
        {'id': 'plate:ledge', 'room': 'room:pelvis', 'outline': rect(3457, -1780, 3713, -1660)},
        # The tops of the flights out of the tar (evt:tar_off).
        {'id': 'plate:atlas_w', 'room': 'room:atlas', 'outline': rect(-4660, -2314, -4547, -2186)},
        {'id': 'plate:atlas_e', 'room': 'room:atlas', 'outline': rect(-3515, -2314, -3402, -2186)},
        {'id': 'plate:run_w', 'room': 'room:run', 'outline': rect(3257, -4230, 3385, -4147)},
        {'id': 'plate:run_e', 'room': 'room:run', 'outline': rect(3785, -4230, 3913, -4147)},
    ]
    for side, (y0, y1) in CHANNEL_Y.items():
        y = (y0 + y1) // 2
        for k, (a, b) in enumerate(CHANNEL_FLIGHT):
            x0, x1 = (b + 4, b + 64) if b > a else (b - 64, b - 4)
            plates.append({'id': f'plate:cath_{side}{k + 1}', 'room': 'room:cathedral',
                           'outline': rect(x0, y - 60, x1, y + 60)})
    for k, x in enumerate((2900, 4270, 3585)):
        plates.append({'id': f'plate:pelvis_s{k + 1}', 'room': 'room:pelvis', 'outline': rect(x - 64, -1180, x + 64,
                                                                                             -1104)})
    for k, x in enumerate((3300, 3870)):
        plates.append({'id': f'plate:pelvis_n{k + 1}', 'room': 'room:pelvis', 'outline': rect(x - 64, 504, x + 64,
                                                                                             576)})
    switches = [hive_button(id='switch:lever', room='room:chapel_n2', wall='north', along=0.5, height=170)]
    # Lane BT: the Hive button's light (the button's middle is (705, -2735) on the chapel's north wall).
    lights.append(button_light('switch:lever', 'room:chapel_n2', [705, -2783], 170))
    ladders = [{'id': 'ladder:eye_s', 'room': 'room:palate', 'at': [-1950, -766], 'facing': 's', 'height': 320,
                'floor_height': 0, 'exit': [-1950, -890], 'surface': BONE}]
    # Lane TY: right-click inspect and the ward link to the Tyrant's group (71).
    destructibles = [{'id': 'destructible:heart2', 'of': 'deco:heart', 'hp': 1000, 'material': 'glass',
                      'on_destroyed': 'evt:ward2_broken', 'title': 'Ward Heart II',
                      'description': 'While it beats, the Ossuary Tyrant cannot be harmed.', 'wards': {'group': 71}}]
    sounds = [{'id': 'sound:ward2', 'room': 'room:pelvis', 'at': HEART, 'height': 300, 'sound': 'hesper/hh_amb_ward.wav',
               'radius': 4200, 'inner_radius': 700, 'volume': 0.6}]
    return {'format': 0, 'start': {'room': 'room:jaws', 'at': [-200, 0], 'facing': 'w'},
            'doors': doors, 'lights': lights, 'monsters': monsters, 'spawns': spawns, 'chests': chests,
            'decorations': decorations, 'plates': plates, 'switches': switches, 'ladders': ladders,
            'destructibles': destructibles, 'sounds': sounds,
            'exits': [{'id': 'exit:door', 'room': 'room:jaws', 'wall': 'east', 'size': [256, 256], 'surface': JAW,
                       'to': 'exit:kreegfall'}]}, casks, chests


def wiring(casks, chests):
    dead = lambda g: {'kills': {'group': g}}  # noqa: E731
    tide = (
        'if IsAtLeast(MapVar("tide"), 1) then\n'
        '    SetValue(MapVar("tide"), 0)\n'
        '    evt.SummonMonsters(1, 1, 1, 2780, -930, -1152, 72, 0)\n'
        '    evt.SummonMonsters(1, 1, 1, 3200, 330, -1152, 72, 0)\n'
        'else\n'
        '    SetValue(MapVar("tide"), 1)\n'
        '    evt.SummonMonsters(1, 1, 1, 4390, -930, -1152, 72, 0)\n'
        '    evt.SummonMonsters(1, 1, 1, 3970, 330, -1152, 72, 0)\n'
        'end')
    beam_down = [{'hide': 'platform:beam2'}, {'lights_off': ['light:ward2', 'light:ward2_run']}]
    tar_levels = ['level:atlas_tar', 'level:run_w', 'level:run_e', 'level:tar_w', 'level:tar_e', 'level:tar_s'] + \
        [f'level:tar_{s}{k + 1}' for s in CHANNEL_Y for k in range(3)]
    tar_plates = ['plate:atlas_w', 'plate:atlas_e', 'plate:run_w', 'plate:run_e', 'plate:pelvis_s1',
                  'plate:pelvis_s2', 'plate:pelvis_s3', 'plate:pelvis_n1', 'plate:pelvis_n2'] + \
        [f'plate:cath_{s}{k + 1}' for s in CHANNEL_Y for k in range(3)]
    ev = [
        {'id': 'evt:arrive', 'preset': 'text', 'trigger': 'load', 'once': True,
         'text': "The Ossuary of the Eaten. The Leviathan's bones are full of other bones."},
        {'id': 'evt:exit', 'preset': 'exit', 'source': 'exit:door', 'title': 'Kreegfall'},
        {'id': 'evt:brain_door', 'preset': 'door', 'source': 'door:brain', 'title': 'Jaw door'},
        {'id': 'evt:nave_door', 'preset': 'door', 'source': 'door:nave_jaw', 'title': 'Jaw door'},
        {'id': 'evt:eye_s_door', 'preset': 'door', 'source': 'door:eye_s', 'title': 'Bone leaf'},
        {'id': 'evt:marrow_door', 'preset': 'door', 'source': 'door:marrow', 'title': 'Bone leaf'},
        {'id': 'evt:sternum_gate', 'preset': 'door', 'source': 'door:sternum', 'title': 'Rib gate',
         'condition': {'map_var': 'gate_up'}, 'action': 'open',
         'locked_text': "A gate of fused ribs, lifted from elsewhere: a button in one of the cathedral's chapels, "
                        'perhaps.'},
        {'id': 'evt:lever', 'preset': 'switch', 'source': 'switch:lever', 'title': 'Button', 'opens': ['door:sternum'],
         'sets': {'map_var': 'gate_up'}, 'text': 'Far off, bone grinds on bone.'},
        {'id': 'evt:vault', 'preset': 'door', 'source': 'door:vault', 'title': 'Bone jaw', 'condition': dead(71),
         'action': 'open', 'locked_text': 'A jaw of bone, clenched shut. It will not open while the Tyrant lives.'},
        {'id': 'evt:atlas_rise', 'preset': 'script', 'trigger': 'step', 'source': 'platform:atlas_bridge',
         'once': True,
         'effects': [{'summon': {'slot': 1, 'at': [-4380, -2700, -768], 'count': 2, 'group': 72}},
                     {'summon': {'slot': 1, 'at': [-3680, -3100, -768], 'count': 1, 'group': 72}},
                     {'text': 'The tar heaves. Something rises from it.'}]},
        {'id': 'evt:spine_rise', 'preset': 'script', 'trigger': 'step', 'source': 'plate:spine', 'once': True,
         'effects': [{'summon': {'slot': 1, 'at': [-1700, -4079, -896], 'count': 2, 'group': 72}},
                     {'summon': {'slot': 1, 'at': [-200, -4783, -896], 'count': 2, 'group': 72}}]},
        {'id': 'evt:run_rise', 'preset': 'script', 'trigger': 'step', 'source': 'plate:run', 'once': True,
         'effects': [{'summon': {'slot': 1, 'at': [3321, -3000, -1152], 'count': 2, 'group': 72}},
                     {'summon': {'slot': 1, 'at': [3849, -2600, -1152], 'count': 1, 'group': 72}}]},
        # The tar burns: 12 Body damage every 2 s while the party's feet are on its floor (pools.py; the step events only
        # say the line at once).
        {'id': 'evt:tar_on', 'preset': 'script', 'trigger': 'step', 'source': tar_levels[0], 'sources': tar_levels[1:],
         'effects': [{'set': {'var': {'map_var': 'in_tar'}, 'value': 1}}, {'text': 'The tar drags at you and burns!'}]},
        {'id': 'evt:tar_off', 'preset': 'script', 'trigger': 'step', 'source': tar_plates[0], 'sources': tar_plates[1:],
         'effects': [{'set': {'var': {'map_var': 'in_tar'}, 'value': 0}}]},
        {'id': 'evt:tar', 'preset': 'script', 'trigger': 'timer', 'every': 2,
         'effects': [pools.guard(rooms()['rooms'], tar_levels, 'in_tar', 'The tar drags at you and burns!'),
                     {'damage': {'amount': 12, 'kind': 'body'}}]},
        {'id': 'evt:ledge', 'preset': 'script', 'trigger': 'step', 'source': 'plate:ledge', 'once': True,
         'effects': [{'set': {'var': {'map_var': 'in_pelvis'}, 'value': 1}},
                     {'text': 'The Ossuary Tyrant rises from a throne of ribs. Between you, on a bone island, the '
                              'second Ward Heart beats. While it beats, nothing can harm him.'}]},
        {'id': 'evt:tar_rise', 'preset': 'script', 'trigger': 'timer', 'every': 15,
         'condition': {'all': [{'map_var': 'in_pelvis'}, {'not': {'map_var': 'ward_down'}}]},
         'effects': [{'lua': tide}],
         'notes': 'While the Ward stands two Gloamers rise every 15 s, by turns west and east of the bridges.'},
        {'id': 'evt:ward2_broken', 'preset': 'script', 'trigger': 'call',
         'condition': {'not': {'qbit': WARD2_BIT}},
         # Lane VO: no text; the Lantern's Second Ward line plays after the cinematic.
         'effects': [{'lua': 'Hesper.wardBroken(2)'}, {'set': {'var': {'map_var': 'ward_down'}, 'value': 1}},
                     {'cinematic': {'id': 'cinematic:ward2_falls', 'then': 'evt:beam2_down'}}]},
        {'id': 'evt:beam2_down', 'preset': 'script', 'trigger': 'call', 'effects': beam_down},
        {'id': 'evt:ward2_spent', 'preset': 'script', 'trigger': 'load', 'condition': {'qbit': WARD2_BIT},
         'effects': [{'destroy': 'destructible:heart2'}, {'set': {'var': {'map_var': 'ward_down'}, 'value': 1}},
                     *beam_down]},
        {'id': 'evt:tyrant_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': dead(71), 'opens': ['door:vault'],
         'effects': [{'set': {'var': {'map_var': 'in_pelvis'}, 'value': 0}}],   # lane VO: the Lantern speaks
         'notes': "The Tyrant's kill hook (lane W/K10) pays the Tyrant's Scythe and sets d07_cleared."},
        {'id': 'evt:black_pool', 'preset': 'script', 'source': 'deco:pool_black',
         'effects': [{'lua': f"Hesper.drinkFont('black_pool', {cog('deco:pool_black')}, 1, 74)"}],
         'notes': 'Lane K10 hook: Hive Sight for 2 hours and a wave of 6-8 Gloamers (slot 1), once a day.'},
    ]
    for c in chests:
        key = c['id'].split(':')[1]
        ev.append({'id': f'evt:chest_{key}', 'preset': 'chest', 'source': c['id'], 'title': 'Chest'})
    for key, _, _, stat in casks:
        ev.append({'id': f'evt:cask_{key}', 'preset': 'script', 'source': f'deco:cask_{key}',
                   'effects': [{'lua': f"Hesper.drinkCask('{stat}', {cog('deco:cask_' + key)})"}],
                   'notes': 'Lane K10 owns the cask hook (+4 to the drinker, once).'})
    shots = [
        {'at': [3330, -760, -620], 'look_at': [3585, -333, -600], 'seconds': 0.75, 'fov': 74},
        {'at': [3300, -900, -760], 'look_at': [3585, -333, 900], 'seconds': 1.5, 'easing': 'smooth',
         'keys': [{'at': [3420, -700, -700], 'look_at': [3585, -333, -560], 'seconds': 1.5}]},
        {'party': True, 'seconds': 0.4},
    ]
    return {'format': 0, 'variables': ['in_tar', 'in_pelvis', 'ward_down', 'gate_up', 'tide'], 'events': ev,
            'cinematics': [{'id': 'cinematic:ward2_falls', 'shots': shots,
                            'cues': [{'at': 0.42, 'event': 'evt:beam2_down'},
                                     {'at': 0.44, 'shake': 0.8, 'seconds': 1.0}]}]}


if __name__ == '__main__':
    rooms_data = rooms()
    objs, casks, chests = objects()
    dump(os.path.join(HERE, 'rooms.yml'), rooms_data)
    dump(os.path.join(HERE, 'objects.yml'), objs)
    dump(os.path.join(HERE, 'wiring.yml'), wiring(casks, chests))
    print('wrote rooms.yml objects.yml wiring.yml')
