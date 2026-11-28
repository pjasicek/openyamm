"""The crashed Hive-Ship, D13's mouth (maps/d13/PLAN.md "Outdoor entrance"; painting l09_crown_from_pass: the split
chitin hull in the crater, its spiny back, glowing cracks).

A burnt meteor-ship of chitin plates about 14 x 9 cells (7,168 long north-south, 4,608 wide), half sunk in the
crater floor, its torn bow at the south end with the door: a 512-wide membrane iris (hh_iris whole at x2, on the 256
grid of the bow's iron bulkhead) at the foot of the tear, a rubble of basalt either side of the way in (V-O's arrival 2 cells south stays clear). A crest of broken
chitin fins along the spine, bone spikes from the flanks, the Shell Crack's tear on the east flank.

Writes hive_ship.glb (hull, fins, spikes, rubble, door) and hive_ship_glow.glb (the reactor glow: the cracks, the
bow tear's lit membrane; V-W hides it on d13_cleared and the dark hull and flesh behind show). Origin: the door's
foot, middle; door facing -y (south), the hull running north (+y).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402
from mathutils import Vector  # noqa: E402

ZC = -500.0     # the hull's axis height: half sunk
# Sections along y: (y, rx, rz). The bow at y = 0 is broken off (a tear through the shell).
SECTIONS = [(0.0, 1800.0, 1900.0), (1024.0, 2150.0, 2400.0), (2304.0, 2304.0, 2700.0), (3584.0, 2304.0, 2750.0),
            (4864.0, 2200.0, 2600.0), (6144.0, 1700.0, 2000.0), (7168.0, 700.0, 900.0)]
A0, A1, NA = math.radians(-18), math.radians(198), 12


def ring(y, rx, rz, jag=0.0, seed=0):
    import random
    rnd = random.Random(seed)
    pts = []
    for i in range(NA + 1):
        a = A0 + (A1 - A0) * i / NA
        j = 1.0 + (rnd.uniform(-jag, jag) if 0 < i < NA else 0.0)
        pts.append(Vector((rx * j * math.cos(a), y, ZC + rz * j * math.sin(a))))
    return pts


def hull(p, glow):
    rings = [ring(y, rx, rz, 0.04 if 0 < k < len(SECTIONS) - 1 else 0.0, k) for k, (y, rx, rz) in
             enumerate(SECTIONS)]
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        y0, y1 = SECTIONS[k][0], SECTIONS[k + 1][0]
        for i in range(NA):
            quad = [r0[i], r0[i + 1], r1[i + 1], r1[i]]
            axis = Vector((0.0, (y0 + y1) / 2, ZC))
            c = vlm.centroid(quad)
            out = c - axis
            out.y = 0.0 if k < len(rings) - 2 else (c.y - y0) * 0.6
            vlm.split_quad(p, *quad, 'hh_chitpan', out)
    # The stern: a cone to a point.
    tip = Vector((0.0, SECTIONS[-1][0] + 900, ZC + 300))
    last = rings[-1]
    for i in range(NA):
        p.face([last[i], last[i + 1], tip], 'hh_chitpan', out=(0, 1, 0.3))
    # The Shell Crack on the east flank: a glowing jagged slit (glow) over the dark flesh hull band behind it.
    for k, (ya, yb, a) in enumerate(((2304.0, 3200.0, 0.55), (3400.0, 4300.0, 0.3), (4500.0, 5300.0, 0.75))):
        r = 2304.0 * 1.012
        za, zb = ZC + 2700 * math.sin(a) * 1.0, ZC + 2700 * math.sin(a + 0.22)
        xa, xb = r * math.cos(a), r * math.cos(a + 0.22)
        mid = (ya + yb) / 2
        glow.face([(xa, ya, za), (xb + 60, mid, zb), (xa, yb, za + 80), (xa - 40, mid, za - 90)], 'hh_lavacrt',
                  out=(1, 0, 0.6))
        glow.face([(-xa, ya + 300, za), (-xa + 40, mid + 300, za - 90), (-xa, yb + 300, za + 80),
                   (-xb - 60, mid + 300, zb)], 'hh_lavacrt', out=(-1, 0, 0.6))
    return rings


def bow(p, glow, door, rings):
    """The torn bow: the front ring's edge, a jagged opening, an iron bulkhead deep inside with the iris door."""
    front = rings[0]
    # The tear outline (jagged), inside the front section, from the ground up.
    tear = [(-900, 0), (-1000, 500), (-820, 880), (-640, 1240), (-380, 1360), (-160, 1180), (120, 1400), (520, 1250),
            (700, 950), (980, 700), (860, 300), (960, 0)]
    # Front cap: quads between the bow section (above the ground, right to left) and the tear outline resampled to
    # as many points (right to left), split on their shorter diagonal.
    # V-L2: the cap between the bow section and the tear is one polygon with the tear as its hole, tessellated
    # (V-L's quads between the rim and rays to the tear folded over each other: oymap's 3 pairs of faces in one
    # plane and 2 back to back). Coplanar triangles with one planar picture: the importer joins them.
    from mathutils.geometry import tessellate_polygon
    y0, rx, rz = SECTIONS[0]
    xg = rx * math.cos(math.asin(-ZC / rz))
    arc = [q for q in front if q.z > 1.0]
    # One simple outline (the tear's feet stand on the ground line, so it is no hole): along the ground from the
    # right foot of the section to the tear's right foot, up round the tear to its left foot, along the ground to the
    # section's left foot, then over the section's arc back.
    over = sorted(arc, key=lambda v: -math.atan2(v.z - ZC, v.x))          # left to right over the top
    # The tear's peak (1,400) touched the section's crown (ZC + rz = 1,400): keep the tear 160 under the shell.
    tear = [(x, min(z, ZC + rz * math.sqrt(max(0.0, 1 - (x / rx) ** 2)) - 160)) for x, z in tear]
    pts = ([Vector((xg, 0.0, 0.0))] + [Vector((x, 0.0, z)) for x, z in reversed(tear)]
           + [Vector((-xg, 0.0, 0.0))] + over)
    flat2 = [[Vector((v.x, v.z, 0.0)) for v in pts]]
    for tri in tessellate_polygon(flat2):
        p.face([pts[i] for i in tri], 'hh_chitpan', out=(0, -1, 0))
    # The tear's sides: broken shell thickness back 640 (chitin edges).
    vlm.sweep(p, tear, 0.0, 640.0, 'hh_chitgir', 0.0, 600.0, inward=True)   # u round the tear, 10 bands deep
    # Inside: an iron bulkhead (the Ancient-grown hull's inner skin) at y 640, 2,048 wide x 1,536, on the 256 grid,
    # with the iris door hole 512 x 512 in its middle; behind the hole the flesh membrane.
    vlm.wall_x(p, -1024, 1024, 640, -256, 1536, 'hh_wariron', facing=-1, holes=[(-256, -256, 256, 512)])
    vlm.picture(door, -256, 636, 0, 512, 512, 'hh_iris')
    # The reactor glow through the tear: lava-lit membrane strips on the bulkhead's top courses (glow mesh), over the
    # iron (which stays when the glow goes out).
    vlm.wall_x(glow, -768, 768, 632, 1024, 1536, 'hh_lavacrt', facing=-1)


