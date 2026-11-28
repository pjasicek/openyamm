"""Lane V-L's bpy helpers for Vharakesh's landmark BModels: K8's `lm` (level_generation/props/hh_landmarks_claude/
lib/lm.py) plus map 2's texture sizes and the tiling helpers MAP2_PLAN.md asks for ("Tiling and seams").

Tiling rules kept by these helpers:
- one texel per map unit at each texture's logical size (SIZES), as the native BModels and K8;
- `run()` lays a wall run along a polyline: u is the length walked from the run's start (the phase continues
  round every corner), v the height over z = 0 (the ground line), so courses line up between neighbouring runs;
- `snap()` rounds a length to whole repeats; `tiles()` says how many repeats a length holds;
- `picture()` sets a special piece (door, emblem, vortex) whole: its UVs 0..k and its edges at whole tiles of the
  wall it sits in (`at_grid`).
tools/tile_check.py checks a GLB afterwards: partial tiles on tiled faces, cut pictures.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.isdir(os.path.join(REPO, 'level_generation')):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, os.path.join(REPO, 'level_generation/props/hh_landmarks_claude/lib'))
import lm  # noqa: E402,F401  (re-exported)
from lm import *  # noqa: E402,F401,F403

lm.SIZES.update({
    'hh_alovgwl': (256, 256), 'hh_alovgfl': (256, 256), 'hh_alwin': (256, 64), 'hh_hullbur': (256, 256),
    'hh_sulphur': (256, 256), 'hh_glascl': (256, 256), 'hh_bonegld': (256, 256), 'hh_obsgilt': (256, 256),
    'hh_portal': (256, 256), 'hh_resinfl': (256, 256), 'hh_spirevn': (256, 256), 'hh_molten': (256, 256),
    'hh_forgeir': (256, 256), 'hh_shield': (256, 256), 'hh_ivory': (256, 256),
    'hh_chitgdk': (256, 64), 'hh_vault': (256, 256),
})
# V-O2 round 7: the Ancients' lamp bands read as dotted lines at 64 units high on 2,000-5,000 towers (l05, l06);
# the paintings' window strips are about a storey tall. One repeat of hh_alwin covers 512 x 128 (generators put the
# bands on whole 128 courses).
lm.SIZES['hh_alwin'] = (512, 128)
SIZES = lm.SIZES

# Textures whose repeats show (panels, plates, courses, bands): tools/tile_check.py checks these whole.
TILED = {'hh_alloywl', 'hh_alloyfl', 'hh_alloytr', 'hh_alloylt', 'hh_alovgwl', 'hh_alovgfl', 'hh_alwin',
         'hh_hullbur', 'hh_basblk', 'hh_chitpan', 'hh_chitgir', 'hh_chitfl', 'hh_wariron', 'hh_forgeir',
         'hh_obsgilt', 'hh_obsflr', 'hh_resinfl', 'hh_spirevn', 'hh_grate', 'hh_chitgdk'}
# Pictures shown whole once (or k x m times) on their face.
PICTURES = {'hh_jawdoor', 'hh_iris', 'hh_hatch', 'hh_portal', 'hh_vault'}

OUT = os.path.join(HERE, 'out')


def out(name):
    return os.path.join(OUT, name)


def snap(length, period=256.0, least=1):
    return max(least, round(length / period)) * period


def tiles(length, period=256.0):
    return length / period


def run(part, pts, z0, z1, mat, outward=1, u0=0.0, closed=False, vmat=None):
    """Upright wall faces along the 2D polyline `pts` (x, y) from z0 to z1. outward=1: the faces look to the
    right of the walking direction (outside of a counter-clockwise loop; -1 inside, the picture then mirrored). The picture's u is the length walked (continuous round corners), v the height over z = 0."""
    w, h = SIZES.get(mat, (256, 256))
    seq = list(pts) + ([pts[0]] if closed else [])
    u = u0
    for (xa, ya), (xb, yb) in zip(seq[:-1], seq[1:]):
        L = math.hypot(xb - xa, yb - ya)
        if L < 1:
            continue
        dx, dy = (xb - xa) / L, (yb - ya) / L
        nrm = (dy * outward, -dx * outward, 0.0)
        quad = [(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)]
        ua, ub = u / w, (u + L) / w
        uvs = [(ua, z0 / h), (ub, z0 / h), (ub, z1 / h), (ua, z1 / h)]
        part.face(quad, mat, out=nrm, uvs=uvs)
        u += L
    return u


def flat(part, poly, z, mat, up=True, origin=(0.0, 0.0)):
    """A level face (convex polygon) with world-anchored tiles (phase from `origin`, default the model origin)."""
    w, h = SIZES.get(mat, (256, 256))
    pts = [(x, y, z) for x, y in poly]
    uvs = [((x - origin[0]) / w, (y - origin[1]) / h) for x, y in poly]
    part.face(pts, mat, out=(0, 0, 1 if up else -1), uvs=uvs)


def picture(part, x0, y, z0, width, height, mat, facing=-1, reps=(1, 1)):
    """A special piece on the plane y facing -y (facing -1) or +y: the picture `reps` times, whole. x0 and z0 should
    sit on the wall's tile grid (multiples of the neighbour texture's size from the model origin)."""
    x1, z1 = x0 + width, z0 + height
    ru, rv = reps
    if facing < 0:
        pts = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
        uvs = [(0, 0), (ru, 0), (ru, rv), (0, rv)]
    else:
        pts = [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]
        uvs = [(0, 0), (ru, 0), (ru, rv), (0, rv)]
    part.face(pts, mat, out=(0, facing, 0), uvs=uvs)


