"""Hornholt's kit (DECISIONS H-80 e): one bpy generator module for the Kreegan city round the Crown's crater.

Two styles: rib-dome halls (flesh bays between bone ribs, chitin domes and barrels) and horn/chitin towers (tapered
chitin, spire-vent plates, horn crowns). Pieces, each its own GLB (rows_hornholt.py places them):

  spire_a, spire_b          brood spires (square / hexagonal), a flesh niche at the foot for the brood heart
  hall_long, hall_apse      barrel halls under bone hoops (the apse hall ends in a half dome)
  hall_dome, hall_twin      domed halls (one drum / two drums joined by a barrel link) with a jaw-door porch
  shrine                    a small flesh-domed hexagon on a plinth
  tower_watch, tower_horn, tower_kennel
  gatehouse                 the south pass gate: two towers, an open toothed arch, great tusks
  vault, vault_iris         the treasury court's walls and its iris gate (a separate GLB: hidden when it opens)
  bridge                    a rib bridge over a lava gutter
  <hall>_razed, spire_*_razed   the collapsed twins for the raze (same origin and footprint)

Conventions (registry.py): origin = the door's foot (a spire: its niche; a bridge: the deck's middle), z = 0 ground
line, door facing -y, skirt SKIRT below. Tiling: flesh and chitin walls in whole 256 tiles (bays 512 or 768, heights
768/1024), courses continuous round drums (vlm.run) and arches (vlm.portal_t); doors are the jaw picture whole at
x2 (512 x 512) at x -256..256 on the 256 grid; dome and spire facets carry their picture centred per facet (the arris
is the structural line) with v by slant length, so courses run on up every facet.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402
from mathutils import Vector  # noqa: E402

SKIRT = 256.0
WALLM = 'hh_fleshcm'   # hall wall panels
ROOFM = 'hh_chitpan'
RIBM = 'hh_horn'    # ribs and tusks carry the horn picture once along their length (hh_bone streaks)
HORNM = 'hh_horn'
TRIM = 'hh_chitgir'
PLINTH = 'hh_obsflr'
GLOW = 'hh_lavacrt'
SPIRE = 'hh_spirevn'


def _tusk(p, base, mid, tip, r0, steps=4, **kw):
    """A horn or tusk: long ones (over ~800) with vlm.tusk_t (horn rings at texel density), short ones tusk2."""
    length = math.dist(base, mid) + math.dist(mid, tip)
    (vlm.tusk_t if length > 800 else vlm.tusk2)(p, base, mid, tip, r0, steps=steps, **kw)


# ---------------------------------------------------------------- shared shapes

def dome(p, cx, cy, z0, side0, n, rise, mat=ROOFM, bands=4, rot=None, flare=1.0, tipmat=None, cut=None):
    """A faceted dome over a regular n-gon of side `side0` at z0: `bands` rings on a quarter ellipse to `rise`,
    a pyramid cap. Per facet u is centred on the facet, v the slant length up the meridian (continuous band to band).
    `cut`: stop after that many bands (a broken dome, no cap)."""
    rot = math.pi / n if rot is None else rot
    r0 = side0 / (2 * math.sin(math.pi / n)) * flare
    rings = []
    for k in range(bands + 1):
        t = k / (bands + 0.35)
        ang = t * math.pi / 2
        r = r0 * math.cos(ang)
        z = z0 + rise * math.sin(ang)
        rings.append([Vector((cx + r * math.cos(rot + 2 * math.pi * i / n), cy + r * math.sin(rot + 2 * math.pi * i / n), z))
                      for i in range(n)])
    top = len(rings) - 1 if cut is None else cut
    w, h = vlm.SIZES.get(mat, (256, 256))
    vacc = [0.0] * n
    for b in range(top):
        r_lo, r_hi = rings[b], rings[b + 1]
        for i in range(n):
            j = (i + 1) % n
            a, bb, c, d = r_lo[i], r_lo[j], r_hi[j], r_hi[i]
            e = (bb - a).normalized()
            mid = (a + bb) / 2
            midt = (d + c) / 2
            m = (midt - mid)
            m = (m - e * m.dot(e))
            slant = m.length
            m = m.normalized()
            uvs = [((q - mid).dot(e) / w, (vacc[i] + (q - mid).dot(m)) / h) for q in (a, bb, c, d)]
            out = (a + c) / 2 - Vector((cx, cy, z0 - rise))
            p.face([a, bb, c, d], mat, out=out, uvs=uvs)
            vacc[i] += slant
    if cut is None:
        vlm.pyramid(p, rings[-1], (cx, cy, z0 + rise * 1.04), tipmat or mat)
    return rings


def drum(p, cx, cy, z0, z1, side, n, mat=WALLM, rot=None):
    """A regular n-gon drum with sides of `side` (whole tiles): courses continuous round it."""
    rot = math.pi / n if rot is None else rot
    poly = vlm.regular(cx, cy, side, n, rot)
    vlm.run(p, poly, z0, z1, mat, outward=1, closed=True)
    return poly


def corner_ribs(p, poly, z0, z1, cx, cy, rise_top, thick=80, mat=RIBM, every=1):
    """Bone ribs up each drum corner and over the dome to its crown."""
    for k, (x, y) in enumerate(poly):
        if k % every:
            continue
        dx, dy = x - cx, y - cy
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        spine = [(x + ux * 60, y + uy * 60, z0 - 30), (x + ux * 70, y + uy * 70, z1),
                 (cx + ux * L * 0.85, cy + uy * L * 0.85, z1 + rise_top * 0.55),
                 (cx + ux * L * 0.45, cy + uy * L * 0.45, z1 + rise_top * 0.95),
                 (cx + ux * 60, cy + uy * 60, z1 + rise_top * 1.08)]
        nrm = (-uy, ux, 0)
        vlm.rib_t(p, spine, [thick, thick, thick * 0.9, thick * 0.7, thick * 0.4],
                [thick * 0.8] * 3 + [thick * 0.6, thick * 0.3], nrm, mat=mat)


def jaw_porch(p, door, y_front=0.0, depth=512.0, wall=1024.0, half=512.0):
    """A projecting porch with a pointed jaw portal: front face x -half..half at y_front (whole tiles), sides back
    `depth`, a chitin gable roof; the jaw picture whole at x2 (512 x 512) in the reveal's back."""
    yb = y_front + depth
    outer = vlm.arch_points(0, 0, 512, 512, 960, steps=4)
    inner = vlm.arch_points(0, 0, 256, 512, 768, steps=4)
    # Front wall pieces left/right of the portal (when the porch is wider than it), and over it.
    if half > 512:
        vlm.wall_x(p, -half, -512, y_front, -SKIRT, wall, WALLM, facing=-1)
        vlm.wall_x(p, 512, half, y_front, -SKIRT, wall, WALLM, facing=-1)
    vlm.fill_over_arch(p, outer, y_front, wall, WALLM, facing=-1)   # V-L2: clipped at the wall top
    back = vlm.portal_t(p, 0, y_front - 128, 0, outer, inner, 256 + 128, frame=ROOFM, reveal=TRIM, back=WALLM,
                        side=TRIM)
    vlm.picture(door, -256, back - 4, 0, 512, 512, 'hh_jawdoor')
    vlm.teeth_round(p, inner[1:-1], 0, 520, y_front - 130, size=36, length=120, mat=RIBM)
    # Porch sides and gable roof.
    # (Where the portal's jambs stand in the side planes, the side walls leave them a hole: no faces on faces.)
    jamb = [(y_front, -SKIRT, y_front + 256, 512)] if half == 512 else []
    vlm.wall_y(p, y_front, yb, -half, -SKIRT, wall, WALLM, facing=-1, holes=jamb)
    vlm.wall_y(p, y_front, yb, half, -SKIRT, wall, WALLM, facing=1, holes=jamb)
    apex = wall + 512
    ly = yb - (y_front - 64)
    ls = math.hypot(half + 64, apex - wall)
    ru, rv = max(1, round(ly / 256)), max(1, round(ls / 256))
    for s in (-1, 1):
        q = [(s * (half + 64), y_front - 64, wall), (s * (half + 64), yb, wall), (0, yb, apex), (0, y_front - 64, apex)]
        # u along the ridge, v up the slope, both scaled to whole repeats (the ridge and eaves are the trims).
        p.face(q, ROOFM, out=(s * 0.7, 0, 0.7), uvs=[(0, 0), (ru, 0), (ru, rv), (0, rv)])
    p.face([(-half, y_front, wall), (half, y_front, wall), (0, y_front, apex)], WALLM, out=(0, -1, 0))
    # Two tusks framing the porch.
    for s in (-1, 1):
        _tusk(p, (s * (half + 140), y_front - 120, -30), (s * (half + 420), y_front - 260, 900),
                  (s * 120, y_front - 200, apex + 360), 80, steps=5)
    return yb


