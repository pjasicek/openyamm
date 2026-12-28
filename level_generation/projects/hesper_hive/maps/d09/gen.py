#!/usr/bin/env python3
"""D09 Hellwyrm Roost (hh_d09.blv, map 9219, optional): writes rooms.yml, objects.yml, wiring.yml of this Studio
project.

Built by lane V-D1 (its D09 fork) from lane K3b's plan (PLAN.md, plan.py: outlines, floors, ceilings, links) and the
paintings concept/map2/art/d09_a..c (the Roost, the Whelp Warrens, the Lava Falls Grotto): columnar black basalt over
lava falls, cracked glowing crust floors, bone nests with glowing eggs. Caves would be one texture top to bottom, so
every cave wall is split into three bands (a glowing crust foot, rough basalt, dressed basalt above: the 45 % rule of
lanes KD2); the keepers' rooms carry Kreegan chitin bracing. Generated files: change this script, then run it, `oymap
fmt` and `oymap validate`.

The Roost: a lava lake (the room's own floor, -896, `lavatyl`: the game burns a party standing on it) under walkable
rock at -512. The shore, perch C and the crown ledge are raised levels and never crumble; perches N and S and bridges
b2-b5 are floating platforms over the lake (a basalt column or an arch under each, `part_of` it), each a destructible.
Bridge b1 never crumbles. The Matriarch's breath cracks the piece the party stands on (map script: a position check
against each piece's box, since step events on floating platform tops never fire), with a 2 s warning (shake, crack
light, text) before `evt.DestroyDestructible`; a party that falls wades out south through the Slag Tunnel.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from common import ROOM_AMBIENT, opening_finishes, exit_frame, ngon, rect, surf, dump, q  # noqa: E402
from kit import (CHITIN, GIRDER, CALM, SKIN, BONE, HORN, BASALT, DRESSED, OBSIDIAN, CRUST, GRATE, ICHOR, TAR,  # noqa
                 door_spans, hive_bays, horn, arch, VEINED)
import map2_rows  # noqa: E402

LAVA = {'texture': 'lavatyl', 'size': [128, 128], 'liquid': 'lava'}
# The cave's own rock on a 128 grid (MAP2_PLAN.md "Tiling and seams"): each picture at half size, so every room length,
# band and opening of this map is a whole number of repeats. Dressed masonry (hh_basblk) shows bricks and is kept to
# the keepers' rooms; the caves' third material is the black glass (hh_obsflr), as the Wyrm Cliffs' face.
G = 128


def rock(texture):
    return {'texture': texture, 'size': [256, 256], 'scale': 0.5}


RB, RO, RC, RBONE = rock('hh_basraw'), rock('hh_obsflr'), rock('hh_lavacrt'), rock('hh_bone')
# V-DL (#23): rough basalt at its own size for the columns and the grotto's walls: at half size its streaks read as
# stripes down the tapered columns and as red brickwork on the walls (organic: cut anywhere, no grid needed).
RB1 = {'texture': 'hh_basraw', 'size': [256, 256]}
GLASS = {'texture': 'hh_glascl', 'size': [256, 256]}     # black volcanic glass (V-T): the grotto's dark walls

ROOST = rect(-7680, -2304, -4608, 2304)
SHORE = rect(-5248, -2304, -4608, 2304)
CROWN = rect(-7680, -1600, -7040, 2304)
PERCH_C, PERCH_N, PERCH_S = (-5888, 0), (-5888, 1152), (-5888, -1152)
PERCH_R = 334                                # an 8-gon whose sides are 256 long (two repeats)
AP = 309                                     # its flat side from its centre
# Bridges end on the perches' flat sides and the levels' edges (no overlap with a floor under them).
BRIDGES = {'b1': rect(-5579, -128, -5248, 128), 'b2': rect(-6016, 309, -5760, 843),
           'b3': rect(-6016, -843, -5760, -309), 'b4': rect(-7040, 1024, -6197, 1280),
           'b5': rect(-7040, -1280, -6197, -1024)}
LAKE = -896                                  # the plan's -1280 hid the lake under the ledges' edge
TOP = -512                                   # the walkable rock's top
# The crumbling pieces in their destructible order (the Lua position check names them by this index).
PIECES = ['b2', 'b3', 'b4', 'b5', 'perch_n', 'perch_s']
NESTS = {'perch_n': PERCH_N, 'perch_s': PERCH_S}
WARREN_NESTS = [(-4700, 3300), (-3800, 3300), (-4250, 3800)]
COLUMNS = [(-6208, -3648), (-5568, -3392), (-3968, -3392), (-3456, -3648)]   # free-standing columns, 128 square
FALLS_X = [-6080, -5312, -4544, -3904]       # the grotto's four falls (left edges, on the south wall's grid)
MATRIARCH_AT = [-7360, 600]
SEEP_C = (-2720, -3520)


def mon(*wanted):
    """The first descriptor V-W's monsters.yml has, else map2_rows' stand-in for the first."""
    known = map2_rows.descriptors()
    for w in wanted:
        if w in known:
            return w
    return map2_rows.row(wanted[0])


def cog(key, kind='decorations'):
    """A decoration's number in the built map (ids.lock.yml keeps it once given); 0 before the first build."""
    import yaml
    path = os.path.join(HERE, 'ids.lock.yml')
    if not os.path.exists(path):
        return 0
    lock = yaml.safe_load(open(path)) or {}
    return (lock.get(kind) or {}).get(key, 0)


def room(key, name, outline, floor, ceiling, theme, **details):
    return {'id': 'room:' + key, 'name': name, 'outline': outline, 'floor': floor, 'ceiling': ceiling,
            'theme': 'theme:' + theme, **details}


def op(a, b, width, height=288, key=None, **details):
    return {'id': f'open:{key or a + "_" + b}', 'from': 'room:' + a, 'to': 'room:' + b, 'width': width,
            'height': height, **details}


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


def taken_on(spans, r, i):
    return [(a, b) for e, a, b, _, _ in spans.get(r['id'], []) if e == i]


def stripes(r, spans, panels=(RB, RC, RB), gap=G, width=2 * G, skip=()):
    """Full-height strips on every wall of a sloped room (a ramp takes no bands): rough basalt between crust and
    dressed basalt strips by turns, clear of the openings."""
    for i in range(len(r['outline'])):
        if i in skip:
            continue
        p0, ux, uy, ln = edge(r['outline'], i)
        taken = taken_on(spans, r, i)
        x, k = float(G), 0
        out = wall_entry(r, i)
        while x + width <= ln - gap:
            if free(x, x + width, taken, 16):
                out.append({'offset': q(x), 'length': width, 'surface': panels[k % len(panels)]})
                k += 1
            x += width + gap


def cave_bands(r, foot=RC, foot_h=G, mid=RB, top_h=None):
    """The room's own three bands: a foot, rough basalt, black glass above (the theme's wall, `top_h` tall, by default
    about a third of the wall), every height on the 128 grid."""
    h = r['ceiling'] - r['floor']
    top_h = top_h if top_h is not None else max(G, round(h * 0.35 / G) * G)
    bands = [{'height': foot_h, 'surface': foot}]
    if h - top_h > foot_h + 32:
        bands.append({'height': h - top_h, 'surface': mid})
    r['bands'] = bands


def fang(at, base, length, width=72, surface=GLASS):
    # (V-DL, LOOK_BACKLOG #23: rough basalt; the black glass's veins read as stripes down the tapered faces.)
    """A basalt column hanging from `base + length` down to `base` (a block narrow at its foot)."""
    return {'at': at, 'size': [12, 12], 'top_size': [width, width], 'base': base, 'rise': length, 'surface': surface,
            'top_surface': surface}