def fins(p):
    # A crest of chitin fins along the spine, leaning aft, some broken (cut lower).
    import random
    rnd = random.Random(3)
    for k, y in enumerate(range(900, 6800, 560)):
        sec = max(s for s in SECTIONS if s[0] <= y)
        top = ZC + sec[2] - 40
        h = rnd.uniform(500, 1200) * (0.55 if k % 4 == 2 else 1.0)
        w = rnd.uniform(220, 360)
        vlm.pyramid(p, [(-90, y - w, top), (90, y - w, top), (90, y + w, top), (-90, y + w, top)],
                    (0, y + w * 0.9, top + h), 'hh_chitpan')
    # Rows of smaller plates down both shoulders.
    for s in (-1, 1):
        for y in range(1400, 6400, 700):
            a = math.radians(55)
            x, z = s * 2250 * math.cos(a), ZC + 2650 * math.sin(a)
            vlm.pyramid(p, [(x - s * 80, y - 220, z), (x + s * 60, y - 200, z - 120), (x + s * 60, y + 220, z - 120),
                            (x - s * 80, y + 220, z)], (x + s * 380, y + 260, z + 320), 'hh_chitpan')


def spikes(p):
    for s in (-1, 1):
        for y, a, L in ((1600, 20, 1500), (2900, 35, 1800), (4200, 15, 1600), (5400, 40, 1300)):
            ar = math.radians(a)
            bx, bz = s * 2200 * math.cos(ar), ZC + 2600 * math.sin(ar)
            vlm.tusk_t(p, (bx, y, bz), (bx + s * L * 0.6, y + 300, bz + L * 0.5), (bx + s * L * 0.8, y + 600, bz + L),
                      110, steps=5)


def prow(p):
    # The broken prow: torn shell plates jutting forward and up over the tear, and a keel spike low on one side, so
    # the bow reads as a ship's broken nose and not a dome.
    top = ZC + SECTIONS[0][2]
    vlm.pyramid(p, [(-520, 200, top - 160), (520, 200, top - 160), (0, 900, top + 120)], (-120, -1300, top + 700),
                'hh_chitpan')
    vlm.pyramid(p, [(300, 300, top - 500), (1100, 300, top - 700), (700, 1000, top - 300)], (1300, -700, top + 150),
                'hh_chitpan')
    vlm.pyramid(p, [(-1500, 400, 300), (-1100, 400, 900), (-1300, 1100, 500)], (-1900, -900, 1300), 'hh_chitpan')
    vlm.tusk_t(p, (1250, 300, 200), (1700, -500, 600), (1500, -1400, 1500), 120, steps=5)


def rubble(p):
    # A ramp of broken basalt and shell plates before the bow, 2 cells long.
    for k, (x, y, rx, ry, h) in enumerate(((-760, -420, 440, 320, 180), (700, -480, 420, 360, 220),
                                           (900, -160, 360, 280, 260), (-1100, -150, 420, 300, 240))):
        vlm.blob(p, x, y, -60, rx, ry, h, 'hh_basraw', sides=7, rings=2, seed=k)


def main():
    body = vlm.Part('ship_hull')
    glow = vlm.Part('ship_glow')
    door = vlm.Part('door')
    rings = hull(body, glow)
    front = vlm.Part('ship_bow')
    bow(front, glow, door, rings)
    crest = vlm.Part('ship_crest')
    fins(crest)
    spikes(crest)
    rubble(front)
    prow(crest)
    vlm.export(vlm.out('hive_ship.glb'), [body, front, crest, door])
    vlm.export(vlm.out('hive_ship_glow.glb'), [glow])


main()