def hoops(p, x0, x1, step, y0, y1, zt, rise, thick=90, mat=RIBM, ground=-40):
    """Bone hoops over a barrel (x every `step`), feet in the ground both sides."""
    yc, half = (y0 + y1) / 2, (y1 - y0) / 2
    x = x0
    while x <= x1 + 1:
        spine = [(x, y0 - 140, ground), (x, y0 - 110, zt * 0.75), (x, yc - half * 0.62, zt + rise * 0.82),
                 (x, yc, zt + rise * 1.05), (x, yc + half * 0.62, zt + rise * 0.82), (x, y1 + 110, zt * 0.75),
                 (x, y1 + 140, ground)]
        n = len(spine)
        vlm.rib_t(p, spine, [thick] * n, [thick * 0.8] * n, (1, 0, 0), mat=mat)
        x += step


def barrel(p, x0, x1, y0, y1, zt, rise, reps, mat=ROOFM, ends=WALLM, steps=8):
    """A barrel roof along x over y0..y1 from the eaves at zt; `reps` whole repeats round the vault."""
    yc, R = (y0 + y1) / 2, (y1 - y0) / 2
    pts = [(yc - R * math.cos(math.pi * i / steps), zt + rise * math.sin(math.pi * i / steps)) for i in range(steps + 1)]
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:])]
    scale = sum(seg) / (reps * 256.0)
    w = vlm.SIZES.get(mat, (256, 256))[0]
    v = 0.0
    xs = [x0]
    while xs[-1] + 512 < x1 - 1:
        xs.append(xs[-1] + 512)
    xs.append(x1)
    for (ya, za), (yb, zb), L in zip(pts[:-1], pts[1:], seg):
        dv = L / scale / 256
        for xa, xb in zip(xs[:-1], xs[1:]):   # pre-cut at 512 so the importer's strip cuts match band to band
            quad = [(xa, ya, za), (xb, ya, za), (xb, yb, zb), (xa, yb, zb)]
            uvs = [(xa / w, v), (xb / w, v), (xb / w, v + dv), (xa / w, v + dv)]
            p.face(quad, mat, out=(0, (ya + yb) / 2 - yc, (za + zb) / 2 - zt + 1), uvs=uvs)
        v += dv
    if ends:
        for x, f in ((x0, -1), (x1, 1)):
            p.face([(x, y, z) for y, z in pts], ends, out=(f, 0, 0))
    return pts


