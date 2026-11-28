"""The Brimstone Gap's curtain walls on either side of the fort (target concept/kreegfall_art/landmarks_c/l10_gap_fort.png
and its paint-over concept/l10_gap_fort): big proud triangular chitin plates on the outer face, horn merlons along
the parapet and horn fire bowls on the wall top. They replace K9's parametric walls `lm_gap_fort_wall_n/_s`.

Modelled in Kreegfall's frame round the fort gate FORT_GATE (129, 33): x east, y north, map units. Each run is its
own GLB (so each stands on its own ground through `at`): gap_wall_n (north of the fort, y 2304..5632 at x 0),
gap_wall_s1 (south of the fort, down to the corner) and gap_wall_s2..s4 (the leg east to the Rift's lip along
cell y 40.5, H-59). Outer face: west for the north-south runs, south for the east leg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import lm  # noqa: E402
from mathutils import Vector  # noqa: E402

OUTDIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))
H, T = 896.0, 384.0
SKIRT = 1400.0      # deep: the east leg runs out toward the Rift, where the land falls away
PLATE = 640.0       # one triangle plate bay along the wall
FORT_HALF = 4.5 * 512


def run(p, a, b, outward, bowls=True, merlons=True):
    """A straight wall from a to b (x, y), outer face toward `outward` (unit x, y)."""
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
    d = (b - a).normalized()
    o = Vector((outward[0], outward[1], 0))
    L = (b - a).length
    oa, ob = a + o * T / 2, b + o * T / 2
    ia, ib = a - o * T / 2, b - o * T / 2
    z0 = -SKIRT

    def P(v, z):
        return (v.x, v.y, z)

    p.face([P(oa, z0), P(ob, z0), P(ob, H), P(oa, H)], 'hh_chitpan', out=tuple(o))
    p.face([P(ia, z0), P(ib, z0), P(ib, H), P(ia, H)], 'hh_chitpan', out=tuple(-o))
    p.face([P(oa, H), P(ob, H), P(ib, H), P(ia, H)], 'hh_chitfl', out=(0, 0, 1))
    for v0, v1, s in ((oa, ia, -1), (ob, ib, 1)):
        p.face([P(v0, z0), P(v1, z0), P(v1, H), P(v0, H)], 'hh_chitpan', out=tuple(d * s))
    # Proud triangle plates on the outer face: each bay a shallow four-sided pyramid (its apex 70 out).
    n = max(1, int(round(L / PLATE)))
    step = L / n
    for k in range(n):
        c = oa + d * (step * (k + 0.5))
        lo, hi = 60.0, H - 90.0
        zc = (lo + hi) / 2
        w = step / 2 - 30
        base = [P(c - d * w, zc), P(c, lo), P(c + d * w, zc), P(c, hi)]
        lm.pyramid(p, base, P(c + o * 190, zc), 'hh_chitpan')
    # Horn merlons on the outer edge of the parapet, curling outward.
    if merlons:
        m = max(1, int(L / 640))
        for k in range(m):
            c = oa + d * (L * (k + 0.5) / m) - o * 60
            lm.tusk2(p, P(c, H - 20), P(c + o * 260, H + 380), P(c + o * 60, H + 640), 85, steps=3)
    # Horn fire bowls on the wall top.
    if bowls:
        for t in (0.2, 0.5, 0.8) if L > 2500 else (0.5,):
            c = a + d * (L * t)
            # Twice the first size, so the row of fires reads from the l10 camera.
            lm.frustum(p, c.x, c.y, H, H + 420, 90, 70, 4, 'hh_horn')
            lm.frustum(p, c.x, c.y, H + 420, H + 600, 120, 260, 6, 'hh_lavacrt', top='hh_lavacrt')  # glows, seen from below


def wall(name, segments):
    p = lm.Part(name)
    for a, b, o, kw in segments:
        run(p, a, b, o, **kw)
    lm.export(os.path.join(OUTDIR, name + '.glb'), [p])


C = 512.0
# North of the fort: from the fort's end (cell y 28.5) north to the Creep Ridge (cell y 22).
wall('gap_wall_n', [((0, FORT_HALF), (0, (33 - 22) * C), (-1, 0), {})])
# South of the fort: down to the corner at cell y 40.5.
corner = (0.0, -(40.5 - 33) * C)
wall('gap_wall_s1', [((0, -FORT_HALF), (corner[0], corner[1] + T / 2), (-1, 0), {'bowls': False})])
# The east leg to cell x 138, in three runs (each on its own ground); outer face south.
xs = [corner[0] - T / 2, 1536.0, 3072.0, (138 - 129) * C]
for i in range(3):
    wall(f'gap_wall_s{i + 2}', [((xs[i], corner[1]), (xs[i + 1], corner[1]), (0, -1), {'bowls': i == 0})])