def columns_along(r, i, spans, lo, hi, local_floor, top, step=3, size=(G, G), surface=RO, flank=RB, margin=24):
    """Basalt columns against edge i of room r between offsets lo and hi, one every `step` grid cells, standing on the
    floor at `local_floor` (absolute) up to `top` (absolute): the painting's columns between the rough rock. Each column
    one block, its edges on the wall's 128 grid, its height whole repeats."""
    p0, ux, uy, ln = edge(r['outline'], i)
    nx, ny = -uy, ux
    taken = taken_on(spans, r, i)
    facing = round(math.degrees(math.atan2(uy, ux)) % 180, 2)
    w, d = size
    out = []
    k0 = math.ceil(lo / G)
    for k in range(k0, int(hi // G)):
        a = k * G
        if (k - k0) % step or a + w > hi or not free(a, a + w, taken, margin):
            continue
        s = a + w / 2
        cx, cy = p0[0] + ux * s + nx * (d / 2 + 1), p0[1] + uy * s + ny * (d / 2 + 1)
        out.append({'at': [q(cx), q(cy)], 'size': [w, d], 'rise': top - local_floor, 'facing': facing,
                    'surface': surface, 'end_surface': flank, 'top_surface': surface})
    r.setdefault('platforms', []).extend(out)


def roost_pieces():
    """Floating platforms of the Roost over the lake: the perches N and S on their basalt columns, the bridges with
    arches under them; every crumbling one with its parts (`part_of`). Slabs a whole repeat (128) thick."""
    plats, beams = [], []
    for key in ('perch_n', 'perch_s'):
        c = NESTS[key]
        pid = f'platform:{key}'
        plats.append({'id': pid, 'outline': ngon(c, PERCH_R, 8), 'base': TOP - G - LAKE, 'rise': G,
                      'surface': RB, 'top_surface': RC, 'bottom_surface': RB,
                      'notes': 'A crumbling perch (destructible): a whelp nest on it.'})
        plats.append({'outline': ngon(c, 240, 8), 'rise': TOP - G - LAKE, 'surface': RO, 'top_surface': RB,
                      'part_of': pid, 'notes': 'The perch\'s column, out of the lava.'})
        # The nest: a ring of bone tusks round the eggs (painting d09_b's nests).
        for k in range(7):
            a = math.radians(k * 360 / 7 + 10)
            for p in horn([q(c[0] + 150 * math.cos(a)), q(c[1] + 150 * math.sin(a))], height=150 + 30 * (k % 2),
                          base=40, surface=BONE, foot=TOP - LAKE):
                plats.append({**p, 'part_of': pid})
    for key, o in BRIDGES.items():
        xs, ys = [p[0] for p in o], [p[1] for p in o]
        along_x = (max(xs) - min(xs)) > (max(ys) - min(ys))
        pid = f'platform:{key}'
        plats.append({'id': pid, 'outline': o, 'base': TOP - G - LAKE, 'rise': G, 'surface': RB,
                      'top_surface': RC, 'bottom_surface': RB,
                      'notes': 'A rock bridge (b1 never crumbles).' if key == 'b1' else 'A crumbling rock bridge.'})
        # The arch under it: two raking ribs from the ends up to the slab's middle (painting d09_a).
        if along_x:
            y = (min(ys) + max(ys)) // 2
            x0, x1 = min(xs) + 8, max(xs) - 8
            mid = (x0 + x1) // 2
            path_a, path_b = [[x0, y], [mid, y]], [[x1, y], [mid, y]]
            width = max(ys) - min(ys) - 64
        else:
            x = (min(xs) + max(xs)) // 2
            y0, y1 = min(ys) + 8, max(ys) - 8
            mid = (y0 + y1) // 2
            path_a, path_b = [[x, y0], [x, mid]], [[x, y1], [x, mid]]
            width = max(xs) - min(xs) - 64
        for n, path in enumerate((path_a, path_b)):
            # (the second rib 16 narrower: the two ribs' sides never share a plane, so no pattern step at the crown)
            # Shallow arches: a party wading in the lake passes under every bridge (its ribs 216 over the lake).
            b = {'path': path, 'width': width - 16 * n, 'depth': 48, 'bottom': LAKE + 216, 'bottom_end': TOP - G - 48,
                 'surface': RB}
            if key != 'b1':
                b['part_of'] = pid
            beams.append(b)
    return plats, beams


MIDS = {}                                     # opening id -> (x, y, outward normal of its `from` wall)


def door_points(key, out=160):
    """A point either side of an opening's middle: (in its `from` room, in its `to` room)."""
    x, y, (nx, ny) = MIDS['open:' + key]
    return (q(x - nx * out), q(y - ny * out)), (q(x + nx * (out + 32)), q(y + ny * (out + 32)))


def sill_thresholds(rs, themes, ops):
    """Each doorway's floor (its threshold) in a material neither room's floor has: the Studio lays a threshold's
    picture turned with its wall, so the same texture as the floor would step its pattern at the jamb line (MAP2_PLAN.md
    "Tiling and seams"); a sill of another rock meets the floors on the jamb line, a structural line."""
    floor = {t['id']: t['floor']['texture'] for t in themes}
    by = {r['id']: r for r in rs}
    for o in ops:
        if o.get('in') == 'floor':
            continue
        used = {floor[by[o['from']]['theme']], floor[by[o['to']]['theme']]}
        o['threshold'] = next(sf for sf in (RO, RB, RC) if sf['texture'] not in used)


def grid_openings(rs, ops):
    """Puts each opening's jambs on the 128 grid of both its walls (MAP2_PLAN.md "Tiling and seams": a wall's pieces
    round an opening each start the picture at their own end, so a jamb off the grid steps the pattern). Finds the
    facing walls as kit.door_spans does and sets `along`; an opening with `along` given is left alone."""
    by = {r['id']: r for r in rs}
    for o in ops:
        if o.get('in') == 'floor':
            continue
        a, b = by[o['from']], by[o['to']]
        best = None
        for i in range(len(a['outline'])):
            p0, ux, uy, ln = edge(a['outline'], i)
            nx, ny = uy, -ux
            for j in range(len(b['outline'])):
                r0, vx, vy, lb = edge(b['outline'], j)
                if ux * vx + uy * vy > -0.999:
                    continue
                gap = (r0[0] - p0[0]) * nx + (r0[1] - p0[1]) * ny
                if not 0.5 <= gap <= 512.5:
                    continue
                t0 = (r0[0] - p0[0]) * ux + (r0[1] - p0[1]) * uy
                t1 = t0 + vx * lb * ux + vy * lb * uy
                lo, hi = max(0.0, min(t0, t1)), min(ln, max(t0, t1))
                if hi - lo > 1 and (best is None or hi - lo > best[0]):
                    best = (hi - lo, lo, hi, p0, (ux, uy), r0, (vx, vy), gap)
        if best is None:
            continue
        _, lo, hi, p0, (ux, uy), r0, (vx, vy), gap = best
        nx, ny = uy, -ux
        if 'along' in o or o['width'] == 'full':
            t = lo + (hi - lo) * o.get('along', 0.5)
            MIDS[o['id']] = (q(p0[0] + ux * t), q(p0[1] + uy * t), (nx, ny))
            continue
        w = o['width']
        centre = (lo + hi) / 2
        choices = []
        for k in range(int(lo // G) - 1, int(hi // G) + 2):
            jamb = k * G
            if jamb < lo + 16 or jamb + w > hi - 16:
                continue
            # The same jamb along the other room's wall (from its own start corner, the far end of the opening).
            px, py = p0[0] + ux * (jamb + w), p0[1] + uy * (jamb + w)
            jb = (px - r0[0]) * vx + (py - r0[1]) * vy
            both = abs(jb - round(jb / G) * G) < 0.5
            choices.append((not both, abs(jamb + w / 2 - centre), jamb))
        if choices:
            _, _, jamb = min(choices)
            o['along'] = round((jamb + w / 2 - lo) / (hi - lo), 6)
        t = lo + (hi - lo) * o.get('along', 0.5)
        MIDS[o['id']] = (q(p0[0] + ux * t), q(p0[1] + uy * t), (nx, ny))


# The Roost's overlook (an accepted plan change, maps/d09/STATUS.md): a ledge of rock on the shore's south end against
# the east wall, 448 over the shore, reached by a flight; its parapets keep anyone from jumping off. Painting d09_a's
# view is from above the ledges, and no camera at the shore's height shows the lake.
OVER_TOP = -64
OVERLOOK = [
    # One L-shaped ledge (the overlook and the flight's landing), 2 off the south and east walls: a side in a wall's
    # plane, or two blocks' sides in one plane, step the pattern.
    {'id': 'platform:overlook', 'outline': [[-5152, -2302], [-4610, -2302], [-4610, -1408], [-4864, -1408],
                                            [-4864, -2112], [-5152, -2112]],
     'rise': OVER_TOP - LAKE, 'surface': RB, 'top_surface': RO, 'notes': 'The overlook (painting d09_a\'s view).'},
]
OVERLOOK_FLIGHTS = [{'from': [-5056, -1216], 'to': [-5056, -2112], 'to_height': OVER_TOP, 'width': 192}]
# The overlook's rail: a low bone curb and bone bars 192 high every 64 (gaps 48, narrower than a party), so the view
# west over the lake stays open (a solid parapet 160 high filled the painting camera's frame) and nobody jumps off.
OVERLOOK_PARAPETS = [
    {'path': [[-4848, -2096], [-4848, -1424]], 'height': 48, 'thickness': 32, 'surface': BONE},
    {'path': [[-4848, -1424], [-4626, -1424]], 'height': 48, 'thickness': 32, 'surface': BONE},
    {'path': [[-5136, -2286], [-5136, -2128]], 'height': 48, 'thickness': 32, 'surface': BONE},
    {'path': [[-4944, -2128], [-4880, -2128]], 'height': 48, 'thickness': 32, 'surface': BONE},
]
OVERLOOK.extend(
    {'at': [x, y], 'size': [12, 12], 'base': OVER_TOP - LAKE, 'rise': 192, 'surface': BONE, 'top_surface': BONE,
     'part_of': 'platform:overlook'}
    for x, y in ([(-4848, y) for y in range(-2080, -1423, 64)] + [(x, -1424) for x in range(-4784, -4626, 64)] +
                 [(-5136, y) for y in range(-2272, -2127, 64)] + [(-4912, -2128)]))


def rooms():
    plats, beams = roost_pieces()
    lake_mid = [(-6900, -1900), (-6400, -1700), (-5500, -1900), (-6500, 1900), (-5600, 1800), (-6700, 600),
                (-6500, -500), (-5300, 700), (-5300, -700), (-6900, -300),
                (-6200, 1600), (-6800, 1300), (-5600, -1300), (-6250, -1500), (-6950, -900), (-5450, 1250),
                (-6600, 200), (-6100, 650)]
    # Hanging basalt columns over the lake (the painting's ceiling), clear of the falls.
    stalactites = [fang([x, y], 1024 - LAKE - L, L - 8, w) for (x, y), L, w in
                   zip(lake_mid, (512, 384, 640, 512, 512, 768, 384, 384, 640, 512, 640, 512, 768, 384, 512, 640,
                                  896, 512),
                       (88, 72, 96, 80, 72, 104, 64, 88, 96, 72, 96, 80, 112, 72, 88, 96, 120, 80))]
    rough = {'step': G, 'depth': 40}
    # Outlines and heights on the 128 grid (lane V-D1's tiling pass): every room length and height a whole number of
    # repeats of the cave's rock; the plan's outlines moved by at most 64 (its links are unchanged).
    rs = [
        room('mouth', 'Cave Mouth', rect(-1280, -448, 0, 448), 0, 640, 'cave', rough=rough,
             notes='Arrival; the exit to the Wyrm Cliffs is the east wall. A lava crack in the floor.',
             levels=[{'id': 'level:seam', 'outline': rect(-896, -320, -768, 320), 'floor': -G, 'surface': LAVA,
                      'edge': RC}]),
        room('camp', "Keepers' Camp", rect(-2624, -832, -1344, 832), 0, 640, 'camp'),
        room('slope', 'Cinder Slope', rect(-3920, -256, -2640, 256), 0, 384, 'cave',
             slope={'to': -512, 'toward': 'w'}),
        room('hub', 'Ember Gallery', rect(-4576, -1536, -3936, 1536), -512, 128, 'cave',
             levels=[{'id': 'level:runnel_n', 'outline': rect(-4096, 256, -3968, 1408), 'floor': -512 - G,
                      'surface': LAVA, 'edge': RC},
                     {'id': 'level:runnel_s', 'outline': rect(-4096, -1408, -3968, -256), 'floor': -512 - G,
                      'surface': LAVA, 'edge': RC}],
             notes='Three barred windows in the west wall look into the Roost; a lava runnel along the east wall.'),
        room('roost', 'The Roost', ROOST, LAKE, 1024, 'roost', ambient=13,
             levels=[{'id': 'level:shore', 'outline': SHORE, 'floor': TOP, 'surface': RC, 'edge': RB},
                     {'id': 'level:crown', 'outline': CROWN, 'floor': TOP, 'surface': RC, 'edge': RB},
                     {'id': 'level:perch_c', 'outline': ngon(PERCH_C, PERCH_R, 8), 'floor': TOP, 'surface': RC,
                      'edge': RB}],
             platforms=plats + stalactites + OVERLOOK, beams=beams, flights=OVERLOOK_FLIGHTS,
             parapets=OVERLOOK_PARAPETS,
             notes='Painting d09_a: the lava lake, the perches and bridges, the falls, the Matriarch on her ledge.'),
        room('hoard', "Matriarch's Hoard", rect(-8736, -448, -7712, 448), -512, 256, 'hoard',
             levels=[{'id': 'level:hoard_crack', 'outline': rect(-8448, -64, -8064, 64), 'floor': -512 - G,
                      'surface': LAVA, 'edge': RC}]),
        room('warren_tunnel', 'Warren Tunnel', rect(-4448, 1568, -4064, 2848), -512, 128, 'cave',
             slope={'to': -256, 'toward': 'n'}),
        room('warrens', 'Whelp Warrens', rect(-5120, 2880, -3328, 4160), -256, 384, 'nest',
             # Lane FN (2026-11-28): the nest hollows 32 deep (were 128): a walker that falls in climbs out.
             levels=[{'id': f'level:nest_{k + 1}', 'outline': ngon(c, 224, 8), 'floor': -256 - 32, 'surface': RC,
                      'edge': RBONE} for k, c in enumerate(WARREN_NESTS)],
             notes='Painting d09_b: nest hollows with glowing eggs, the sleeping whelps.'),
        room('brood_ledge', 'Brood Ledge', rect(-7392, 2880, -5216, 3648), -256, 512, 'nest', ambient=9,
             levels=[{'id': 'level:brood_crack', 'outline': rect(-6912, 3072, -6656, 3200), 'floor': -256 - G,
                      'surface': LAVA, 'edge': RC},
                     {'id': 'level:channel', 'outline': rect(-6400, 3504, -5888, 3632), 'floor': -256 - G,
                      'surface': LAVA, 'edge': RC}]),
        room('crown_pass', 'Crown Passage', rect(-7392, 2336, -7136, 2848), -256, 128, 'cave',
             slope={'to': -512, 'toward': 's'}),
        room('watch', "Keepers' Watch", rect(-2880, 864, -1600, 1760), 0, 512, 'camp', ambient=8),
        room('larder', "Keepers' Larder", rect(-1536, 864, -640, 1504), 0, 384, 'camp'),
        room('pens_ramp', 'Pens Ramp', rect(-2784, 1792, -2400, 2816), 0, 384, 'cave',
             slope={'to': -256, 'toward': 'n'}),
        room('pens', 'Taming Pens', rect(-3296, 2880, -2016, 3776), -256, 384, 'camp'),
        room('moult', 'Moulting Grotto', rect(-4832, 4192, -3680, 5088), -256, 384, 'glass', rough=rough, ambient=11,
             levels=[{'id': 'level:moult_crack', 'outline': rect(-4384, 4480, -4128, 4608), 'floor': -256 - G,
                      'surface': LAVA, 'edge': RC},
                     {'id': 'level:moult_crack_2', 'outline': rect(-4096, 4864, -3840, 4992), 'floor': -256 - G,
                      'surface': LAVA, 'edge': RC}]),
        room('bone_cache', 'Bone Cache', rect(-6912, 3744, -6144, 4384), -256, 128, 'nest', notes='Secret.'),
        room('falls_descent', 'Falls Descent', rect(-4448, -2848, -4064, -1568), -512, -128, 'cave',
             slope={'to': -1024, 'toward': 's'}),
        room('falls', 'Lava Falls Grotto', rect(-6464, -4160, -3264, -2880), -1024, 512, 'cave',
             levels=[{'id': 'level:falls_channel', 'outline': rect(-6448, -4144, -3280, -3888), 'floor': -1024 - G,
                      'surface': LAVA, 'edge': RC},
                     {'id': 'level:zealot_step', 'outline': rect(-5120, -3840, -4352, -3328), 'floor': -1024 + G,
                      'surface': RC, 'edge': RB}],
             platforms=[{'outline': rect(-4864, -3328, -4608, -3072), 'rise': G, 'top_slope': {'to': 0, 'toward': 'n'},
                         'surface': RB, 'top_surface': RC, 'notes': 'The ramp up onto the Zealots\' step.'}] + [{'at': list(c), 'size': [G, G], 'rise': 1536, 'surface': RO, 'top_surface': RO}
                        for c in COLUMNS],
             notes='Painting d09_c: four falls down the south wall, the basalt columns, the Pyre Zealots\' step.'),
        room('slag_tunnel', 'Slag Tunnel', rect(-6336, -2848, -5952, -2336), LAKE, -512, 'cave',
             slope={'to': -1024, 'toward': 's'},
             notes='The way out of the lava: a crust ramp from the lake floor down to the Falls Grotto.'),
        room('obsidian', 'Obsidian Grotto', rect(-7520, -3904, -6496, -3136), -1024, -640, 'glass', notes='Secret.'),
        room('seep', 'Black Ichor Seep', rect(-3232, -4032, -2208, -3008), -1024, -384, 'glass',
             levels=[{'id': 'level:black_pool', 'outline': ngon(SEEP_C, 320, 12), 'floor': -1024 - G, 'surface': TAR,
                      'edge': RC},
                     {'id': 'level:seep_crack', 'outline': rect(-3104, -3968, -2848, -3840), 'floor': -1024 - G,
                      'surface': LAVA, 'edge': RC}]),
        room('vents', 'Cinder Vents', rect(-2368, -1760, -1600, -864), 0, 384, 'cave', rough=rough),
        room('midden', 'Kill Midden', rect(-1152, -1408, -256, -512), 0, 384, 'cave', rough=rough),
    ]
    by = {r['id']: r for r in rs}
    hub_west = 3072

    def grid_along(k, width, length=hub_west):
        """`along` for an opening of `width` whose left jamb is k repeats along the wall."""
        return (k * G + width / 2) / length
    ops = [
        arch(op('mouth', 'camp', 384, 384), 128),
        op('mouth', 'midden', 256, 256),
        op('camp', 'vents', 384, 256),
        arch(op('camp', 'slope', 384, 256), 64),
        op('camp', 'watch', 256, 256),
        op('watch', 'larder', 256, 256),
        op('watch', 'pens_ramp', 256, 256),
        op('pens_ramp', 'pens', 'full', 256),
        op('slope', 'hub', 'full', 256),
        arch(op('hub', 'roost', 384, 384, along=grid_along(11, 384)), 128),
        # The barred windows into the Roost (sill 128 over the gallery's floor): sight, no way through.
        op('hub', 'roost', 384, 256, key='hub_win_n', along=grid_along(3, 384), sill=G),
        op('hub', 'roost', 384, 256, key='hub_win_m', along=grid_along(7, 384), sill=G),
        op('hub', 'roost', 384, 256, key='hub_win_s', along=grid_along(18, 384), sill=G),
        op('hub', 'warren_tunnel', 'full', 384),
        op('warren_tunnel', 'warrens', 'full', 256),
        op('warrens', 'pens', 256, 256),
        op('warrens', 'moult', 256, 256),
        arch(op('warrens', 'brood_ledge', 384, 384), 64),
        op('brood_ledge', 'bone_cache', 256, 256),
        op('brood_ledge', 'crown_pass', 'full', 256),
        op('crown_pass', 'roost', 'full', 256),
        op('roost', 'hoard', 384, 384),
        op('hub', 'falls_descent', 'full', 384),
        op('falls_descent', 'falls', 'full', 384),
        op('slag_tunnel', 'roost', 'full', 256),
        op('slag_tunnel', 'falls', 'full', 256),
        op('falls', 'obsidian', 256, 256),
        op('falls', 'seep', 256, 256),
    ]
    themes = [
        {'id': 'theme:cave', 'wall': RO, 'floor': RC, 'ceiling': RB,
         'bands': [{'height': G, 'surface': RC}], 'reveal': RB, 'door': RB},
        {'id': 'theme:camp', 'wall': RO, 'floor': RB, 'ceiling': RB,
         'bands': [{'height': G, 'surface': RBONE}], 'reveal': GIRDER, 'door': SKIN},
        {'id': 'theme:nest', 'wall': RO, 'floor': RC, 'ceiling': RB,
         'bands': [{'height': G, 'surface': RBONE}], 'reveal': BONE, 'door': BONE},
        {'id': 'theme:glass', 'wall': RB, 'floor': RO, 'ceiling': RB,
         'bands': [{'height': G, 'surface': RC}], 'reveal': RB, 'door': RO},
        {'id': 'theme:roost', 'wall': RO, 'floor': LAVA, 'ceiling': RB,
         'bands': [{'height': 4 * G, 'surface': RC}, {'height': 9 * G, 'surface': RB}], 'reveal': RB,
         'door': BONE},
        {'id': 'theme:hoard', 'wall': RO, 'floor': RO, 'ceiling': RB,
         'bands': [{'height': G, 'surface': RC}, {'height': 2 * G, 'surface': RBONE}, {'height': 4 * G, 'surface': RB}],
         'reveal': BONE, 'door': BONE},
    ]
    opening_finishes(rs, themes, ops, RC)
    grid_openings(rs, ops)
    sill_thresholds(rs, themes, ops)
    exit_frame(by['room:mouth'], 'east', DRESSED, {**GIRDER, 'offset': [16, 24]}, width=256, jamb_width=16)
    form(rs, ops)
    return {'format': 0, 'themes': themes, 'defaults': {'theme': 'theme:cave', 'ambient': ROOM_AMBIENT},
            'rooms': rs, 'openings': ops}


def form(rs, ops):
    by = {r['id']: r for r in rs}
    spans = door_spans(rs, ops)
    spans['room:mouth'].append((1, 448 - 144, 448 + 144, 0, 304))      # the exit, east wall (edge 1)
    # Caves: three bands (crust foot, rough basalt, black glass above), every height on the grid.
    for key in ('mouth', 'vents', 'midden'):
        cave_bands(by['room:' + key])
    cave_bands(by['room:hub'], top_h=2 * G)
    for key in ('warrens', 'bone_cache'):
        cave_bands(by['room:' + key], foot=RBONE)
    cave_bands(by['room:brood_ledge'], foot=RBONE, foot_h=2 * G, top_h=2 * G)
    # The glass rooms: a crust foot, black glass, rough basalt above (the theme's wall).
    for key in ('moult', 'obsidian', 'seep'):
        cave_bands(by['room:' + key], foot=RC, mid=RO)
    # V-DL (#23): one crust course at the foot; the crust's half-size picture read as red brick up the walls.
    by['room:falls']['bands'] = [{'height': G, 'surface': RC}, {'height': 9 * G, 'surface': GLASS}]
    for key in ('slope', 'warren_tunnel', 'pens_ramp', 'crown_pass', 'falls_descent', 'slag_tunnel'):
        # A ramp's band follows its floor: a crust foot, rough basalt strips on the black glass.
        by['room:' + key]['bands'] = [{'height': G, 'surface': RC}]
        stripes(by['room:' + key], spans)

    # The keepers' rooms: Kreegan chitin bracing (kit piers and hide panels, a girder frieze from the theme's wall).
    for key, bay in (('watch', 384), ('larder', 384), ('pens', 384), ('camp', 384)):
        r = by['room:' + key]
        h = r['ceiling'] - r['floor']
        r['bands'] = [{'height': G, 'surface': RBONE}, {'height': h - G, 'surface': RB}]
        hive_bays(r, spans, bay=bay, band=G, frieze=0, panel=VEINED, pier=(128, 64), pier_surface=CHITIN,
                  flank=BONE, panel_top=h - G, split=True, pier_base=DRESSED,
                  panel_alt=CALM if key == 'camp' else None)
    camp = by['room:camp']
    # Girder beams wall to wall, 1280 long (five whole girder repeats).
    camp['beams'] = [{'path': [[-2624, y], [-1344, y]], 'width': 64, 'depth': 64, 'bottom': 640 - 64,
                      'surface': GIRDER} for y in (-576, -192, 192, 576)]
    for key in ('watch', 'larder', 'pens'):
        r = by['room:' + key]
        xs = [p[0] for p in r['outline']]
        ys = [p[1] for p in r['outline']]
        # Girder beams wall to wall where the room is whole girder repeats long (1280), bone ribs elsewhere.
        r['beams'] = [{'path': [[min(xs), y], [max(xs), y]], 'width': 64, 'depth': 64,
                       'bottom': r['ceiling'] - 64, 'surface': GIRDER if (max(xs) - min(xs)) % 256 == 0 else BONE}
                      for y in range(min(ys) + 320, max(ys) - 96, 384)]
    # The pens: three bone stalls along the north wall (open gates).
    pens = by['room:pens']
    for x in (-3040, -2656, -2272):
        for dx in (-160, 160):
            pens['platforms'].append({'at': [x + dx, 3640], 'size': [24, 256], 'rise': 256, 'surface': BONE,
                                      'top_surface': BONE})

    # The Roost: basalt columns over the lake and on the shore and the crown ledge; two lava falls down the north
    # and south walls (128 wide, on the wall's grid).
    roost = by['room:roost']
    for i in (0, 2):
        p0, ux, uy, ln = edge(roost['outline'], i)

        def off(x):
            return (x - p0[0]) / ux
        lake = sorted((off(-7040), off(-5248)))
        shore = sorted((off(-5248), off(-4608)))
        crown = sorted((off(-7680), off(-7040)))
        falls = sorted((off(-6912), off(-6400)))
        spans_i = spans.setdefault('room:roost', [])
        spans_i.append((i, falls[0], falls[1], 0, 0))
        columns_along(roost, i, spans, lake[0], lake[1], LAKE, 1024, step=4, size=(G, 64), surface=GLASS, flank=GLASS)
        columns_along(roost, i, spans, shore[0] + G, shore[1], TOP, 1024, step=3, size=(G, 64), surface=GLASS,
                      flank=GLASS)
        columns_along(roost, i, spans, crown[0] + G, crown[1], TOP, 1024, step=3, size=(G, 64), surface=GLASS,
                      flank=GLASS)
        spans_i.pop()
        panels = wall_entry(roost, i)
        for x in (-6912, -6656):
            o = min(off(x), off(x + G))
            panels.append({'offset': q(o), 'length': G, 'bottom': 0, 'height': 1024 - LAKE - 2 * G,
                           'surface': {**LAVA, 'flow': 'down'}})
    for i in (1, 3):
        p0, ux, uy, ln = edge(roost['outline'], i)
        columns_along(roost, i, spans, G, ln - G, TOP, 1024, step=4, size=(G, 64), surface=GLASS, flank=GLASS)

    # The hub: bone bars in the three windows.
    hub = by['room:hub']
    for k in (3, 7, 18):
        y_top = 1536 - k * G
        for j in range(1, 6):
            hub.setdefault('platforms', []).append(
                {'at': [-4562, y_top - 64 * j], 'size': [24, 24], 'base': G, 'rise': 2 * G, 'surface': BONE,
                 'top_surface': BONE})

    # The Falls Grotto: four lava falls down the south wall, basalt columns along the north wall; the westmost
    # fall's neighbour on the west wall is the Obsidian Grotto's secret leaf (a fall itself).
    falls = by['room:falls']
    p0, ux, uy, ln = edge(falls['outline'], 0)
    panels = wall_entry(falls, 0)
    for x in FALLS_X:
        # V-DL (#23): the falls two grid cells wide (d09_c's broad falls), not thin strips.
        panels.append({'offset': x - p0[0], 'length': 2 * G, 'bottom': G, 'height': 9 * G,
                       'surface': {**LAVA, 'flow': 'down'}})
    columns_along(falls, 2, spans, G, 3200 - G, -1024, 512, step=3, surface=RB1, flank=RB1)

    # The Brood Ledge: a lava fall down its north wall into the channel.
    bl = by['room:brood_ledge']
    p0, ux, uy, ln = edge(bl['outline'], 2)       # north wall, from x -5216 west
    o = 7 * G                                      # x -6112 .. -6240
    wall_entry(bl, 2).append({'offset': o, 'length': G, 'bottom': 0, 'height': 5 * G,
                              'surface': {**LAVA, 'flow': 'down'}})
    spans.setdefault(bl['id'], []).append((2, o - G, o + 2 * G, 0, 0))     # the fall's stretch
    for i in (0, 2):
        p0, ux, uy, ln = edge(bl['outline'], i)
        columns_along(bl, i, spans, G, ln - G, -256, 512, step=3)

    # Warrens: bone rims round the three nest hollows.
    war = by['room:warrens']
    for k, c in enumerate(WARREN_NESTS):
        for j in range(7):
            a = math.radians(j * 360 / 7 + 15 * k)
            war.setdefault('platforms', []).extend(
                horn([q(c[0] + 200 * math.cos(a)), q(c[1] + 200 * math.sin(a))], height=170 + 40 * (j % 2),
                     base=44, surface=BONE, foot=0))
    for i in (0, 2):
        p0, ux, uy, ln = edge(war['outline'], i)
        columns_along(war, i, spans, G, ln - G, -256, 384, step=3)
    # The hoard: bone ribs over its door wall.
    hd = by['room:hoard']
    hd['beams'] = [{'path': [[-8732, y], [-7716, y]], 'width': 64, 'depth': 64, 'bottom': 256 - 64, 'surface': BONE}
                   for y in (-256, 0, 256)]


def objects():
    ff = 'hh_horn_fire_bowl'
    decorations = [
        {'id': 'deco:skull_exit', 'room': 'room:mouth', 'at': [-230, -270], 'decoration': 'hh_beast_skull_large',
         'facing': 90},
        {'id': 'deco:skull_mouth', 'room': 'room:mouth', 'at': [-420, 330], 'decoration': 'hh_beast_skull',
         'facing': 140},
        {'id': 'deco:shards_mouth', 'room': 'room:mouth', 'at': [-1100, -320], 'decoration': 'hh_glass_shards'},
        # (The two east corners: every wall has a door, and the chest stands in the north-west corner.)
        {'id': 'deco:tent_n', 'room': 'room:camp', 'at': [-1640, 545], 'decoration': 'hh_brood_tent', 'facing': 270},
        {'id': 'deco:tent_s', 'room': 'room:camp', 'at': [-1640, -545], 'decoration': 'hh_brood_tent', 'facing': 90},
        {'id': 'deco:palisade_n', 'room': 'room:camp', 'at': [-1960, 520], 'decoration': 'hh_horn_palisade',
         'facing': 90},
        {'id': 'deco:palisade_s', 'room': 'room:camp', 'at': [-1960, -520], 'decoration': 'hh_horn_palisade',
         'facing': 90},
        # (Clear of the Watch's door: the skull's collision mesh is about 460 across.)
        {'id': 'deco:skull_larder', 'room': 'room:larder', 'at': [-880, 1300], 'decoration': 'hh_beast_skull',
         'facing': 300},
        {'id': 'deco:shards_moult_1', 'room': 'room:moult', 'at': [-4600, 4900], 'decoration': 'hh_glass_shards'},
        {'id': 'deco:shards_moult_2', 'room': 'room:moult', 'at': [-3900, 4350], 'decoration': 'hh_glass_shards',
         'facing': 120},
        {'id': 'deco:skull_midden_1', 'room': 'room:midden', 'at': [-900, -1200], 'decoration': 'hh_beast_skull',
         'facing': 30},
        {'id': 'deco:skull_midden_2', 'room': 'room:midden', 'at': [-500, -1250], 'decoration': 'hh_beast_skull',
         'facing': 250},
        {'id': 'deco:fire_overlook', 'room': 'room:roost', 'at': [-4700, -2220], 'floor_height': OVER_TOP,
         'decoration': 'hh_horn_fire_bowl'},
        {'id': 'deco:egg_cache', 'room': 'room:bone_cache', 'at': [-6472, 4182], 'decoration': 'hh_hot_scoria'},
        {'id': 'deco:pool_black', 'room': 'room:seep', 'at': [-2350, -3200], 'decoration': 'hh_ichor_pool'},
    ]
    for k, at in enumerate(((-4650, -3050), (-3550, -3100), (-5850, -3050))):
        decorations.append({'id': f'deco:vent_falls_{k + 1}', 'room': 'room:falls', 'at': list(at),
                            'decoration': 'hh_imp_vent'})
    for k, at in enumerate(((-2150, -1550), (-1800, -1100))):
        decorations.append({'id': f'deco:vent_{k + 1}', 'room': 'room:vents', 'at': list(at),
                            'decoration': 'hh_imp_vent'})
    # Glowing eggs in the nests (the warrens' hollows, perches N and S).
    for k, c in enumerate(WARREN_NESTS):
        decorations.append({'id': f'deco:eggs_{k + 1}', 'room': 'room:warrens', 'at': list(c),
                            'decoration': 'hh_hot_scoria'})
    for key, c in NESTS.items():
        decorations.append({'id': f'deco:eggs_{key}', 'room': 'room:roost', 'at': list(c), 'decoration': 'hh_hot_scoria'})
    bowls = [('camp_1', 'camp', [-1840, 0]), ('camp_2', 'camp', [-2500, 0]), ('camp_3', 'camp', [-2450, -650]),
             ('watch_1', 'watch', [-2732, 1466]), ('watch_2', 'watch', [-1680, 1650]),
             ('seep_fire', 'seep', [-2350, -3880]), ('watch_3', 'watch', [-2780, 1250]), ('watch_4', 'watch', [-1708, 1320]), ('watch_5', 'watch', [-2200, 1650]),
             ('larder', 'larder', [-1440, 1420]),
             ('pens_1', 'pens', [-3200, 2980]), ('pens_2', 'pens', [-2120, 2980])]
    decorations += [{'id': f'deco:fire_{k}', 'room': 'room:' + rm, 'at': at, 'decoration': ff} for k, rm, at in bowls]
    casks = [('watch', 'room:watch', [-2780, 960], 'might'), ('moult', 'room:moult', [-3780, 4950], 'intellect'),
             ('obsidian', 'room:obsidian', [-7420, -3800], 'luck'), ('seep', 'room:seep', [-3130, -3110], 'endurance')]
    for key, rm, at, stat in casks:
        decorations.append({'id': f'deco:cask_{key}', 'room': rm, 'at': at, 'decoration': f'hh_ichor_cask_{stat}'})

    lights = [
        {'id': 'light:exit', 'room': 'room:mouth', 'at': [-120, 0], 'height': 240, 'radius': 600,
         'color': [150, 90, 140]},
        {'id': 'light:seam', 'room': 'room:mouth', 'at': [-832, 0], 'height': 48, 'radius': 900,
         'color': [255, 100, 30], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.2}},
        {'id': 'light:seep_crack', 'room': 'room:seep', 'at': [-2976, -3904], 'height': 48, 'radius': 800,
         'color': [255, 100, 30], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.2}},
        {'id': 'light:pool', 'room': 'room:seep', 'at': list(SEEP_C), 'height': 40, 'radius': 650,
         'color': [100, 220, 40], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.15}},
        {'id': 'light:moult', 'room': 'room:moult', 'at': [-4256, 4544], 'height': 64, 'radius': 900,
         'color': [255, 100, 30], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.18}},
        {'id': 'light:moult_2', 'room': 'room:moult', 'at': [-3968, 4928], 'height': 64, 'radius': 700,
         'color': [255, 100, 30], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.21}},
        {'id': 'light:cache', 'room': 'room:bone_cache', 'at': [-6528, 4100], 'height': 40, 'radius': 420,
         'color': [255, 110, 40]},
        {'id': 'light:obsidian', 'room': 'room:obsidian', 'at': [-6600, -3520], 'height': 120, 'radius': 640,
         'color': [255, 90, 30], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.2}},
        {'id': 'light:vents_1', 'room': 'room:vents', 'at': [-2150, -1550], 'height': 96, 'radius': 700,
         'color': [255, 110, 40], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.3}},
        {'id': 'light:vents_2', 'room': 'room:vents', 'at': [-1800, -1100], 'height': 96, 'radius': 700,
         'color': [255, 110, 40], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.27}},
        {'id': 'light:midden', 'room': 'room:midden', 'at': [-700, -900], 'height': 30, 'radius': 420,
         'color': [255, 100, 30]},
        {'id': 'light:fall_ledge', 'room': 'room:brood_ledge', 'at': [-6176, 3560], 'height': 300, 'radius': 900,
         'color': [255, 110, 30], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.2}},
        {'id': 'light:channel_ledge', 'room': 'room:brood_ledge', 'at': [-5950, 3568], 'height': 20, 'radius': 520,
         'color': [255, 100, 30]},
        {'id': 'light:brood_crack', 'room': 'room:brood_ledge', 'at': [-6784, 3136], 'height': 48, 'radius': 900,
         'color': [255, 100, 30], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.19}},
        {'id': 'light:moult_3', 'room': 'room:moult', 'at': [-4600, 4300], 'height': 160, 'radius': 700,
         'color': [255, 110, 40], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.24}},
        {'id': 'light:hoard_1', 'room': 'room:hoard', 'at': [-8400, -200], 'height': 48, 'radius': 800,
         'color': [255, 140, 40], 'pulse': {'intensity': [0.8, 1.0], 'frequency': 0.2}},
        {'id': 'light:hoard_2', 'room': 'room:hoard', 'at': [-8000, 250], 'height': 48, 'radius': 800,
         'color': [255, 140, 40], 'pulse': {'intensity': [0.8, 1.0], 'frequency': 0.23}},
    ]
    for k, y in enumerate((-1000, 0, 1000)):
        lights.append({'id': f'light:runnel_{k + 1}', 'room': 'room:hub', 'at': [-4032, y if y else 700],
                       'height': 20, 'radius': 800, 'color': [255, 100, 30],
                       'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.2 + 0.03 * k}})
    # The Roost: the lake from below, the falls, the nests' eggs; a crack light per crumbling piece (dark until the
    # breath cracks it).
    for k, (x, y) in enumerate(((-6900, -1700), (-6600, 1500), (-5450, -1600), (-5450, 1500), (-6500, 0),
                                (-5600, 600), (-6400, -800), (-5600, -600), (-6900, 900))):
        lights.append({'id': f'light:lake_{k + 1}', 'room': 'room:roost', 'at': [x, y], 'height': 24,
                       'radius': 900, 'color': [255, 110, 30],
                       'pulse': {'intensity': [0.75, 1.0], 'frequency': 0.15 + 0.02 * k}})
    for k, (x, y) in enumerate(((-6720, 2200), (-6720, -2200))):
        lights.append({'id': f'light:fall_{k + 1}', 'room': 'room:roost', 'at': [x, y], 'height': 900,
                       'radius': 1000, 'color': [255, 120, 40], 'pulse': {'intensity': [0.8, 1.0], 'frequency': 0.2}})
    for key, c in NESTS.items():
        lights.append({'id': f'light:eggs_{key}', 'room': 'room:roost', 'at': list(c), 'height': 120 + TOP - LAKE,
                       'radius': 400, 'color': [255, 150, 60], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.4}})
    lights.append({'id': 'light:crown', 'room': 'room:roost', 'at': [-7360, 600], 'height': 320 + TOP - LAKE,
                   'radius': 900, 'color': [255, 90, 40], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.25}})
    for key in PIECES:
        at = list(NESTS[key]) if key in NESTS else [sum(p[0] for p in BRIDGES[key]) // 4,
                                                     sum(p[1] for p in BRIDGES[key]) // 4]
        lights.append({'id': f'light:crack_{key}', 'room': 'room:roost', 'at': at, 'height': 64 + TOP - LAKE,
                       'radius': 500, 'color': [255, 70, 20], 'on': False,
                       'pulse': {'intensity': [0.4, 1.0], 'frequency': 3.0}})
    for k, c in enumerate(WARREN_NESTS):
        lights.append({'id': f'light:eggs_{k + 1}', 'room': 'room:warrens', 'at': list(c), 'height': 60,
                       'radius': 460, 'color': [255, 140, 50], 'pulse': {'intensity': [0.6, 1.0],
                                                                         'frequency': 0.35 + 0.05 * k}})
    for k, x in enumerate(FALLS_X):
        lights.append({'id': f'light:falls_{k + 1}', 'room': 'room:falls', 'at': [x + 64, -4000], 'height': 500,
                       'radius': 900, 'color': [255, 110, 30],
                       'pulse': {'intensity': [0.75, 1.0], 'frequency': 0.2 + 0.02 * k}})
    for k, x in enumerate((-5800, -4900, -3800)):
        lights.append({'id': f'light:channel_{k + 1}', 'room': 'room:falls', 'at': [x, -4030], 'height': 20,
                       'radius': 600, 'color': [255, 100, 30]})

    hell = lambda t: mon(f'HH Hellwyrm {t}')  # noqa: E731
    harrower = lambda t: mon(f'HH Harrower {t}')  # noqa: E731
    monsters = [
        {'id': 'monster:matriarch', 'room': 'room:roost', 'at': MATRIARCH_AT, 'monster': mon('HH Cinder Matriarch'),
         'name': 'The Cinder Matriarch', 'group': 90, 'hostile': True, 'facing': 'e', 'leash': 1800,
         'notes': 'Asleep on her crown ledge; leashed to the Roost (she never follows into the tunnels).'},
        {'id': 'monster:camp_blooded', 'room': 'room:camp', 'at': [-2200, 0], 'monster': harrower('B'), 'group': 92,
         'hostile': True, 'facing': 'e'},
        {'id': 'monster:ssarn', 'room': 'room:watch', 'at': [-2500, 1550], 'monster': harrower('C'),
         'name': 'Wyrm Keeper Ssarn', 'group': 95, 'hostile': True, 'facing': 's'},
        {'id': 'monster:watch_1', 'room': 'room:watch', 'at': [-2300, 1250], 'monster': harrower('B'), 'group': 95,
         'hostile': True, 'facing': 's'},
        {'id': 'monster:watch_2', 'room': 'room:watch', 'at': [-2000, 1350], 'monster': harrower('B'), 'group': 95,
         'hostile': True, 'facing': 's'},
        {'id': 'monster:elder', 'room': 'room:brood_ledge', 'at': [-6400, 3300], 'monster': hell('C'), 'group': 94,
         'hostile': True, 'facing': 'e'},
        {'id': 'monster:moult', 'room': 'room:moult', 'at': [-4300, 4750], 'monster': hell('B'), 'group': 97,
         'hostile': True, 'facing': 's'},
        {'id': 'monster:zealot_1', 'room': 'room:falls', 'at': [-4900, -3700], 'monster': mon('HH Pyre-Gog II C'),
         'group': 98, 'hostile': True, 'facing': 'n'},
        {'id': 'monster:zealot_2', 'room': 'room:falls', 'at': [-4560, -3700], 'monster': mon('HH Pyre-Gog II C'),
         'group': 98, 'hostile': True, 'facing': 'n'},
    ]
    for k, c in enumerate(WARREN_NESTS):
        monsters.append({'id': f'monster:whelp_{k + 1}', 'room': 'room:warrens', 'at': list(c),
                         'monster': hell('A'), 'group': 93, 'hostile': True, 'facing': 's'})
    monsters.append({'id': 'monster:warren_drake', 'room': 'room:warrens', 'at': [-4250, 3950], 'monster': hell('B'),
                     'group': 93, 'hostile': True, 'facing': 's'})
    for k, x in enumerate((-2900, -2400)):
        monsters.append({'id': f'monster:pen_drake_{k + 1}', 'room': 'room:pens', 'at': [x, 3500],
                         'monster': hell('B'), 'group': 96, 'hostile': True, 'facing': 's'})
    spawns = [
        {'id': 'spawn:mouth', 'room': 'room:mouth', 'at': [-1150, 250], 'slot': 2},
        {'id': 'spawn:camp_n', 'room': 'room:camp', 'at': [-2400, 420], 'slot': 2},
        {'id': 'spawn:camp_s', 'room': 'room:camp', 'at': [-2400, -420], 'slot': 2},
        {'id': 'spawn:hub', 'room': 'room:hub', 'at': [-4300, 900], 'slot': 1},
        {'id': 'spawn:warren_tunnel', 'room': 'room:warren_tunnel', 'at': [-4256, 2300], 'slot': 1},
        # Discord 2026-12-04 (save5): the larder and midden spawns stood under the skulls' low overhang (their
        # undersides hang 22-78 above the floor), so the whole group was placed on the point, inside the skull.
        # Both now keep 180+ clear of every solid: a group spreads up to 64 round its point.
        {'id': 'spawn:larder', 'room': 'room:larder', 'at': [-1376, 1088], 'slot': 2},
        {'id': 'spawn:pens', 'room': 'room:pens', 'at': [-2650, 3100], 'slot': 2},
        {'id': 'spawn:falls_descent', 'room': 'room:falls_descent', 'at': [-4256, -2400], 'slot': 3},
        {'id': 'spawn:falls_w', 'room': 'room:falls', 'at': [-5850, -3200], 'slot': 3},
        {'id': 'spawn:falls_e', 'room': 'room:falls', 'at': [-3550, -3250], 'slot': 3},
        {'id': 'spawn:falls_m', 'room': 'room:falls', 'at': [-5300, -3150], 'slot': 3},
        {'id': 'spawn:vents', 'room': 'room:vents', 'at': [-1950, -1300], 'slot': 3},
        {'id': 'spawn:vents_2', 'room': 'room:vents', 'at': [-2200, -1000], 'slot': 3},
        {'id': 'spawn:midden', 'room': 'room:midden', 'at': [-832, -768], 'slot': 1},
        {'id': 'spawn:brood_ledge', 'room': 'room:brood_ledge', 'at': [-5600, 3200], 'slot': 1},
        {'id': 'spawn:seep', 'room': 'room:seep', 'at': [-2376, -3758], 'slot': 2},
    ]
    gz, coffer, cage = 'hh_hoard_gizzard', 'hh_war_coffer', 'hh_spoils_cage'
    chests = [
        {'id': 'chest:camp', 'room': 'room:camp', 'at': [-2520, 700], 'decoration': gz, 'facing': 0,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:larder', 'room': 'room:larder', 'at': [-760, 960], 'decoration': cage, 'facing': 180,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:warrens', 'room': 'room:warrens', 'at': [-3460, 4040], 'decoration': gz, 'facing': 180,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:moult', 'room': 'room:moult', 'at': [-4720, 4320], 'decoration': gz, 'facing': 0,
         'treasure_level': 6, 'random_items': 3},
        {'id': 'chest:bone_cache', 'room': 'room:bone_cache', 'at': [-6800, 4240], 'decoration': gz, 'facing': 0,
         'treasure_level': 6, 'random_items': 3, 'gold': 5000},
        {'id': 'chest:obsidian', 'room': 'room:obsidian', 'at': [-7420, -3240], 'decoration': gz, 'facing': 0,
         'treasure_level': 6, 'random_items': 3, 'gold': 4000},
        {'id': 'chest:midden', 'room': 'room:midden', 'at': [-1040, -560], 'decoration': cage, 'facing': 0,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:hoard_w', 'room': 'room:hoard', 'at': [-8600, -250], 'decoration': coffer, 'facing': 0,
         'treasure_level': 6, 'random_items': 5, 'gold': 15000},
        {'id': 'chest:hoard_e', 'room': 'room:hoard', 'at': [-8600, 250], 'decoration': coffer, 'facing': 0,
         'treasure_level': 6, 'random_items': 5, 'gold': 15000},
        {'id': 'chest:hoard_cage', 'room': 'room:hoard', 'at': [-8200, 340], 'decoration': cage, 'facing': 270,
         'treasure_level': 6, 'random_items': 2},
    ]
    doors = [
        {'id': 'door:larder', 'opening': 'open:watch_larder', 'kind': 'slide_up', 'surface': SKIN, 'speed': 160},
        {'id': 'door:hoard', 'opening': 'open:roost_hoard', 'kind': 'slide_up', 'leaves': 2, 'surface': RBONE,
         'speed': 96},
        {'id': 'door:bone_cache', 'opening': 'open:brood_ledge_bone_cache', 'secret': True, 'surface': RBONE,
         'tile': True},
        {'id': 'door:obsidian', 'opening': 'open:falls_obsidian', 'secret': True, 'surface': LAVA, 'tile': True},
    ]
    plates = [
    ]
    destructibles = [{'id': f'destructible:{k}', 'of': f'platform:{k}', 'hp': 400, 'material': 'stone',
                      'on_destroyed': f'evt:{k}_fell'} for k in PIECES]
    sounds = [{'id': 'sound:lake', 'room': 'room:roost', 'at': [-6144, 0], 'height': 100,
               'sound': 'hesper/hh_amb_crucible.wav', 'radius': 4200, 'inner_radius': 1200, 'volume': 0.6},
              {'id': 'sound:falls', 'room': 'room:falls', 'at': [-4864, -3900], 'height': 100,
               'sound': FALLS_SOUND, 'radius': 2800, 'inner_radius': 900, 'volume': 0.55}]
    return {'format': 0, 'start': {'room': 'room:mouth', 'at': [-220, 0], 'facing': 'w'},
            'doors': doors, 'lights': lights, 'monsters': monsters, 'spawns': spawns, 'chests': chests,
            'decorations': decorations, 'plates': plates, 'destructibles': destructibles, 'sounds': sounds,
            'exits': [{'id': 'exit:door', 'room': 'room:mouth', 'wall': 'east', 'size': [256, 256],
                       'surface': surf('hh_basblk', 256, 256, fit=True), 'to': 'exit:vharakesh'}]}, casks, chests


# Lane V-AU's lava-fall bed once it is in the root; the crucible's roar until then.
FALLS_SOUND = ('hesper/hh_amb_lavafall.wav' if os.path.exists(os.path.join(
    HERE, '../../../../../output/hesper_hive/root/worlds/hesper/audio/hesper/hh_amb_lavafall.wav'))
    else 'hesper/hh_amb_crucible.wav')


def piece_box(key):
    if key in NESTS:
        c = NESTS[key]
        return (c[0] - AP, c[1] - AP, c[0] + AP, c[1] + AP)
    o = BRIDGES[key]
    return (min(p[0] for p in o), min(p[1] for p in o), max(p[0] for p in o), max(p[1] for p in o))


def wiring(casks, chests):
    boxes = ', '.join('{%d, %d, %d, %d}' % piece_box(k) for k in PIECES)
    # Lane V-W's Matriarch behaviour (world/behaviors/cinder_matriarch.lua, hesper_crown.lua) hops perch to perch every
    # 14 s and breathes; after each breath it runs this map's hook `matriarch_breath`, and at 2/3 and 1/3 of her health
    # `matriarch_scream` (Hesper.callMapHook). The breath marks the crumbling piece the party stands on (a position
    # check against each piece's box: step events on floating platform tops never fire), the timers below crack it (2 s
    # warning) and break it, once the shore has woken her (`in_roost`); the scream hatches two whelps at each nest. Each hook counts its runs in a named
    # map variable the playtest asserts (hh_breath_hooks, hh_scream_hooks).
    nests = 'evt.SetMapVar("hh_scream_hooks", evt.GetMapVar("hh_scream_hooks", 0) + 1)\n' + '\n'.join(
        f'    if not evt.IsDestructibleDestroyed({cog("destructible:" + key, "destructibles")}) then '
        f'evt.SummonMonsters(1, 1, 2, {c[0]}, {c[1]}, {TOP + 64}, 91, 0) end'
        for key, c in NESTS.items())
    check = (
        'evt.SetMapVar("hh_breath_hooks", evt.GetMapVar("hh_breath_hooks", 0) + 1)\n'
        '    if IsAtLeast(MapVar("crack"), 1) or not IsAtLeast(MapVar("in_roost"), 1) then return end\n'
        '    local x, y, z = evt.GetPartyPosition()\n'
        f'    if z < {TOP - 48} or z > {TOP + 72} then return end\n'
        f'    local boxes = {{{boxes}}}\n'
        '    for k, b in ipairs(boxes) do\n'
        '        if x >= b[1] and x <= b[3] and y >= b[2] and y <= b[4] then\n'
        '            SetValue(MapVar("crack"), k)\n'
        '            return\n'
        '        end\n'
        '    end\n')
    ev = [
        {'id': 'evt:arrive', 'preset': 'text', 'trigger': 'load', 'once': True,
         'text': 'Hellwyrm Roost. The air tastes of sulphur and old blood. Something enormous breathes below.'},
        # Lane V-W's map hooks (lanes/V-D1.md, "map hooks"): her behaviour's events run these in this map's program
        # through Hesper.callMapHook after each breath and each scream.
        {'id': 'evt:breath_hook', 'preset': 'script', 'trigger': 'call', 'title': 'hook:matriarch_breath',
         'effects': [{'lua': check}],
         'notes': 'After each breath: marks the crumbling piece under the party (the crack timers break it).'},
        {'id': 'evt:scream_hook', 'preset': 'script', 'trigger': 'call', 'title': 'hook:matriarch_scream',
         'effects': [{'lua': nests}],
         'notes': 'At 2/3 and 1/3 of her health: two whelps at each standing nest.'},
        {'id': 'evt:exit', 'preset': 'exit', 'source': 'exit:door', 'title': 'Vharakesh'},
        {'id': 'evt:larder_door', 'preset': 'door', 'source': 'door:larder', 'title': 'Hide flap'},
        {'id': 'evt:bone_cache_door', 'preset': 'door', 'source': 'door:bone_cache', 'title': 'Scorched bone'},
        {'id': 'evt:obsidian_door', 'preset': 'door', 'source': 'door:obsidian', 'title': 'Lava fall'},
        {'id': 'evt:hoard', 'preset': 'door', 'source': 'door:hoard', 'title': 'Wyrm-rib door',
         'condition': {'kills': {'group': 90}}, 'action': 'open',
         'locked_text': 'A door of fused wyrm ribs. It does not move while she lives.'},
        {'id': 'evt:shore', 'preset': 'script', 'trigger': 'step', 'source': 'level:shore', 'once': True,
         'effects': [{'set': {'var': {'map_var': 'in_roost'}, 'value': 1}},
                     {'text': 'The Cinder Matriarch lifts her head. The rock round the lake is cracked and black with '
                              'old fire; yours will crack it as surely as hers.'}]},
        {'id': 'evt:crack_tick', 'preset': 'script', 'trigger': 'timer', 'every': 1,
         'condition': {'map_var': {'name': 'crack_t', 'at_least': 1}},
         'effects': [{'add': {'var': {'map_var': 'crack_t'}, 'value': 1}}]},
        {'id': 'evt:matriarch_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': {'kills': {'group': 90}}, 'opens': ['door:hoard'],
         'effects': [{'shake': {'strength': 1.0, 'seconds': 2}},
                     {'lights_off': [f'light:lake_{k}' for k in (1, 3, 5)]},
                     {'set': {'var': {'map_var': 'in_roost'}, 'value': 0}},
                     {'text': 'Behind the crown ledge, the Matriarch\'s hoard lies open.'}],
         'notes': "Lane W's kill hook completes Slay the Matriarch, sets d09_cleared and pays the Heartscale (H-12)."},
        {'id': 'evt:black_pool', 'preset': 'script', 'source': 'deco:pool_black',
         'effects': [{'lua': f"Hesper.drinkFont('black_pool', {cog('deco:pool_black')}, 1, 99)"}],
         'notes': 'Hive Sight and a wave from the seep (slot 1 here: the Roost has no Brood slot).'},
    ]
    for k, key in enumerate(PIECES, start=1):
        ev.append({'id': f'evt:crack_{key}', 'preset': 'script', 'trigger': 'timer', 'every': 1,
                   'condition': {'all': [{'map_var': {'name': 'crack', 'equals': k}},
                                         {'map_var': {'name': 'crack_t', 'equals': 0}}]},
                   'effects': [{'shake': {'strength': 0.3, 'seconds': 1}}, {'lights_on': f'light:crack_{key}'},
                               {'text': 'The rock under you glows and splits. Move!'},
                               {'set': {'var': {'map_var': 'crack_t'}, 'value': 1}}]})
        ev.append({'id': f'evt:fall_{key}', 'preset': 'script', 'trigger': 'timer', 'every': 1,
                   'condition': {'all': [{'map_var': {'name': 'crack', 'equals': k}},
                                         {'map_var': {'name': 'crack_t', 'at_least': 3}}]},
                   'effects': [{'destroy': f'destructible:{key}'},
                               {'set': {'var': {'map_var': 'crack'}, 'value': 0}},
                               {'set': {'var': {'map_var': 'crack_t'}, 'value': 0}}]})
        fell = [{'lights_off': f'light:crack_{key}'}, {'shake': {'strength': 0.5, 'seconds': 1}},
                {'text': 'The rock gives way and slides into the lava.'}]
        if key in NESTS:
            # Lane V-W's perch table strikes a perch off her list by this variable.
            fell += [{'lights_off': f'light:eggs_{key}'}, {'hide': f'deco:eggs_{key}'},
                     {'lua': f'evt.SetMapVar("hh_perch_{key[-1]}_fell", 1)'}]
        ev.append({'id': f'evt:{key}_fell', 'preset': 'script', 'trigger': 'call', 'effects': fell})
    for c in chests:
        key = c['id'].split(':')[1]
        ev.append({'id': f'evt:chest_{key}', 'preset': 'chest', 'source': c['id'], 'title': 'Chest'})
    for key, _, _, stat in casks:
        ev.append({'id': f'evt:cask_{key}', 'preset': 'script', 'source': f'deco:cask_{key}',
                   'effects': [{'lua': f"Hesper.drinkCask('{stat}', {cog('deco:cask_' + key)})"}],
                   'notes': 'Lane K10 owns the cask hook (+4 to the drinker, once).'})
    return {'format': 0, 'variables': ['in_roost', 'crack', 'crack_t'], 'events': ev}


MATRIARCH_ID, WHELP_ID = 10229, 10220          # lane V-W's rows (lanes/V-W.md)


def matriarch_hp():
    """Her hit points from the root's monster table (lane KB rebalances them; never hard-coded)."""
    table = os.path.join(HERE, '../../../../../output/hesper_hive/root/worlds/hesper/data_tables/monster_data.txt')
    for line in open(table):
        cells = line.split('\t')
        if cells[0] == str(MATRIARCH_ID):
            return int(cells[4])
    raise SystemExit('no Cinder Matriarch row in the root')


def playtest():
    """maps/d09/playtest.yml from the built map's numbers (ids.lock.yml): the walk from the mouth through the camp,
    the keepers' rooms, the warrens, both secrets, onto the Roost (the shore wakes her), a crumbling perch under the
    party (fall into the lake, wade out by the Slag Tunnel), the falls and the seep, her death, the Hoard, the exit."""
    import yaml
    path = os.path.join(HERE, 'ids.lock.yml')
    if not os.path.exists(path):
        return False
    lock = yaml.safe_load(open(path)) or {}
    E, V, D, X = lock['events'], lock['map_vars'], lock['doors'], lock['destructibles']

    def w(x, y, z, r=128, t=90, clear=1500):
        step = {'x': x, 'y': y, 'z': z, 'radius': r, 'timeout_seconds': t}
        if clear:
            step['clear_hostiles'] = clear
        return {'walk_to': step}

    def lua(src):
        return {'play_lua': {'source': src}}

    def loot(key, what):
        return lua(f'local g = gold()\nloot_chest({E["evt:chest_" + key]})\n'
                   f'log("{what} looted: gold " .. g .. " -> " .. gold())')

    def door(evt, mech, what):
        return lua(f'click({E[evt]}); wait(5)\nif door_state({D[mech]}) ~= "open" then error("{what} did not open: " '
                   f'.. door_state({D[mech]})) end')
    perch_n = X['destructible:perch_n']
    steps = [
        {'new_game_flow': {'start_map': 'hh_d09.blv'}},
        {'assert': {'map': 'hh_d09.blv'}},
        {'setup_shortcut': {'kind': 'immortal', 'value': True}},
        {'assert_mechanism': {'id': D['door:hoard'], 'state': 'closed'}},
        # The mouth, the midden, the camp and the vents.
        w(-700, -300, 0), w(-700, -900, 0), loot('midden', 'Kill Midden'),
        w(-700, 0, 0), w(-1950, 0, 0), loot('camp', "Keepers' Camp"),
        w(-1968, -1000, 0), w(-1950, -1300, 0), w(-1950, 0, 0),
        # The Watch, the Larder's hide flap, the Pens.
        w(-2096, 1200, 0), w(*door_points('watch_larder')[0], 0),
        door('evt:larder_door', 'door:larder', "the larder's hide flap"),
        w(*door_points('watch_larder')[1], 0, r=96), w(-1000, 960, 0), loot('larder', "Keepers' Larder"),
        w(*door_points('watch_larder')[1], 0, r=96), w(*door_points('watch_larder')[0], 0), w(-2200, 1300, 0),
        w(-2592, 1700, 0), w(-2592, 2700, -256, t=60), w(-2650, 3300, -256),
        # Into the Warrens and the Moulting Grotto.
        w(-3100, 3360, -256), w(-3700, 3360, -256), loot('warrens', 'Whelp Warrens'),
        w(-4256, 4100, -256), w(-4256, 4600, -256), loot('moult', 'Moulting Grotto'),
        # The Brood Ledge, the Bone Cache's secret leaf.
        w(-4256, 3500, -256), w(-5400, 3300, -256), w(-6528, 3450, -256),
        door('evt:bone_cache_door', 'door:bone_cache', "the Bone Cache's leaf"),
        w(-6528, 4000, -256, r=96), loot('bone_cache', 'Bone Cache'),
        # Down the Crown Passage onto the crown ledge: the Hoard is shut while she lives.
        w(-6528, 3450, -256), w(-7232, 3100, -256), w(-7232, 2600, -512, t=60), w(-7300, 1800, -512, clear=0),
        lua(f'click({E["evt:hoard"]}); wait(1)\nif door_state({D["door:hoard"]}) ~= "closed" then '
            'error("the Hoard opened while she lives") end'),
        # Over the bridges and perches to the shore: the shore wakes her.
        # H-55-style jump test: no jump off the overlook clears its parapets (west over the shore, north).
        {'movement_segment': {'input': 'forward', 'jump': True, 'seconds': 1.2, 'actor_collision': False,
                              'actor_ai': False,
                              'start': {'map': 'hh_d09.blv', 'x': -4760, 'y': -1800, 'z': OVER_TOP,
                                        'yaw_degrees': 180, 'pitch': 0},
                              'expect_stop': {'map': 'hh_d09.blv', 'x': -4800, 'y': -1800, 'z': OVER_TOP,
                                              'yaw_degrees': 180, 'pitch': 0},
                              'loose_tolerance': True, 'tolerance_xy': 1400, 'tolerance_z': 1000}},
        {'advance_runtime': {'seconds': 2}},
        {'assert': {'party_position': {'x': -4736, 'y': -1800, 'radius': 300, 'z_min': OVER_TOP - 20,
                                       'z_max': OVER_TOP + 200}}},
        {'movement_segment': {'input': 'forward', 'jump': True, 'seconds': 1.2, 'actor_collision': False,
                              'actor_ai': False,
                              'start': {'map': 'hh_d09.blv', 'x': -4736, 'y': -1600, 'z': OVER_TOP,
                                        'yaw_degrees': 90, 'pitch': 0},
                              'expect_stop': {'map': 'hh_d09.blv', 'x': -4736, 'y': -1500, 'z': OVER_TOP,
                                              'yaw_degrees': 90, 'pitch': 0},
                              'loose_tolerance': True, 'tolerance_xy': 1400, 'tolerance_z': 1000}},
        {'advance_runtime': {'seconds': 2}},
        {'assert': {'party_position': {'x': -4736, 'y': -1600, 'radius': 300, 'z_min': OVER_TOP - 20,
                                       'z_max': OVER_TOP + 200}}},
        # (Not over the bridges: her breath may already crack one under the party, and the walk then ends in the lake.)
        {'set_pose': {'map': 'hh_d09.blv', 'x': -5000, 'y': 0, 'z': -512, 'yaw_degrees': 0}},
        {'advance_runtime': {'seconds': 0.5}},
        w(-4800, 100, -512, r=96, t=20, clear=0),
        {'advance_runtime': {'seconds': 1}},
        lua(f'if mapvar({V["in_roost"]}) ~= 1 then error("the shore did not set in_roost") end'),
        # The crumble: stand on perch N; after the breath the rock cracks (2 s), then falls with the party into the lake.
        {'set_pose': {'map': 'hh_d09.blv', 'x': -5888, 'y': 1152, 'z': -512, 'yaw_degrees': 0}},
        {'console': {'line': f'destructible {perch_n} state', 'expect_contains': 'standing'}},
        # Her behaviour (lane V-W) breathes every 14 s after a 5.5 s hop and telegraph: within 30 s the crack shows.
        {'advance_runtime': {'seconds': 30}},
        lua(f'log("crack " .. mapvar({V["crack"]}) .. " t " .. mapvar({V["crack_t"]}))'),
        {'console': {'line': f'destructible {perch_n} state', 'expect_contains': 'broken'}},
        lua('if mapvar("hh_breath_hooks") < 1 then error("the breath hook never ran") end\n'
            'log("breath hooks " .. mapvar("hh_breath_hooks"))'),
        # The broken perch drops the party into the lava lake.
        {'advance_runtime': {'seconds': 3}},
        {'assert': {'party_position': {'x': -5888, 'y': 1152, 'radius': 600, 'z_min': LAKE - 20, 'z_max': LAKE + 60}}},
        # Wade out through the Slag Tunnel to the Falls Grotto.
        # (From the fall the wade goes on at the lake's south end: the walker does not path out of the column's
        # broken footprint, and the Matriarch hovers over the lake in the way.)
        {'set_pose': {'map': 'hh_d09.blv', 'x': -6144, 'y': -1900, 'z': LAKE, 'yaw_degrees': 270}},
        {'advance_runtime': {'seconds': 0.5}},
        w(-6144, -2100, LAKE, t=60, clear=0),
        w(-6144, -2500, -960, t=60, clear=0),
        w(-6144, -3000, -1024, t=60),
        # The falls: the Obsidian Grotto behind the westmost fall.
        w(-6300, -3520, -1024, r=96), door('evt:obsidian_door', 'door:obsidian', "the Obsidian Grotto's fall"),
        w(-7000, -3520, -1024, r=96), loot('obsidian', 'Obsidian Grotto'),
        w(-6300, -3200, -1024), w(-3500, -3300, -1024, t=120), w(-2900, -3300, -1024),
        # Her screams at 2/3 and 1/3 health (lane V-W's behaviour; the pattern of tests/vw_d09_matriarch.yml): her
        # health set to 30 % by Lua, then a small blow crosses both thresholds; a killing blow would skip them.
        # The standing nest (perch S; N fell above) hatches two whelps at each scream.
        {'set_pose': {'map': 'hh_d09.blv', 'x': -4900, 'y': 0, 'z': TOP, 'yaw_degrees': 180}},
        {'advance_runtime': {'seconds': 1}},
        {'lua_event': {'world_common': True, 'source':
            'local found = false\n'
            'for i = 0, 400 do\n'
            f'  if evt.GetMapActorMonsterId(i) == {MATRIARCH_ID} and not evt.IsMapActorDead(i) then\n'
            '    local _, full = evt.GetMapActorHp(i)\n'
            '    evt.SetMapActorHp(i, full * 30 // 100)\n'
            '    found = true\n'
            '  end\n'
            'end\n'
            'assert(found, "the Matriarch")\n'}},
        {'damage_actor': {'all': True, 'monster_ids': [MATRIARCH_ID], 'amount': 1, 'tier': 'spell'}},
        {'advance_runtime': {'seconds': 3}},
        lua('if mapvar("hh_matriarch_screams") ~= 2 then error("screams " .. mapvar("hh_matriarch_screams")) end\n'
            'if mapvar("hh_scream_hooks") ~= 2 then error("scream hooks " .. mapvar("hh_scream_hooks")) end'),
        {'assert': {'actor_count': {'near': [PERCH_S[0], PERCH_S[1], 1200], 'monster_id': WHELP_ID, 'min': 2}}},
        # Kill her: the Hoard's bone door opens.
        {'damage_actor': {'all': True, 'monster_ids': [MATRIARCH_ID], 'amount': matriarch_hp() * 20}},
        {'advance_runtime': {'seconds': 1}},
        {'clear_hostiles': {'radius': 12000}},
        {'advance_runtime': {'seconds': 5}},
        {'assert_mechanism': {'id': D['door:hoard'], 'state': 'open'}},
        {'set_pose': {'map': 'hh_d09.blv', 'x': -7300, 'y': 0, 'z': -512, 'yaw_degrees': 180}},
        {'advance_runtime': {'seconds': 0.5}},
        w(-7900, 200, -512, r=96), w(-8300, 200, -512, r=96), loot('hoard_w', 'Hoard (west coffer)'), loot('hoard_e', 'Hoard (east coffer)'),
        loot('hoard_cage', 'Hoard (cage)'),
        lua('if gold() < 30000 then error("the Hoard paid " .. gold()) end'),
        # Out by the mouth into Vharakesh, at the Roost's mouth in the Wyrm Cliffs.
        {'set_pose': {'map': 'hh_d09.blv', 'x': -640, 'y': 0, 'z': 0, 'yaw': 0.0, 'pitch': 0}},
        {'advance_runtime': {'seconds': 0.5}},
        w(-110, 0, 0, r=64, t=120, clear=1200),
        {'set_pose': {'map': 'hh_d09.blv', 'x': -110, 'y': 0, 'z': 0, 'yaw': 0.0, 'pitch': 0}},
        {'advance_runtime': {'seconds': 0.3}},
        {'press_interact': {'expect': {'kind': 'event_target'}}},
        {'advance_runtime': {'seconds': 0.3, 'present_dialogs': True}},
        {'assert': {'dialog': {'active': True, 'action_label_present': 'OK'}}},
        {'select_topic': {'match_label': 'OK'}},
        {'advance_runtime': {'seconds': 1.5, 'follow_map_move': True}},
        # Vharakesh's entrance:d09 (lane V-O, cell (44, 34), facing south); its z settles with V-O's next install.
        {'assert': {'map': 'hh_vharakesh.odm', 'party_position': {'x': -18432, 'y': 23552, 'radius': 400}}},
    ]
    doc = {'id': 'hesper_hive.d09.walk',
           'title': 'Hellwyrm Roost, the mouth to the Hoard (keepers, warrens, both secrets, the shore, a crumbling '
                    'perch and the wade out, the falls, the Matriarch, the Hoard, the way out)',
           'world': 'mm6', 'mode': 'faithful', 'steps': steps}
    with open(os.path.join(HERE, 'playtest.yml'), 'w') as f:
        f.write('# GENERATED by gen.py from ids.lock.yml (lane V-D1, D09).\n')
        import yaml as _y
        _y.safe_dump(doc, f, sort_keys=False, width=120, default_flow_style=None)
    return True


if __name__ == '__main__':
    rooms_data = rooms()
    objs, casks, chests = objects()
    dump(os.path.join(HERE, 'rooms.yml'), rooms_data)
    dump(os.path.join(HERE, 'objects.yml'), objs)
    dump(os.path.join(HERE, 'wiring.yml'), wiring(casks, chests))
    playtest()
    used = map2_rows.standins_used()
    print('wrote rooms.yml objects.yml wiring.yml' + (f'; stand-ins {used}' if used else ''))