def plinth(p, x0, y0, x1, y1, h=128.0, top=PLINTH, side=TRIM):
    """A plinth snapped outward to the 256 grid (whole tiles round its sides and over its top)."""
    x0, y0 = math.floor(x0 / 256) * 256, math.floor(y0 / 256) * 256
    x1, y1 = math.ceil(x1 / 256) * 256, math.ceil(y1 / 256) * 256
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    # The paint-overs' glowing seam where the city meets the ground: the plinth's first course above the ground
    # line is lava crust (64, or all of a 64 plinth), the courses above it the girder band (whole 64 courses).
    vlm.run(p, ring, -SKIRT, 0, side, outward=1, closed=True, u0=x0)
    vlm.run(p, ring, 0, min(h, 64), GLOW, outward=1, closed=True, u0=x0)
    if h > 64:
        vlm.run(p, ring, 64, h, side, outward=1, closed=True, u0=x0)
    vlm.flat(p, ring, h, top, origin=(x0, y0))


def seam(p, xa, xb, y, facing=-1, h=48.0):
    """A glowing lava seam at a wall's foot: a band of lava crust 8 in front of the wall plane y."""
    yy = y + facing * 8
    vlm.wall_x(p, xa, xb, yy, -16, h, GLOW, facing=facing)


def horn_crown(p, cx, cy, z, r, height=900, thick=90, pair=True, n=2, rot=0.0):
    """Crescent horns from a spire's top, curving out and up (the painting's two-horn crowns)."""
    for k in range(n):
        a = rot + (math.pi * k if pair and n == 2 else 2 * math.pi * k / n)
        ux, uy = math.cos(a), math.sin(a)
        _tusk(p, (cx + ux * r * 0.5, cy + uy * r * 0.5, z - 60),
                  (cx + ux * (r + height * 0.55), cy + uy * (r + height * 0.55), z + height * 0.35),
                  (cx + ux * (r + height * 0.15), cy + uy * (r + height * 0.15), z + height), thick, steps=5)


def rubble(p, cx, cy, spread, count, seed, mats=(ROOFM, WALLM, TRIM), size=(160, 360)):
    """Fallen chunks: small tilted pyramids and slabs on the ground."""
    rnd = random.Random(seed)
    for i in range(count):
        x = cx + rnd.uniform(-spread, spread)
        y = cy + rnd.uniform(-spread * 0.6, spread * 0.6)
        s = rnd.uniform(*size)
        rot = rnd.uniform(0, math.pi)
        base = vlm.ngon(x, y, -20, s, 3 + (i % 2), rot)
        vlm.pyramid(p, base, (x + rnd.uniform(-s, s) * 0.3, y + rnd.uniform(-s, s) * 0.3, s * rnd.uniform(0.5, 1.1)),
                    mats[i % len(mats)])


def broken_top(p, ring, z_hi, seed, mat, jag=0.35):
    """Cap a broken ring with jagged teeth (triangles from each edge to a random height) and a glowing ember core."""
    rnd = random.Random(seed)
    n = len(ring)
    c = sum((Vector(q) for q in ring), Vector()) / n
    for i in range(n):
        a, b = Vector(ring[i]), Vector(ring[(i + 1) % n])
        m = (a + b) / 2
        tip = m + (m - c) * -0.15
        tip.z = m.z + (z_hi - m.z) * rnd.uniform(0.2, 1.0) * (1 if i % 2 else jag)
        vlm.pyramid(p, [a, b, m + (c - m) * 0.25], tip, mat)
    p.face([Vector(q) for q in ring], GLOW, out=(0, 0, 1))


# ---------------------------------------------------------------- spires

def spire_a(body, niche, razed=False):
    """Square brood spire: a stepped chitin base, four tapering spire-vent bands to a point, two crescent horns."""
    plinth(body, -768, 0, 768, 1536, h=256)
    cx, cy = 0.0, 768.0
    levels = [(256, 1024.0), (1280, 896.0), (2304, 768.0), (3328, 640.0), (4352, 384.0), (4864, 256.0)]
    if razed:
        levels = levels[:3]
        levels[-1] = (1792, 832.0)
    rings = vlm.tapered_tower(body, cx, cy, levels, 4, SPIRE, rot=math.pi / 4,
                              bands=[SPIRE] * (len(levels) - 1))
    _niche(body, niche, cy - 512)
    if razed:
        broken_top(body, rings[-1], 2600, 11, SPIRE)
        # The top shattered on its own plinth (a fallen top would block a lane or the square), a horn lies by it.
        rubble(body, 0, 768, 680, 10, 5, size=(200, 420))
        _tusk(body, (560, 180, 270), (900, 420, 420), (1050, 900, 330), 70, steps=4)
        return
    top = levels[-1][0]
    vlm.pyramid(body, rings[-1], (cx, cy, top + 900), SPIRE)
    horn_crown(body, cx, cy, top + 300, 300, height=1100, thick=110, rot=0.0)
    # Bone buttress tusks at the four corners.
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        ux, uy = math.cos(a), math.sin(a)
        _tusk(body, (cx + ux * 1000, cy + uy * 1000, -20), (cx + ux * 1100, cy + uy * 1100, 900),
                  (cx + ux * 600, cy + uy * 600, 1700), 80, steps=4)


