"""Ashgate, the Kreegan war camp (targets concept/kreegfall_art/landmarks_a/l03_ashgate_square.png and
concept/two_maps/art/war_camp.png). Writes several GLBs, each its own structure so each stands on its own ground:

- ashgate_wall_1..4: the curved palisade, a low chitin wall with tall horns leaning out, round the camp on an ellipse
  (camp-local: x east, y north, centre (76, 94) of the Kreegfall grid); gaps for the west gatehouse and the north lane.
- ashgate_gatehouse: two tapering flesh towers banded with chitin, a toothed jaw beam over the open passage and two
  great tusks arching over it (passage along Y, outside toward -Y; turned to face the mesa road in the map).
- ashgate_kennel: the kennel hive (D02): a long ribbed flesh hall under bone hoops, a rounded back, the jaw portal in
  front (door faces -Y).
- ashgate_furnace: the furnace mouth (D01) at the crucible chimney's foot: an iron-and-chitin portal with a grate
  door, horns over it (door faces -Y; its back stands against the chimney).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import lm  # noqa: E402

OUTDIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))

# Kreegfall gen.py: CAMP_A 12, CAMP_B 11.2 cells, a superellipse of power 3 (camp_point), y north here.
RX, RY = 12.0 * 512, 11.2 * 512
WALL_H, WALL_T, SKIRT = 448.0, 200.0, 256.0
GATE_ANGLE = math.radians(180.0)
GATE_HALF = 0.215
NORTH_ANGLE = math.radians(90.0)
NORTH_HALF = 0.13
ARCS = [(NORTH_ANGLE + NORTH_HALF, GATE_ANGLE - GATE_HALF),
        (GATE_ANGLE + GATE_HALF, math.radians(282)),
        (math.radians(282), math.radians(360)),
        (math.radians(360), NORTH_ANGLE + 2 * math.pi - NORTH_HALF)]


def ell(a, grow=0.0):
    c, s = math.cos(a), math.sin(a)
    r = 1.0 / ((abs(c) / RX) ** 3 + (abs(s) / RY) ** 3) ** (1 / 3)
    return ((r + grow) * c, (r + grow) * s)


def wall_arc(p, a0, a1, index):
    n = max(2, int(abs(a1 - a0) * RX / 900) + 1)
    angles = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
    outer = [ell(a, WALL_T / 2) for a in angles]
    inner = [ell(a, -WALL_T / 2) for a in angles]
    z0, z1 = -SKIRT, WALL_H
    for k in range(n):
        (ox0, oy0), (ox1, oy1) = outer[k], outer[k + 1]
        (ix0, iy0), (ix1, iy1) = inner[k], inner[k + 1]
        mx, my = (ox0 + ox1) / 2, (oy0 + oy1) / 2
        p.face([(ox0, oy0, z0), (ox1, oy1, z0), (ox1, oy1, z1), (ox0, oy0, z1)], 'hh_chitpan', out=(mx, my, 0))
        p.face([(ix0, iy0, z0), (ix1, iy1, z0), (ix1, iy1, z1), (ix0, iy0, z1)], 'hh_chitpan', out=(-mx, -my, 0))
        p.face([(ox0, oy0, z1), (ox1, oy1, z1), (ix1, iy1, z1), (ix0, iy0, z1)], 'hh_chitgir', out=(0, 0, 1))
        # A chitin plate tooth on the wall top, leaning out.
        a = (angles[k] + angles[k + 1]) / 2
        c = ell(a)
        ox, oy = math.cos(a), math.sin(a)
        tx, ty = -oy, ox
        base = [(c[0] - tx * 120, c[1] - ty * 120, z1), (c[0] + tx * 120, c[1] + ty * 120, z1),
                (c[0] - ox * 80, c[1] - oy * 80, z1)]
        lm.pyramid(p, base, (c[0] + ox * 90, c[1] + oy * 90, z1 + 260), 'hh_chitpan')
    # End caps.
    for k, sgn in ((0, -1), (n, 1)):
        (ox, oy), (ix, iy) = outer[k], inner[k]
        a = angles[k]
        tx, ty = -math.sin(a) * sgn * (1 if a1 > a0 else -1), math.cos(a) * sgn * (1 if a1 > a0 else -1)
        p.face([(ox, oy, z0), (ix, iy, z0), (ix, iy, z1), (ox, oy, z1)], 'hh_chitpan', out=(tx, ty, 0))
    # Horns outside the wall at every other post, leaning out and curling up.
    horns = lm.Part(f'ashgate_wall_{index}_horns')
    for k in range(1, n, 2) if n > 2 else range(1, n):
        a = angles[k]
        ox, oy = math.cos(a), math.sin(a)
        b = ell(a, WALL_T / 2 + 170)
        h = 1150 + 180 * ((k * 7) % 3)
        lm.tusk2(horns, (b[0], b[1], -40), (b[0] + ox * 520, b[1] + oy * 520, h * 0.62),
                 (b[0] + ox * 140, b[1] + oy * 140, h), 95, steps=4)
    return horns


def palisade():
    for i, (a0, a1) in enumerate(ARCS, 1):
        p = lm.Part(f'ashgate_wall_{i}')
        horns = wall_arc(p, a0, a1, i)
        lm.export(os.path.join(OUTDIR, f'ashgate_wall_{i}.glb'), [p, horns])


def gatehouse():
    p = lm.Part('gatehouse')
    half = 448.0
    for s in (-1, 1):
        cx = s * (half + 400)
        rings = [(-SKIRT, 470), (520, 400), (520, 440), (1060, 330), (1060, 370), (1500, 250)]
        lm.loft(p, [lm.ngon(cx, 0, z, r, 4, math.pi / 4) for z, r in rings],
                ['hh_fleshwl', 'hh_chitgir', 'hh_fleshwl', 'hh_chitgir', 'hh_fleshwl'])
        lm.pyramid(p, lm.ngon(cx, 0, 1500, 250, 4, math.pi / 4), (cx, 0, 2050), 'hh_chitpan')
        # Diamond chitin plates on the outward face of each tier (the Kreegan wall plating).
        for z0, r in ((120, 455), (640, 390)):
            y = -r * math.cos(math.pi / 4) - 30
            lm.pyramid(p, [(cx - 130, y + 20, z0 + 180), (cx, y + 20, z0), (cx + 130, y + 20, z0 + 180),
                           (cx, y + 20, z0 + 360)], (cx, y - 90, z0 + 180), 'hh_chitpan')
        # Crown horns.
        for k in (-1, 1):
            lm.tusk2(p, (cx + k * 140, 0, 1420), (cx + k * 560, 0, 1700), (cx + k * 260, 0, 2350), 70, steps=4)
    # The jaw over the passage: a pointed bone arch from tower to tower with teeth hanging from it.
    spine = [(-half - 80, 0, 760), (-half * 0.62, 0, 1130), (0, 0, 1380), (half * 0.62, 0, 1130), (half + 80, 0, 760)]
    lm.rib(p, spine, [200, 190, 180, 190, 200], [240, 230, 220, 230, 240], (0, 1, 0), mat='hh_bone')
    for k, (x, z) in enumerate(((-half * 0.62, 1030), (-half * 0.3, 1200), (half * 0.3, 1200), (half * 0.62, 1030))):
        lm.pyramid(p, [(x - 70, -100, z), (x + 70, -100, z), (x, 90, z)], (x * 0.9, -20, z - 260 - 50 * (k % 2)),
                   'hh_horn')
    # Two great tusks from the ground outside the towers, arching over the passage.
    horns = lm.Part('gatehouse_tusks')
    for s in (-1, 1):
        lm.tusk2(horns, (s * (half + 420), -620, -40), (s * (half + 650), -800, 2100), (s * 120, -560, 2050), 150,
                 steps=6)
    lm.export(os.path.join(OUTDIR, 'ashgate_gatehouse.glb'), [p, horns])


def kennel():
    p = lm.Part('kennel')
    door = lm.Part('door')
    L0, L1 = -1300.0, 1300.0
    W, H = 820.0, 940.0
    prof = [(-W, 0), (-W * 0.92, H * 0.55), (-W * 0.5, H), (W * 0.5, H), (W * 0.92, H * 0.55), (W, 0)]
    # Hull of flesh along Y (open at the ground).
    for k in range(len(prof) - 1):
        (xa, za), (xb, zb) = prof[k], prof[k + 1]
        nx, nz = (xa + xb) / 2, (za + zb) / 2 + 1
        p.face([(xa, L0, za), (xb, L0, zb), (xb, L1, zb), (xa, L1, za)], 'hh_fleshwl', out=(nx, 0, nz))
    # Rounded back: the profile converging to a point.
    back = [(x * 0.55, L1 + 700, z * 0.62) for x, z in prof]
    tip = (0, L1 + 1050, 0)
    for k in range(len(prof) - 1):
        a, b = (prof[k][0], L1, prof[k][1]), (prof[k + 1][0], L1, prof[k + 1][1])
        c, d = back[k + 1], back[k]
        mid = ((a[0] + b[0]) / 2, L1 + 300, (a[2] + b[2]) / 2 + 1)
        lm.split_quad(p, a, b, c, d, 'hh_fleshwl', (mid[0], 1, mid[2] * 0.5))
        p.face([d, c, tip], 'hh_fleshwl', out=(mid[0], 1.5, mid[2]))
    # The front gable (flesh), with the jaw portal standing in front of it.
    p.face([(x, L0, z) for x, z in prof], 'hh_fleshcm', out=(0, -1, 0))
    outer = lm.arch_points(0, 0, 470, 430, 900, steps=3, pointed=True)
    inner = lm.arch_points(0, 0, 300, 380, 660, steps=3, pointed=True)
    lm.portal(p, 0, L0 - 252, 0, outer, inner, 248, frame='hh_chitpan', reveal='hh_chitgir', back=None,
              door=door, door_mat='hh_jawdoor', door_size=(320, 360))
    lm.teeth_round(p, inner, 0, 300, L0 - 254, size=55, length=190, mat='hh_horn')
    # Bone hoops over the hall.
    # Close-set, as the paint-over (concept/kennel_hive): ten hoops.
    # Hoops standing well proud of the skin (220 deep), so they read in depth and cast shadow.
    for k in range(9):
        y = L0 + 160 + k * (L1 - L0 - 320) / 8
        spine = [(x * 1.13, y, z * 1.12 if z > 0 else -30) for x, z in prof]
        lm.rib(p, spine, [220] * len(spine), [150] * len(spine), (0, 1, 0), mat='hh_bone')
    # Chitin plates along the ridge.
    for k in range(6):
        y = L0 + 400 + k * 380
        lm.pyramid(p, [(-260, y - 150, H + 20), (260, y - 150, H + 20), (0, y + 170, H + 20)], (0, y, H + 230),
                   'hh_chitpan')
    lm.export(os.path.join(OUTDIR, 'ashgate_kennel.glb'), [p, door])


def furnace():
    """Kept small so the crucible chimney (about 1,050 high) stays the landmark over it."""
    p = lm.Part('furnace')
    door = lm.Part('door')
    # The opening is 256 x 256 to its spring so the grate shows whole repeats (H-97: 2 x 2 of the 128 hh_grate, was
    # 320 x 270 = 2.5 x 2.1; the jambs' wariron is one whole course high with it).
    outer = lm.arch_points(0, 0, 300, 300, 580, steps=3, pointed=True)
    inner = lm.arch_points(0, 0, 128, 256, 384, steps=3, pointed=True)
    yb = lm.portal(p, 0, -340, 0, outer, inner, 340, frame='hh_bone', reveal='hh_wariron', back=None,
                   side='hh_fleshwl')
    # The grate door (a tiled face) fills the opening up to its spring, laid from its own corner.
    door.face([(-128, yb - 4, 0), (128, yb - 4, 0), (128, yb - 4, 256), (-128, yb - 4, 256)], 'hh_grate',
              out=(0, -1, 0), uvs=[(0, 0), (2, 0), (2, 2), (0, 2)])
    # A gabled chitin hood over the portal (its ridge front to back) and two horns from its shoulders.
    ridge, eave = 780.0, 540.0
    for sx in (-1, 1):
        p.face([(sx * 360, -380, eave), (sx * 360, 20, eave), (0, 20, ridge), (0, -380, ridge)], 'hh_chitpan',
               out=(sx, 0, 1))
    for y, f in ((-380, -1), (20, 1)):
        p.face([(-360, y, eave), (360, y, eave), (0, y, ridge)], 'hh_chitpan', out=(0, f, 0))
    p.face([(-360, -380, eave), (360, -380, eave), (360, 20, eave), (-360, 20, eave)], 'hh_chitgir', out=(0, 0, -1))
    for sx in (-1, 1):
        lm.tusk2(p, (sx * 300, -320, 470), (sx * 700, -390, 820), (sx * 380, -350, 1200), 60, steps=4)
    # The iron housing behind the door, running back into the chimney's foot.
    lm.prism(p, [(-300, 0), (300, 0), (250, 420), (-250, 420)], -64, 540, 'hh_wariron', top='hh_chitpan')
    # A sill of lava crust before the door.
    lm.box(p, -300, -540, -64, 300, -340, 16, 'hh_wariron', top='hh_lavacrt')
    lm.export(os.path.join(OUTDIR, 'ashgate_furnace.glb'), [p, door])


palisade()
gatehouse()
kennel()
furnace()
