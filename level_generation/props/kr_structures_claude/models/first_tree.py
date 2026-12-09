"""The First Tree (lane P, route S, wave 2; P_INVENTORY.md section 1; views first_v6_tree_halt, first_v7_heartwood_door):
two structures read by Map Studio through the hook, both with their origin at the trunk's middle on the hilltop
(z 0 = the land there, 2,560 on Firstleaf), the door toward -y (map south).

- kr_first_tree_trunk: the trunk 2,048 across at its foot and 4,240 tall (the baseline's 4,096 plus the flare into
  the limbs), grey-green bark, eight roots running down lane O's hill (sampled from maps/firstleaf/heights.json so
  each sinks into the land), and Heartwood's door on the south face between two roots: a pointed portal of pale
  alloy with a verdigris band, the door leaf of grown wood (mesh `door`, the click into kr_d06.blv). Meshes `trunk`,
  `roots`, `door`. Solid.
- kr_first_tree_crown: limbs of bark from the trunk's top and seventeen leaf masses, 9,216 across, from about 3,700
  to 6,400 over the hilltop (the baseline's "crown to 6,400 over the hilltop"). Meshes `limbs`, `leaves_a`,
  `leaves_b`. The hook places it `ethereal` (nobody reaches it; no collision needed). Its faces are lit by the
  outdoor bake as any structure (a decoration this high takes one light probe from its middle and draws flat).
Textures: kr_ftbark (bark) and kr_ftleaf (spring leaves with white blossom) are lane P's requests of lane T; until
they exist the hook maps them to kr_hwbark and kr_hedgetp (kore_structures.TEXTURE_STANDINS).
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import lm  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.abspath(os.path.join(HERE, '..', 'out'))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
HEIGHTS = os.path.join(REPO, 'level_generation/projects/web_world2/kore/maps/firstleaf/heights.json')
TREE = (90.0, 71.5)          # cells (y south): lane O's gen.py TREE, two cells north of D06's door (90, 73.5)
CELL = 512.0
BARK, MOSS, LEAF = 'kr_ftbark', 'kr_hwmoss', 'kr_ftleaf'
FRAME, BAND, DOOR = 'kr_racalm', 'kr_ghtrim', 'kr_hwdoor'
lm.SIZES.update({BARK: (384, 384), MOSS: (256, 256), LEAF: (768, 768), FRAME: (256, 256), BAND: (256, 64),
                 DOOR: (256, 256)})

_H = json.load(open(HEIGHTS))
NODES, UNIT = _H['nodes'], _H['unit']
TOP = NODES[int(TREE[1])][int(TREE[0])] * UNIT


def land(x, y):
    """The land under model point (x, y) (x east, y north, map units from the trunk's middle) over the hilltop."""
    cx, cy = TREE[0] + x / CELL, TREE[1] - y / CELL
    i, j = int(math.floor(cx)), int(math.floor(cy))
    fx, fy = cx - i, cy - j
    h = (NODES[j][i] * (1 - fx) * (1 - fy) + NODES[j][i + 1] * fx * (1 - fy) + NODES[j + 1][i] * (1 - fx) * fy
         + NODES[j + 1][i + 1] * fx * fy) * UNIT
    return h - TOP


def out(name):
    return os.path.join(OUTDIR, name + '.glb')


# ---------------------------------------------------------------------------------------------------- the trunk
# Ring corners: the south side between -125 and -55 degrees is one straight chord (the door's facade); the other 15
# corners spread round the rest.
CHORD = (-125.0, -55.0)
ANGLES = [CHORD[1] + (360.0 - (CHORD[1] - CHORD[0])) * k / 15 for k in range(16)]     # -55 ... 235 (= -125)
FACADE_Y, FACADE_HW, FACADE_TOP = -820.0, 560.0, 1900.0
# The trunk flares hard into its roots at the foot and again into the limbs (the views' buttressed bole).
PROFILE = [(-320, 1300), (0, 1250), (420, 1080), (1100, 940), (FACADE_TOP, 875), (2700, 850), (3300, 900),
           (3800, 1030), (4240, 1210)]


def trunk_rings():
    rnd = random.Random(61)
    lobe = [1.0 + rnd.uniform(-0.07, 0.07) for _ in ANGLES]           # bark ridges run up the trunk
    rings = []
    for k, (z, r) in enumerate(PROFILE):
        twist = 0.0 if z <= FACADE_TOP else math.radians(4.0 * (z - FACADE_TOP) / 1000.0)
        ring = []
        for i, a in enumerate(ANGLES):
            if z <= FACADE_TOP and i in (0, 15):     # the chord's ends hold the facade's plane
                ring.append((FACADE_HW if i == 0 else -FACADE_HW, FACADE_Y, z))
                continue
            rr = r * lobe[i] * (1.0 + rnd.uniform(-0.025, 0.025))
            t = math.radians(a) + twist
            ring.append((rr * math.cos(t), rr * math.sin(t), z))
        rings.append(ring)
    return rings


def door_outlines():
    outer = lm.arch_points(0.0, -48.0, 440.0, 900.0, 1520.0, steps=4)
    inner = lm.arch_points(0.0, -48.0, 320.0, 840.0, 1380.0, steps=4)
    return outer, inner


def trunk():
    body, door = lm.Part('trunk'), lm.Part('door')
    rings = trunk_rings()
    n = len(ANGLES)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        z1 = PROFILE[k + 1][0]
        mat = MOSS if PROFILE[k][0] < 1000 else BARK          # moss on the foot (the view: moss and lichen)
        for i in range(n):
            j = (i + 1) % n
            if i == n - 1 and z1 <= FACADE_TOP:
                continue                                       # the chord below the facade's top: the facade
            quad = [r0[i], r0[j], r1[j], r1[i]]
            outv = lm.centroid(quad) - lm.Vector((0.0, 0.0, lm.centroid(quad).z))
            lm.split_quad(body, *quad, mat, outv)
    # the top: a low cone of triangles (hidden in the crown)
    top = rings[-1]
    apex = (0.0, 0.0, PROFILE[-1][0] + 160.0)
    for i in range(n):
        body.face([top[i], top[(i + 1) % n], apex], BARK, out=(0, 0, 1))
    # the facade (y -820, x -560..560, from under the land to 1,700) round the portal's outer outline
    outer, inner = door_outlines()
    first = body.count()
    lm.wall_with_opening(body, -FACADE_HW, FACADE_HW, FACADE_Y, -320.0, FACADE_TOP, outer, BARK, facing=-1)
    # the portal: a frame 160 proud of the facade (its outer 45 % a verdigris band, the rest pale alloy: one plane, two
    # textures side by side), outer sides and the reveal back 256 into the trunk, the door leaf at the back
    y_front = FACADE_Y - 160.0
    yb = y_front + 256.0
    mid = [(o[0] + 0.45 * (i[0] - o[0]), o[1] + 0.45 * (i[1] - o[1])) for o, i in zip(outer, inner)]
    for k in range(len(outer) - 1):
        for a, b, mat in ((outer, mid, BAND), (mid, inner, FRAME)):
            q = [(a[k][0], y_front, a[k][1]), (a[k + 1][0], y_front, a[k + 1][1]),
                 (b[k + 1][0], y_front, b[k + 1][1]), (b[k][0], y_front, b[k][1])]
            lm.split_quad(body, *q, mat, (0, -1, 0))
    for outline, mat, sign in ((outer, BAND, 1), (inner, FRAME, -1)):
        for (xa, za), (xb, zb) in zip(outline[:-1], outline[1:]):
            if abs(xa - xb) < 0.5 and abs(za - zb) < 0.5:
                continue
            nx, nz = (zb - za), -(xb - xa)
            if nx * (xa + xb) / 2 + nz * ((za + zb) / 2 + 47.0) < 0:     # away from the arch's middle at the floor
                nx, nz = -nx, -nz
            body.face([(xa, y_front, za), (xb, y_front, zb), (xb, yb, zb), (xa, yb, za)], mat,
                      out=(sign * nx, 0, sign * nz))
    lm.unjoin_halves(body, first, body.count())
    door.face([(x, yb - 4.0, z) for x, z in inner], DOOR, out=(0, -1, 0),
              uvs=[((x + 320.0) / 640.0, (z + 48.0) / 1428.0) for x, z in inner])
    return body, door


# ---------------------------------------------------------------------------------------------------- the roots
# (angle in degrees from east, counter-clockwise; length beyond the trunk; base thickness; bend in degrees)
ROOTS = [(-128, 1350, 900, -12), (-52, 1350, 900, 12), (-12, 1150, 820, 8), (32, 1300, 860, -6),
         (78, 1050, 780, 10), (120, 1250, 840, -8), (163, 1100, 800, 6), (204, 1300, 880, -10)]


def root(part, angle, length, thick0, bend):
    a0 = math.radians(angle)
    pts, th, wd = [], [], []
    steps = 5
    r_start = 700.0
    for s in range(steps + 1):
        t = s / steps
        r = r_start + (length + 1060.0 - r_start) * t
        a = a0 + math.radians(bend) * t * t
        x, y = r * math.cos(a), r * math.sin(a)
        thick = thick0 * (1.0 - 0.84 * t ** 0.7)
        width = thick0 * 1.05 * (1.0 - 0.8 * t ** 0.8)
        g = land(x, y)
        z = g + thick * 0.5 - thick * (0.42 + 0.35 * t) - 48.0 * t   # its back proud, its belly in the land
        if s == 0:
            z = max(z, 300.0)
        pts.append((x, y, z))
        th.append(thick)
        wd.append(width)
    # the plane of the root: upright, along its mean direction
    a = a0 + math.radians(bend) * 0.5
    normal = (-math.sin(a), math.cos(a), 0.0)
    lm.rib(part, pts, th, wd, normal, mat=MOSS)


def roots():
    p = lm.Part('roots')
    for spec in ROOTS:
        root(p, *spec)
    return p


# ---------------------------------------------------------------------------------------------------- the crown
LIMBS = [  # (angle, reach, top z, base z): limbs from the trunk's top into the leaf masses
    (10, 2700, 4900, 3500), (60, 3000, 5200, 3650), (110, 2600, 4800, 3450), (160, 3100, 5100, 3600),
    (205, 2800, 4950, 3500), (250, 2500, 4700, 3450), (300, 3000, 5000, 3600), (340, 2400, 5300, 3750)]


def limbs():
    p = lm.Part('limbs')
    for ang, reach, ztop, zb in LIMBS:
        a = math.radians(ang)
        base = (620 * math.cos(a), 620 * math.sin(a), zb)
        mid = (reach * 0.45 * math.cos(a), reach * 0.45 * math.sin(a), zb + (ztop - zb) * 0.75)
        tip = (reach * math.cos(a), reach * math.sin(a), ztop)
        lm.tusk2(p, base, mid, tip, 430.0, steps=4, mat=BARK, flat=0.85, end=210.0)   # boughs, not spikes (w2c)
    # the central leader up into the top mass
    lm.tusk2(p, (0, 0, 3700), (120, -80, 4700), (60, 40, 5600), 520.0, steps=3, mat=BARK, flat=0.9, end=140.0)
    return p


def mass(part, cx, cy, cz, rx, ry, up, down, seed, mat=LEAF, sides=10):
    """One leaf mass: an irregular ellipsoid, flatter below, as triangles (a ring of `sides` corners at three
    latitudes, fans to a top and a bottom point)."""
    rnd = random.Random(seed)
    rot = rnd.uniform(0, math.pi)
    lats = [(-0.6, down), (-0.05, down), (0.4, up), (0.78, up)]
    rings = []
    for lat, h in lats:
        f = math.cos(lat * math.pi / 2)
        z = cz + math.sin(lat * math.pi / 2) * h
        ring = []
        for i in range(sides):
            a = rot + 2 * math.pi * (i + 0.5 * (len(rings) % 2)) / sides
            j = 1.0 + rnd.uniform(-0.14, 0.14)
            ring.append((cx + rx * f * j * math.cos(a), cy + ry * f * j * math.sin(a), z + rnd.uniform(-0.06, 0.06) * h))
        rings.append(ring)
    centre = lm.Vector((cx, cy, cz))
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(sides):
            j = (i + 1) % sides
            for tri in ((r0[i], r0[j], r1[i]), (r0[j], r1[j], r1[i])):
                part.face(list(tri), mat, out=lm.centroid(tri) - centre)
    top = (cx + rnd.uniform(-0.1, 0.1) * rx, cy + rnd.uniform(-0.1, 0.1) * ry, cz + up * rnd.uniform(0.95, 1.05))
    bot = (cx, cy, cz - down * 0.85)
    for i in range(sides):
        j = (i + 1) % sides
        part.face([rings[-1][i], rings[-1][j], top], mat, out=lm.centroid([rings[-1][i], rings[-1][j], top]) - centre)
        part.face([rings[0][j], rings[0][i], bot], mat, out=lm.centroid([rings[0][j], rings[0][i], bot]) - centre)


def crown():
    a_part, b_part = lm.Part('leaves_a'), lm.Part('leaves_b')
    rnd = random.Random(7)
    masses = [(0.0, 0.0, 5300.0, 2400.0, 2300.0, 1100.0, 1050.0)]                  # the top, over the leader
    for k in range(7):                                                              # the middle ring
        a = math.radians(20 + k * 360 / 7 + rnd.uniform(-8, 8))
        r = 2450 + rnd.uniform(-200, 200)
        masses.append((r * math.cos(a), r * math.sin(a), 4900 + rnd.uniform(-150, 250), 1850 + rnd.uniform(-150, 200),
                       1750 + rnd.uniform(-150, 200), 1000.0, 900.0))
    for k in range(9):                                                              # the rim, lower and smaller
        a = math.radians(k * 40 + rnd.uniform(-10, 10))
        r = 3300 + rnd.uniform(-150, 150)
        masses.append((r * math.cos(a), r * math.sin(a), 4300 + rnd.uniform(-150, 150), 1250 + rnd.uniform(-100, 150),
                       1200 + rnd.uniform(-100, 150), 800.0, 750.0))
    for k, (x, y, z, rx, ry, up, down) in enumerate(masses):
        mass(a_part if k < 9 else b_part, x, y, z, rx, ry, up, down, seed=100 + k)
    return a_part, b_part


def main():
    body, door = trunk()
    lm.export(out('kr_first_tree_trunk'), [body, roots(), door])
    a, b = crown()
    lm.export(out('kr_first_tree_crown'), [limbs(), a, b])


main()
