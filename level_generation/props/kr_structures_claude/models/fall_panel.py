"""The broken sky panel high over the Fall (lane P, route S; PLAN.md 10.11, SLICE_0.md P11, P_INVENTORY.md
section 1). It cannot be in the tiling seam layer, so it is a structure in the air, seen from below:

- the panel's underside (kr_skypn, painted as the vault's own panel) 6,144 square, 96 thick, with a ragged hole
  about 3,000 across in its middle;
- the broken edge round the hole (kr_skybrk) and five shards bent down from it;
- a dark backing plate 768 over the hole (kr_skybrk, the outer skin with the cold behind it), so the hole shows
  the ship's broken skin and not the painted vault; kr_snow_column (a decoration) falls from it to the frost circle.

Frame: map units, the panel's middle at x = y = 0, its underside at z = 0 (Studio puts the lowest point on the land:
place with raise = the panel's height over the ground minus the shards' drop, SHARD_DROP). Seen from below only: the
upper faces are left out. The snow column's top fits inside the hole (its radius 1,024 against the hole's ~1,500).
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import lm  # noqa: E402

OUTDIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))
HALF = 3072.0
THICK = 96.0
BACK = 768.0
N = 16
SHARD_DROP = 640.0


def outer_points():
    """N points round the square's edge, at the angles of the hole's corners (rays from the middle)."""
    pts = []
    for i in range(N):
        a = 2 * math.pi * (i + 0.5) / N
        c, s = math.cos(a), math.sin(a)
        t = HALF / max(abs(c), abs(s))
        pts.append((c * t, s * t))
    return pts


def main():
    rng = random.Random(1011)
    p = lm.Part('kr_fall_panel')
    hole = []
    for i in range(N):
        a = 2 * math.pi * (i + 0.5) / N
        r = 1500.0 * (1.0 + rng.uniform(-0.18, 0.22))
        hole.append((r * math.cos(a), r * math.sin(a)))
    outer = outer_points()
    corners = [(HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF)]
    # Underside ring: a convex quad between each pair of rays (with the square's corner where a pair spans one).
    for i in range(N):
        j = (i + 1) % N
        quad = [(hole[i][0], hole[i][1], 0.0), (outer[i][0], outer[i][1], 0.0)]
        a0 = math.atan2(outer[i][1], outer[i][0]) % (2 * math.pi)
        a1 = math.atan2(outer[j][1], outer[j][0]) % (2 * math.pi)
        for cx, cy in corners:
            ac = math.atan2(cy, cx) % (2 * math.pi)
            inside = (a0 < ac < a1) if a0 < a1 else (ac > a0 or ac < a1)
            if inside:
                quad.append((cx, cy, 0.0))
        quad += [(outer[j][0], outer[j][1], 0.0), (hole[j][0], hole[j][1], 0.0)]
        p.face(quad, 'kr_skypn', out=(0, 0, -1))
    # The outer rim (seen edge-on from far off).
    rim = [(HALF, -HALF), (HALF, HALF), (-HALF, HALF), (-HALF, -HALF)]
    for k in range(4):
        (ax, ay), (bx, by) = rim[k], rim[(k + 1) % 4]
        out = ((ax + bx) / 2, (ay + by) / 2, 0)
        p.face([(ax, ay, 0), (bx, by, 0), (bx, by, THICK), (ax, ay, THICK)], 'kr_skybrk', out=out)
    # The broken edge round the hole, facing in, and up to the backing plate.
    for i in range(N):
        j = (i + 1) % N
        (ax, ay), (bx, by) = hole[i], hole[j]
        inward = (-(ax + bx) / 2, -(ay + by) / 2, 0)
        p.face([(ax, ay, 0), (bx, by, 0), (bx, by, BACK), (ax, ay, BACK)], 'kr_skybrk', out=inward)
    # Backing plate over the hole, facing down.
    back = [(x * 1.02, y * 1.02, BACK) for x, y in hole]
    p.face(back, 'kr_skybrk', out=(0, 0, -1))
    # Five shards bent down from the hole's edge, each a triangle showing its underside (kr_skypn) out and down.
    for i in (1, 4, 7, 10, 13):
        j = (i + 1) % N
        (ax, ay), (bx, by) = hole[i], hole[j]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        r = math.hypot(mx, my)
        drop = SHARD_DROP * rng.uniform(0.6, 1.0)
        tip = (mx * (1 - 520.0 / r), my * (1 - 520.0 / r), -drop)
        out = (-mx / r * 0.4, -my / r * 0.4, -1.0)
        p.face([(ax, ay, 0), (bx, by, 0), tip], 'kr_skypn', out=out)
    lm.export(os.path.join(OUTDIR, 'kr_fall_panel.glb'), [p])


main()
