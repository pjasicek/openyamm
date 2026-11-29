#!/usr/bin/env python3
"""D14 The Brood Throne (hh_d14.blv, map 9224, the finale): writes rooms.yml, objects.yml, wiring.yml of this Studio
project.

Built by lane V-D2 (fork vd2-d14) from lane K3b's plan (PLAN.md; plan.py is imported for every outline, floor,
ceiling and link, so the two never drift) and the paintings concept/map2/art/d14_* (a: the Brood Throne, b: the Root
Nexus, c: the Tar Fens, d: the Seam Hall), in KD's Hive kit (maps/kit.py). A descent (H-75): the crust, the root
caverns, the throne; the finale per H-79. Generated files: change this script, then run it, `oymap fmt` and
`oymap validate`.

Liquids lie in sunken `levels` (the walks are each room's floor); the throne's lava is the arena's own floor and the
round platform, causeway, root mass, rib bridges and egg niches are one raised level (one simple outline) over it.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from common import ROOM_AMBIENT, opening_finishes, exit_frame, ngon, rect, surf, dump, q  # noqa: E402
from kit import (CHITIN, GIRDER, CALM, FLESH, SKIN, BONE, HORN, BASALT, DRESSED, FLOOR, OBSIDIAN, CRUST,  # noqa
                 FLESH_FLOOR, IRIS, JAW, ICHOR, BILE, TAR, LAVA, door_spans, hive_bays, rib_vault, dome_ribs,
                 ngon_piers, ngon_side_index, horn, IVORY, VEINED, EMBER)
import vdl  # noqa: E402
from map2_rows import row, standins_used  # noqa: E402
import plan  # noqa: E402

WARIRON = surf('hh_wariron', 256, 256)
SKY = {'texture': 'hh_chitpan', 'size': [256, 256], 'sky': True}
BLACK = {'texture': 'hh_tar', 'size': [128, 128], 'liquid': 'liquid'}
RIB_DECOS = []      # lane V-DL: curved bone decorations form() places (ribs, tusks, horns), added to objects.yml

CLEANSED = 120060            # H-79: set in the queen_dies cinematic's done event
D14_CLEARED = 120044

ARENA_C = plan.ARENA_C
QUEEN_AT = plan.QUEEN_AT
SACS = plan.SACS
FEN_ISLAND = plan.FEN_ISLAND
NURSE_HEART = plan.NURSE_HEART
BY_PLAN = {r.id: r for r in plan.rooms}

# Studio room ids are the plan's (room:<key>); themes by the plan's theme names, the arena its own (a lava floor).
THEME_OF = {r.id: r.theme for r in plan.rooms}
THEME_OF['room:arena'] = 'lake'
THEME_OF['room:shaft_foot'] = 'shaft'


def cog(key):
    import yaml
    path = os.path.join(HERE, 'ids.lock.yml')
    lock = (yaml.safe_load(open(path)) if os.path.exists(path) else None) or {}
    return (lock.get('decorations') or {}).get(key, 0)


# ---- geometry helpers --------------------------------------------------------------------------------------------

def bbox(poly):
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    return min(xs), min(ys), max(xs), max(ys)


def floor_at(r, x, y):
    """The plan room's floor height at (x, y) (a slope runs from `floor` at the far side to `to` at `slope`'s side)."""
    if not r.slope:
        return r.floor
    x0, y0, x1, y1 = bbox(r.outline)
    t = {'n': (y - y0) / (y1 - y0), 's': (y1 - y) / (y1 - y0), 'e': (x - x0) / (x1 - x0),
         'w': (x1 - x) / (x1 - x0)}[r.slope]
    t = min(1.0, max(0.0, t))
    return r.floor + (r.to - r.floor) * t


def ceil_at(r, x, y):
    if not r.slope:
        return r.ceiling
    return r.ceiling + floor_at(r, x, y) - r.floor


def shared_mid(a, b):
    """The middle of the longest stretch of facing parallel walls of rooms a and b (as kit.door_spans finds it)."""
    best = None
    pa, pb = a.outline, b.outline
    for i in range(len(pa)):
        p0, p1 = pa[i], pa[(i + 1) % len(pa)]
        ln = math.dist(p0, p1)
        ux, uy = (p1[0] - p0[0]) / ln, (p1[1] - p0[1]) / ln
        nx, ny = uy, -ux
        for j in range(len(pb)):
            r0, r1 = pb[j], pb[(j + 1) % len(pb)]
            lb = math.dist(r0, r1)
            vx, vy = (r1[0] - r0[0]) / lb, (r1[1] - r0[1]) / lb
            if ux * vx + uy * vy > -0.999:
                continue
            gap = (r0[0] - p0[0]) * nx + (r0[1] - p0[1]) * ny
            if not 0.5 <= gap <= 512.5:
                continue
            t0 = (r0[0] - p0[0]) * ux + (r0[1] - p0[1]) * uy
            t1 = (r1[0] - p0[0]) * ux + (r1[1] - p0[1]) * uy
            lo, hi = max(0.0, min(t0, t1)), min(ln, max(t0, t1))
            if hi - lo > 1 and (best is None or hi - lo > best[0]):
                m = (lo + hi) / 2
                best = (hi - lo, p0[0] + ux * m + nx * gap / 2, p0[1] + uy * m + ny * gap / 2, ux, uy)
    return best


def clip(poly, keep):
    """Sutherland-Hodgman: the part of a polygon inside the convex polygon `keep` (both counter-clockwise)."""
    out = [list(p) for p in poly]
    for i in range(len(keep)):
        a, b = keep[i], keep[(i + 1) % len(keep)]

        def inside(p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-6
        src, out = out, []
        for k in range(len(src)):
            p, n = src[k], src[(k + 1) % len(src)]
            if inside(p):
                out.append(p)
            if inside(p) != inside(n):
                dx, dy = n[0] - p[0], n[1] - p[1]
                ex, ey = b[0] - a[0], b[1] - a[1]
                t = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / (dx * ey - dy * ex)
                out.append([p[0] + t * dx, p[1] + t * dy])
    res = []
    for p in out:
        p = [q(p[0]), q(p[1])]
        if not res or p != res[-1]:
            res.append(p)
    if res and res[0] == res[-1]:
        res.pop()
    return res


def polar(c, a_deg, r):
    a = math.radians(a_deg)
    return [c[0] + r * math.cos(a), c[1] + r * math.sin(a)]


def arena_walk():
    """The throne's walkable level (painting d14_a): the round platform (16-gon r 1100), the causeway from the Queen's
    Stair (west), the root mass the Queen sits in (east, to the wall), a rib bridge south to the Hoard's sphincter and
    four rib bridges to the tusked egg niches on the diagonals: one simple outline, counter-clockwise."""
    cx, cy = ARENA_C
    r = 1100
    ap = r * math.cos(math.pi / 16)
    verts = [polar(ARENA_C, 101.25 + 22.5 * k, r) for k in range(16)]   # vertex k at 101.25 + 22.5 k degrees
    wall = ngon(ARENA_C, 1762 - 24, 16)
    flat = {}
    flat[180] = [[q(cx - ap), 4576], [-704, 4576], [-704, 4320], [q(cx - ap), 4320]]
    x0 = q(cx + ap)
    rm = clip(rect(x0, 3712, 2752, 5184), wall)
    start = rm.index([x0, 3712])
    ring = rm[start:] + rm[:start]
    flat[0] = [[x0, 3712]] + [p for p in ring[1:] if p[0] != x0] + [[x0, 5184]]
    flat[270] = [[cx - 128, q(cy - ap)], [cx - 128, cy - 1728 + 8], [cx + 128, cy - 1728 + 8], [cx + 128, q(cy - ap)]]
    niches = []
    for a in (45, 135, 225, 315):
        rad = math.radians(a)
        nx, ny, tx, ty = math.cos(rad), math.sin(rad), -math.sin(rad), math.cos(rad)
        c = polar(ARENA_C, a, 1450)
        n_ap = 1450 - 224 * math.cos(math.pi / 8)
        pts = [[cx + nx * ap - tx * 80, cy + ny * ap - ty * 80], [cx + nx * n_ap - tx * 80, cy + ny * n_ap - ty * 80]]
        pts += [polar(c, a + 202.5 + 45 * k, 224) for k in range(8)]     # from the inner flat's -t corner, round
        pts += [[cx + nx * n_ap + tx * 80, cy + ny * n_ap + ty * 80], [cx + nx * ap + tx * 80, cy + ny * ap + ty * 80]]
        niches.append(pts)
    out = []
    for k in range(16):
        out.append(verts[k])
        normal = (101.25 + 22.5 * k + 11.25) % 360
        if abs(normal - round(normal)) < 1e-6 and int(round(normal)) % 360 in flat:
            out.extend(flat[int(round(normal)) % 360])
    def tidy(pts):
        res = []
        for p in pts:
            p = [q(p[0]), q(p[1])]
            if not res or p != res[-1]:
                res.append(p)
        return res
    return tidy(out), [tidy(n) for n in niches]


def keep_left(poly, p, d):
    """The part of a convex polygon left of the line through p along direction d."""
    far = 100000
    a = [p[0] - d[0] * far, p[1] - d[1] * far]
    b = [p[0] + d[0] * far, p[1] + d[1] * far]
    half = [a, b, [b[0] - d[1] * far, b[1] + d[0] * far], [a[0] - d[1] * far, a[1] + d[0] * far]]
    return clip(poly, half)


def fen_pieces(lake):
    """The Tar Fens' lake round the island, cut by the three root bridges (E, N, W, 256 wide) and a narrow root ridge
    to the south: four convex pieces, each also cut off by a line 330 from the island's middle."""
    ix, iy = FEN_ISLAND
    out = []
    for quad, cuts in (('ne', [((ix, iy + 128), (1, 0)), ((ix + 128, iy), (0, -1))]),
                       ('nw', [((ix - 128, iy), (0, 1)), ((ix, iy + 128), (1, 0))]),
                       ('sw', [((ix, iy - 128), (-1, 0)), ((ix - 16, iy), (0, 1))]),
                       ('se', [((ix + 16, iy), (0, -1)), ((ix, iy - 128), (-1, 0))])):
        poly = [list(p) for p in lake]
        for p, d in cuts:
            poly = keep_left(poly, p, d)
        mid = math.radians({'ne': 45, 'nw': 135, 'sw': 225, 'se': 315}[quad])
        dx, dy = math.cos(mid), math.sin(mid)
        p = (ix + dx * 330, iy + dy * 330)
        poly = keep_left(poly, p, (dy, -dx))
        out.append(poly)
    return out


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


def stripes(r, spans, panels=(CALM, BONE), gap=48, width=128, skip=()):
    """Full-height strips on every wall of a sloped room (D07's): chitin gaps between strips by turns."""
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


def seeps(r, walls, every=320, width=16, surface=LAVA, start=None):
    """Thin liquid strips down a room's walls (KD2's seeps: a liquid face glows and lights the wall in the bake),
    from the band to under the frieze, in the gaps the walls' panels leave."""
    from common import wall_rects
    height = r['ceiling'] - r['floor']
    lo_z, hi_z = 48, height - 96
    if hi_z - lo_z < 96:
        return
    for i in walls:
        p0, ux, uy, ln = edge(r['outline'], i)
        named = [w for w in r.get('walls', []) if w['wall'] == i]
        taken = [t for w in named for t in wall_rects(r['outline'], w)]
        n = max(1, round(ln / every))
        for k in range(1, n, 2):
            for shift in (0, 40, -40, 80, -80, 120, -120):
                at = q(ln * k / n) + shift
                a, b = at - width // 2, at + width // 2
                if a < 32 or b > ln - 32:
                    continue
                if all(b <= t0 or a >= t1 or hi_z <= z0 or lo_z >= z1 for t0, t1, z0, z1 in taken):
                    wall_entry(r, i).append({'offset': a, 'length': width, 'bottom': lo_z, 'height': hi_z - lo_z,
                                             'surface': surface})
                    taken.append((a, b, lo_z, hi_z))
                    break


# ---- rooms -------------------------------------------------------------------------------------------------------