def spire_b(body, niche, razed=False):
    """Hexagonal brood spire: taller, flared collars between bands (chitin girders), horn crown of four."""
    plinth(body, -768, 0, 768, 1536, h=256)
    cx, cy = 0.0, 768.0
    lv = [(256, 768.0), (1536, 640.0), (1536, 768.0), (1792, 640.0), (3072, 512.0), (3072, 640.0), (3328, 512.0),
          (4608, 256.0)]
    bands = [SPIRE, TRIM, TRIM, SPIRE, TRIM, TRIM, SPIRE]
    if razed:
        lv = lv[:5]
        lv[-1] = (2560, 576.0)
        bands = bands[:4]
    rings = vlm.tapered_tower(body, cx, cy, lv, 6, SPIRE, rot=math.pi / 6, bands=bands)
    _niche(body, niche, cy - 768 * 0.866)
    if razed:
        broken_top(body, rings[-1], 3200, 13, SPIRE)
        rubble(body, 0, 768, 680, 10, 7, size=(200, 420))
        _tusk(body, (-560, 200, 270), (-900, 440, 420), (-1040, 920, 330), 64, steps=4)
        return
    top = lv[-1][0]
    vlm.pyramid(body, rings[-1], (cx, cy, top + 1100), SPIRE)
    horn_crown(body, cx, cy, top + 200, 200, height=1200, thick=100, rot=math.pi / 2)
    for k in range(6):
        a = math.pi / 6 + k * math.pi / 3
        ux, uy = math.cos(a), math.sin(a)
        _tusk(body, (cx + ux * 760, cy + uy * 760, 1560), (cx + ux * 1000, cy + uy * 1000, 1900),
                  (cx + ux * 820, cy + uy * 820, 2400), 56, steps=3)


def _niche(body, niche, y_face):
    """The brood heart's niche at the spire's foot (facing -y): a flesh-lined pointed recess with a glowing back,
    its frame on the 256 grid (opening x -256..256)."""
    outer = vlm.arch_points(0, 256, 512, 768, 1271, steps=4)   # outline 10 tiles long: whole at both feet
    inner = vlm.arch_points(0, 256, 256, 768, 1024, steps=4)
    # The glowing back stands just in front of the tower's facet (y_face), the frame 128 out from it.
    vlm.portal_t(niche, 0, y_face - 8 - 128, 256, outer, inner, 128, frame=ROOFM, reveal='hh_fleshwl', back=GLOW,
                 side=TRIM)


def _lay_down(body, part, at, yaw):
    """Copy `part`'s faces into `body` turned onto its side (fallen along +x), yawed, moved to `at`."""
    ca, sa = math.cos(yaw), math.sin(yaw)
    for pts, mat, uvs, planar in part.faces:
        moved = []
        for q in pts:
            x, y, z = q.z, q.y, -q.x          # tip over: up becomes +x
            x, y = x * ca - y * sa, x * sa + y * ca
            moved.append(Vector((x + at[0], y + at[1], z + at[2])))
        body.faces.append((moved, mat, uvs, planar))


# ---------------------------------------------------------------- halls (rib-dome style)

def hall_long(body, door, razed=False, half=1024.0, depth=1280.0, wall=1024.0, apse=False):
    """A barrel hall along x (bays of 512 between bone hoops), the jaw porch in the middle of its long front."""
    y0, y1 = 512.0, 512.0 + depth
    plinth(body, -half - 256, y0 + 256, half + 256, y1 + 256, h=64)   # inside the front wall (no faces on faces)
    if razed:
        _razed_walls(body, -half, half, y0, y1, wall, seed=21)
        hoops(body, -half, half, 1024, y0, y1, wall * 0.4, depth * 0.2, thick=90)
        rubble(body, 0, (y0 + y1) / 2, half, 16, 3)
        return
    vlm.wall_x(body, -half, -512, y0, -SKIRT, wall, WALLM, facing=-1)
    vlm.wall_x(body, 512, half, y0, -SKIRT, wall, WALLM, facing=-1)
    vlm.wall_x(body, -half, half, y1, -SKIRT, wall, WALLM, facing=1)
    vlm.wall_y(body, y0, y1, -half, -SKIRT, wall, WALLM, facing=-1)
    if not apse:
        vlm.wall_y(body, y0, y1, half, -SKIRT, wall, WALLM, facing=1)
    pts = barrel(body, -half, half, y0, y1, wall, depth * 0.45, reps=round(depth * 1.3 / 256), ends=None)
    body.face([(-half, y, z) for y, z in pts], WALLM, out=(-1, 0, 0))
    if not apse:
        body.face([(half, y, z) for y, z in pts], WALLM, out=(1, 0, 0))
    hoops(body, -half, half, 512, y0, y1, wall, depth * 0.45 + 120, thick=96)
    jaw_porch(body, door, y_front=0.0, depth=y0, wall=wall)
    if apse:
        # Half dome at the east end over a half drum of flesh bays.
        yc = (y0 + y1) / 2
        r = depth / 2
        pts = [(half + r * math.sin(math.pi * i / 6), yc - r * math.cos(math.pi * i / 6)) for i in range(7)]
        vlm.run(body, pts, -SKIRT, wall, WALLM, outward=1)
        dome_half(body, half, yc, wall, r, depth * 0.45)
    # Horned finials on the gable ends.
    for x in (-half, half + (depth / 2 if apse else 0)):
        horn_crown(body, x, (y0 + y1) / 2, wall + depth * 0.45, 120, height=700, thick=70, rot=math.pi / 2)