def wall_x(part, x0, x1, y, z0, z1, mat, facing=-1, holes=()):
    """A wall in the plane y (facing -y or +y) from x0..x1, z0..z1 with rectangular holes [(hx0, hz0, hx1, hz1)],
    cut into convex pieces; UVs world-anchored (u = x, v = z) so the courses run on through every piece and round
    the holes. Holes should lie on the tile grid."""
    w, h = SIZES.get(mat, (256, 256))
    sgn = -facing  # facing -y: u grows with x; facing +y: u grows with -x (picture not mirrored)
    xs = sorted({x0, x1} | {hx for hx0, _, hx1, _ in holes for hx in (hx0, hx1)})
    for xa, xb in zip(xs[:-1], xs[1:]):
        cuts = sorted([(hz0, hz1) for hx0, hz0, hx1, hz1 in holes if hx0 <= xa and hx1 >= xb])
        z = z0
        spans = []
        for hz0, hz1 in cuts:
            if hz0 > z:
                spans.append((z, hz0))
            z = max(z, hz1)
        if z < z1:
            spans.append((z, z1))
        for za, zb in spans:
            pts = [(xa, y, za), (xb, y, za), (xb, y, zb), (xa, y, zb)]
            uvs = [(sgn * p[0] / w, p[2] / h) for p in pts]
            part.face(pts, mat, out=(0, facing, 0), uvs=uvs)


def fill_over_arch(part, outline, y, top, mat, facing=-1):
    """The wall face between an arch's outline and the wall's top `top` on the plane y (V-L2): segments wholly above
    the top are left out and a segment crossing it is clipped there, so no face folds over itself where the arch
    rises over the wall (the gatehouse's back-to-back pairs; the forge skipped those segments and left gaps)."""
    for (xa, za), (xb, zb) in zip(outline[:-1], outline[1:]):
        if abs(xa - xb) < 0.5 or (za >= top and zb >= top):
            continue
        if za < top and zb < top:
            part.face([(xa, y, za), (xb, y, zb), (xb, y, top), (xa, y, top)], mat, out=(0, facing, 0))
            continue
        t = (top - za) / (zb - za)
        xc = xa + (xb - xa) * t
        if za < top:
            safe_face(part, [(xa, y, za), (xc, y, top), (xa, y, top)], mat, out=(0, facing, 0))
        else:
            safe_face(part, [(xc, y, top), (xb, y, zb), (xb, y, top)], mat, out=(0, facing, 0))


def wall_y(part, y0, y1, x, z0, z1, mat, facing=-1, holes=()):
    """wall_x for a wall in the plane x facing -x (facing -1) or +x; holes [(hy0, hz0, hy1, hz1)]."""
    w, h = SIZES.get(mat, (256, 256))
    sgn = facing  # facing +x: u grows with y
    ys = sorted({y0, y1} | {hy for hy0, _, hy1, _ in holes for hy in (hy0, hy1)})
    for ya, yb in zip(ys[:-1], ys[1:]):
        cuts = sorted([(hz0, hz1) for hy0, hz0, hy1, hz1 in holes if hy0 <= ya and hy1 >= yb])
        z = z0
        spans = []
        for hz0, hz1 in cuts:
            if hz0 > z:
                spans.append((z, hz0))
            z = max(z, hz1)
        if z < z1:
            spans.append((z, z1))
        for za, zb in spans:
            pts = [(x, ya, za), (x, yb, za), (x, yb, zb), (x, ya, zb)]
            uvs = [(sgn * p[1] / w, p[2] / h) for p in pts]
            part.face(pts, mat, out=(facing, 0, 0), uvs=uvs)


def tiled_box(part, x0, y0, z0, x1, y1, z1, side, top=None, bottom=None):
    """A box whose sides carry continuous courses round the corners (u by perimeter from the south-west corner)."""
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    run(part, ring, z0, z1, side, outward=1, closed=True, u0=x0)
    if top:
        flat(part, ring, z1, top)
    if bottom:
        flat(part, list(reversed(ring)), z0, bottom, up=False)


def tiled_prism(part, poly, z0, z1, side, top=None, u0=0.0):
    """An upright prism over a convex CCW polygon with continuous courses round it; when every side is a whole
    number of repeats the courses close without a partial tile."""
    run(part, poly, z0, z1, side, outward=1, closed=True, u0=u0)
    if top:
        flat(part, poly, z1, top)


def regular(cx, cy, side_len, n, rot=0.0):
    """A regular n-gon (CCW) with sides of exactly side_len (pick a whole number of repeats)."""
    r = side_len / (2 * math.sin(math.pi / n))
    return [(cx + r * math.cos(rot + 2 * math.pi * i / n), cy + r * math.sin(rot + 2 * math.pi * i / n))
            for i in range(n)]