SLOPE_STEPS = {'room:stair_w': 16, 'room:stair_rw': 20, 'room:marrow_stair': 16, 'room:descent1': 24,
               'room:qstair': 24}


def base_room(pr):
    r = {'id': pr.id, 'name': pr.name, 'outline': [list(p) for p in pr.outline], 'floor': pr.floor,
         'ceiling': pr.ceiling, 'theme': 'theme:' + THEME_OF[pr.id]}
    if pr.slope:
        r['slope'] = {'to': pr.to, 'toward': pr.slope}
        if pr.id in SLOPE_STEPS:
            r['slope']['steps'] = SLOPE_STEPS[pr.id]
        r['ceiling_slope'] = {'to': pr.ceiling + pr.to - pr.floor, 'toward': pr.slope}
        r['bands'] = []
    return r


def rooms():
    rs = [base_room(pr) for pr in plan.rooms]
    by = {r['id']: r for r in rs}

    def R(key):
        return by['room:' + key]

    def add(key, field, items):
        R(key).setdefault(field, []).extend(items)

    # Round 10: the Marrow Pits read too bright (bone walls under two bowls): darker corners there.
    by['room:marrow']['ambient_override'] = True
    # Ambient (KD2: higher is darker): crust 14, roots 18, throne 10 (its lava lights it).
    for pr in plan.rooms:
        # Round 2 (v14-1 tour: 14 of 21 views under the mean of 26): corners a little lighter.
        amb = {'crust': 11, 'dig': 11, 'breach': 12, 'rootrock': 12, 'flesh': 11, 'tar': 11, 'marrow': 14,
               'taproot': 12, 'throne': 10, 'core': 10}.get(pr.theme)
        if amb is not None:
            by[pr.id]['ambient'] = amb
    by['room:marrow']['ambient'] = 18
    by['room:marrow'].pop('ambient_override', None)

    # 1 Breach: slag heaps of the dead reactor's plates.
    add('breach', 'platforms', [
        {'outline': ngon((-380, -5800), 150, 8), 'rise': 48, 'surface': CRUST, 'top_surface': CRUST},
        {'outline': ngon((420, -5760), 170, 8), 'rise': 64, 'surface': CRUST, 'top_surface': CRUST},
        {'at': [-520, -6150], 'size': [64, 320], 'top_size': [24, 280], 'rise': 420, 'facing': 0,
         'surface': WARIRON, 'top_surface': WARIRON, 'notes': 'A hull plate driven into the floor.'},
        {'at': [540, -6200], 'size': [64, 360], 'top_size': [24, 300], 'rise': 520, 'facing': 90,
         'surface': WARIRON, 'top_surface': WARIRON}])
    # 3 Shard Gallery: three hull shards standing in the floor like teeth.
    for (x, y, f, h) in ((-640, -4900, 0, 512), (80, -5100, 90, 448), (700, -4750, 0, 512)):
        add('shard', 'platforms', [
            {'at': [x, y], 'size': [96, 384], 'top_size': [16, 200], 'rise': h, 'facing': f, 'surface': CHITIN,
             'end_surface': WARIRON, 'top_surface': WARIRON}])
    # 5 Seam Hall (painting d14_d): the lava channel E-W with two basalt bridges at x +-704; the raised middle.
    seam_cut = [(-1408 + 16, -1408 + 16 + 0), (-832, -576), (576, 832)]
    pieces = [(-1392, -832), (-576, 576), (832, 1392)]
    R('seam')['levels'] = [{'id': f'level:seam_lava{k + 1}', 'outline': rect(x0, -2080, x1, -1824), 'floor': -416,
                            'surface': LAVA, 'edge': CRUST} for k, (x0, x1) in enumerate(pieces)]
    R('seam')['ceiling_levels'] = [{'outline': rect(-1024, -2464, 1024, -1440), 'ceiling': 768,
                                    'top_scale': [1, 0.35]}]
    # 9 Magma Chamber: the pool, with its rim walk.
    R('magma')['levels'] = [{'id': 'level:magma', 'outline': rect(1504, -5216, 2528, -4576), 'floor': -32,
                             'surface': LAVA, 'edge': CRUST}]
    # 10 Slag Pit: two terraces to the south.
    add('slag', 'platforms', [{'outline': rect(1584, -6128, 2448, -5904), 'rise': 64, 'surface': CRUST,
                               'top_surface': BASALT},
                              {'outline': rect(1584, -6128, 2448, -6000), 'base': 64, 'rise': 64, 'surface': DRESSED,
                               'top_surface': BASALT}])
    # 12 The Bore: the drill rig over its hole (a floor opening); the rig a chitin-and-iron drum hanging over it.
    R('bore')['ceiling_levels'] = [{'ceiling': 1152, 'top_scale': 0.35}]
    R('bore')['beams'] = [{'path': [[2406 - 360, -1952], [2406 + 360, -1952]], 'width': 64, 'depth': 64,
                           'bottom': 760, 'surface': WARIRON},
                          {'path': [[2406, -1952 - 360], [2406, -1952 + 360]], 'width': 64, 'depth': 64,
                           'bottom': 760, 'surface': WARIRON}]
    # 13 Rift: the lava river N-S with one basalt bridge.
    R('rift')['levels'] = [{'id': 'level:river_s', 'outline': rect(-2976, -2768, -2592, -2080), 'floor': -416,
                            'surface': LAVA, 'edge': CRUST},
                           {'id': 'level:river_n', 'outline': rect(-2976, -1824, -2592, -1136), 'floor': -416,
                            'surface': LAVA, 'edge': CRUST}]
    # 16 Sinkhole: broken crust plates round the hole.
    for k in range(6):
        a = 30 + 60 * k
        p = polar((0, -512), a, 520)
        add('sinkhole', 'platforms', [{'at': [q(p[0]), q(p[1])], 'size': [160, 96], 'rise': 24, 'facing': (a + 90) % 180,
                                       'surface': CRUST, 'top_surface': CRUST}])
    # 18 Basin: the ceiling rises where nothing is above; the flesh mound under the hole.
    R('basin')['ceiling_levels'] = [{'outline': rect(-944, 160, 944, 1264), 'ceiling': 64, 'top_scale': [1, 0.4]}]
    add('basin', 'platforms', [{'outline': ngon((0, -512), 300, 8), 'rise': 24, 'surface': FLESH,
                                'top_surface': FLESH_FLOOR, 'notes': 'The flesh mound that breaks the fall.'}])
    add('basin', 'pillars', [{'outline': ngon((-560, -160), 150, 8), 'surface': HORN,
                              'notes': 'The taproot plunging past northward.'}])
    # 20 Black Ichor Sump: the pool.
    R('ichor')['levels'] = [{'id': 'level:black_pool', 'outline': ngon((1376, -320), 288, 12), 'floor': -928,
                             'surface': BLACK, 'edge': CHITIN}]
    # 23 Root Knot Cave: the knot of roots (pillars).
    for c, rr in (((2500, 1056), 200), ((3300, 1056), 170), ((2900, 820), 120), ((2900, 1300), 110)):
        add('knot', 'pillars', [{'outline': ngon(c, rr, 8), 'surface': HORN}])
    # 24 Bloat Roost: bile pool in the middle.
    R('gasbag')['levels'] = [{'id': 'level:roost_bile', 'outline': rect(3904, 1856, 4544, 2336), 'floor': -1568,
                              'surface': BILE, 'edge': FLESH}]
    # 26 Root Nexus (painting d14_b): six root columns round the middle; a vault.
    R('nexus')['theme'] = 'theme:nexus'
    for k, c in enumerate(((-900, 3400), (900, 3400), (-1100, 4100), (1100, 4100), (-500, 4450), (500, 4450))):
        add('nexus', 'pillars', [{'outline': ngon(c, 160, 8), 'surface': VEINED}])    # V-DL: darker veined trunks
        # V-DL: a twisted root trunk (hh_dungeon_vdl's hh_vdl_root) round each pillar, floor to ceiling.
        RIB_DECOS.append({'id': f'deco:nexus_root_{k + 1}', 'room': 'room:nexus', 'at': list(c),
                          'decoration': vdl.other('hh_vdl_root_1312', 'hh_vdl_root', 1312), 'facing': 37 * k})
    # 29 Tar Fens (painting d14_c): a tar lake inside a shore 256 wide, root bridges E, N, W to the island.
    fx0, fy0, fx1, fy1 = bbox(plan.FENS)
    lake = rect(fx0 + 256, fy0 + 256, fx1 - 256, fy1 - 256)
    fens_tar = fen_pieces(lake)
    R('fens')['levels'] = [{'id': f'level:fen_tar{k + 1}', 'outline': p, 'floor': -1568, 'surface': TAR,
                            'edge': BASALT} for k, p in enumerate(fens_tar)]
    add('fens', 'platforms', [{'outline': ngon(FEN_ISLAND, 300, 8), 'rise': 32, 'surface': BONE,
                               'top_surface': FLESH_FLOOR, 'notes': 'The island of Root Heart I.'}])
    # Paint-over (d14_c): bone tusks along both edges of the three root bridges.
    ix, iy = FEN_ISLAND
    for d in (360, 520, 680):
        for (bx, by_), side in (((ix + d, iy), 'y'), ((ix - d, iy), 'y'), ((ix, iy + d), 'x')):
            for s in (-150, 150):
                at = [bx, by_ + s] if side == 'y' else [bx + s, by_]
                # V-DL (#7): curved ivory tusks leaning out over the tar, not striped cones.
                inward = (90 if s < 0 else 270) if side == 'y' else (0 if s < 0 else 180)
                RIB_DECOS.append(vdl.tusk(f'fen_tusk_{d}_{side}_{bx}_{by_}_{s}'.replace('-', 'm'), 'room:fens', at,
                                          184, inward))
    # 30 Gloamer Nest, 32 Tar Channel, 33 Spawning Pool: tar.
    cx0, cy0, cx1, cy1 = bbox(plan.CHANNEL)
    R('channel')['levels'] = [{'id': 'level:channel_tar', 'outline': rect(-4768, cy0 + 16, -4576, cy1 - 16),
                               'floor': -1568, 'surface': TAR, 'edge': BASALT}]
    sx0, sy0, sx1, sy1 = bbox(plan.SPAWN_POOL)
    R('spawn_pool')['levels'] = [{'id': 'level:spawn_tar', 'outline': ngon((-4672, (sy0 + sy1) // 2), 384, 8),
                                  'floor': -1568, 'surface': TAR, 'edge': BASALT}]
    # 31 Drowned Shrine: tar floor round a ring level (the idol up to its chest in tar): a tar pool round the idol.
    dx0, dy0, dx1, dy1 = bbox(plan.DROWNED)
    R('drowned')['levels'] = [{'id': 'level:drowned_tar', 'outline': rect(dx0 + 96, dy0 + 96, dx1 - 96, dy1 - 160),
                               'floor': -1568, 'surface': TAR, 'edge': BONE}]
    # 35 Nurseries: six sunken flesh beds; the Heart's root dais in the middle.
    nx0, ny0, nx1, ny1 = bbox(plan.NURSERY)
    beds = [(x, y) for x in (nx0 + 192, nx1 - 704) for y in (ny0 + 192, (ny0 + ny1) // 2 - 224, ny1 - 640)]
    R('nursery')['levels'] = [{'id': f'level:bed{k + 1}', 'outline': rect(x, y, x + 512, y + 448), 'floor': -1568,
                               'surface': BILE, 'edge': FLESH} for k, (x, y) in enumerate(beds)]
    add('nursery', 'platforms', [{'outline': ngon(NURSE_HEART, 260, 8), 'rise': 48, 'surface': HORN,
                                  'top_surface': FLESH_FLOOR, 'notes': 'The root dais of Root Heart II.'}])
    # 40 Marrow Pits: four sunken bone pits.
    R('marrow')['levels'] = [{'id': f'level:marrow{k + 1}', 'outline': rect(x, y, x + 512, y + 512),
                              'floor': -2080, 'surface': BONE, 'edge': BONE}
                             for k, (x, y) in enumerate((x, y) for x in (5504, 6208) for y in (320, 1248))]
    # 44 Rootcoil Landing: the taproot coils round its middle.
    add('landing1', 'pillars', [{'outline': ngon((0, 8096), 256, 8), 'surface': HORN}])
    # 47 Deep Landing: lava seams in the floor.
    lx0, ly0, lx1, ly1 = bbox(plan.LANDING2)
    R('landing2')['levels'] = [{'id': 'level:deep_seam', 'outline': rect(lx0 + 160, ly0 + 448, lx1 - 160, ly0 + 544),
                                'floor': -3104, 'surface': LAVA, 'edge': CRUST}]
    # 48 Weeping Root: the basin.
    wx0, wy0, wx1, wy1 = bbox(plan.WEEPING)
    R('weeping')['levels'] = [{'id': 'level:weeping', 'outline': ngon(((wx0 + wx1) // 2, wy1 - 200), 120, 8),
                               'floor': -3104, 'surface': ICHOR, 'edge': HORN}]
    # 53 The Brood Throne (painting d14_a): lava floor (32 under the walk, so a party that falls in climbs out), one
    # raised walkable level, a rib dome.
    R('arena')['floor'] = -4640
    walk, niches = arena_walk()
    R('arena')['levels'] = [{'id': 'level:walk', 'outline': walk, 'floor': -4608, 'surface': OBSIDIAN,
                             'edge': CRUST}] + [
        {'id': f'level:niche{k + 1}', 'outline': n, 'floor': -4608, 'surface': OBSIDIAN, 'edge': CRUST}
        for k, n in enumerate(niches)]
    R('arena')['ceiling_levels'] = [{'ceiling': -1856, 'top_scale': 0.3}]
    # 54 Heartroot: the core shaft.
    R('heartroot')['levels'] = [{'id': 'level:core', 'outline': ngon((3424, 4448), 320, 8), 'floor': -4640,
                                 'surface': LAVA, 'edge': CRUST}]
    R('heartroot')['ceiling_levels'] = [{'outline': rect(2800, 3824, 4048, 5072), 'ceiling': -2304,
                                         'top_scale': 0.3}]

    ops = openings(rs)
    themes = theme_list()
    opening_finishes(rs, themes, [o for o in ops if o.get('in') != 'floor'], FLOOR, 32)
    form(rs, ops)
    for o in ops:
        o.pop('_sill', None)
    return {'format': 0, 'themes': themes, 'defaults': {'theme': 'theme:crust', 'ambient': ROOM_AMBIENT},
            'rooms': rs, 'openings': ops}


def theme_list():
    def t(name, wall, floor, ceiling, bands, reveal, door=JAW):
        return {'id': 'theme:' + name, 'wall': wall, 'floor': floor, 'ceiling': ceiling,
                'bands': [{'height': h, 'surface': s} for h, s in bands], 'reveal': reveal, 'door': door}
    return [
        t('crust', BASALT, BASALT, BASALT, [(96, CRUST)], DRESSED),
        t('breach', CHITIN, FLOOR, CHITIN, [(128, DRESSED)], GIRDER, WARIRON),
        t('dig', DRESSED, OBSIDIAN, BASALT, [(96, CHITIN)], WARIRON, WARIRON),
        t('shaft', CHITIN, OBSIDIAN, SKY, [(96, DRESSED)], WARIRON, WARIRON),
        t('rootrock', BASALT, FLESH_FLOOR, BASALT, [(96, FLESH)], BONE, IRIS),
        t('flesh', CALM, FLESH_FLOOR, CALM, [(128, BASALT)], GIRDER, IRIS),
        t('tar', BASALT, FLESH_FLOOR, CALM, [(160, FLESH)], BONE, IRIS),
        t('marrow', CHITIN, FLOOR, CALM, [(128, DRESSED)], BONE, IRIS),
        t('taproot', CHITIN, FLOOR, CALM, [(128, BASALT)], IVORY, IRIS),
        t('throne', CHITIN, EMBER, CALM, [(192, CRUST)], GIRDER, IRIS),
        t('lake', CALM, LAVA, CALM, [(256, CRUST)], GIRDER, IRIS),
        t('core', CRUST, OBSIDIAN, BASALT, [(128, DRESSED)], GIRDER, IRIS),
        # V-DL (#8, paint-over d14_nexus): the Root Nexus in dark chitin round its root trunks, a seamed stone floor.
        t('nexus', CHITIN, EMBER, CALM, [(128, BASALT)], IVORY, IRIS),
    ]


# Opening details beyond the plan: arches (KD's kit) and fixed heights.
OPEN_HEIGHT = {'open:qstair_arena': 384, 'open:arena_heartroot': 320, 'open:arena_hoard': 256,
               'open:nexus_root_gate': 448}


def openings(rs):
    out = []
    for lk in plan.links:
        a, b = BY_PLAN[lk.a], BY_PLAN[lk.b]
        ka, kb = lk.a.split(':')[1], lk.b.split(':')[1]
        oid = f'open:{ka}_{kb}'
        if lk.kind == 'drop':
            hole = {'open:sinkhole_basin': ngon((0, -512), 400, 8), 'open:bore_sump': ngon((2406, -1952), 320, 8)}[oid]
            out.append({'id': oid, 'from': lk.a, 'to': lk.b, 'in': 'floor', 'outline': hole})
            continue
        geo = shared_mid(a, b)
        if geo is None:
            raise SystemExit(f'no shared wall for {oid}')
        _, mx, my, ux, uy = geo
        w = lk.width
        pts = [(mx - ux * w / 2, my - uy * w / 2), (mx, my), (mx + ux * w / 2, my + uy * w / 2)]
        fl = max(max(floor_at(a, x, y), floor_at(b, x, y)) for x, y in pts)
        ce = min(min(ceil_at(a, x, y), ceil_at(b, x, y)) for x, y in pts)
        avail = ce - fl
        h = OPEN_HEIGHT.get(oid) or min(q(avail - 48), 384 if w >= 384 else 320)
        h = max(160, min(h, q(avail - 16)))
        o = {'id': oid, 'from': lk.a, 'to': lk.b, 'width': w, 'height': h, '_sill': q(fl)}
        if lk.kind == 'open' and h + 96 + 48 <= avail and w <= 384:
            o['shape'] = 'arch'
            o['apex'] = h + 96
        out.append(o)
    return out


def form(rs, ops):
    by = {r['id']: r for r in rs}
    spans = {r['id']: [] for r in rs}
    for o in ops:
        if o.get('in') == 'floor':
            continue
        # kit.door_spans takes the higher of the two rooms' `floor`; a stair's floor at the doorway is its own.
        sill = o.get('_sill')
        for rid, entries in door_spans(rs, [o]).items():
            for e, lo, hi, bottom, top in entries:
                if sill is not None:
                    floor = by[rid]['floor'] if 'slope' not in by[rid] else None
                    base = floor if floor is not None else sill
                    bottom, top = sill - base if floor is not None else 0, sill - base + o['height'] + 96 \
                        if floor is not None else o['height'] + 96
                spans[rid].append((e, lo, hi, bottom, top))
    # The exits on walls are kept clear of piers and panels.
    spans['room:breach'].append((0, 640 - 160, 640 + 160, 0, 384))          # south wall: the funnel to D13
    spans['room:shaft_foot'].append((3, 320 - 160, 320 + 160, 0, 384))     # west wall: the lift cage
    spans['room:heartroot'].append((1, 640 - 192, 640 + 192, 0, 384))      # east wall: the Ascent Root

    per_theme = {
        # V-DL (LOOK_BACKLOG #15): rough basalt and chitin bays, not dressed slabs.
        'crust': dict(pier_surface=CHITIN, flank=DRESSED, panel=DRESSED, panel_alt=CRUST, band=96, frieze=48),
        'breach': dict(pier_surface=CHITIN, flank=GIRDER, panel=WARIRON, panel_alt=VEINED, band=128, frieze=64,
                       pier_base=DRESSED),
        'dig': dict(pier_surface=WARIRON, flank=GIRDER, panel=CHITIN, panel_alt=BASALT, band=96, frieze=48),
        'shaft': dict(pier_surface=WARIRON, flank=GIRDER, panel=DRESSED, panel_alt=WARIRON, band=96, frieze=48),
        'rootrock': dict(pier_surface=CHITIN, flank=IVORY, panel=CALM, panel_alt=VEINED, band=96, frieze=48,
                         pier_base=CHITIN),
        'flesh': dict(pier_surface=CHITIN, flank=IVORY, panel=VEINED, panel_alt=CALM, band=128, frieze=64,
                      pier_base=BASALT),
        'tar': dict(pier_surface=CHITIN, flank=IVORY, panel=CALM, panel_alt=VEINED, band=160, frieze=64),
        'marrow': dict(pier_surface=BONE, flank=CHITIN, panel=CALM, panel_alt=BONE, band=128, frieze=64,
                       pier_base=DRESSED),
        'taproot': dict(pier_surface=HORN, flank=BONE, panel=CALM, panel_alt=FLESH, band=128, frieze=64,
                        pier_base=BASALT),
        'throne': dict(pier_surface=CHITIN, flank=IVORY, panel=VEINED, panel_alt=CALM, band=192, frieze=64,
                       pier_base=DRESSED),
        'core': dict(pier_surface=CHITIN, flank=BONE, panel=FLESH, panel_alt=DRESSED, band=128, frieze=64),
        'nexus': dict(pier_surface=CHITIN, flank=IVORY, panel=CALM, panel_alt=DRESSED, band=128, frieze=64,
                      pier_base=BASALT),
    }
    # Stair risers count as wall (K5's share check): three strip surfaces and narrow gaps keep each under 45 %.
    strip_panels = {'crust': (DRESSED, CHITIN, CRUST), 'rootrock': (CALM, BONE, FLESH),
                    'taproot': (VEINED, IVORY, CALM, FLESH), 'marrow': (CALM, BONE, FLESH),
                    'throne': (VEINED, IVORY, CALM, CRUST), 'core': (FLESH, DRESSED, CHITIN)}
    for r in rs:
        th = r['theme'].split(':')[1]
        if r['id'] in ('room:arena', 'room:bore'):
            continue
        if 'slope' in r:
            stripes(r, spans, panels=strip_panels.get(th, (CALM, BONE)), gap=24)
            continue
        opts = dict(per_theme.get(th, per_theme['crust']))
        height = r['ceiling'] - r['floor']
        bay = 384 if height >= 512 else 320
        if height < 448:
            opts['frieze'] = 32
        hive_bays(r, spans, bay=bay, split=True, **opts)

    # The Root Gate's little room: horn root ribs over its calm flesh (v14-1: flesh 49 %, v14-2 chitin 58 %).
    seeps(by['room:root_gate'], range(4), every=128, width=48, surface=HORN)
    # Ribbed vaults over the big halls (KD's kit), bone or horn ribs.
    def vault(key, rise, axis, n, surface=BONE):
        r = by['room:' + key]
        x0, y0, x1, y1 = bbox(r['outline'])
        lo, hi = (y0, y1) if axis == 'y' else (x0, x1)
        at = [q(lo + (hi - lo) * (k + 1) / (n + 1)) for k in range(n)]
        if surface in (BONE, HORN):
            # V-DL (LOOK_BACKLOG #1): curved ivory rib decorations under the vault, not straight bone beams.
            vdl.vault_ribs(r, key, rise, at, axis, 128, RIB_DECOS)
            return
        rib_vault(r, rise, at, axis=axis, gap=128, scale=0.3, width=64, depth=48, spring=128, surface=surface)
    def ribs(key, axis, n, surface=BONE):
        """Straight ribs across a room with pillars (no vault: a ceiling level would cut the pillars)."""
        r = by['room:' + key]
        x0, y0, x1, y1 = bbox(r['outline'])
        for k in range(n):
            if axis == 'y':
                y = q(y0 + (y1 - y0) * (k + 1) / (n + 1))
                path = [[x0 + 2, y], [x1 - 2, y]]
            else:
                x = q(x0 + (x1 - x0) * (k + 1) / (n + 1))
                path = [[x, y0 + 2], [x, y1 - 2]]
            r.setdefault('beams', []).append({'path': path, 'width': 72, 'depth': 56, 'bottom': r['ceiling'] - 120,
                                              'surface': surface})
    vault('shard', 160, 'x', 4, BONE)
    vault('dig_camp', 128, 'x', 4, GIRDER)
    # V-DL (LOOK_BACKLOG #8, painting d14_b): curved ribs clear of the six root trunks (two across, one along the
    # middle), and the Root Gate framed by two great horns leaning out and curving back over it.
    nx = by['room:nexus']
    vdl.flat_ribs(nx, 'nexus', [3060, 3760], 'x', RIB_DECOS)
    vdl.flat_ribs(nx, 'nexus_mid', [0], 'y', RIB_DECOS)
    for sx, side in ((-1, 'w'), (1, 'e')):
        RIB_DECOS.append(vdl.tusk(f'root_gate_{side}', 'room:nexus', [sx * 320, 4600], 720,
                                  180 if sx < 0 else 0, model='hh_vdl_horn'))
    vault('nursery', 320, 'y', 4, BONE)
    vault('fens', 320, 'y', 4, HORN)
    vault('court', 256, 'x', 3, BONE)
    ribs('knot', 'x', 5, IVORY)
    vault('marrow', 192, 'y', 3, BONE)
    ribs('landing1', 'x', 3, IVORY)
    vault('magma', 192, 'x', 3, GIRDER)
    # The Seam Hall's Kreegan shoring: chitin girder beams across every 384 (painting d14_d).
    seam = by['room:seam']
    x0, y0, x1, y1 = bbox(seam['outline'])
    # V-DL (#15): raking shores, from low on the south wall up under the raised ceiling (painting d14_d's struts).
    seam.setdefault('beams', []).extend(
        {'path': [[x, y0 + 2], [x, -2464]], 'width': 56, 'depth': 56, 'bottom': -160, 'bottom_end': 360,
         'surface': GIRDER}
        for x in range(x0 + 256, x1 - 128, 384))
    # Lava seams down the crust's walls (painting d14_d): thin glowing strips.
    # V-DL (#15): in the Seam Hall the cracks wider and more of them, 32 and 16 by turns.
    seeps(seam, range(len(seam['outline'])), every=256, width=32, surface=LAVA)
    seeps(seam, range(len(seam['outline'])), every=160, width=16, surface=LAVA)
    for key in ('shard', 'rift', 'magma', 'sinkhole', 'landing2'):
        seeps(by['room:' + key], range(len(by['room:' + key]['outline'])), every=256, width=16, surface=LAVA)
    # Ichor seeps in the root bark.
    for key in ('basin', 'nexus', 'landing1', 'weeping'):
        seeps(by['room:' + key], range(len(by['room:' + key]['outline'])), every=640, width=16, surface=ICHOR)

    # The Bore: piers at its 12 flats, panels between.
    bore = by['room:bore']
    hive_bays(bore, spans, bay=600, piers=False, split=True, **{k: v for k, v in per_theme['dig'].items()
                                                                  if k not in ('pier_surface', 'flank')})
    ngon_piers(bore, plan.BORE_C, 1000, 12, pier=(112, 48), frieze=48, pier_surface=WARIRON, flank=GIRDER,
               skip={ngon_side_index(12, 180), ngon_side_index(12, 270)})
    bore['beams'].extend(dome_ribs(plan.BORE_C, 1000, 12, 896, 1152, 0.35, surface=GIRDER, spring=96, crown=False))

    # The Brood Throne: chitin piers framing flesh panels (painting d14_a), a horn-ribbed dome.
    ar = by['room:arena']
    hive_bays(ar, spans, bay=700, piers=False, split=True, panel=FLESH, panel_alt=CALM, band=256, frieze=96,
              panel_top=1600)
    # Painting d14_a: a tall glowing lava fall in the middle of every wall bay (the flame niches between the
    # pilasters), from the crust band up; liquid faces glow and light the walls in the bake.
    for i in range(16):
        if i in (ngon_side_index(16, 180), ngon_side_index(16, 0), ngon_side_index(16, 270)):
            continue
        p0, ux, uy, ln = edge(ar['outline'], i)
        panels = wall_entry(ar, i)
        mid = ln / 2
        from common import wall_rects
        taken = [t for w in ar['walls'] if w['wall'] == i for t in wall_rects(ar['outline'], w)]
        lo, hi, z0, z1 = q(mid - 48), q(mid + 48), 288, 900
        panels[:] = [p for p in panels if not (p.get('offset', 0) < hi and p.get('offset', 0) + p.get('length', 0) > lo
                                               and p.get('bottom', 0) < z1 and p.get('bottom', 0) + p.get('height', 9999) > z0)]
        panels.append({'offset': lo, 'length': hi - lo, 'bottom': z0, 'height': z1 - z0, 'surface': LAVA})
    doors = {ngon_side_index(16, 180), ngon_side_index(16, 0), ngon_side_index(16, 270)}
    ngon_piers(ar, ARENA_C, 1762, 16, pier=(144, 64), frieze=96, pier_surface=CHITIN, flank=HORN, skip=doors)
    ar['beams'] = dome_ribs(ARENA_C, 1762, 16, -2560, -1856, 0.3, surface=IVORY, width=72, depth=56, spring=320,
                            crown=False)     # the crown ring's segments overlapped coplanar (audit)
    # Tusks along the causeway (painting d14_a) and round the egg niches.
    # V-DL (#20): curved ivory tusks (decorations) instead of horn cones.
    for x in range(-368, -96, 192):
        for y in (4340, 4556):
            # (round 2: leaning out over the lava, not into the walk at the camera)
            RIB_DECOS.append(vdl.tusk(f'causeway_{x}_{y}'.replace('-', 'm'), 'room:arena', [x, y], 152,
                                      90 if y < 4448 else 270, floor_height=-4608))
    for a in (45, 135, 225, 315):
        c = polar(ARENA_C, a, 1450)
        for da in (-50, 50, 0):
            p = polar(c, a + da, 180)
            # leaning in toward the niche's middle
            RIB_DECOS.append(vdl.tusk(f'niche_{a}_{da}'.replace('-', 'm'), 'room:arena', [q(p[0]), q(p[1])],
                                      360, (a + da) % 360, floor_height=-4608))
    # The Queen's throne of flesh against the east wall: a stepped root mass behind her.
    ar['platforms'].extend([
        # The flesh wall she is fused to, either side of the Heartroot's door (y 4256-4640), which must stay walkable.
        {'outline': rect(2560, 3968, 2720, 4224), 'rise': 640, 'surface': FLESH, 'top_surface': HORN,
         'notes': 'The flesh wall she is fused to (south of the Heartroot door).'},
        {'outline': rect(2560, 4672, 2720, 4928), 'rise': 640, 'surface': FLESH, 'top_surface': HORN,
         'notes': 'The flesh wall she is fused to (north of the Heartroot door).'}])


# ---- objects -----------------------------------------------------------------------------------------------------

def objects():
    ff = 'hh_horn_fire_bowl'
    decorations, lights = [], []

    def light(lid, room, at, h, radius, color, pulse=None, on=True):
        d = {'id': 'light:' + lid, 'room': 'room:' + room, 'at': [q(at[0]), q(at[1])], 'height': h,
             'radius': radius, 'color': color}
        if pulse:
            d['pulse'] = {'intensity': [0.6, 1.0], 'frequency': pulse}
        if not on:
            d['on'] = False
        lights.append(d)

    def bowl(did, room, at, radius=500, h=150):
        decorations.append({'id': 'deco:fire_' + did, 'room': 'room:' + room, 'at': [q(at[0]), q(at[1])],
                            'decoration': ff})

    LAVA_C, ICHOR_C, BILE_C, SAC_C = [255, 90, 30], [235, 52, 36], [200, 230, 60], [255, 150, 150]
    # ---- the crust
    light('funnel', 'breach', (0, -6250), 820, 900, [120, 255, 140], 0.2)
    light('slag_w', 'breach', (-380, -5800), 80, 400, [255, 120, 40])
    light('slag_e', 'breach', (420, -5760), 90, 400, [255, 120, 40])
    light('shaft_sky', 'shaft_foot', (-1152, -5952), 1400, 700, [255, 110, 80])
    # Lane BZ (2026-11-28): shaft, marrow1 and the bore's r2 bowls off their doorways (tests/deco_clearance.py).
    bowl('shaft', 'shaft_foot', (-800, -6182))
    for k, (x, y) in enumerate(((-1100, -5000), (1100, -5000), (-1100, -4500), (1100, -4500))):
        light(f'shard_seam{k + 1}', 'shard', (x, y), 96, 500, [255, 100, 40], 0.25)
    bowl('shard_w', 'shard', (-900, -4500)); bowl('shard_e', 'shard', (900, -5300))
    light('runnel1', 'slope1', (-200, -4000), 60, 500, LAVA_C, 0.3)
    light('runnel2', 'slope1', (-200, -3100), 60, 500, LAVA_C, 0.27)
    for k, x in enumerate((-1100, -300, 300, 1100)):
        light(f'channel{k + 1}', 'seam', (x, -1952), 40, 800, LAVA_C, 0.2)
    for k, (x, y) in enumerate(((-2900, -5200), (-1400, -5200), (-2900, -4200), (-1400, -4200))):
        bowl(f'camp{k + 1}', 'dig_camp', (x, y))
    bowl('ore', 'ore_store', (-3360, -4600))
    bowl('barracks_w', 'barracks', (-2600, -3400)); bowl('barracks_e', 'barracks', (-1650, -3400))
    for k, x in enumerate((1700, 2000, 2350)):
        light(f'magma{k + 1}', 'magma', (x, -4900), 40, 900, [255, 110, 40], 0.15)
    light('slag_seep', 'slag', (2016, -6080), 120, 450, LAVA_C, 0.3)
    light('drill', 'bore', plan.BORE_C, 600, 700, [255, 120, 50], 0.4)
    bowl('bore_n', 'bore', (2406, -1100)); bowl('bore_e', 'bore', (3250, -1952))
    for k, y in enumerate((-2600, -2250, -1700, -1300)):
        light(f'river{k + 1}', 'rift', (-2784, y), 40, 800, LAVA_C, 0.2)
    light('hollow', 'hollow', (-4048, -2048), 200, 350, [120, 170, 255])
    light('sink_w', 'sinkhole', (-450, -512), 60, 600, LAVA_C, 0.3)
    light('sink_e', 'sinkhole', (450, -512), 60, 600, LAVA_C, 0.33)
    # ---- the roots
    for k, (x, y) in enumerate(((-3700, 600), (-3300, 1100))):
        light(f'ledge{k + 1}', 'rim_w', (x, y), 300, 450, SAC_C, 0.4)
    for k, (x, y) in enumerate(((-900, -600), (900, 0), (-900, 900))):
        light(f'basin_seep{k + 1}', 'basin', (x, y), 200, 600, ICHOR_C, 0.3)
    light('basin_sac1', 'basin', (600, 1000), 300, 450, SAC_C, 0.5)
    light('basin_sac2', 'basin', (-600, -200), 300, 450, SAC_C, 0.45)
    for k, x in enumerate((-2500, -1500)):
        light(f'rootway{k + 1}', 'rootway', (x, 992), 300, 450, SAC_C, 0.4)
    light('black_pool', 'ichor', (1376, -320), 60, 800, [120, 200, 60], 0.15)
    light('sump', 'sump', (2406, -1952), 300, 500, [255, 120, 50])
    for k, y in enumerate((-1000, 0)):
        light(f'gnawed{k + 1}', 'gnawed', (2406, y), 250, 450, SAC_C, 0.4)
    for k, x in enumerate((2100, 2900, 3700)):
        light(f'knot{k + 1}', 'knot', (x, 700), 400, 500, SAC_C, 0.35)
    light('roost_bile1', 'gasbag', (4100, 2100), 60, 700, BILE_C, 0.3)
    light('roost_bile2', 'gasbag', (4400, 2100), 60, 700, BILE_C, 0.27)
    light('slope_sac1', 'root_slope', (0, 1700), 200, 450, SAC_C, 0.4)
    light('slope_sac2', 'root_slope', (0, 2500), 200, 450, SAC_C, 0.45)
    nexus_sacs = []
    for k, (x, y) in enumerate(((-1250, 3100), (1250, 3100), (-1250, 4500), (1250, 4500))):
        light(f'nexus_sac{k + 1}', 'nexus', (x, y), 500, 600, SAC_C, 0.4)
        nexus_sacs.append(f'light:nexus_sac{k + 1}')
    light('nexus_seep1', 'nexus', (-900, 3400), 300, 500, ICHOR_C, 0.3)
    light('nexus_seep2', 'nexus', (900, 3400), 300, 500, ICHOR_C, 0.33)
    nexus_sacs += ['light:nexus_seep1', 'light:nexus_seep2']
    light('root_stair', 'stair_rw', (-3520, 2000), 0, 450, SAC_C, 0.4)
    for k, x in enumerate((-2600, -1800)):
        light(f'fen_walk{k + 1}', 'fen_walk', (x, 3904), 250, 450, SAC_C, 0.4)
    light('heart1', 'fens', FEN_ISLAND, 300, 1300, [255, 60, 60], 0.8)
    for k, (x, y) in enumerate(((-4800, 3000), (-3100, 3000), (-4800, 4800), (-3100, 4800))):
        light(f'fen_sac{k + 1}', 'fens', (x, y), 450, 450, SAC_C, 0.35)
    light('fen_tar', 'fens', (-3968, 3300), 20, 700, [200, 40, 30], 0.12)
    light('nest', 'fen_nest', (-5408, 4608), 250, 400, SAC_C, 0.4)
    light('drowned_eyes', 'drowned', (-4672, 2300), 250, 350, [120, 170, 255])
    light('channel_tar', 'channel', (-4672, 5600), 20, 500, [200, 40, 30], 0.12)
    light('pool_sac1', 'spawn_pool', (-5100, 6400), 350, 450, SAC_C, 0.4)
    light('pool_sac2', 'spawn_pool', (-4250, 6900), 350, 450, SAC_C, 0.45)
    for k, x in enumerate((1800, 2600)):
        light(f'nurse_walk{k + 1}', 'nurse_walk', (x, 3904), 250, 450, SAC_C, 0.4)
    light('heart2', 'nursery', NURSE_HEART, 300, 1300, [255, 60, 60], 0.8)
    nx0, ny0, nx1, ny1 = bbox(plan.NURSERY)
    for k, (x, y) in enumerate(((nx0 + 448, ny0 + 416), (nx1 - 448, ny0 + 416), (nx0 + 448, ny1 - 416),
                                (nx1 - 448, ny1 - 416))):
        light(f'bed{k + 1}', 'nursery', (x, y), 20, 500, BILE_C, 0.3)
    light('egg_vault', 'egg_vault', (5408, 4608), 250, 400, SAC_C, 0.4)
    light('creche', 'creche', (4224, 5600), 250, 400, SAC_C, 0.4)
    light('den1', 'den', (3800, 6656), 350, 500, SAC_C, 0.4)
    light('den2', 'den', (4650, 6656), 350, 500, SAC_C, 0.45)
    bowl('marrow1', 'marrow', (5708, 904)); bowl('marrow2', 'marrow', (6700, 1056))
    light('marrow_seep1', 'marrow', (6112, 600), 200, 500, ICHOR_C, 0.3)
    light('marrow_seep2', 'marrow', (6112, 1600), 200, 500, ICHOR_C, 0.33)
    light('ossuary', 'ossuary', (6112, -224), 200, 350, [120, 170, 255])
    light('gate', 'root_gate', (0, 4960), 300, 500, ICHOR_C, 0.5)
    # ---- the throne
    for k, y in enumerate((5800, 6500, 7200)):
        light(f'descent{k + 1}', 'descent1', (0, y), 200, 450, SAC_C, 0.4)
    light('coil_seep1', 'landing1', (-500, 8096), 300, 500, ICHOR_C, 0.3)
    light('coil_seep2', 'landing1', (500, 8096), 300, 500, ICHOR_C, 0.33)
    light('sheds', 'sheds', (1120, 8096), 250, 400, SAC_C, 0.4)
    light('lower_descent', 'descent2', (-1700, 8096), 200, 450, SAC_C, 0.4)
    light('deep_seam1', 'landing2', (-3600, 8096), 20, 600, LAVA_C, 0.25)
    light('deep_seam2', 'landing2', (-3050, 8096), 20, 600, LAVA_C, 0.28)
    light('weeping', 'weeping', (-3328, 9080), 100, 600, ICHOR_C, 0.3)
    throat_lights = []
    for k, y in enumerate((7000, 6100, 5300)):
        light(f'throat{k + 1}', 'throat', (-3328, y), 150, 600, LAVA_C, 0.25)
        throat_lights.append(f'light:throat{k + 1}')
    for k, (x, y) in enumerate(((-4050, 3850), (-2600, 3850), (-4050, 4800), (-2600, 4800))):
        bowl(f'court{k + 1}', 'court', (x, y))
    light('reliquary', 'reliquary', (-4640, 4448), 250, 400, SAC_C, 0.4)
    arena_lights = []
    for k in range(8):
        a = 22.5 + 45 * k
        p = polar(ARENA_C, a, 1420)
        light(f'lava{k + 1}', 'arena', p, 40, 800, LAVA_C, 0.2)
        arena_lights.append(f'light:lava{k + 1}')
    # V-C1's Queen: her egg sac (the glowing core) is 444 above her feet; the four egg sacs glow the same ember.
    light('belly', 'arena', QUEEN_AT, 444, 1600, [255, 110, 60], 0.4)
    for k, (x, y) in enumerate(SACS):
        light(f'sac{k + 1}', 'arena', (x, y), 200, 500, [255, 110, 60], 1.0)
    # The dull glow left after her death (off until then).
    for k in range(4):
        a = 45 + 90 * k
        p = polar(ARENA_C, a, 1000)
        light(f'dull{k + 1}', 'arena', p, 300, 1100, [180, 70, 30], None, on=False)
    light('core', 'heartroot', (3424, 4448), 140, 700, [255, 120, 50], 0.3)
    light('hoard1', 'hoard', (700, 2304), 150, 500, ICHOR_C)
    light('hoard2', 'hoard', (1350, 2304), 150, 500, ICHOR_C)

    # Round 2: more sources where the v14-1 tour was too dark (fire bowls of the diggers, glow sacs on the roots).
    # Round 10: the Shard Gallery keeps only its seams and two bowls (it read too bright for its darkness share).
    for k, (room, at) in enumerate((('dig_camp', (-2128, -4704)),
                                    ('bore', (1788, -1984)), ('bore', (2398, -2604)), ('barracks', (-2128, -3400)))):
        bowl(f'r2_{k + 1}', room, at)
        light(f'r2_bowl{k + 1}', room, at, 150, 550, [255, 130, 50], 0.3)
    for k, (room, at, h) in enumerate((('basin', (0, -100), 300), ('basin', (500, 900), 300),
                                       ('nexus', (0, 3400), 600), ('nexus', (-600, 4500), 500),
                                       ('nexus', (600, 4500), 500), ('fens', (-3968, 3300), 300),
                                       ('fens', (-3968, 4500), 300), ('root_gate', (0, 4800), 300),
                                       ('descent1', (0, 6100), 200), ('knot', (2900, 1400), 400),
                                       ('nursery', (3400, 3200), 400), ('nursery', (4500, 4600), 400))):
        light(f'r2_sac{k + 1}', room, at, h, 650, SAC_C, 0.35 + 0.02 * k)
    # Decorations: the black pool's rim, casks, membrane banners, skulls.
    decorations += [
        {'id': 'deco:x_pool_black', 'room': 'room:ichor', 'at': [1100, -650], 'decoration': 'hh_ichor_pool'},
        {'id': 'deco:skull_marrow1', 'room': 'room:marrow', 'at': [5760, 576], 'decoration': 'hh_beast_skull',
         'facing': 90},
        {'id': 'deco:skull_marrow2', 'room': 'room:marrow', 'at': [6464, 1504], 'decoration': 'hh_beast_skull',
         'facing': 200},
        {'id': 'deco:skull_court', 'room': 'room:court', 'at': [-3328, 3800], 'decoration': 'hh_beast_skull_large',
         'facing': 90},
    ]
    casks = [('ore', 'ore_store', [-3500, -4900], 'might'), ('hollow', 'hollow', [-4200, -2300], 'intellect'),
             ('nest', 'fen_nest', [-5650, 4900], 'endurance'), ('drowned', 'drowned', [-4900, 2200], 'luck'),
             ('egg_vault', 'egg_vault', [5650, 4300], 'personality'),
             ('ossuary', 'ossuary', [5900, -420], 'accuracy'), ('reliquary', 'reliquary', [-4900, 4100], 'speed'),
             ('hoard', 'hoard', [1400, 2000], 'might')]
    for key, rm, at, stat in casks:
        decorations.append({'id': f'deco:cask_{key}', 'room': 'room:' + rm, 'at': at,
                            'decoration': f'hh_ichor_cask_{stat}'})
    # The Root Hearts (destructibles) are platforms of their own (below); here only their light.

    # ---- monsters (maps/map2_rows.py row(): V-W's rows, else a logged map-1 stand-in)
    mons = []

    def mon(mid, room, at, monster, group, **kw):
        m = {'id': 'monster:' + mid, 'room': 'room:' + room, 'at': [q(at[0]), q(at[1])], 'monster': row(monster),
             'group': group, 'hostile': True}
        m.update(kw)
        mons.append(m)

    mon('breach_h1', 'breach', (-300, -5650), 'HH Harrower C', 90, facing='s')
    mon('breach_h2', 'breach', (300, -5650), 'HH Harrower C', 90, facing='s')
    mon('shaft_pl', 'shaft_foot', (-1000, -5800), 'HH Pit Lord II B', 91, facing='e', leash=700)
    mon('seam_pl', 'seam', (704, -1952), 'HH Pit Lord II B', 92, facing='s', leash=900)
    for k, (x, y, t) in enumerate(((-2600, -4700, 'C'), (-1700, -4700, 'C'), (-2200, -5000, 'B'),
                                   (-2800, -4400, 'B'), (-1600, -4400, 'B'))):
        mon(f'camp{k + 1}', 'dig_camp', (x, y), f'HH Kreegan II {t}', 93, facing='e')
    for k, x in enumerate((-2500, -2128, -1750)):
        mon(f'barracks{k + 1}', 'barracks', (x, -3600), 'HH Kreegan II B', 93, facing='s')
    mon('magma_pl', 'magma', (2016, -4440), 'HH Pit Lord II B', 94, facing='w', leash=800)
    mon('bore_pl', 'bore', (2406, -1300), 'HH Pit Lord II C', 95, facing='s', leash=900)
    mon('rift_pl', 'rift', (-2784, -1952), 'HH Pit Lord II B', 96, facing='e', leash=700)
    mon('basin_bloat', 'basin', (600, 600), 'HH Bile Bloat II C', 97, above_floor=250)
    mon('knot_mother', 'knot', (2900, 1100), 'HH Brood II D', 98, facing='w')
    for k, (x, y) in enumerate(((3900, 2400), (4300, 1900), (4600, 2500))):
        mon(f'roost{k + 1}', 'gasbag', (x, y), 'HH Bile Bloat II C', 97, above_floor=300 + 100 * k)
    mon('nexus_mother', 'nexus', (0, 4300), 'HH Brood II D', 105, facing='s')
    for k, (x, y) in enumerate(((-5504, 4400), (-5250, 4800), (-5300, 4400))):
        mon(f'nest{k + 1}', 'fen_nest', (x, y), 'HH Gloamer C', 100, facing='e')
    for k, y in enumerate((5400, 5800)):
        mon(f'channel{k + 1}', 'channel', (-4500, y), 'HH Gloamer C', 100, facing='s')
    for k, (x, y) in enumerate(((-5100, 6400), (-4300, 6400), (-5052, 6950), (-4300, 6950))):
        mon(f'pool_gloamer{k + 1}', 'spawn_pool', (x, y), 'HH Gloamer C', 100, facing='s')
    for k, (x, y) in enumerate(((-4900, 6300), (-4450, 7000))):
        mon(f'pool_egg{k + 1}', 'spawn_pool', (x, y), 'HH Egg Cluster II A', 122 + k, immobile=True)
    # Nurseries: eight egg clusters in the beds, two Brood Mothers.
    beds = [(x + 256, y + 224) for x in (nx0 + 192, nx1 - 704)
            for y in (ny0 + 192, (ny0 + ny1) // 2 - 224, ny1 - 640)]
    egg_at = beds + [(nx0 + 900, ny0 + 300), (nx1 - 900, ny1 - 300)]
    for k, (x, y) in enumerate(egg_at[:8]):
        mon(f'nursery_egg{k + 1}', 'nursery', (x, y), 'HH Egg Cluster II A', 130 + k, immobile=True)
    mon('nursery_mother1', 'nursery', (NURSE_HEART[0] - 500, NURSE_HEART[1] + 300), 'HH Brood II D', 101, facing='w')
    mon('nursery_mother2', 'nursery', (NURSE_HEART[0] + 500, NURSE_HEART[1] - 300), 'HH Brood II D', 101, facing='w')
    mon('deep_mother', 'den', (4224, 6900), 'HH Brood II D', 102, facing='s', name='Mother of the Deep',
        hp=2 * 900)
    for k, (x, y) in enumerate(((3800, 6400), (4650, 6400))):
        mon(f'den_egg{k + 1}', 'den', (x, y), 'HH Egg Cluster II A', 140 + k, immobile=True)
    for k, (x, y) in enumerate(((5760, 1056), (6464, 1056))):
        mon(f'marrow_pl{k + 1}', 'marrow', (x, y), 'HH Pit Lord II B', 103, facing='w', leash=900)
    mon('coil_pl', 'landing1', (0, 8450), 'HH Pit Lord II C', 104, facing='s', leash=700)
    for k, y in enumerate((7900, 8300)):
        mon(f'sheds{k + 1}', 'sheds', (1120, y), 'HH Bile Bloat II C', 106)
    mon('weeping_pl', 'weeping', (-3328, 8850), 'HH Pit Lord II B', 107, facing='s', leash=500)
    for k, (x, y) in enumerate(((-3900, 4100), (-2800, 4100))):
        mon(f'court_mother{k + 1}', 'court', (x, y), 'HH Brood II D', 108, facing='n')
    # The Root Hearts (V-W rows 10370/10371 on V-P's beating heart): groups 120 (Fens island), 121 (Nurseries dais).
    mon('root_heart1', 'fens', FEN_ISLAND, 'HH Root Heart 1', 120, immobile=True, name='Root Heart')
    mon('root_heart2', 'nursery', NURSE_HEART, 'HH Root Heart 2', 121, immobile=True, name='Root Heart')
    # The Hive Queen and her four egg sacs (H-74, H-79).
    queen = {'name': 'The Hive Queen', 'facing': 'w', 'immobile': True}
    if row('HH Hive Queen') != 'HH Hive Queen':
        queen['hp'] = 9000          # the stand-in (HH Brood D) made boss-tough until V-W's row lands
    mon('queen', 'arena', QUEEN_AT, 'HH Hive Queen', 99, floor_height=-4608, **queen)
    for k, (x, y) in enumerate(SACS):
        mon(f'sac{k + 1}', 'arena', (x, y), 'HH Egg Cluster B', 110 + k, immobile=True, floor_height=-4608,
            name="Queen's Egg Sac")

    spawns = []

    def spawn(sid, room, at, slot, **kw):
        s = {'id': 'spawn:' + sid, 'room': 'room:' + room, 'at': [q(at[0]), q(at[1])], 'slot': slot}
        s.update(kw)
        spawns.append(s)

    for sid, room, at, slot in (
            ('shard1', 'shard', (-400, -4700), 2), ('shard2', 'shard', (500, -5200), 2),
            ('slope1', 'slope1', (0, -3200), 1), ('seam1', 'seam', (-900, -1500), 2),
            ('seam2', 'seam', (900, -2400), 3), ('magma1', 'magma', (1400, -4500), 3),
            ('slag1', 'slag', (2016, -5700), 3), ('bore1', 'bore', (2900, -2300), 2),
            ('rift1', 'rift', (-2000, -1500), 2), ('stair_w1', 'stair_w', (-3520, -500), 1),
            ('sink1', 'sinkhole', (-500, 0), 1), ('ledge1', 'rim_w', (-3520, 900), 1),
            ('basin1', 'basin', (-500, 300), 1), ('basin2', 'basin', (500, -900), 1),
            ('rootway1', 'rootway', (-2000, 992), 3), ('sump1', 'sump', (2406, -1800), 3),
            ('gnawed1', 'gnawed', (2406, -500), 1), ('knot1', 'knot', (2100, 1300), 1),
            ('slope_r1', 'root_slope', (0, 2000), 1), ('nexus1', 'nexus', (-700, 3200), 1),
            ('nexus2', 'nexus', (700, 4300), 1), ('stair_rw1', 'stair_rw', (-3520, 1800), 3),
            ('fen_walk1', 'fen_walk', (-2200, 3904), 1), ('nurse_walk1', 'nurse_walk', (2200, 3904), 1),
            ('nursery1', 'nursery', (3400, 4600), 1), ('egg_vault1', 'egg_vault', (5300, 4700), 1),
            ('creche1', 'creche', (4224, 5400), 3), ('marrow1', 'marrow', (6148, 400), 3),
            ('marrow2', 'marrow', (6100, 1700), 3), ('descent1', 'descent1', (0, 5700), 1),
            ('descent2', 'descent1', (0, 6900), 2), ('descent3', 'descent2', (-1300, 8096), 1),
            ('landing2', 'landing2', (-3328, 7800), 2), ('throat1', 'throat', (-3328, 6800), 1),
            ('throat2', 'throat', (-3328, 5600), 2), ('court1', 'court', (-3328, 4300), 1),
            ('court2', 'court', (-3700, 4700), 2)):
        spawn(sid, room, at, slot)

    gz, wc, sc, bc = 'hh_hoard_gizzard', 'hh_war_coffer', 'hh_spoils_cage', 'hh_breach_cache'
    chests = [
        ('camp', 'dig_camp', [-1350, -5200], wc, 0, 6, 3, 0), ('ore', 'ore_store', [-3200, -4900], gz, 180, 6, 2, 0),
        ('barracks', 'barracks', [-1600, -3700], bc, 270, 6, 2, 0),
        ('slag', 'slag', [2300, -6050], sc, 90, 6, 2, 0),
        ('hollow', 'hollow', [-4200, -1800], gz, 0, 6, 3, 4000),
        ('sump', 'sump', [2600, -2150], bc, 90, 6, 2, 0), ('knot', 'knot', [3800, 1400], gz, 180, 6, 2, 0),
        ('nest', 'fen_nest', [-5650, 4350], gz, 0, 6, 2, 0),
        ('drowned', 'drowned', [-4450, 2250], wc, 180, 6, 4, 6000),
        ('pool', 'spawn_pool', [-5150, 7050], sc, 0, 6, 2, 0),
        ('egg_vault', 'egg_vault', [5650, 4900], gz, 180, 6, 2, 0), ('den', 'den', [4700, 7050], wc, 180, 6, 3, 0),
        ('ossuary', 'ossuary', [6300, -420], gz, 180, 6, 3, 0), ('sheds', 'sheds', [1400, 8350], gz, 180, 6, 2, 0),
        ('weeping', 'weeping', [-3100, 9150], gz, 180, 6, 2, 0),
        ('reliquary', 'reliquary', [-4400, 4800], gz, 0, 6, 3, 0),
        ('hoard1', 'hoard', [650, 2550], wc, 270, 6, 5, 8000), ('hoard2', 'hoard', [1400, 2550], wc, 270, 6, 5, 8000),
        ('hoard3', 'hoard', [1024, 2050], sc, 90, 6, 3, 0)]
    chest_list = []
    for key, rm, at, deco, facing, tl, items, gold in chests:
        c = {'id': 'chest:' + key, 'room': 'room:' + rm, 'at': at, 'decoration': deco, 'facing': facing,
             'treasure_level': tl, 'random_items': items}
        if gold:
            c['gold'] = gold
        chest_list.append(c)

    doors = [
        {'id': 'door:ore', 'opening': 'open:dig_camp_ore_store', 'kind': 'slide_up', 'surface': WARIRON,
         'speed': 160},
        {'id': 'door:egg_vault', 'opening': 'open:nursery_egg_vault', 'kind': 'slide_up', 'leaves': 2,
         'surface': IRIS, 'speed': 160},
        {'id': 'door:hollow', 'opening': 'open:rift_hollow', 'secret': True, 'surface': BASALT, 'tile': True},
        {'id': 'door:drowned', 'opening': 'open:fens_drowned', 'secret': True, 'surface': BASALT, 'tile': True},
        {'id': 'door:ossuary', 'opening': 'open:marrow_ossuary', 'secret': True, 'surface': BONE, 'tile': True},
        {'id': 'door:reliquary', 'opening': 'open:court_reliquary', 'secret': True, 'surface': CHITIN,
         'tile': True},
        {'id': 'door:root_gate', 'opening': 'open:nexus_root_gate', 'kind': 'slide_down', 'surface': FLESH,
         'tile': True, 'speed': 96, 'notes': 'The Root Gate: a knot of roots; it sinks when both Root Hearts burst.'},
        {'id': 'door:heartroot', 'opening': 'open:arena_heartroot', 'kind': 'slide_up', 'leaves': 2,
         'surface': FLESH, 'speed': 96, 'notes': 'Her flesh wall; parts when she dies.'},
        {'id': 'door:hoard', 'opening': 'open:arena_hoard', 'kind': 'slide_up', 'leaves': 2, 'surface': IRIS,
         'speed': 96},
    ]

    plates = [
        {'id': 'plate:sinkhole_rim', 'room': 'room:sinkhole', 'outline': rect(-150, -130, 150, -60)},
        {'id': 'plate:bore_rim', 'room': 'room:bore', 'outline': rect(2280, -1560, 2530, -1460)},
        {'id': 'plate:nexus', 'room': 'room:nexus', 'outline': rect(-192, 2900, 192, 3020)},
        {'id': 'plate:court', 'room': 'room:court', 'outline': rect(-3520, 4840, -3136, 4940)},
        {'id': 'plate:ascent', 'room': 'room:heartroot', 'outline': rect(3850, 4250, 4040, 4646)},
    ]
    fx0, fy0, fx1, fy1 = bbox(plan.FENS)
    ix, iy = FEN_ISLAND
    # Fen bridge plates (the Gloamers rise as the party crosses), on the bridges E, N, W of the island.
    for k, (x0, y0, x1, y1) in enumerate(((ix + 500, iy - 112, ix + 620, iy + 112),
                                          (ix - 112, iy + 500, ix + 112, iy + 620),
                                          (ix - 620, iy - 112, ix - 500, iy + 112))):
        plates.append({'id': f'plate:fen_{k + 1}', 'room': 'room:fens', 'outline': rect(x0, y0, x1, y1),
                       'rise': 8, 'surface': BONE})
    exits = [
        {'id': 'exit:funnel', 'room': 'room:breach', 'wall': 'south', 'size': [256, 320], 'surface': WARIRON,
         'to': 'exit:d13'},
        {'id': 'exit:lift', 'room': 'room:shaft_foot', 'wall': 'west', 'size': [256, 320], 'surface': WARIRON,
         'to': 'exit:vharakesh'},
    ]
    sounds = [{'id': 'sound:throne', 'room': 'room:arena', 'at': [1600, 4448], 'height': 300,
               'sound': 'hesper/hh_amb_heartbeat.wav', 'radius': 4200, 'inner_radius': 900, 'volume': 0.55}]
    objs = {'format': 0, 'start': {'room': 'room:breach', 'at': [0, -6100], 'facing': 'n'},
            'doors': doors, 'lights': lights, 'monsters': mons, 'spawns': spawns, 'chests': chest_list,
            'decorations': decorations, 'plates': plates, 'sounds': sounds,
            'exits': exits}
    return objs, casks, chest_list, nexus_sacs, arena_lights, throat_lights


# ---- wiring ------------------------------------------------------------------------------------------------------

def wiring(casks, chests, nexus_sacs, arena_lights, throat_lights):
    dead = lambda g: {'kills': {'group': g}}          # noqa: E731
    alive = lambda g: {'not': {'kills': {'group': g}}}  # noqa: E731
    ev = [
        {'id': 'evt:arrive', 'preset': 'text', 'trigger': 'load', 'once': True,
         'text': 'The Descent. The rock is warm, and it breathes.'},
        {'id': 'evt:exit_d13', 'preset': 'exit', 'source': 'exit:funnel', 'title': 'The Hive-Ship'},
        {'id': 'evt:exit_crater', 'preset': 'exit', 'source': 'exit:lift', 'title': 'The crater'},
        {'id': 'evt:sinkhole_rim', 'preset': 'script', 'trigger': 'step', 'source': 'plate:sinkhole_rim',
         'once': True, 'effects': [{'text': 'The crust is thin as eggshell here. Below, something vast is '
                                            'breathing.'}]},
        {'id': 'evt:bore_rim', 'preset': 'script', 'trigger': 'step', 'source': 'plate:bore_rim', 'once': True,
         'effects': [{'text': 'The drill hole falls into the dark. You hear wet roots below.'}]},
        {'id': 'evt:nexus_text', 'preset': 'script', 'trigger': 'step', 'source': 'plate:nexus', 'once': True,
         'effects': [{'text': 'The roots knot shut to the north. Two hearts pump through them: one in the west, '
                              'one in the east.'}]},
        {'id': 'evt:court_text', 'preset': 'script', 'trigger': 'step', 'source': 'plate:court', 'once': True,
         'effects': [{'text': 'The floor beats. Ahead, down the stair, the Queen of the hive is waiting.'}]},
        # Hazards (KD's tar rule, the plan's lava): a ticker reads the party's height over each pool every second
        # and sets in_tar / in_lava; the pools are 32 deep, so a party walks out of them anywhere.
        {'id': 'evt:hazards', 'preset': 'script', 'trigger': 'timer', 'every': 1, 'effects': [{'lua': HAZARD_LUA}]},
        {'id': 'evt:tar', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'condition': {'map_var': 'in_tar'},
         'effects': [{'damage': {'amount': 12, 'kind': 'body'}}, {'text': 'The tar drags at you and burns!'}]},
        {'id': 'evt:lava', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'condition': {'map_var': 'in_lava'},
         'effects': [{'damage': {'amount': 30, 'kind': 'fire'}}, {'text': 'The lava sears you!'}]},
    ]
    # Gloamers rise from the tar on each bridge (once each).
    ix, iy = FEN_ISLAND
    for k, (dx, dy) in enumerate(((560, 0), (0, 560), (-560, 0))):
        ev.append({'id': f'evt:fen_rise_{k + 1}', 'preset': 'script', 'trigger': 'step',
                   'source': f'plate:fen_{k + 1}', 'once': True,
                   'effects': [{'summon': {'slot': 1, 'at': [ix + dx + (dy and 300), iy + dy + (dx and 300), -1664],
                                           'count': 1, 'tier': 'c', 'group': 100}},
                               {'lua': f'evt.SummonMonsters(1, 3, 1, {ix + dx - (dy and 300)}, '
                                       f'{iy + dy - (dx and 300)}, -1664, 100, 0)'},
                               {'text': 'The tar heaves. Something rises from it.'}]})
    # Egg clusters hatch two Brood each the first time the party comes near (D04's pattern, as timers per room).
    hatch = (('pool', 'spawn_pool', range(120, 122), (-4672, 6656, -1536)),
             ('nursery', 'nursery', range(130, 138), (NURSE_HEART[0], NURSE_HEART[1], -1536)),
             ('den', 'den', range(140, 142), (4224, 6656, -1536)))
    for key, room, groups, at in hatch:
        ev.append({'id': f'evt:{key}_hatch', 'preset': 'script', 'trigger': 'timer', 'every': 1, 'once': True,
                   'condition': {'map_var': f'near_{key}'},
                   'effects': [{'summon': {'slot': 1, 'at': [at[0] + 300, at[1] - 300, at[2]], 'count': 2,
                                           'tier': 'b', 'group': 109}},
                               {'summon': {'slot': 1, 'at': [at[0] - 300, at[1] + 300, at[2]], 'count': 2,
                                           'tier': 'b', 'group': 109}},
                               {'text': 'The eggs split. Wet things crawl out.'}]})
    # The Root Gate (H-75): two hearts, in either order.
    for k in (1, 2):
        ev.append({'id': f'evt:heart_{k}_broken', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
                   'condition': dead(119 + k),
                   'effects': [{'lights_off': f'light:heart{k}'}, {'shake': {'strength': 0.6, 'seconds': 1}},
                               {'add': {'var': {'map_var': 'hearts'}, 'value': 1}},
                               {'lua': 'local n = IsAtLeast(MapVar("hearts"), 2) and 2 or 1\n'
                                       'evt.StatusText(string.format("The root heart bursts. Far off, the roots of '
                                       'the gate shudder. (%d of 2)", n))'}]})
    ev += [
        {'id': 'evt:gate_withers', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': {'map_var': {'name': 'hearts', 'at_least': 2}}, 'opens': ['door:root_gate'],
         'effects': [{'shake': {'strength': 0.8, 'seconds': 2}},
                     {'text': 'The roots of the gate blacken and part. The way down to the Queen is open.'}]},
        {'id': 'evt:gate_text', 'preset': 'door', 'source': 'door:root_gate', 'title': 'Root Gate',
         'condition': {'map_var': {'name': 'hearts', 'at_least': 2}}, 'action': 'open',
         'locked_text': 'Roots as thick as towers, knotted shut. Two root hearts pump through them, one in the '
                        'Tar Fens and one in the Brood Nurseries.'},
        {'id': 'evt:egg_vault_door', 'preset': 'door', 'source': 'door:egg_vault', 'title': 'Iris'},
        {'id': 'evt:ore_door', 'preset': 'door', 'source': 'door:ore', 'title': 'Iron door'},
        {'id': 'evt:hollow_door', 'preset': 'door', 'source': 'door:hollow', 'title': 'Basalt leaf'},
        {'id': 'evt:drowned_door', 'preset': 'door', 'source': 'door:drowned', 'title': 'Basalt leaf'},
        {'id': 'evt:ossuary_door', 'preset': 'door', 'source': 'door:ossuary', 'title': 'Bone heap'},
        {'id': 'evt:reliquary_door', 'preset': 'door', 'source': 'door:reliquary', 'title': 'A husk'},
        {'id': 'evt:heartroot_door', 'preset': 'door', 'source': 'door:heartroot', 'title': 'Living flesh',
         'condition': dead(99), 'action': 'open', 'locked_text': 'Living flesh, clenched shut. It answers only to her.'},
        {'id': 'evt:hoard_door', 'preset': 'door', 'source': 'door:hoard', 'title': 'Sphincter',
         'condition': dead(99), 'action': 'open', 'locked_text': 'Living flesh, clenched shut. It answers only to her.'},
        {'id': 'evt:black_pool', 'preset': 'script', 'source': 'deco:x_pool_black',
         'effects': [{'lua': f"Hesper.blackIchorPool({cog('deco:x_pool_black')}, 1, 109)"}],
         'notes': 'Hive Sight and a brood wave of 6-8 (slot 1), once a day (K10 hook).'},
    ]
    # Near-plates for the hatcheries: the egg rooms' entrances.
    # The finale (H-79): the throne.
    ev += [
        {'id': 'evt:throne_enter', 'preset': 'script', 'trigger': 'step', 'source': 'level:walk', 'once': True,
         'condition': alive(99),
         'effects': [{'set': {'var': {'map_var': 'in_throne'}, 'value': 1}},
                     {'set': {'var': {'map_var': 'queen_phase'}, 'value': 1}},
                     {'text': 'The Hive Queen lifts her head from the roots of the world.'}]},
        # Phase 1 (100-70 %): every 20 s two of the four vents (alternating pairs) spit two Brood C each.
        {'id': 'evt:wave_a', 'preset': 'script', 'trigger': 'timer', 'every': 20,
         'condition': {'all': [{'map_var': 'in_throne'}, alive(99), {'not': {'map_var': {'name': 'queen_phase',
                                                                                         'at_least': 2}}}]},
         'effects': [{'lua': WAVE_LUA}]},
        # Phase 2 (the egg-sac shield): every 30 s one Brood per vent.
        {'id': 'evt:wave_b', 'preset': 'script', 'trigger': 'timer', 'every': 30,
         'condition': {'all': [{'map_var': 'in_throne'}, alive(99), {'map_var': {'name': 'queen_phase',
                                                                                 'at_least': 2}},
                               {'not': {'map_var': {'name': 'queen_phase', 'at_least': 3}}}]},
         'effects': [{'lua': VENT_LUA.replace('TIER', '3').replace('COUNT', '1')}]},
        # Phase 3 (enraged, 35 %): every 15 s a Brood Stalker from every vent; shake every 10 s.
        {'id': 'evt:wave_c', 'preset': 'script', 'trigger': 'timer', 'every': 15,
         'condition': {'all': [{'map_var': 'in_throne'}, alive(99), {'map_var': {'name': 'queen_phase',
                                                                                 'at_least': 3}}]},
         'effects': [{'lua': VENT_LUA.replace('TIER', '3').replace('COUNT', '1')}]},
        {'id': 'evt:enraged_shake', 'preset': 'script', 'trigger': 'timer', 'every': 10,
         'condition': {'all': [{'map_var': 'in_throne'}, alive(99), {'map_var': {'name': 'queen_phase',
                                                                                 'at_least': 3}}]},
         'effects': [{'shake': {'strength': 0.3, 'seconds': 1}}]},
        {'id': 'evt:queen_phase_hook', 'preset': 'script', 'trigger': 'call', 'title': 'hook:queen_phase',
         'effects': [{'lua': PHASE_LUA}],
         'notes': 'V-W\'s map hook: hive_queen.lua at 70 % and 35 % -> Hesper.queenPhase -> Hesper.callMapHook('
                  '"queen_phase", 2 | 3); the phase is in hh_hook_queen_phase. Sets queen_phase (the vent waves).'},
    ]
    for k in range(4):
        ev.append({'id': f'evt:sac_{k + 1}_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
                   'condition': dead(110 + k),
                   'effects': [{'lights_off': f'light:sac{k + 1}'}, {'shake': {'strength': 0.6, 'seconds': 1}},
                               {'add': {'var': {'map_var': 'sacs'}, 'value': 1}},
                               {'lua': 'local n = 0\nfor k = 1, 4 do if IsAtLeast(MapVar("sacs"), k) then n = k end end\n'
                                       'evt.StatusText(string.format("An egg sac bursts. (%d of 4)", n))\n'
                                       'if n >= 4 then evt.StatusText("Her shield breaks.") end'}]})
    # Her death: the cinematic (H-79), then the done event.
    ev += [
        {'id': 'evt:queen_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': dead(99),
         'effects': [{'set': {'var': {'map_var': 'in_throne'}, 'value': 0}},
                     {'cinematic': {'id': 'cinematic:queen_dies', 'then': 'evt:queen_done'}}]},
        {'id': 'evt:queen_dims', 'preset': 'script', 'trigger': 'call',
         'effects': [{'lights_off': nexus_sacs + throat_lights}]},
        {'id': 'evt:throne_dims', 'preset': 'script', 'trigger': 'call',
         'effects': [{'lights_off': arena_lights + ['light:belly']},
                     {'lights_on': ['light:dull1', 'light:dull2', 'light:dull3', 'light:dull4']}]},
        {'id': 'evt:queen_done', 'preset': 'script', 'trigger': 'call',
         'opens': ['door:heartroot', 'door:hoard'],
         'effects': [{'lua': 'if Hesper.broodEnded ~= nil then Hesper.broodEnded() end\n'
                             'if Hesper.queenDead ~= nil then Hesper.queenDead({-740, 2680, 2790, 6220}) end'},
                     {'qbit': CLEANSED}, {'qbit': D14_CLEARED},
                     {'message': 'The Hive Queen is dead. Above you, for the first time in an age, Hesper\'s sky '
                                 'is clearing.'}],
         'notes': 'H-79: V-W\'s Hesper.broodEnded() completes End the Brood (sets 120060 cleansed and 120044) here, '
                  'so the certificate follows the cinematic; Hesper.queenDead(box) clears the throne room\'s hive '
                  'monsters only.'},
        {'id': 'evt:throne_spent', 'preset': 'script', 'trigger': 'load', 'condition': {'qbit': CLEANSED},
         'opens': ['door:heartroot', 'door:hoard'],
         'effects': [{'lights_off': nexus_sacs + throat_lights + arena_lights + ['light:belly']},
                     {'lights_on': ['light:dull1', 'light:dull2', 'light:dull3', 'light:dull4']}]},
        {'id': 'evt:ascent', 'preset': 'script', 'trigger': 'step', 'source': 'plate:ascent',
         'condition': dead(99),
         'effects': [{'text': 'The root contracts around you and hauls you up through the crust.'},
                     {'exit': 'exit:vharakesh'}]},
    ]
    for c in chests:
        key = c['id'].split(':')[1]
        ev.append({'id': f'evt:chest_{key}', 'preset': 'chest', 'source': c['id'], 'title': 'Chest'})
    for key, _, _, stat in casks:
        ev.append({'id': f'evt:cask_{key}', 'preset': 'script', 'source': f'deco:cask_{key}',
                   'effects': [{'lua': f"Hesper.drinkCask('{stat}', {cog('deco:cask_' + key)})"}]})
    # Near-plates: entering an egg room arms its hatch.
    for key, plate in (('pool', 'plate:near_pool'), ('nursery', 'plate:near_nursery'), ('den', 'plate:near_den')):
        ev.append({'id': f'evt:near_{key}', 'preset': 'script', 'trigger': 'step', 'source': plate, 'once': True,
                   'effects': [{'set': {'var': {'map_var': f'near_{key}'}, 'value': 1}}]})

    # The cinematic, about 14 s (H-79): convulsing Queen; roots blackening up the Throat and through the Nexus as its
    # glow sacs go out; the Throne from the causeway as the lava dims to dull orange. Sounds (lane V-AU): her death
    # scream, cracking roots, the rumble and the finale sting.
    qx, qy = QUEEN_AT
    shots = [
        # The Queen stands about 1500 tall (V-C1's model): frame her from her chest up to the horns.
        {'at': [qx - 1300, qy - 450, -4250], 'look_at': [qx, qy, -3850], 'seconds': 4.5, 'fov': 70,
         'easing': 'smooth', 'keys': [{'at': [qx - 1000, qy - 300, -4300], 'look_at': [qx, qy, -3700],
                                       'seconds': 4.5}]},
        {'at': [-3328, 6900, -3000], 'look_at': [-3328, 5000, -3500], 'seconds': 2.0, 'fov': 74},
        {'at': [0, 2950, -1300], 'look_at': [0, 4400, -1250], 'seconds': 2.5, 'fov': 74,
         'easing': 'smooth', 'keys': [{'at': [0, 3150, -1250], 'look_at': [0, 4500, -1200], 'seconds': 2.5}]},
        {'at': [-640, 4448, -4400], 'look_at': [qx, qy, -3950], 'seconds': 4.5, 'fov': 74},
        {'party': True, 'seconds': 0.5},
    ]
    cues = [
        {'at': 0.2, 'sound': 'hesper/hh_queen_death.wav'},
        {'at': 0.3, 'shake': 0.9, 'seconds': 2.5},
        {'at': 4.6, 'sound': 'hesper/hh_roots_crack.wav'},
        {'at': 5.0, 'event': 'evt:queen_dims'},
        {'at': 7.0, 'sound': 'hesper/hh_roots_crack.wav'},
        {'at': 9.2, 'event': 'evt:throne_dims'},
        {'at': 9.3, 'sound': 'hesper/hh_throne_rumble.wav'},
        {'at': 9.4, 'shake': 0.5, 'seconds': 2.0},
        {'at': 12.6, 'sound': 'hesper/hh_finale_sting.wav'},
        {'at': 13.4, 'fade': 'out', 'seconds': 0.6},
    ]
    variables = ['in_tar', 'in_lava', 'wave', 'hh_hook_queen_phase', 'hearts', 'in_throne', 'queen_phase', 'sacs', 'near_pool', 'near_nursery',
                 'near_den']
    return {'format': 0, 'variables': variables, 'events': ev,
            'cinematics': [{'id': 'cinematic:queen_dies', 'skippable': True, 'shots': shots, 'cues': cues}]}


# Brood vents (painting d14_a: flesh mouths in the wall); the Brood land on the platform's rim below them.
VENTS = [(1024, 4448 + 1000), (1024, 4448 - 1000), (1024 - 950, 4448 + 330), (1024 - 950, 4448 - 330)]
WAVE_LUA = ('local w = IsAtLeast(MapVar("wave"), 1) and 1 or 0\n'
            'local vents = {' + ', '.join(f'{{{x}, {y}}}' for x, y in VENTS) + '}\n'
            'local pair = (w % 2 == 0) and {1, 3} or {2, 4}\n'
            'for _, i in ipairs(pair) do\n'
            '    evt.SummonMonsters(1, 3, 2, vents[i][1], vents[i][2], -4608, 115, 0)\n'
            'end\n'
            'SetValue(MapVar("wave"), 1 - w)')
VENT_LUA = ('local vents = {' + ', '.join(f'{{{x}, {y}}}' for x, y in VENTS) + '}\n'
            'for i = 1, 4 do evt.SummonMonsters(1, TIER, COUNT, vents[i][1], vents[i][2], -4608, 115, 0) end')
def _zones():
    """(x0, y0, x1, y1, z under which the party stands in it, kind) of every pool that burns."""
    fx0, fy0, fx1, fy1 = bbox(plan.FENS)
    cx0, cy0, cx1, cy1 = bbox(plan.CHANNEL)
    sx0, sy0, sx1, sy1 = bbox(plan.SPAWN_POOL)
    dx0, dy0, dx1, dy1 = bbox(plan.DROWNED)
    lx0, ly0, lx1, ly1 = bbox(plan.LANDING2)
    return [(fx0 + 256, fy0 + 256, fx1 - 256, fy1 - 256, -1552, 'tar'), (-4768, cy0, -4576, cy1, -1552, 'tar'),
            (sx0, sy0, sx1, sy1, -1552, 'tar'), (dx0, dy0, dx1, dy1, -1552, 'tar'),
            (-1408, -2080, 1408, -1824, -400, 'lava'), (-2976, -2784, -2592, -1120, -400, 'lava'),
            (1504, -5216, 2528, -4576, -16, 'lava'), (lx0, ly0, lx1, ly1, -3088, 'lava'),
            (-704, 2686, 2752, 6210, -4624, 'lava'), (2784, 3808, 4064, 5088, -4624, 'lava')]


HAZARD_LUA = ('local x, y, z = evt.GetPartyPosition()\n'
              'local tar, lava = 0, 0\n'
              'local zones = {' + ', '.join('{%d, %d, %d, %d, %d, %d}' % (z[0], z[1], z[2], z[3], z[4],
                                                                         1 if z[5] == 'tar' else 2) for z in _zones())
              + '}\n'
              'if x ~= nil then\n'
              '    for _, p in ipairs(zones) do\n'
              '        if x >= p[1] and x <= p[3] and y >= p[2] and y <= p[4] and z <= p[5] then\n'
              '            if p[6] == 1 then tar = 1 else lava = 1 end\n'
              '        end\n'
              '    end\n'
              'end\n'
              'SetValue(MapVar("in_tar"), tar)\n'
              'SetValue(MapVar("in_lava"), lava)')
# The phase arrives in the named variable hh_hook_queen_phase (Hesper.callMapHook); the map's own queen_phase is a
# declared variable, MapVar("queen_phase") in Lua (the build numbers it), not a named one (V-W, 2026-11-26).
PHASE_LUA = ('local phase = evt.GetMapVar("hh_hook_queen_phase", 0)\n'
             'if not IsAtLeast(MapVar("queen_phase"), phase) then SetValue(MapVar("queen_phase"), phase) end')


def snap_frames(data, unit=96):
    """MAP2_PLAN.md "Tiling and seams": a girder frame 24 high holds whole tiles only in steps of 96 (one tile of
    hh_chitgir at the scale that makes it one tile tall); each bay's frame and its panel shrink together to a whole
    number of steps, centred where they were."""
    for room in data['rooms']:
        for w in room.get('walls', []):
            panels = w.get('panels', [])
            spans = {}
            for p in panels:
                s = p.get('surface')
                if isinstance(s, dict) and s.get('texture') == 'hh_chitgir' and p.get('height', 999) <= 32 \
                        and 'offset' in p and 'length' in p and 'at' not in p and 'from' not in p:
                    spans.setdefault((p['offset'], p['length']), True)
            for (off, ln) in spans:
                new = max(unit, (ln // unit) * unit)
                if new > ln:
                    continue
                shift = (ln - new) // 2
                for p in panels:
                    if p.get('offset') == off and p.get('length') == ln and 'at' not in p:
                        p['offset'], p['length'] = off + shift, new


GLOW_SAC = vdl.other('hh_vdl_glow_sac', 'hh_brood_eggsac', 120)


def glow_sacs(data, objs):
    """Every glow-sac light hangs in a sac of its own (a small skin-covered block under the light), so no light in
    the roots is sourceless (CALIBRATION round 3)."""
    by = {r['id']: r for r in data['rooms']}
    for lt in objs['lights']:
        if 'sac' not in lt['id'] or lt['id'].startswith('light:sac'):
            continue
        r = by[lt['room']]
        x, y = lt['at']
        z = floor_at(BY_PLAN[r['id']], x, y) + lt['height']
        top = ceil_at(BY_PLAN[r['id']], x, y)
        if z + 40 >= top:
            continue
        # V-DL (LOOK_BACKLOG #8): a hanging glowing egg sac (the brood's sac model), not a skin cube.
        objs['decorations'].append({'id': 'deco:sac_' + lt['id'].split(':')[1], 'room': lt['room'], 'at': [x, y],
                                    'decoration': GLOW_SAC, 'height': q(lt['height'] - 70), 'hangs': True,
                                    'facing': 0, **({'floor_height': lt['floor_height']}
                                                    if 'floor_height' in lt else {})})


def near_plates(objs):
    objs['plates'] += [
        {'id': 'plate:near_pool', 'room': 'room:channel', 'outline': rect(-4560, 5900, -4464, 6040)},
        {'id': 'plate:near_nursery', 'room': 'room:nurse_walk', 'outline': rect(2700, 3720, 2880, 4088)},
        {'id': 'plate:near_den', 'room': 'room:creche', 'outline': rect(4100, 5900, 4350, 6040)},
    ]


if __name__ == '__main__':
    rooms_data = rooms()
    # Tiling: lane KT fixes whole tiles in maps/kit.py and common.py (no per-room tuning here; tests/seams_blv.py).
    objs, casks, chests, nexus_sacs, arena_lights, throat_lights = objects()
    near_plates(objs)
    glow_sacs(rooms_data, objs)
    objs['decorations'] += [d for d in RIB_DECOS if d]
    dump(os.path.join(HERE, 'rooms.yml'), rooms_data)
    dump(os.path.join(HERE, 'objects.yml'), objs)
    dump(os.path.join(HERE, 'wiring.yml'), wiring(casks, chests, nexus_sacs, arena_lights, throat_lights))
    vdl.save('d14')
    used = standins_used()
    print('wrote rooms.yml objects.yml wiring.yml; stand-ins:', ', '.join(f'{k} = {v}' for k, v in used.items()))