def dome_half(p, cx, cy, z0, r, rise, n=6, bands=3):
    """A half dome east of x = cx over the half circle of radius r (facets as `dome`)."""
    rings = []
    for k in range(bands + 1):
        t = k / (bands + 0.35)
        ang = t * math.pi / 2
        rr, z = r * math.cos(ang), z0 + rise * math.sin(ang)
        rings.append([Vector((cx + rr * math.sin(math.pi * i / n), cy - rr * math.cos(math.pi * i / n), z))
                      for i in range(n + 1)])
    w, h = vlm.SIZES[ROOFM]
    for b in range(bands):
        for i in range(n):
            a, bb, c, d = rings[b][i], rings[b][i + 1], rings[b + 1][i + 1], rings[b + 1][i]
            e = (bb - a).normalized()
            mid = (a + bb) / 2
            m = ((d + c) / 2 - mid)
            m = (m - e * m.dot(e)).normalized()
            uvs = [((q - mid).dot(e) / w, (q - mid).dot(m) / h + b * 1.0) for q in (a, bb, c, d)]
            p.face([a, bb, c, d], ROOFM, out=(a + c) / 2 - Vector((cx, cy, z0 - rise)), uvs=uvs)
    apex = Vector((cx, cy, z0 + rise * 1.03))
    top = rings[-1]
    for i in range(n):
        p.face([top[i], top[i + 1], apex], ROOFM, out=(top[i] + top[i + 1]) / 2 - Vector((cx, cy, z0)))


def _razed_walls(body, x0, x1, y0, y1, wall, seed):
    """Burnt wall stumps along a hall's outline: bays at random lower heights (whole 256 courses), jagged tops."""
    rnd = random.Random(seed)
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    u = 0.0
    for (xa, ya), (xb, yb) in zip(ring, ring[1:] + ring[:1]):
        L = math.hypot(xb - xa, yb - ya)
        nb = max(1, int(round(L / 512)))
        for k in range(nb):
            t0, t1 = k / nb, (k + 1) / nb
            pa = (xa + (xb - xa) * t0, ya + (yb - ya) * t0)
            pb = (xa + (xb - xa) * t1, ya + (yb - ya) * t1)
            hgt = 256.0 * rnd.choice((1, 1, 2, 2, 3)) if wall > 256 else wall
            vlm.run(body, [pa, pb], -SKIRT, hgt, WALLM, outward=1, u0=u)
            # Jagged ember top.
            mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
            body.face([(pa[0], pa[1], hgt), (pb[0], pb[1], hgt), (mx, my, hgt + rnd.uniform(120, 360))], WALLM,
                      out=(pb[1] - pa[1], pa[0] - pb[0], 0))   # one jagged tooth in the wall's plane
            u += math.hypot(pb[0] - pa[0], pb[1] - pa[1])


def hall_dome(body, door, razed=False, side=512.0, wall=768.0):
    """An octagonal drum (sides 512 = 2 tiles) under a chitin dome with bone ribs; a jaw porch in front."""
    n = 8
    ap = side / (2 * math.tan(math.pi / n))
    cx, cy = 0.0, 512.0 + ap
    plinth(body, -ap - 256, 768, ap + 256, cy + ap + 256, h=64)
    if razed:
        poly = vlm.regular(cx, cy, side, n, math.pi / n)
        rnd = random.Random(31)
        u = 0.0
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]
            hgt = 256.0 * rnd.choice((1, 2, 2, 3))
            vlm.run(body, [a, b], -SKIRT, hgt, WALLM, outward=1, u0=u)
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            body.face([(a[0], a[1], hgt), (b[0], b[1], hgt), (mx, my, hgt + 300)], WALLM,
                      out=(b[1] - a[1], a[0] - b[0], 0))
            u += side
        # Two ribs still standing, broken.
        for k in (1, 5):
            x, y = poly[k]
            _tusk(body, (x, y, -30), (x + (cx - x) * 0.1, y + (cy - y) * 0.1, wall), (x + (cx - x) * 0.4,
                      y + (cy - y) * 0.4, wall + 500), 70, steps=3)
        rubble(body, cx, cy, ap, 14, 9)
        return
    poly = drum(body, cx, cy, -SKIRT, wall, side, n, rot=math.pi / n)
    dome(body, cx, cy, wall, side, n, ap * 0.95, rot=math.pi / n, bands=4)
    corner_ribs(body, poly, 0, wall, cx, cy, ap * 0.95, every=2)
    jaw_porch(body, door, y_front=0.0, depth=512.0 + ap - ap * math.cos(math.pi / n) + 64, wall=1024.0,
              half=512.0)
    horn_crown(body, cx, cy, wall + ap * 0.95, 80, height=700, thick=70)


