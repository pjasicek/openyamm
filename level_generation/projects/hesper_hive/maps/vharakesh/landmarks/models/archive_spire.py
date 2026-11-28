"""The Archive spire (painting l06_archive_spire, camera (84, 116) on the plaza looking SE): the tallest Ancient tower,
half swallowed. A round (12-sided) tapered alloy tower in banded panels with blue lamp bands, its west half under a
draped mass of red flesh wrapped by great bone ribs and violet chitin plates, a round vault door (the Ancient
pressure hatch, hh_hatch at x2) at its foot facing the plaza.

Origin: the vault door's sill middle, ground line z = 0, door facing -y (turn 135 points it NW). The tower's axis
stands RAD behind the door. Tiling: the bottom drum is upright (facets 512 = 2 tiles, the door facet's tiles centred
on the door so its jambs fall on tile edges); the lamp bands (hh_alwin, 512 x 128 since V-O2 r7) at whole 128 courses; facets above
taper with centred tiles, courses level all round.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402

SKIRT = 256.0
N = 12
SIDE0 = 512.0
APO = SIDE0 / (2 * math.tan(math.pi / N))   # facet middle distance from the axis
CY = APO + 8                                  # the axis, behind the door facet
ROT = -math.pi / 2 - math.pi / N               # a facet's middle at -y


def tower(p):
    # (z, facet side): drum to 1536, then tapering with lamp bands every 768.
    levels = [(-SKIRT, SIDE0), (1536, SIDE0)]
    mats = ['hh_alloywl']
    z, s = 1536.0, SIDE0
    while z < 5632:
        levels.append((z + 128, s - 6))     # V-O2 r7: lamp bands on whole 128 courses (hh_alwin 512 x 128)
        mats.append('hh_alwin')
        z, s = z + 128 + 640, s - 6 - 40
        levels.append((z, s))
        mats.append('hh_alloywl')
    rings = vlm.tapered_tower(p, 0, CY, levels, N, 'hh_alloywl', bands=mats, rot=ROT)
    # Crown: a stepped lip and a low cap.
    top = rings[-1]
    zt = top[0][2]
    vlm.loft(p, [top, [(x * 1.06, CY + (y - CY) * 1.06, zt) for x, y, _ in top],
                 [(x * 1.06, CY + (y - CY) * 1.06, zt + 64) for x, y, _ in top]], ['hh_alloytr', 'hh_alloytr'])
    lip = [(x * 1.06, CY + (y - CY) * 1.06, zt + 64) for x, y, _ in top]   # V-O2 r7: a light-strip trim (was hh_alwin)
    vlm.pyramid(p, lip, (0, CY, zt + 512), 'hh_alloywl')
    return rings


def door(d, p):
    # The vault door, picture x2, its frame a ring of trim on the drum (the hatch is round in its picture).
    y = CY - APO - 4
    vlm.picture(d, -256, y, 0, 512, 512, 'hh_vault')    # V-O2 r8: the painting's round vault door (was hh_hatch)
    vlm.tiled_box(p, -320, y - 64, 512, 320, y + 4, 576, 'hh_alloytr')


def swallow(p, rnd):
    """The flesh mass over the west half (the door's left as seen from the plaza): a bulging shell up to 650 out
    from the facets, ragged at its edges, from the ground to about 4,800; three great horn ribs sweep up across it
    from the ground at the front, and chitin plates stand out of it."""
    R0 = APO / math.cos(math.pi / N)
    rings = []
    zs = [-SKIRT, 500, 1300, 2100, 2900, 3700, 4400, 4900]
    for k, z in enumerate(zs):
        t = k / (len(zs) - 1)
        taper = 1.0 - 0.05 * max(0.0, (z - 1536) / 768)
        bulge = 180 + 470 * math.sin(math.pi * min(1.0, t * 1.15))
        a0, a1 = math.radians(98 + 5 * k), math.radians(262 - 7 * k)
        ring = []
        for i in range(9):
            a = a0 + (a1 - a0) * i / 8
            edge = math.sin(math.pi * i / 8)          # thin at the shell's two edges, full in the middle
            rr = R0 * taper + 60 + bulge * edge * (1.0 + rnd.uniform(-0.12, 0.12))
            ring.append((rr * math.cos(a), CY + rr * math.sin(a), z + rnd.uniform(-90, 90)))
        rings.append(ring)
    vlm.loft(p, rings, 'hh_fleshwl', closed=False, axis_out=True)
    vlm.pyramid(p, rings[-1], (0, CY + 60, zs[-1] + 500), 'hh_fleshwl')
    return R0


def ribs(p, R0):
    # Three great horn ribs: from the ground at the west-front, sweeping up and back across the flesh, standing out.
    for k, (a0, z1, a1, out) in enumerate(((205, 4300, 120, 820), (225, 3300, 140, 760), (245, 2300, 160, 700))):
        a0r, a1r = math.radians(a0), math.radians(a1)
        base = ((R0 + 500) * math.cos(a0r), CY + (R0 + 500) * math.sin(a0r), -120)
        am = math.radians((a0 + a1) / 2)
        mid = ((R0 + out) * math.cos(am), CY + (R0 + out) * math.sin(am), z1 * 0.55)
        tip = ((R0 + 250) * math.cos(a1r) * 1.05, CY + (R0 + 250) * math.sin(a1r), z1)
        vlm.tusk_t(p, base, mid, tip, 240 - 30 * k, steps=7, mat='hh_horn', flat=0.7)


def plates(p, R0, rnd):
    """V-L2 (l06): layered curved chitin plates climbing the tower over the flesh, like overlapping talons: each a
    thin tapering curved blade (vlm.bone flattened against the tower) growing from the flesh and curling out and up,
    in staggered rows from the foot to about 4,600 over the west half; V-L's flat pyramids read as one slab."""
    rows = [(-60, 6, 0.0), (650, 5, 0.5), (1350, 5, 0.0), (2050, 5, 0.5), (2750, 4, 0.0), (3450, 4, 0.5),
            (4100, 3, 0.0)]
    for k, (z0, count, stagger) in enumerate(rows):
        t = max(0.0, z0) / 4900
        for i in range(count):
            a = math.radians(160 + (100 - 8 * k) * (i + stagger + rnd.uniform(-0.15, 0.15)) / count + 4 * k)
            rr = R0 * (1.0 - 0.05 * max(0.0, (z0 - 1536) / 768)) + 60 \
                + (180 + 470 * math.sin(math.pi * min(1.0, t * 1.15))) * 0.55
            ox, oy = math.cos(a), math.sin(a)
            tx, ty = -oy, ox
            L = rnd.uniform(1400, 1900) * (1.0 - 0.06 * k)
            lean = rnd.choice((-1, 1)) * rnd.uniform(0.1, 0.3)
            pts = [(rr * ox, CY + rr * oy, z0),
                   ((rr + 120) * ox + tx * L * lean * 0.3, CY + (rr + 120) * oy + ty * L * lean * 0.3, z0 + L * 0.45),
                   ((rr + 330) * ox + tx * L * lean * 0.6, CY + (rr + 330) * oy + ty * L * lean * 0.6, z0 + L * 0.8),
                   ((rr + 620) * ox + tx * L * lean, CY + (rr + 620) * oy + ty * L * lean, z0 + L)]
            w = rnd.uniform(380, 470) * (1.0 - 0.05 * k)
            vlm.bone(p, pts, [w, w * 0.8, w * 0.45, 0], flat=0.2, mat='hh_glascl', root=0.0, sides=6,
                     normal=(ox, oy, 0.0), bend=30, max_seg=500)


def main():
    rnd = random.Random(3)
    body = vlm.Part('archive_tower')
    tower(body)
    d = vlm.Part('door')
    door(d, body)
    drape = vlm.Part('archive_flesh')
    R0 = swallow(drape, rnd)
    plaza = vlm.Part('archive_plaza')
    # The plaza before the door: overgrown alloy deck 2048 x 1536 (8 x 6 tiles) laid flush on the land (8 up).
    x0, x1, y0, y1 = -1024, 1024, CY - APO - 1536, CY - APO
    vlm.flat(plaza, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 8, 'hh_alovgfl', origin=(x0, y0))
    bones = vlm.Part('archive_ribs')
    ribs(bones, R0)
    talons = vlm.Part('archive_plates')
    plates(talons, R0, rnd)
    vlm.export(vlm.out('archive_spire.glb'), [body, drape, bones, talons, plaza, d])


main()