def tapered_tower(part, cx, cy, levels, n, mat, bands=None, rot=None, tip=None, tipmat=None, u_whole_at=0):
    """A faceted tower: levels [(z, side_len), ...]; each band's faces get u from their middle line so the picture
    is centred on every facet (the slanted arrises are the structural line where tiles end), v = z. `bands`:
    one material per band (default mat). The side lengths at `u_whole_at` level are whole repeats."""
    rot = math.pi / n if rot is None else rot
    rings = []
    for z, s in levels:
        r = s / (2 * math.sin(math.pi / n))
        rings.append([(cx + r * math.cos(rot + 2 * math.pi * i / n), cy + r * math.sin(rot + 2 * math.pi * i / n), z)
                      for i in range(n)])
    for b in range(len(rings) - 1):
        m = bands[b] if bands else mat
        w, h = SIZES.get(m, (256, 256))
        r0, r1 = rings[b], rings[b + 1]
        for i in range(n):
            j = (i + 1) % n
            a, bb, c, d = r0[i], r0[j], r1[j], r1[i]
            if abs(a[2] - d[2]) < 0.5 and abs(bb[2] - c[2]) < 0.5:
                # A flat collar (both rings at one height): world-planar UVs (lm's horizontal mapping), so the
                # picture runs on across the facets' joins; u along the facet with v = z would smear one texel row
                # and step half a tile at every arris (lane V-Q, the Hornholt seam audit).
                grows = math.hypot(d[0] - cx, d[1] - cy) > math.hypot(a[0] - cx, a[1] - cy)
                part.face([a, bb, c, d], m, out=(0.0, 0.0, -1.0 if grows else 1.0))
                continue
            mx, my = (a[0] + bb[0]) / 2, (a[1] + bb[1]) / 2
            ex, ey = bb[0] - a[0], bb[1] - a[1]
            L = math.hypot(ex, ey) or 1.0
            ex, ey = ex / L, ey / L
            # Horizontal u axis along the facet, centred; a half-tile offset when the base holds an odd count so a
            # whole number of repeats sits symmetric about the middle.
            base_reps = round(levels[min(u_whole_at, len(levels) - 1)][1] / w)
            off = 0.5 if base_reps % 2 else 0.0
            nrm = (ey, -ex, 0)
            pts = [a, bb, c, d]
            uvs = [(((p[0] - mx) * ex + (p[1] - my) * ey) / w + off, p[2] / h) for p in pts]
            # The face leans: v along z only keeps courses level all round the tower.
            out = ((a[0] + c[0]) / 2 - cx, (a[1] + c[1]) / 2 - cy, 0.0)
            if abs(a[0] - d[0]) + abs(a[1] - d[1]) < 1 and abs(bb[0] - c[0]) + abs(bb[1] - c[1]) < 1:
                part.face(pts, m, out=out, uvs=uvs)
            else:
                # Tapered: a planar trapezoid with an affine picture (v by z only, u along the facet).
                part.face(pts, m, out=out, uvs=uvs)
    if tip is not None:
        lm.pyramid(part, [(p[0], p[1], p[2]) for p in rings[-1]], (cx, cy, tip), tipmat or mat)
    return rings


# ---------------------------------------------------------------- tiling check and export

def _key(p):
    return (round(p.x, 1), round(p.y, 1), round(p.z, 1))


def tile_report(parts, tol=0.03):
    """Faces of tiled textures that are rectangles in picture space (walls, bands, slabs, reveals): every boundary
    edge that is a constant-u or constant-v line must fall on a whole tile. An edge shared with a face of the same
    texture whose picture runs on across it (same UVs at both ends) is no boundary; edges in the ground (z < 1) are
    skipped. Pictures must show whole (corners on whole numbers). Returns (problems, counts)."""
    problems = []
    counts = {'tiled_rect': 0, 'tiled_free': 0, 'pictures': 0}
    shared = {}
    for part in parts:
        for pts, mat, uvs, _ in part.faces:
            n = len(pts)
            for i in range(n):
                j = (i + 1) % n
                a, b = _key(pts[i]), _key(pts[j])
                k = (mat,) + tuple(sorted([(a, tuple(round(c, 3) for c in uvs[i])),
                                           (b, tuple(round(c, 3) for c in uvs[j]))]))
                shared[k] = shared.get(k, 0) + 1
    for part in parts:
        for idx, (pts, mat, uvs, _) in enumerate(part.faces):
            if mat in PICTURES:
                counts['pictures'] += 1
                bad = [uv for uv in uvs if abs(uv[0] - round(uv[0])) > tol or abs(uv[1] - round(uv[1])) > tol]
                if bad:
                    problems.append(f'{part.name}#{idx} {mat}: picture cut at {bad[0]}')
                continue
            if mat not in TILED:
                continue
            n = len(pts)
            edges = [(i, (i + 1) % n) for i in range(n)]
            rect = all(abs(uvs[a][0] - uvs[b][0]) < 1e-4 or abs(uvs[a][1] - uvs[b][1]) < 1e-4 for a, b in edges)
            if not rect:
                counts['tiled_free'] += 1
                continue
            w, h = SIZES.get(mat, (256, 256))
            us, vs = [uv[0] for uv in uvs], [uv[1] for uv in uvs]
            if (max(us) - min(us)) * w <= 96 or (max(vs) - min(vs)) * h <= 96:
                counts['trim_ends'] = counts.get('trim_ends', 0) + 1   # a beam's end or a narrow edge strip
                continue
            counts['tiled_rect'] += 1
            for a, b in edges:
                if pts[a].z < 1 and pts[b].z < 1:
                    continue  # in the ground
                k = (mat,) + tuple(sorted([(_key(pts[a]), tuple(round(c, 3) for c in uvs[a])),
                                           (_key(pts[b]), tuple(round(c, 3) for c in uvs[b]))]))
                if shared.get(k, 0) > 1:
                    continue  # the picture runs on into the neighbour
                for c in (0, 1):
                    if abs(uvs[a][c] - uvs[b][c]) < 1e-4:
                        val = uvs[a][c]
                        if abs(val - round(val)) > tol:
                            where = tuple(round(q) for q in (pts[a] + pts[b]) / 2)
                            problems.append(f'{part.name}#{idx} {mat}: {"uv"[c]} edge at {val:.2f} tiles, {where}')
    return problems, counts