def hall_twin(body, door, razed=False, side=512.0, wall=768.0):
    """Two octagonal domed drums (sides 512) joined by a barrel link whose front carries the jaw porch."""
    n = 8
    ap = side / (2 * math.tan(math.pi / n))
    r = side / (2 * math.sin(math.pi / n))
    lx = 512.0           # the link's half length
    off = lx + r
    cy = 512.0 + ap
    plinth(body, -off - ap - 256, 768, off + ap + 256, cy + ap + 256, h=64)
    if razed:
        for s, seed in ((-1, 41), (1, 43)):
            rnd = random.Random(seed)
            poly = vlm.regular(s * off, cy, side, n, math.pi / n)
            u = 0.0
            for i in range(n):
                a, b = poly[i], poly[(i + 1) % n]
                hgt = 256.0 * rnd.choice((1, 1, 2))
                vlm.run(body, [a, b], -SKIRT, hgt, WALLM, outward=1, u0=u)
                u += side
            rubble(body, s * off, cy, ap, 8, seed)
        _razed_walls(body, -lx, lx, 512, 512 + 2 * ap, 512, seed=45)
        return
    for s in (-1, 1):
        poly = drum(body, s * off, cy, -SKIRT, wall, side, n, rot=math.pi / n)
        dome(body, s * off, cy, wall, side, n, ap * 1.1, rot=math.pi / n, bands=3)
        corner_ribs(body, poly, 0, wall, s * off, cy, ap * 1.1, thick=64, every=2)
        horn_crown(body, s * off, cy, wall + ap * 1.1, 60, height=520, thick=56)
    # The link: walls between the drums, a barrel over it.
    y0, y1 = 512.0, 512.0 + 2 * ap
    vlm.wall_x(body, -lx, lx, y1, -SKIRT, wall, WALLM, facing=1)
    barrel(body, -lx, lx, y0, y1, wall, ap * 0.7, reps=round(2 * ap * 1.2 / 256), ends=None)
    hoops(body, -256, 256, 512, y0, y1, wall, ap * 0.7 + 100, thick=80)
    jaw_porch(body, door, y_front=0.0, depth=y0, wall=wall + 256)


def shrine(body, door, razed=False, side=512.0, wall=512.0):
    """A small hexagonal shrine (sides 512) on a plinth under an onion dome of flesh with ribs; a glowing slit."""
    n = 6
    ap = side / (2 * math.tan(math.pi / n))
    cx, cy = 0.0, 256.0 + ap
    plinth(body, -ap - 256, 0, ap + 256, cy + ap + 256, h=128)
    if razed:
        poly = vlm.regular(cx, cy, side, n, math.pi / 6 + math.pi / 2)
        vlm.run(body, poly, -SKIRT, 256, WALLM, outward=1, closed=True)
        broken_top(body, [(x, y, 256) for x, y in poly], 640, 51, WALLM)
        rubble(body, cx, cy, ap, 6, 53)
        return
    poly = drum(body, cx, cy, -SKIRT, wall, side, n, rot=math.pi / 6 + math.pi / 2)
    # Onion: a flared ring then the dome.
    vlm.loft(body, [[(x, y, wall) for x, y in poly],
                    [(cx + (x - cx) * 1.25, cy + (y - cy) * 1.25, wall + 192) for x, y in poly]], 'hh_fleshwl')
    dome(body, cx, cy, wall + 192, side * 1.25, n, ap * 1.6, mat='hh_fleshwl', rot=math.pi / 6 + math.pi / 2,
         bands=3)
    corner_ribs(body, [(cx + (x - cx) * 1.25, cy + (y - cy) * 1.25) for x, y in poly], wall, wall + 192, cx, cy,
                ap * 1.6, thick=56)
    # A glowing slit on the front facet (the shrine is sealed).
    y = cy - ap - 4
    door.face([(-96, y, 128), (96, y, 128), (64, y, 448), (-64, y, 448)], GLOW, out=(0, -1, 0))


# ---------------------------------------------------------------- towers (horn/chitin style)

def tower_watch(body, door, razed=False):
    """A square chitin watch tower in four tapering bands with girder collars, glowing slits, horn crown."""
    cx, cy = 0.0, 768.0
    plinth(body, -768, 0, 768, 1536, h=128)
    lv = [(128, 1024.0), (1152, 896.0), (1152, 1024.0), (1408, 896.0), (2432, 768.0), (2432, 896.0), (2688, 768.0),
          (3200, 640.0)]
    rings = vlm.tapered_tower(body, cx, cy, lv, 4, ROOFM, rot=math.pi / 4,
                              bands=[ROOFM, TRIM, TRIM, ROOFM, TRIM, TRIM, ROOFM])
    vlm.pyramid(body, rings[-1], (cx, cy, 3900), ROOFM)
    horn_crown(body, cx, cy, 3300, 260, height=900, thick=90, n=4, pair=False, rot=math.pi / 4)
    for z0, z1 in ((400, 900), (1650, 2150)):
        y = cy - 448 - 8
        door.face([(-48, y, z0), (48, y, z0), (40, y + 12, z1), (-40, y + 12, z1)], GLOW, out=(0, -1, 0))


def tower_horn(body, door, razed=False):
    """A hexagonal chitin drum from which two great horns rise and curl toward each other, a platform between."""
    cx, cy = 0.0, 640.0
    side = 512.0
    plinth(body, -768, 0, 768, 1280, h=128)
    # A faceted, tapering chitin base with a girder collar (not a plain drum).
    rings = vlm.tapered_tower(body, cx, cy, [(-SKIRT, 640.0), (768, 512.0), (768, 576.0), (1024, 512.0)], 6, ROOFM,
                              rot=math.pi / 6 + math.pi / 2, bands=[ROOFM, TRIM, TRIM])
    body.face([Vector(q) for q in rings[-1]], 'hh_chitfl', out=(0, 0, 1))
    for s in (-1, 1):
        _tusk(body, (s * 300, cy, 900), (s * 1100, cy, 2400), (s * 150, cy, 3600), 170, steps=7)
    vlm.frustum(body, cx, cy, 1024, 1400, 120, 90, 6, HORNM)
    vlm.frustum(body, cx, cy, 1400, 1560, 110, 300, 8, TRIM, top=GLOW)
    y = cy - 443 - 6
    door.face([(-64, y, 256), (64, y, 256), (48, y + 10, 768), (-48, y + 10, 768)], GLOW, out=(0, -1, 0))


