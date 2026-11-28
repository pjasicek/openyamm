"""The Hall of Sins temple exterior (target concept/kreegfall_art/landmarks_b/l07_hall_of_sins.png).

A cathedral-sized Kreegan temple on a basalt plinth: a steep chitin gable with a toothed pointed-arch jaw door at the
top of a stair, two great tusks arching over the gable, a horn-crowned spire behind it, long flesh-walled wings with
rib tusks rising over their chitin roofs, a horned corner spire at each end, and a causeway with tusk rails in front.
The door faces -Y (south). Origin: the door's foot (sill) is at (0, DOOR_Y, PLINTH); ground line z = 0.
Also writes hall_beam.glb: Ward I's red beam (its own structure, hidden once the Ward is broken).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import lm  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', 'out', 'hall_of_sins.glb'))
BEAM = os.path.abspath(os.path.join(HERE, '..', 'out', 'hall_beam.glb'))

SKIRT = 256.0
PLINTH = 384.0           # the plinth top, the door's sill
PX, PY0, PY1 = 3900.0, -1700.0, 1500.0   # plinth extent
GX, GY0, GY1 = 900.0, -1450.0, 600.0     # the gable block
EAVE, RIDGE = 1700.0, 2900.0             # gable block eaves and apex
WX, WY0, WY1 = 3500.0, -950.0, 1150.0    # wings (x from GX to WX)
WEAVE, WRIDGE = 1350.0, 2050.0
DOOR_W, DOOR_H = 448.0, 512.0
OPEN_HALF, OPEN_SPRING, OPEN_APEX = 330.0, PLINTH + 560.0, PLINTH + 980.0
RECESS = 256.0
# Lane ST (2026-11-27): K8's risers of 48 needed a jump. Twelve steps of 32 on 80 treads now, from the causeway (z 0)
# to the plinth top (the first block's tread level with the causeway, its riser reaching 32 below it), walked on an
# invisible ramp over them (lib/lm.py stair_ramp; lanes/ST.md).
STEPS, RISE, TREAD = 13, 32.0, 80.0


def plinth(p):
    # Lower skirt tier, wider; upper tier with the walk round the building.
    lm.box(p, -PX - 256, PY0 + 128, -SKIRT, PX + 256, PY1 + 256, 160, 'hh_basblk', top='hh_basraw')
    lm.box(p, -PX, PY0, 160, PX, PY1, PLINTH, 'hh_basblk', top='hh_chitfl')


def stair(p):
    y_front = PY0 - STEPS * TREAD
    lm.stairs(p, -480, 480, y_front, TREAD, -RISE, RISE, STEPS, 'hh_basblk', 'hh_basblk', direction=1)
    # The walking ramp over the flight: 3 over the second-last nosing, ending at the last (the top tread's front edge,
    # level with the plinth), starting 8 under the causeway.
    y_last = y_front + (STEPS - 1) * TREAD
    slope = (RISE - 3.0) / TREAD
    lm.stair_ramp(p, -480, 480, y_last - (PLINTH + 8.0) / slope, -8.0, y_last, PLINTH)
    # Side cheeks of the stair: chitin wedges.
    for s in (-1, 1):
        x0, x1 = s * 480, s * 600
        a, b = min(x0, x1), max(x0, x1)
        pts_top = [(a, y_front, 64), (b, y_front, 64), (b, PY0, PLINTH + 96), (a, PY0, PLINTH + 96)]
        p.face(pts_top, 'hh_chitgir', out=(0, -0.3, 1))
        p.face([(a, y_front, -SKIRT), (b, y_front, -SKIRT), (b, y_front, 64), (a, y_front, 64)], 'hh_chitpan',
               out=(0, -1, 0))
        for x, f in ((a, -1), (b, 1)):
            p.face([(x, y_front, -SKIRT), (x, PY0, -SKIRT), (x, PY0, PLINTH + 96), (x, y_front, 64)], 'hh_chitpan',
                   out=(f, 0, 0))


def gable_block(p):
    y0, y1 = GY0, GY1
    opening = lm.arch_points(0, PLINTH, OPEN_HALF, OPEN_SPRING, OPEN_APEX, steps=4, pointed=True)
    # Front face: the gable pentagon with the opening, as convex pieces (left, right, the head strips, the gable).
    lm.wall_with_opening(p, -GX, GX, y0, PLINTH, EAVE, opening, 'hh_chitpan', facing=-1, soffit_mat='hh_chitgir',
                         depth=RECESS)
    p.face([(-GX, y0, EAVE), (GX, y0, EAVE), (0, y0, RIDGE)], 'hh_chitpan', out=(0, -1, 0))
    # The alcove's back: flesh, with the door picture in front of it.
    yb = y0 + RECESS
    back = [(x, yb, z) for x, z in opening]
    p.face(back, 'hh_fleshwl', out=(0, -1, 0))
    # Sides and back of the block (the back is hidden by the spire base, still closed).
    for x, f in ((-GX, -1), (GX, 1)):
        p.face([(x, y0, PLINTH), (x, y1, PLINTH), (x, y1, EAVE), (x, y0, EAVE)], 'hh_chitpan', out=(f, 0, 0))
    p.face([(GX, y1, PLINTH), (-GX, y1, PLINTH), (-GX, y1, EAVE), (GX, y1, EAVE)], 'hh_chitpan', out=(0, 1, 0))
    p.face([(GX, y1, EAVE), (-GX, y1, EAVE), (0, y1, RIDGE)], 'hh_chitpan', out=(0, 1, 0))
    # Roof slopes (steep, chitin).
    for s in (-1, 1):
        p.face([(s * GX, y0, EAVE), (0, y0, RIDGE), (0, y1, RIDGE), (s * GX, y1, EAVE)], 'hh_chitpan',
               out=(s, 0, 0.7))
    # A girder band framing the gable's two rakes, standing proud of the face.
    for s in (-1, 1):
        a = (s * (GX + 60), y0 - 40, EAVE - 60)
        b = (s * 70, y0 - 40, RIDGE + 20)
        lm.rib(p, [a, b], [120, 120], [90, 90], (0, 1, 0), mat='hh_chitgir')
    # The jaw: a bone ring round the opening, standing proud of the gable (the paint-over's toothed arch).
    jaw = []
    for x, z in opening:
        dx, dz = x - 0.0, z - (PLINTH + 200)
        dd = math.hypot(dx, dz) or 1.0
        jaw.append((x + dx / dd * 95, y0 - 60, max(PLINTH - 10, z + dz / dd * 95)))
    lm.rib(p, jaw, [150] * len(jaw), [130] * len(jaw), (0, 1, 0), mat='hh_bone')
    # Teeth round the opening (bone points aimed into the arch).
    cx, cz = 0.0, (OPEN_SPRING + PLINTH) / 2
    ring = opening[1:-1]
    for i, (x, z) in enumerate(ring):
        if i % 1:
            continue
        dx, dz = cx - x, (OPEN_SPRING + 80) - z
        d = math.hypot(dx, dz)
        dx, dz = dx / d, dz / d
        base = [(x - dz * 85, y0 - 70, z + dx * 85), (x + dz * 85, y0 - 70, z - dx * 85), (x, y0 - 150, z)]
        lm.pyramid(p, base, (x + dx * 240, y0 - 100, z + dz * 240), 'hh_horn')
    # Two more teeth rising from the sill.
    for s in (-1, 1):
        x = s * (OPEN_HALF - 60)
        lm.pyramid(p, [(x - 50, y0 - 4, PLINTH), (x + 50, y0 - 4, PLINTH), (x, y0 - 80, PLINTH)],
                   (x - s * 30, y0 - 30, PLINTH + 200), 'hh_horn')


def door():
    d = lm.Part('door')
    yb = GY0 + RECESS - 4
    d.face([(-DOOR_W / 2, yb, PLINTH), (DOOR_W / 2, yb, PLINTH), (DOOR_W / 2, yb, PLINTH + DOOR_H),
            (-DOOR_W / 2, yb, PLINTH + DOOR_H)], 'hh_jawdoor', out=(0, -1, 0), uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    return d


def great_tusks(p):
    for s in (-1, 1):
        lm.tusk2(p, (s * 1250, GY0 - 120, PLINTH - 40), (s * 1500, GY0 - 260, RIDGE + 500),
                 (s * 380, GY0 - 200, RIDGE + 420), 210, steps=6, flat=0.85, mat='hh_bone')


def spire(p):
    cx, cy = 0.0, 250.0
    rings = [(EAVE - 200, 640), (2300, 560), (2300, 620), (3000, 470), (3000, 520), (3700, 340), (3700, 380),
             (4250, 230)]
    lm.loft(p, [lm.ngon(cx, cy, z, r, 8, math.pi / 8) for z, r in rings],
            ['hh_chitpan', 'hh_chitgir', 'hh_chitpan', 'hh_chitgir', 'hh_chitpan', 'hh_chitgir', 'hh_chitpan'])
    lm.pyramid(p, lm.ngon(cx, cy, 4250, 230, 8, math.pi / 8), (cx, cy, 5200), 'hh_chitpan')
    # Glowing slits on the spire's front facets.
    for z0, z1, r in ((2420, 2850, 548), (3120, 3550, 418)):
        y = cy - r * math.cos(math.pi / 8) - 6
        p.face([(-50, y, z0), (50, y, z0), (40, y + 8, z1), (-40, y + 8, z1)], 'hh_lavacrt', out=(0, -1, 0))
    # The crown: two great horns curling up and in.
    for s in (-1, 1):
        lm.tusk2(p, (s * 330, cy, 3900), (s * 1250, cy, 4500), (s * 700, cy, 5600), 150, steps=6, flat=0.8)


def wing(p, s):
    x0, x1 = s * GX, s * WX
    a, b = min(x0, x1), max(x0, x1)
    ym = (WY0 + WY1) / 2
    p.face([(a, WY0, PLINTH), (b, WY0, PLINTH), (b, WY0, WEAVE), (a, WY0, WEAVE)], 'hh_fleshwl', out=(0, -1, 0))
    p.face([(b, WY1, PLINTH), (a, WY1, PLINTH), (a, WY1, WEAVE), (b, WY1, WEAVE)], 'hh_fleshwl', out=(0, 1, 0))
    p.face([(a, WY0, WEAVE), (b, WY0, WEAVE), (b, ym, WRIDGE), (a, ym, WRIDGE)], 'hh_chitpan', out=(0, -1, 1))
    p.face([(a, ym, WRIDGE), (b, ym, WRIDGE), (b, WY1, WEAVE), (a, WY1, WEAVE)], 'hh_chitpan', out=(0, 1, 1))
    xe = x1
    p.face([(xe, WY0, PLINTH), (xe, WY1, PLINTH), (xe, WY1, WEAVE), (xe, ym, WRIDGE), (xe, WY0, WEAVE)],
           'hh_fleshwl', out=(s, 0, 0))
    # A chitin girder along the eave, in front of the flesh wall.
    lm.box(p, a, WY0 - 90, WEAVE - 120, b, WY0, WEAVE + 20, 'hh_chitgir', top='hh_chitgir', bottom='hh_chitgir')
    # Rib tusks: from the plinth in front, up the wall and back over the roof; and from the back over the ridge.
    n = 5
    for i in range(n):
        x = s * (GX + 330 + i * (WX - GX - 560) / (n - 1))
        lm.tusk2(p, (x, WY0 - 280, PLINTH - 20), (x, WY0 - 440, WRIDGE + 500), (x, ym + 150, WRIDGE + 520), 140,
                 steps=4, flat=0.9, mat='hh_bone')
    for i in range(n - 2):
        x = s * (GX + 520 + i * (WX - GX - 880) / (n - 3))
        lm.tusk2(p, (x, WY1 + 280, PLINTH - 20), (x, WY1 + 440, WRIDGE + 450), (x, ym - 100, WRIDGE + 420), 120,
                 steps=4, flat=0.9, mat='hh_bone')


def l_wing(p):
    """The L: a lower ribbed hall running north from the west wing's back (the dungeon's west wing, K3/K9)."""
    x0, x1, y0, y1 = -3300.0, -1500.0, WY1, WY1 + 3300.0
    xm = (x0 + x1) / 2
    eave, ridge = 1150.0, 1800.0
    lm.box(p, x0 - 200, PY1, -SKIRT, x1 + 200, y1 + 200, PLINTH, 'hh_basblk', top='hh_chitfl')
    p.face([(x0, y0, PLINTH), (x0, y1, PLINTH), (x0, y1, eave), (x0, y0, eave)], 'hh_fleshwl', out=(-1, 0, 0))
    p.face([(x1, y1, PLINTH), (x1, y0, PLINTH), (x1, y0, eave), (x1, y1, eave)], 'hh_fleshwl', out=(1, 0, 0))
    p.face([(x0, y0, eave), (x0, y1, eave), (xm, y1, ridge), (xm, y0, ridge)], 'hh_chitpan', out=(-1, 0, 1))
    p.face([(xm, y0, ridge), (xm, y1, ridge), (x1, y1, eave), (x1, y0, eave)], 'hh_chitpan', out=(1, 0, 1))
    p.face([(x1, y1, PLINTH), (x0, y1, PLINTH), (x0, y1, eave), (xm, y1, ridge), (x1, y1, eave)], 'hh_fleshwl',
           out=(0, 1, 0))
    for k in range(3):
        y = y0 + 800 + k * 1000
        spine = [(x0 - 150, y, PLINTH - 20), (x0 - 260, y, eave + 150), (xm, y, ridge + 260), (x1 + 260, y, eave + 150),
                 (x1 + 150, y, PLINTH - 20)]
        lm.rib(p, spine, [150] * 5, [130] * 5, (0, 1, 0), mat='hh_bone')


def corner_spire(p, s):
    cx, cy = s * (WX + 200), WY0 - 150
    rings = [(PLINTH - 40, 420), (1100, 380), (1100, 430), (1800, 320), (1800, 360), (2500, 220)]
    lm.loft(p, [lm.ngon(cx, cy, z, r, 6, math.pi / 6) for z, r in rings],
            ['hh_chitpan', 'hh_chitgir', 'hh_chitpan', 'hh_chitgir', 'hh_chitpan'])
    lm.pyramid(p, lm.ngon(cx, cy, 2500, 220, 6, math.pi / 6), (cx, cy, 3100), 'hh_chitpan')
    # A lava slit at the foot of each tier on the front.
    for z0, z1, r in ((520, 960, 400), (1240, 1660, 340)):
        y = cy - r * math.cos(math.pi / 6) - 6
        p.face([(cx - 45, y, z0), (cx + 45, y, z0), (cx + 35, y + 8, z1), (cx - 35, y + 8, z1)], 'hh_lavacrt',
               out=(0, -1, 0))
    for k in (-1, 1):
        lm.tusk2(p, (cx + k * 160, cy, 2350), (cx + k * 700, cy, 2700), (cx + k * 330, cy, 3500), 95, steps=5)


def causeway(c):
    # A deck from the stair's foot out over the moat line, with tusk rails.
    y_front = PY0 - STEPS * TREAD
    y_far = y_front - 1400
    lm.box(c, -448, y_far, -SKIRT, 448, y_front, 0, 'hh_basblk', top='hh_chitfl')
    for s in (-1, 1):
        for k in range(2):
            y = y_far + 300 + k * 700
            lm.tusk2(c, (s * 400, y, -20), (s * 560, y, 560), (s * 250, y + 120, 700), 60, steps=3)


def beam():
    b = lm.Part('beam')
    lm.frustum(b, 0, 0, 0, 4096, 96, 96, 8, 'hh_wardray', top='hh_wardray')
    lm.export(BEAM, [b])


def main():
    body = lm.Part('hall')
    plinth(body)
    stair(body)
    gable_block(body)
    great_tusks(body)
    spire(body)
    wings = []
    for s, name in ((-1, 'hall_wing_w'), (1, 'hall_wing_e')):
        w = lm.Part(name)
        wing(w, s)
        corner_spire(w, s)
        wings.append(w)
    lw = lm.Part('hall_lwing')
    l_wing(lw)
    cw = lm.Part('causeway')
    causeway(cw)
    lm.export(OUT, [body] + wings + [lw, cw, door()])
    beam()


main()