def sweep(part, outline, y0, y1, mat, cx, cz, inward=False, u0=0.0):
    """Faces swept from the plane y0 to y1 along a 2D outline [(x, z), ...] (an arch's jambs and head): u is the
    length along the outline (continuous), v the depth from y0, so a reveal or a frame's side carries its courses
    round the arch. Faces look away from (cx, cz) (toward it when `inward`)."""
    w, h = SIZES.get(mat, (256, 256))
    u = u0
    for (xa, za), (xb, zb) in zip(outline[:-1], outline[1:]):
        L = math.hypot(xb - xa, zb - za)
        if L < 0.5:
            continue
        mx, mz = (xa + xb) / 2 - cx, (za + zb) / 2 - cz
        nx, nz = (zb - za), -(xb - xa)
        if nx * mx + nz * mz < 0:
            nx, nz = -nx, -nz
        if inward:
            nx, nz = -nx, -nz
        quad = [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)]
        d = abs(y1 - y0)
        uvs = [(u / w, 0.0), ((u + L) / w, 0.0), ((u + L) / w, d / h), (u / w, d / h)]
        part.face(quad, mat, out=(nx, 0, nz), uvs=uvs)
        u += L
    return u


def portal_t(part, cx, y_front, z0, outer, inner, depth, frame='hh_chitpan', reveal='hh_chitgir', back='hh_lavacrt',
             side=None):
    """K8's portal with tiling UVs: the front frame world-anchored (courses as the wall's), the outer sides and the
    reveal swept with continuous u round the arch and v by depth (make `depth` whole tiles). Returns the back y."""
    yb = y_front + depth
    n = len(outer)
    for k in range(n - 1):
        q = [(outer[k][0], y_front, outer[k][1]), (outer[k + 1][0], y_front, outer[k + 1][1]),
             (inner[k + 1][0], y_front, inner[k + 1][1]), (inner[k][0], y_front, inner[k][1])]
        split_quad(part, *q, frame, (0, -1, 0))
    sweep(part, outer, y_front, yb, side or frame, cx, z0 - 1)
    sweep(part, inner, y_front, yb, reveal, cx, z0 - 1, inward=True)
    if back:
        part.face([(x, yb, z) for x, z in inner], back, out=(0, -1, 0))
    return yb


# Map 2's palette (the orchestrator's look pass, lane V-O, 2026-11-26): near-black chitin with gilt edges and
# crimson flesh, as the Vharakesh paintings; the hive's lilac chitin and blue-veined flesh read pink/lilac there.
# Same picture sizes (256 x 256), so UVs and tiling stay. Map 1's models (props/hh_landmarks_claude) are untouched.
MAP2_PALETTE = {'hh_chitpan': 'hh_obsflr', 'hh_chitfl': 'hh_obsflr', 'hh_fleshwl': 'hh_fleshcm',
                'hh_chitgir': 'hh_chitgdk'}   # V-O2 r7: the lilac girder read as a pink lattice (art/tools/hh_dark_twin.py)   # r6: the gilt
# lattice of hh_obsgilt read as a gold grid over whole walls; gilt stays where V-L names hh_obsgilt itself


def map2_palette(parts):
    for part in parts:
        part.faces = [(f[0], MAP2_PALETTE.get(f[1], f[1]), *f[2:]) for f in part.faces]


def export(path, parts, strict=False):
    """lm.export plus the tiling report (printed; written beside the GLB as <name>.tiles.txt)."""
    map2_palette(parts)
    parts = split_parts(parts)
    problems, counts = tile_report(parts)
    lm.export(path, parts)
    report = [f'{os.path.basename(path)}: {counts}', f'partial tiles / cut pictures: {len(problems)}'] + problems
    with open(path[:-4] + '.tiles.txt', 'w') as f:
        f.write('\n'.join(report) + '\n')
    print(report[0], '|', report[1])
    for p in problems[:12]:
        print('  ', p)
    if strict and problems:
        raise SystemExit(f'{len(problems)} tiling problems')


# ---------------------------------------------------------------- round bone (lane V-L2)
#
# V-L2 (2026-11-26): ribs, arches, horns and tusks were flat planks (lm.rib: two strips and two sides) in one pale
# ivory; the paintings draw round, tapered, curved bone with a ridge along its back, a darker ringed root and a sharp
# tip. `bone()` is that shape, shared by every generator (rib_t and tusk_t below call it):
# - the spine is smoothed (Catmull-Rom through the given points) and resampled by arc length, more rings where the
#   bone bends, so 8-12 sided rings read round at the views' distance;
# - the section is round (or flattened by `flat`) with a keel ridge on the bone's convex side;
# - the first `root` share of the length is a flared collar of dark glassy chitin (hh_glascl) ending in a lip, the
#   rest hh_ivory with the grain along the length; both wrap round a whole number of times (no seam);
# - the importer's limits hold by construction: no triangle under 48 square units, no corner under 2.5 degrees
#   (segments are cut shorter where the ring's sides are narrow), and export() splits a mesh over 950 faces.

BONE_IVORY = 'hh_ivory'
BONE_ROOT = 'hh_glascl'
# Detail scale for bone rings and stations (Hornholt's kit, many small bones seen from afar, builds at 0.6).
BONE_DETAIL = 1.0
# The concave side's material (None: all ivory).
BONE_UNDER = 'hh_horn'