def tower_kennel(body, door, razed=False):
    """The kennels: a squat 10-sided drum (sides 512) under a low chitin cap with bone ribs, a jaw door."""
    n = 10
    side = 512.0
    ap = side / (2 * math.tan(math.pi / n))
    cx, cy = 0.0, 512.0 + ap
    plinth(body, -ap - 256, 768, ap + 256, cy + ap + 256, h=64)
    poly = drum(body, cx, cy, -SKIRT, 1024, side, n, mat='hh_fleshwl', rot=math.pi / n)
    dome(body, cx, cy, 1024, side, n, ap * 0.45, rot=math.pi / n, bands=3)
    corner_ribs(body, poly, 0, 1024, cx, cy, ap * 0.45, thick=70, every=1)
    jaw_porch(body, door, y_front=0.0, depth=512.0 + ap - ap * math.cos(math.pi / n) + 64, wall=1024, half=512.0)


# ---------------------------------------------------------------- gate, vault, bridges

def gatehouse(body, door, razed=False):
    """The south pass gate (open: the road runs through): a curtain wall 3,584 long (14 tiles) with a toothed
    pointed arch 1,024 wide in its middle, two octagonal horn-crowned towers, two great tusks over the arch.
    Origin: the passage's middle at the wall's outer (south) face; the passage runs along +y."""
    T = 512.0
    H = 1280.0
    half = 1792.0
    # Wall: front and back faces with the arch opening, top, ends.
    outer = vlm.arch_points(0, 0, 768, 768, 1408, steps=5)
    inner = vlm.arch_points(0, 0, 512, 768, 1152, steps=5)
    for y, f in ((0.0, -1), (T, 1)):
        vlm.wall_x(body, -half, -768, y, -SKIRT, H, ROOFM, facing=f)
        vlm.wall_x(body, 768, half, y, -SKIRT, H, ROOFM, facing=f)
        seam(body, -half, -768, y, facing=f)
        seam(body, 768, half, y, facing=f)
    for y, f in ((0.0, -1), (T, 1)):
        vlm.fill_over_arch(body, outer, y, H, ROOFM, facing=f)   # V-L2: the arch rises over H (faces folded)
    vlm.portal_t(body, 0, -128, 0, outer, inner, T + 256, frame=ROOFM, reveal=TRIM, back=None, side=TRIM)
    vlm.teeth_round(body, inner[1:-1], 0, 700, -132, size=56, length=200, mat=RIBM)
    vlm.flat(body, [(-half, 0), (half, 0), (half, T), (-half, T)], H, 'hh_chitfl', origin=(-half, 0))
    for x, f in ((-half, -1), (half, 1)):
        vlm.wall_y(body, 0, T, x, -SKIRT, H, ROOFM, facing=f)
    # Merlons: triangular chitin teeth along both parapets.
    for y in (0.0, T):
        for x in range(-int(half) + 128, int(half), 256):
            if abs(x) < 900:
                continue
            vlm.pyramid(body, [(x - 96, y, H), (x + 96, y, H), (x, y + (64 if y == 0 else -64), H)],
                        (x, y - (30 if y == 0 else -30), H + 220), ROOFM)
    # Towers: octagonal, sides 768 at the foot, tapering, collars, horn crowns.
    for s in (-1, 1):
        cx, cy = s * (half + 256), T / 2
        lv = [(-SKIRT, 768.0), (1536, 640.0), (1536, 768.0), (1792, 640.0), (2816, 512.0)]
        rings = vlm.tapered_tower(body, cx, cy, lv, 8, ROOFM, rot=math.pi / 8,
                                  bands=[ROOFM, TRIM, TRIM, ROOFM])
        vlm.pyramid(body, rings[-1], (cx, cy, 3500), ROOFM)
        horn_crown(body, cx, cy, 2900, 300, height=1000, thick=100, rot=0.0)
        for z0, z1 in ((500, 1100), (1950, 2450)):
            y = cy - 640 * 1.2071 - 6
            door.face([(cx - 50, y, z0), (cx + 50, y, z0), (cx + 40, y + 12, z1), (cx - 40, y + 12, z1)], GLOW,
                      out=(0, -1, 0))
    # The great tusks over the arch (the painting's frame horns), rising from the wall's foot outside.
    for s in (-1, 1):
        _tusk(body, (s * 1100, -360, -40), (s * 1600, -600, 1900), (s * 260, -420, 2900), 190, steps=7)


