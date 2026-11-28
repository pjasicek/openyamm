"""The Derelict on the Rift (target concept/kreegfall_art/landmarks_b/l06_derelict.png).

A broken Ancient hull lying along +X: its torn west end is the breach (an octagonal corridor to the hatch, D03's
door), the long panelled body runs east and its tapering nose hangs out over the Rift. Kreegan flesh grows over the
breach end: lumpy masses and vein cords draped over the hull; broken fin plates stand up from the back.
Origin: the breach's floor at (0, 0, FLOOR); ground line z = 0 under the breach. Door faces -X (west).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import lm  # noqa: E402
from mathutils import Vector  # noqa: E402

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'derelict.glb'))

SKIRT = 160.0
FLOOR = 96.0
HATCH_W, HATCH_H = 240.0, 320.0
# Lane PG (2026-11-28, lane EN's entrance check): the corridor was 480 deep, so a party walking straight at the hatch
# from off the axis stopped against the torn end beside the mouth (the corridor's slanted lower side, about 180 over
# the land) 550 from the hatch, beyond the 512 reach. 320 deep keeps that stop within reach.
TUNNEL = 320.0


def section(x, w, h, zc, jag=None):
    """A flattened octagon round (y=0, zc) in the plane x (counter-clockwise seen from -x ... any order: axis_out)."""
    pts = [(0.45, -1.0), (1.0, -0.42), (1.0, 0.42), (0.45, 1.0), (-0.45, 1.0), (-1.0, 0.42), (-1.0, -0.42),
           (-0.45, -1.0)]
    out = []
    for k, (a, b) in enumerate(pts):
        j = 1.0 + (jag[k] if jag else 0.0)
        out.append((x, a * w * j, zc + b * h * j))
    return out


def hull(p):
    # x, half-width, half-height, centre height. The bottom touches the ground under the first half.
    st = [(0, 760, 600, 600), (500, 820, 640, 640), (2000, 860, 660, 660), (4000, 840, 640, 660),
          (5600, 700, 520, 720), (7000, 470, 340, 780), (8100, 200, 140, 820)]
    jag = [0.06, -0.04, 0.08, 0.0, 0.1, -0.05, 0.04, 0.0]
    rings = [section(x, w, h, zc, jag if i == 0 else None) for i, (x, w, h, zc) in enumerate(st)]
    mats = ['hh_alloywl', 'hh_alloywl', 'hh_alloywl', 'hh_alloywl', 'hh_alloywl', 'hh_alloywl']
    lm.loft(p, rings, mats, axis_out=True)
    lm.pyramid(p, rings[-1], (8800, 0, 850), 'hh_alloywl')
    # The torn end: the annulus between the hull's first ring and the corridor mouth.
    inner = section(0, 430, 330, FLOOR + 330 - 0.001)
    inner = [(x, y, max(z, FLOOR)) for x, y, z in inner]
    outer = rings[0]
    for k in range(8):
        j = (k + 1) % 8
        lm.split_quad(p, outer[k], outer[j], inner[j], inner[k], 'hh_alloywl', (-1, 0, 0))
    # The corridor: inward faces back to the hatch wall.
    back = [(TUNNEL, y, z) for _, y, z in inner]
    for k in range(8):
        j = (k + 1) % 8
        a, b, c, d = inner[k], inner[j], back[j], back[k]
        mid = Vector((TUNNEL / 2, 0, FLOOR + 330))
        q = [Vector(a), Vector(b), Vector(c), Vector(d)]
        out = mid - lm.centroid(q)
        mat = 'hh_alloyfl' if (a[2] <= FLOOR + 1 and b[2] <= FLOOR + 1) else (
            'hh_graft' if k in (2, 5) else 'hh_alloywl')
        lm.split_quad(p, a, b, c, d, mat, out)
    p.face(back, 'hh_alloywl', out=(-1, 0, 0))
    # A trim rail along each flank.
    for s in (-1, 1):
        y = s * 875
        lm.box(p, 300, y - 40 if s > 0 else y - 30, 820, 5400, y + 30 if s < 0 else y + 40, 900, 'hh_alloytr',
               top='hh_alloytr', bottom='hh_alloytr')


def hatch():
    d = lm.Part('door')
    x = TUNNEL - 4
    d.face([(x, HATCH_W / 2, FLOOR), (x, -HATCH_W / 2, FLOOR), (x, -HATCH_W / 2, FLOOR + HATCH_H),
            (x, HATCH_W / 2, FLOOR + HATCH_H)], 'hh_hatch', out=(-1, 0, 0), uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    return d


def foundation(p):
    # The hull's belly rests in a bed of rubble and flesh under the breach end.
    lm.box(p, -200, -700, -SKIRT, 2600, 700, 40, 'hh_basraw', top='hh_basraw')
    # Lane ST (2026-11-27): a rubble ramp up to the corridor floor (K8's bed top, 40 over the land, and the floor, 56
    # over the bed, each needed a jump). From 16 under the ground line out to the floor's front edge, as wide as
    # the floor (the corridor section's flat bottom) at the top.
    # Lane PG (2026-11-28): as wide as the corridor mouth at the top (its slanted lower sides then meet the ramp, not
    # the land) and as the bed at its foot, 800 out, so a party coming at the hatch from off the axis walks up it
    # instead of stopping at the bed's 40 edge (a planar trapezoid; its sloped sides close it down to the skirt).
    x0, x1, z0, hw, foot = -800.0, 0.0, -16.0, 430.0, 700.0
    p.face([(x0, -foot, z0), (x1, -hw, FLOOR), (x1, hw, FLOOR), (x0, foot, z0)], 'hh_basraw',
           out=(z0 - FLOOR, 0, x1 - x0))
    for s in (-1, 1):
        p.face([(x0, s * foot, -SKIRT), (x1, s * hw, -SKIRT), (x1, s * hw, FLOOR), (x0, s * foot, z0)], 'hh_basraw',
               out=(0, s, 0))
    p.face([(x0, -foot, -SKIRT), (x0, foot, -SKIRT), (x0, foot, z0), (x0, -foot, z0)], 'hh_basraw', out=(-1, 0, 0))


def shards(p):
    # Torn plates round the breach rim.
    for y, z, dy, dz, ln in ((-560, 1050, -0.4, 0.7, 380), (380, 1180, 0.3, 0.8, 300), (-780, 520, -0.9, 0.1, 260),
                             (700, 300, 0.95, 0.0, 240)):
        base = [(-10, y - 90, z - 60), (-10, y + 90, z + 60), (60, y, z)]
        lm.pyramid(p, base, (-ln * 0.5, y + dy * ln, z + dz * ln), 'hh_alloywl')


def fins(p):
    for k, (x, h, lean) in enumerate(((2600, 900, -0.5), (3400, 700, -0.6), (1900, 520, -0.3))):
        t = 40
        yo = (k - 1) * 160
        base_z = 1250
        a = (x - 450, 0, base_z)
        b = (x + 350, 0, base_z)
        c = (x - 450 + h * lean - 300, 0, base_z + h)
        for y, f in ((yo - t, -1), (yo + t, 1)):
            p.face([(a[0], y, a[2]), (b[0], y, b[2]), (c[0], y, c[2])], 'hh_alloywl', out=(0, f, 0))
        for (pa, pb) in ((a, b), (b, c), (c, a)):
            mx, mz = (pa[0] + pb[0]) / 2 - (a[0] + b[0] + c[0]) / 3, (pa[2] + pb[2]) / 2 - (a[2] + b[2] + c[2]) / 3
            p.face([(pa[0], yo - t, pa[2]), (pb[0], yo - t, pb[2]), (pb[0], yo + t, pb[2]), (pa[0], yo + t, pa[2])],
                   'hh_alloytr',
                   out=(mx, 0, mz))


def cord(f, spine, wid, normal):
    n = len(spine)
    # Veined flesh (dark violet arteries on oxblood), not the plain calm membrane, which read as red cloth.
    lm.rib(f, spine, lm.taper(n, wid, wid * 0.55), lm.taper(n, wid * 0.9, wid * 0.5), normal, mat='hh_fleshwl')


def flesh(f):
    """Kreegan flesh draped over the breach end as cords (the paint-over's), one low mass at the hull's foot."""
    lm.blob(f, -350, -1150, 0, 420, 380, 380, 'hh_fleshwl', sides=7, rings=2, seed=9)
    # Cords draped across the hull, flank to flank, thinning toward the nose.
    for i, (x, wid) in enumerate(((220, 190), (620, 170), (1100, 160), (1650, 140), (2300, 120), (3000, 100))):
        spine = []
        for k in range(7):
            a = math.pi * k / 6
            spine.append((x + 90 * math.sin(a * 2 + i), -930 * math.cos(a), 640 + 730 * math.sin(a)))
        spine[0] = (x - 60, -1050, 0)
        spine[-1] = (x + 60, 1050, 0)
        cord(f, spine, wid, (1, 0, 0))
    # Cords running back along the hull's top from the breach rim, and two hanging down the torn end.
    for y, end in ((-330, 2700), (40, 3400), (380, 2200)):
        spine = [(-80, y, 1050), (120, y, 1290)] + [(900 + (end - 900) * k / 3, y, 1340 - 5 * k) for k in range(4)]
        cord(f, spine, 130, (0, 1, 0))
    for y in (-520, 470):
        cord(f, [(-60, y, 1150), (-150, y, 640), (-110, y, 220), (-260, y, 0)], 120, (0, 1, 0))


def spikes(p):
    # Bone horns grown through the hull's back near the breach (the paint-over's).
    for x, y, h in ((350, -260, 900), (900, 220, 750)):
        lm.tusk2(p, (x, y, 1180), (x + 150, y - 60, 1180 + h * 0.6), (x - 250, y, 1180 + h), 90, steps=4)


def main():
    body = lm.Part('derelict')
    foundation(body)
    hull(body)
    shards(body)
    fins(body)
    growth = lm.Part('derelict_flesh')
    flesh(growth)
    spikes(growth)
    lm.export(OUT, [body, growth, hatch()])


main()