def face_ok(points, least=48.0, angle=2.5, thick=4.0):
    """The importer's limits on a triangle after its corners are rounded to whole units (as a BModel stores them),
    with a margin: area at least `least`, no corner sharper than `angle` degrees, at least `thick` units across."""
    q = [Vector((round(p[0]), round(p[1]), round(p[2]))) for p in points]
    area = newell(q).length / 2
    if area < least:
        return False
    longest = max((q[i] - q[i - 1]).length for i in range(len(q)))
    if 2 * area / max(longest, 1e-6) < thick:
        return False
    for i in range(len(q)):
        a, b, c = q[i - 1], q[i], q[(i + 1) % len(q)]
        u_, v_ = a - b, c - b
        if u_.length < 1e-6 or v_.length < 1e-6:
            return False
        if math.degrees(u_.angle(v_)) < angle:
            return False
    return True


def safe_face(part, pts, mat, out=None, uvs=None):
    """part.face for generated free shapes (bones, crags). Their pictures are not one affine map across a quad, so
    the importer keeps each exported triangle as its own face: every triangle must pass its limits. A quad goes in
    whole only when both its diagonal splits pass, else as its passing triangles; a face the importer would refuse
    is left out (a sliver or a speck on a bone's tip shows no hole at that size)."""
    pts = [V(p) for p in pts]
    if len(pts) == 3:
        if face_ok(pts):
            part.face(pts, mat, out=out, uvs=uvs)
        return
    if len(pts) == 4:
        a, b, c, d = pts
        n = newell(pts)
        size = max((a - c).length, (b - d).length)
        planar = n.length > 0 and (abs((d - a).dot(n.normalized())) + abs((c - a).dot(n.normalized()))
                                   + abs((b - a).dot(n.normalized()))) <= 0.002 * size
        splits = (((0, 1, 2), (0, 2, 3)), ((0, 1, 3), (1, 2, 3)))
        if planar and all(face_ok([pts[i] for i in t]) for sp in splits for t in sp):
            part.face(pts, mat, out=out, uvs=uvs)
            return
        tris = splits[0] if (a - c).length <= (b - d).length else splits[1]
        for t in tris:
            safe_face(part, [pts[i] for i in t], mat, out=out, uvs=None if uvs is None else [uvs[i] for i in t])
        return
    fan = [(0, i, i + 1) for i in range(1, len(pts) - 1)]
    if all(face_ok([pts[i] for i in t]) for t in fan):
        part.face(pts, mat, out=out, uvs=uvs)
    else:
        for t in fan:
            safe_face(part, [pts[i] for i in t], mat, out=out, uvs=None if uvs is None else [uvs[i] for i in t])


def _catmull(points, per=10):
    pts = [V(p) for p in points]
    if len(pts) < 3:
        a, b = pts[0], pts[-1]
        return [a.lerp(b, i / per) for i in range(per + 1)]
    ext = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(per):
            t = k / per
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-1])
    return out


def _arclen(pts):
    acc = [0.0]
    for i in range(1, len(pts)):
        acc.append(acc[-1] + (pts[i] - pts[i - 1]).length)
    return acc


def _at(pts, acc, s):
    """The point at arc length s on a polyline, and its tangent."""
    s = max(0.0, min(acc[-1], s))
    for i in range(1, len(pts)):
        if acc[i] >= s or i == len(pts) - 1:
            seg = acc[i] - acc[i - 1]
            t = 0.0 if seg < 1e-9 else (s - acc[i - 1]) / seg
            return pts[i - 1].lerp(pts[i], t), (pts[i] - pts[i - 1]).normalized()
    return pts[-1], (pts[-1] - pts[-2]).normalized()


def _interp(values, params, t):
    for i in range(1, len(params)):
        if params[i] >= t or i == len(params) - 1:
            seg = params[i] - params[i - 1]
            f = 0.0 if seg < 1e-9 else (t - params[i - 1]) / seg
            return values[i - 1] + (values[i] - values[i - 1]) * max(0.0, min(1.0, f))
    return values[-1]