def vault(body, door, razed=False):
    """The treasury court: walls 3,584 x 1,536 (14 x 6 tiles), 768 high, 256 thick, horn posts at the corners and
    every 1,024, an iris gate opening 512 x 512 (x -256..256) in the south wall's middle. Origin: the gate's foot.
    The court inside is open (casks and chests are V-W's)."""
    hx, d, H, T = 1792.0, 1536.0, 768.0, 256.0
    gate = [(-256, 0, 256, 512)]
    vlm.wall_x(body, -hx, hx, 0, -SKIRT, H, ROOFM, facing=-1, holes=gate)
    seam(body, -hx, -256, 0)
    seam(body, 256, hx, 0)
    vlm.wall_x(body, -hx + T, hx - T, T, -SKIRT, H, ROOFM, facing=1, holes=gate)
    vlm.wall_x(body, -hx, hx, d, -SKIRT, H, ROOFM, facing=1)
    vlm.wall_x(body, -hx + T, hx - T, d - T, -SKIRT, H, ROOFM, facing=-1)
    for x, f in ((-hx, -1), (hx, 1)):
        vlm.wall_y(body, 0, d, x, -SKIRT, H, ROOFM, facing=f)
        vlm.wall_y(body, T, d - T, x - f * T, -SKIRT, H, ROOFM, facing=-f)
    # Wall tops (girder band), the gate's jambs and lintel soffit.
    for poly in ([(-hx, 0), (hx, 0), (hx, T), (-hx, T)], [(-hx, d - T), (hx, d - T), (hx, d), (-hx, d)],
                 [(-hx, T), (-hx + T, T), (-hx + T, d - T), (-hx, d - T)],
                 [(hx - T, T), (hx, T), (hx, d - T), (hx - T, d - T)]):
        vlm.flat(body, poly, H, 'hh_chitfl', origin=(-hx, 0))
    for x, f in ((-256, 1), (256, -1)):
        vlm.wall_y(body, 0, T, x, 0, 512, TRIM, facing=f)
    body.face([(-256, 0, 512), (256, 0, 512), (256, T, 512), (-256, T, 512)], TRIM, out=(0, 0, -1),
              uvs=[(-1, 0), (1, 0), (1, 4), (-1, 4)])
    # Horn posts along the walls (every 1,024) and taller horn pairs at the corners and the gate.
    for x in range(-int(hx), int(hx) + 1, 1024):
        for y in (0.0, d):
            vlm.frustum(body, x, y, H - 32, H + 300, 70, 30, 4, HORNM)
    for x, y in ((-hx, 0), (hx, 0), (-hx, d), (hx, d)):
        horn_crown(body, x, y, H, 80, height=700, thick=80, rot=math.atan2(y - d / 2, x))
    for s in (-1, 1):
        _tusk(body, (s * 420, -180, -30), (s * 700, -320, 900), (s * 140, -240, 1500), 100, steps=5)
    # The inner strongroom against the north wall: a low domed chitin block (the stores' look).
    plinth(body, -512, d - T - 768, 512, d - T - 256, h=64)
    vlm.tiled_box(body, -256, d - T - 768, 64, 256, d - T - 256, 768, 'hh_fleshcm')
    dome(body, 0, d - T - 512, 768, 512, 4, 360, rot=math.pi / 4, bands=2)


def vault_iris(body, door, razed=False):
    """The iris gate of the treasury (its own GLB, hidden when the city is razed): the iris picture whole at x2,
    512 x 512 in the vault's opening (x -256..256), set 128 into it; solid both ways."""
    vlm.picture(door, -256, 128, 0, 512, 512, 'hh_iris', facing=-1)
    vlm.picture(door, -256, 136, 0, 512, 512, 'hh_iris', facing=1)


def bridge(body, door, razed=False):
    """A rib bridge over a lava gutter: a deck 768 wide x 1,536 long (3 x 6 tiles) along y, flush with the lane
    (top z 0, so it walks like the road), obsidian top, chitin girder sides 256 deep into the gutter, bone ribs
    arching over it at both ends and the middle, low fang posts on its edges (outside a 1.2-cell lane).
    Origin: the deck's middle."""
    hw, hl, top = 384.0, 768.0, 0.0
    vlm.flat(body, [(-hw, -hl), (hw, -hl), (hw, hl), (-hw, hl)], top, PLINTH, origin=(-hw, -hl))
    for x, f in ((-hw, -1), (hw, 1)):
        vlm.wall_y(body, -hl, hl, x, top - 256, top, TRIM, facing=f)
    for y, f in ((-hl, -1), (hl, 1)):
        vlm.wall_x(body, -hw, hw, y, top - 256, top, TRIM, facing=f)
    for y in (-hl + 64, 0.0, hl - 64):
        spine = [(-hw - 80, y, -60), (-hw - 60, y, 520), (-hw * 0.55, y, 1060), (0, y, 1180), (hw * 0.55, y, 1060),
                 (hw + 60, y, 520), (hw + 80, y, -60)]
        vlm.rib_t(body, spine, [80] * 7, [64] * 7, (0, 1, 0), mat=RIBM)
    for y in (-512.0, -256.0, 256.0, 512.0):
        for s in (-1, 1):
            _tusk(body, (s * (hw - 20), y, top), (s * (hw + 50), y, top + 200), (s * (hw - 6), y, top + 330), 28,
                      steps=3)


PIECES = {
    'spire_a': spire_a, 'spire_b': spire_b, 'hall_long': hall_long, 'hall_dome': hall_dome, 'hall_twin': hall_twin,
    'shrine': shrine, 'tower_watch': tower_watch, 'tower_horn': tower_horn, 'tower_kennel': tower_kennel,
    'gatehouse': gatehouse, 'vault': vault, 'vault_iris': vault_iris, 'bridge': bridge,
    'hall_apse': lambda b, d, razed=False: hall_long(b, d, razed=razed, half=768.0, depth=1024.0, apse=True),
}
RAZED = ('spire_a', 'spire_b', 'hall_long', 'hall_dome', 'hall_twin', 'shrine', 'hall_apse')


def build(name):
    """Write out/hh_<name>.glb (name may end in _razed)."""
    razed = name.endswith('_razed')
    key = name[:-6] if razed else name
    body = vlm.Part(f'hh_{name}')
    door = vlm.Part('door')
    extra = vlm.Part(f'hh_{name}_horns')
    fn = PIECES[key]
    fn(body, door, razed=razed)
    # Split horn/bone/trim-heavy faces into their own mesh when the body is large (budget 1000 per mesh).
    if body.count() > 900:
        keep = []
        for f in body.faces:
            (extra.faces if f[1] in (HORNM, RIBM) else keep).append(f)
        body.faces = keep
    vlm.export(vlm.out(f'hh_{name}.glb'), [body, extra, door])


def all_names():
    return list(PIECES) + [f'{k}_razed' for k in RAZED]