def bone(part, spine, radii, flat=1.0, sides=None, mat=None, root=0.22, ridge=0.16, tip=None, cap_root=False,
         normal=None, min_r=14.0, max_seg=None, root_mat=None, start_open=True, bend=18.0):
    """A round tapered bone along `spine` (points; smoothed). `radii`: one per spine point (the last may be 0 for a
    point). `flat`: the section's depth along `normal` over its width (one value or one per point). `tip`: True ends
    in a point (default when the last radius is under min_r), else the end is capped. `root`: share of the length in
    the dark ringed root (0: none). `mat`: one material for the whole bone instead of ivory and horn (a girder)."""
    raw = [V(p) for p in spine]
    rr = list(radii) if isinstance(radii, (list, tuple)) else [float(radii)] * len(raw)
    ff = list(flat) if isinstance(flat, (list, tuple)) else [float(flat)] * len(raw)
    if tip is None:
        tip = rr[-1] < min_r
    racc = _arclen(raw)
    rpar = [a / max(racc[-1], 1e-9) for a in racc]
    dense = _catmull(raw, per=12)
    dacc = _arclen(dense)
    L = dacc[-1]
    if L < 1:
        return
    rmax = max(rr)
    if sides is None:
        sides = 6 if rmax < 45 else 8 if rmax < 110 else 10 if rmax < 220 else 12
        if BONE_DETAIL < 0.8:
            sides = max(6, sides - 2)
    # The convex side (keel): away from the spine's chord-weighted middle.
    mid = sum(dense, Vector((0, 0, 0))) / len(dense)

    def radius(t):
        return max(min_r, _interp(rr, rpar, t))

    # Ring stations: a step no longer than max_seg, than 1/14 of the length, than 11 ring sides (no slivers), and
    # shorter where the spine turns.
    stations = [0.0]
    max_seg = max_seg or max(120.0, L / 10.0) / BONE_DETAIL   # V-L2 r-c: fewer rings (the bake's lightmap pages)
    while stations[-1] < L - 1e-6:
        s = stations[-1]
        t = s / L
        r = radius(t)
        side = 2 * r * math.sin(math.pi / sides)
        step = min(max_seg, 11.0 * side)
        # bend: look ahead and shorten when the tangent turns more than 14 degrees
        _, t0 = _at(dense, dacc, s)
        while step > 40:
            _, t1 = _at(dense, dacc, min(L, s + step))
            if t0.angle(t1, 0.0) <= math.radians(bend / BONE_DETAIL):
                break
            step *= 0.7
        nxt = min(L, s + step)
        if L - nxt < step * 0.35:
            nxt = L
        stations.append(nxt)
    if tip and len(stations) > 2 and stations[-1] - stations[-2] < 60:
        stations.pop(-2)
    n_ring = len(stations) - (1 if tip else 0)
    # Frames: the keel direction projected on each ring's plane, falling back to a transported one.
    frames = []
    prev_k = None
    for idx in range(n_ring):
        s = stations[idx]
        p, tg = _at(dense, dacc, s)
        if normal is not None:
            nn = V(normal).normalized()
            k = tg.cross(nn)
            if (p - mid).dot(k) < 0:
                k = -k
        else:
            k = (p - mid) - tg * (p - mid).dot(tg)
        if k.length < 1e-3 * max(1.0, (p - mid).length):
            k = prev_k - tg * prev_k.dot(tg) if prev_k is not None else tg.orthogonal()
        k = k.normalized()
        if prev_k is not None and k.dot(prev_k) < 0.2:
            k2 = prev_k - tg * prev_k.dot(tg)
            if k2.length > 1e-6:
                k = k2.normalized()
        prev_k = k
        frames.append((p, tg, k, tg.cross(k).normalized(), s / L))
    tip_p = _at(dense, dacc, L)[0] if tip else None
    # Rings.
    rings = []
    for p, tg, k, b, t in frames:
        r = radius(t)
        f = _interp(ff, rpar, t)
        ring = []
        for j in range(sides):
            a = 2 * math.pi * j / sides
            ca, sa = math.cos(a), math.sin(a)
            rj = r * (1.0 + ridge * max(0.0, ca) ** 4)
            ring.append(p + k * (rj * ca) + b * (r * f * sa))
        rings.append(ring)
    # Materials and UVs per band: the ivory body, and a flared collar of dark glassy chitin round the root (and the
    # far foot of an arch standing on two feet) ending in a lip, as the paintings sheathe their horns' roots.
    single = mat is not None and mat not in ('hh_ivory', 'hh_horn')
    body_mat = mat if single else BONE_IVORY
    root_mat = root_mat or BONE_ROOT
    w, h = SIZES.get(body_mat, (256, 256))
    rmed = sorted(rr)[len(rr) // 2] if rr else min_r
    n_wrap = max(1, round(2 * math.pi * max(rmed, min_r) / w))
    rw, rh = SIZES.get(root_mat, (256, 256))
    n_ring_all = len(rings)

    def station(frac):
        return max(1, min(n_ring_all - 2, min(range(n_ring_all), key=lambda i: abs(frames[i][4] - frac))))

    root_end = 0 if single or root <= 0 else station(root)
    end_start = n_ring_all
    if not single and root > 0 and not tip and rr[-1] >= 0.6 * rr[0]:
        end_start = max(root_end + 2, station(1.0 - root))
        if end_start >= n_ring_all - 1:
            end_start = n_ring_all

    def collar(i, lip):
        """Ring i flared: 1.22 at the foot to 1.1 at the lip."""
        p, tg, k, b, t = frames[i]
        if i <= root_end:
            q = frames[i][4] / max(frames[root_end][4], 1e-6)
        else:
            q = (1.0 - frames[i][4]) / max(1.0 - frames[end_start][4], 1e-6)
        f = 1.1 + 0.12 * (1.0 - q) if not lip else 1.1
        return [p + (v - p) * f for v in rings[i]]

    def uv(i, j, kind):
        s = frames[i][4] * L
        if kind == 'body':
            return (j / sides * n_wrap, s / h)
        if kind == 'under':
            return (j / sides * n_wrap * 2, s / 384.0)
        nw = max(1, round(2 * math.pi * radius(frames[i][4]) * 1.15 / rw))
        return (j / sides * nw, s / rh)

    def tri_ok(a, b, c):
        ab, ac, bc = b - a, c - a, c - b
        if ab.cross(ac).length / 2 < 48:
            return False
        for u_, v_ in ((ab, ac), (-ab, bc), (-ac, -bc)):
            if u_.length < 1e-6 or v_.length < 1e-6 or math.degrees(u_.angle(v_)) < 2.5:
                return False
        return True

    def band(r0, r1, i, kind, m, axis_mid, under=False):
        for j in range(sides):
            jj = (j + 1) % sides
            a, b_, c, d = r0[j], r0[jj], r1[jj], r1[j]
            # V-L2 r-c: the bone's concave side (away from the keel) in ringed horn, darker, as the paintings shade it.
            kind_j, m_j = kind, m
            if under and math.cos(2 * math.pi * (j + 0.5) / sides) < -0.3:
                kind_j, m_j = 'under', BONE_UNDER
            ua, ub, uc, ud = uv(i, j, kind_j), uv(i, j + 1, kind_j), uv(i + 1, j + 1, kind_j), uv(i + 1, j, kind_j)
            out = (a + b_ + c + d) / 4 - axis_mid
            n = newell([a, b_, c, d])
            planar = False
            if n.length > 0:
                nn = n.normalized()
                size = max((a - c).length, (b_ - d).length)
                planar = (abs((d - a).dot(nn)) + abs((c - a).dot(nn)) + abs((b_ - a).dot(nn))) <= 0.002 * size
            if planar:
                safe_face(part, [a, b_, c, d], m_j, out=out, uvs=[ua, ub, uc, ud])
                continue
            if (a - c).length <= (b_ - d).length:
                tris = (((a, b_, c), (ua, ub, uc)), ((a, c, d), (ua, uc, ud)))
            else:
                tris = (((a, b_, d), (ua, ub, ud)), ((b_, c, d), (ub, uc, ud)))
            for pts3, uv3 in tris:
                if tri_ok(*pts3):
                    safe_face(part, list(pts3), m_j, out=out, uvs=list(uv3))

    def lip(inner, outer, i, toward):
        """The collar's lip: the annulus from the flared ring to the bone, facing along the bone."""
        for j in range(sides):
            jj = (j + 1) % sides
            q = [outer[j], outer[jj], inner[jj], inner[j]]
            us = [(j / sides * 4, 0.0), ((j + 1) / sides * 4, 0.0), ((j + 1) / sides * 4, 0.12), (j / sides * 4, 0.12)]
            safe_face(part, q, root_mat, out=frames[i][1] * toward, uvs=us)

    for i in range(n_ring_all - 1):
        axis_mid = (frames[i][0] + frames[i + 1][0]) / 2
        if i < root_end:
            band(collar(i, False), collar(i + 1, i + 1 == root_end), i, 'root', root_mat, axis_mid)
        elif i >= end_start:
            band(collar(i, i == end_start), collar(i + 1, False), i, 'root', root_mat, axis_mid)
        elif single or not BONE_UNDER:
            band(rings[i], rings[i + 1], i, 'body', body_mat, axis_mid)
        else:
            band(rings[i], rings[i + 1], i, 'body', body_mat, axis_mid, under=True)
    if root_end:
        lip(rings[root_end], collar(root_end, True), root_end, 1)
    if end_start < n_ring_all:
        lip(rings[end_start], collar(end_start, True), end_start, -1)
    last = len(rings) - 1
    if tip:
        rl = rings[last]
        vt = L / h
        for j in range(sides):
            jj = (j + 1) % sides
            out = (rl[j] + rl[jj]) / 2 - frames[last][0]
            ua, ub = uv(last, j, 'body'), uv(last, j + 1, 'body')
            if tri_ok(rl[j], rl[jj], tip_p):
                safe_face(part, [rl[j], rl[jj], tip_p], body_mat, out=out, uvs=[ua, ub, ((ua[0] + ub[0]) / 2, vt)])
    else:
        cap = collar(last, False) if end_start < n_ring_all else rings[last]
        safe_face(part, list(cap), root_mat if end_start < n_ring_all else body_mat, out=frames[last][1])
    if cap_root or not start_open:
        safe_face(part, list(collar(0, False) if root_end else rings[0]), root_mat if root_end else body_mat,
                  out=-frames[0][1])
    return rings


def bezier(p0, p1, p2, p3, steps=8):
    a, b, c, d = V(p0), V(p1), V(p2), V(p3)
    return [a * (1 - t) ** 3 + b * 3 * (1 - t) ** 2 * t + c * 3 * (1 - t) * t * t + d * t ** 3
            for t in (i / steps for i in range(steps + 1))]


def tusk_b(part, base, mid, tip, r0, steps=4, mat='hh_ivory', flat=1.0, end=0.0, root=0.22, power=0.85, **kw):
    """A tusk on a quadratic curve as a round bone tapering from r0 at the base to a point (or `end`)."""
    pts = curve(base, mid, tip, max(4, steps))
    n = len(pts)
    radii = [r0 + (end - r0) * (i / (n - 1)) ** power for i in range(n)]
    return bone(part, pts, radii, flat=flat, mat=mat, root=root, **kw)


def rib_t(part, spine, thick, width, normal, mat='hh_ivory'):
    """V-L's rib (one plane, thickness and width per spine point) as a round bone (V-L2): radius thick/2, depth
    along `normal` width/thick. hh_horn/hh_ivory make bone (dark ringed root, ivory body); any other material makes
    a round strut in that material."""
    radii = [t / 2.0 for t in thick]
    flats = [(wd / t) if t > 1e-6 else 1.0 for t, wd in zip(thick, width)]
    bonemat = mat in ('hh_horn', 'hh_ivory')
    # Ribs with both ends thick (arches standing on two feet) get no dark root at the far end; a root at the start.
    return bone(part, spine, radii, flat=flats, mat=None if bonemat else mat, normal=normal,
                root=0.18 if bonemat else 0.0)


def tusk_t(part, base, mid, tip, r0, steps=4, mat='hh_ivory', flat=0.8, end=0.0):
    """V-L's tusk (quadratic curve, tapering to a point) as a round bone (V-L2)."""
    bonemat = mat in ('hh_horn', 'hh_ivory')
    return tusk_b(part, base, mid, tip, r0, steps=steps, mat=None if bonemat else mat, flat=max(flat, 0.85), end=end,
                  root=0.24 if bonemat else 0.0)


def split_parts(parts, budget=950):
    """Meshes that could exceed the importer's 1,000 faces cut into several (name, name_2, ...) by face order (bones
    stay mostly whole). Counted as triangles (a face of n corners as n - 2): a polygon whose picture is not one
    affine map stays split into the exporter's triangles after the importer's joining."""
    out = []
    for p in parts:
        tris = [max(1, len(f[0]) - 2) for f in p.faces]
        if sum(tris) <= budget:
            out.append(p)
            continue
        chunks, cur, n = [], [], 0
        for f, t in zip(p.faces, tris):
            if cur and n + t > budget:
                chunks.append(cur)
                cur, n = [], 0
            cur.append(f)
            n += t
        if cur:
            chunks.append(cur)
        for k, faces in enumerate(chunks):
            q = Part(p.name if k == 0 else f'{p.name}_{k + 1}')
            q.faces = faces
            out.append(q)
    return out


# ---------------------------------------------------------------- jagged crag (lane V-L2)

def crag(part, cx, cy, h, r, rnd, sides=7, lean=(0.0, 0.0), z0=-256.0, glow_h=160.0, mat='hh_glascl',
         glow='hh_lavacrt', cracks=1, peaks=2, squash=1.0):
    """A jagged eroded crag of black volcanic glass (V-L2, l01): an irregular column narrowing in uneven steps with
    every corner jittered (broken, faceted faces, a ledge where a step cuts in), a crown of `peaks` points instead of
    one tidy apex, its foot banded with glowing crust (lit from the lava below) and `cracks` lava-lit faces running
    up from the foot. `lean` (x, y per unit of height). Returns the top point."""
    fr = [1.12, 1.0, 0.84, 0.66, 0.5, 0.34, 0.2]
    zs = [z0, glow_h, h * 0.22, h * 0.42, h * 0.6, h * 0.76, h * 0.88]
    base_ang = [2 * math.pi * i / sides + rnd.uniform(-0.3, 0.3) * math.pi / sides for i in range(sides)]
    base_r = [r * rnd.uniform(0.78, 1.18) * (squash if abs(math.sin(a)) > 0.7 else 1.0) for a in base_ang]
    ledge = rnd.randrange(2, len(zs) - 1)
    rings = []
    for k, z in enumerate(zs):
        f = fr[k] * (0.82 if k >= ledge else 1.0)
        ox, oy = lean[0] * max(z, 0), lean[1] * max(z, 0)
        ring = []
        for i in range(sides):
            jit = 1.0 if k < 2 else rnd.uniform(0.82, 1.14)
            a = base_ang[i] + (rnd.uniform(-0.12, 0.12) if k >= 2 else 0.0)
            rr = base_r[i] * f * jit
            zz = z + (rnd.uniform(-0.06, 0.06) * h if k >= 2 else 0.0)
            ring.append((cx + ox + rr * math.cos(a), cy + oy + rr * math.sin(a), zz))
        rings.append(ring)
    crack_sides = set(rnd.sample(range(sides), min(cracks, sides)))
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(sides):
            j = (i + 1) % sides
            m = glow if k == 0 or (k == 1 and i in crack_sides) else mat
            q = [r0[i], r0[j], r1[j], r1[i]]
            mid = centroid(q)
            axis = V((cx + lean[0] * mid.z, cy + lean[1] * mid.z, mid.z))
            safe_face(part, q, m, out=mid - axis)
    # The crown: `peaks` points of different heights over the top ring, each over its own share of the ring, joined by
    # the triangles between them.
    top = rings[-1]
    tcx = sum(p[0] for p in top) / sides
    tcy = sum(p[1] for p in top) / sides
    tz = max(p[2] for p in top)
    pts = []
    for n in range(peaks):
        a = 2 * math.pi * n / peaks + rnd.uniform(-0.4, 0.4)
        d = r * 0.12 * (1 if peaks > 1 else 0)
        pts.append(V((tcx + d * math.cos(a) + lean[0] * h * 0.1, tcy + d * math.sin(a) + lean[1] * h * 0.1,
                      h * (1.0 if n == 0 else rnd.uniform(0.9, 0.97)))))
    owner = []
    for i in range(sides):
        p = V(top[i])
        owner.append(min(range(peaks), key=lambda n: (V((pts[n].x, pts[n].y, 0)) - V((p.x, p.y, 0))).length))
    for i in range(sides):
        j = (i + 1) % sides
        a, b = V(top[i]), V(top[j])
        if owner[i] == owner[j]:
            ap = pts[owner[i]]
            safe_face(part, [a, b, ap], mat, out=(a + b) / 2 - V((tcx, tcy, tz)) + V((0, 0, 1)) * 0.3 * (a - b).length)
        else:
            pa, pb = pts[owner[i]], pts[owner[j]]
            o = (a + b) / 2 - V((tcx, tcy, tz))
            safe_face(part, [a, b, pb], mat, out=o)
            safe_face(part, [a, pb, pa], mat, out=o + V((0, 0, 50)))
    return pts[0]


def bone_plates(part, rings, every=2, first=2, last=None, size=1.0, mat='hh_glascl'):
    """Chitin plates along a bone's keel (ring corner 0 is on the keel): a leaning triangular plate every `every`
    rings, its apex out from the keel and back along the bone."""
    last = len(rings) - 2 if last is None else last
    for i in range(first, max(first, last), every):
        r0, r1 = rings[i], rings[min(i + 1, len(rings) - 1)]
        n = len(r0)
        c0 = centroid(r0)
        k0, kl, kr, k1 = V(r0[0]), V(r0[-1]), V(r0[1]), V(r1[0])
        out = (k0 - c0).normalized()
        along = (centroid(r1) - c0)
        rad = (k0 - c0).length
        apex = k0 + out * rad * 0.9 * size + along * 0.6
        pyramid(part, [kl, kr, k1 + (k1 - centroid(r1)) * 0.05], apex, mat)
        del n
