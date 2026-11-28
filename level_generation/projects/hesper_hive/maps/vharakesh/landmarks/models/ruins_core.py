"""The Ruins of the Eaten (painting l05_ruins_approach, camera (62, 104) looking SE; H-68: a digested Ancient facility
in the Custodian's look). A broken wall of overgrown alloy panels with an open doorway in its middle (the ruins road runs through), five tall
chamfered alloy towers behind it with cold blue window bands, red flesh creeping up them, violet chitin spikes at
their feet.

Origin: the doorway's sill middle on V-O's ruins road, ground line z = 0, the wall's face looking -y (turn 130 points
it WNW toward the approach); the towers stand clear of the road beyond the doorway.
Tiling: wall runs and heights whole 256 tiles (hh_alovgwl), the doorway 1024 x 768 on the grid with
alloy trim (hh_alloytr, 256 x 64) as lintel and jambs; tower facets centred tiles with the window bands
(hh_alwin, 256 x 64) on whole 64 courses, all towers' bands at the same heights so they read as one facility.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402

SKIRT = 256.0
TH = 256.0
# Wall segments west to east: (x0, x1, height), broken tops stepping.
SEGMENTS = [(-1536, -512, 768), (-512, 512, 1280), (512, 1536, 768), (1536, 2560, 1024), (2560, 3584, 512)]
# Towers: (x, y, base side, height, rot offset) behind the wall.
TOWERS = [(-1536, 1536, 640, 4352, 0.15), (-1792, 3328, 640, 3328, 0.25), (1792, 1280, 768, 4864, -0.1),
          (2816, 2816, 640, 3072, 0.1), (3328, 1024, 768, 4608, 0.05)]   # V-L2: taller (l05), side = face width


def wall(p, door):
    for x0, x1, h in SEGMENTS:
        holes = [(-512, 0, 512, 768)] if x0 <= 0 < x1 else []
        # V-L2: clean alloy panels (the veined tile repeated as pink wallpaper); the veins are tendrils (wall_flesh).
        vlm.wall_x(p, x0, x1, 0, -SKIRT, h, 'hh_alloywl', facing=-1, holes=holes)
        vlm.wall_x(p, x0, x1, TH, -SKIRT, h, 'hh_alloywl', facing=1, holes=holes)
        vlm.flat(p, [(x0, 0), (x1, 0), (x1, TH), (x0, TH)], h, 'hh_alloyfl')
    # Step ends between segments (the higher side shows) and the run's two ends.
    edges = [SEGMENTS[0][0]] + [s[1] for s in SEGMENTS]
    for i, x in enumerate(edges):
        hl = SEGMENTS[i - 1][2] if i > 0 else 0
        hr = SEGMENTS[i][2] if i < len(SEGMENTS) else 0
        lo, hi = min(hl, hr), max(hl, hr)
        if hi <= lo:
            continue
        facing = -1 if hr > hl else 1
        vlm.wall_y(p, 0, TH, x, lo if lo > 0 else -SKIRT, hi, 'hh_alloywl', facing=facing)
    # The doorway: open (the ruins road runs through it), 1024 x 768 on the grid, a reveal of alloy trim and a
    # trim lintel band (one 64 course) proud of the wall over it.
    for x, f in ((-512, 1), (512, -1)):
        vlm.wall_y(p, 0, TH, x, 0, 768, 'hh_alloytr', facing=f)
    vlm.flat(p, [(-512, 0), (512, 0), (512, TH), (-512, TH)], 768, 'hh_alloytr', up=False)
    vlm.tiled_box(p, -768, -64, 768, 768, 0, 832, 'hh_alloytr')


def scaled(names, k):
    """Map these textures at k times their size for the faces made inside (V-L2: the towers' big plates)."""
    class _S:
        def __enter__(self):
            self.old = {n: vlm.SIZES[n] for n in names}
            for n in names:
                vlm.SIZES[n] = (self.old[n][0] * k, self.old[n][1] * k)

        def __exit__(self, *a):
            vlm.SIZES.update(self.old)
    return _S()


def tower(p, veins, x, y, side, height, rot, rnd):
    """V-L2 (l05): a tall four-sided Ancient tower tapering to a chisel top cut on a slant, in big clean alloy plates
    (hh_alloywl at 2x: the 256 veined tile read as pink wallpaper on V-L's cones), an overgrown band at its foot, two
    window bands; flesh tendrils climb its faces (the painting's red veins, as geometry) from chitin blades at its
    foot."""
    n = 4
    z1 = 1024.0
    z2 = z1 + 128
    z3 = round((height * 0.62) / 128) * 128
    z4 = z3 + 128
    ztop = height * 0.86
    top = side * 0.7
    levels = [(-SKIRT, side), (z1, side * 0.95), (z2, side * 0.94), (z3, side * 0.8), (z4, side * 0.79), (ztop, top)]
    mats = ['hh_alovgwl', 'hh_alwin', 'hh_alloywl', 'hh_alwin', 'hh_alloywl']
    a0 = math.pi / 4 + rot
    with scaled(['hh_alloywl', 'hh_alovgwl'], 2):
        rings = vlm.tapered_tower(p, x, y, levels, n, 'hh_alloywl', bands=mats, rot=a0)
        # The chisel top: a ridge across the top, one end higher (the painting's slanted blade tops).
        c = [vlm.V(q) for q in rings[-1]]
        up = vlm.V((0, 0, 1))
        A = (c[3] + c[0]) / 2 + up * side * 0.95
        B = (c[1] + c[2]) / 2 + up * side * 0.45
        mid = vlm.centroid(c)
        vlm.split_quad(p, c[0], c[1], B, A, 'hh_alloywl', (c[0] + c[1]) / 2 - mid + up * 50)
        vlm.split_quad(p, c[2], c[3], A, B, 'hh_alloywl', (c[2] + c[3]) / 2 - mid + up * 50)
        p.face([c[3], c[0], A], 'hh_alloywl', out=(c[3] + c[0]) / 2 - mid)
        p.face([c[1], c[2], B], 'hh_alloywl', out=(c[1] + c[2]) / 2 - mid)
    # Tendrils up the faces: each from the foot of a face, wandering up it, held just off the plates.
    base, top_r = rings[0], rings[-1]
    for i in range(n):
        j = (i + 1) % n
        for t in range(2):
            f = rnd.uniform(0.15, 0.85)
            climb = rnd.uniform(0.35, 0.85)
            pts, radii = [], []
            steps = 7
            for k in range(steps + 1):
                q = k / steps
                z = -120 + (ztop * climb + 120) * q
                # the face's line at this height between the base ring and the top ring
                w = max(0.0, min(1.0, (z + SKIRT) / (ztop + SKIRT)))
                pa = vlm.V(base[i]).lerp(vlm.V(top_r[i]), w)
                pb = vlm.V(base[j]).lerp(vlm.V(top_r[j]), w)
                ff = f + 0.12 * math.sin(q * 5 + i + t * 2)
                pt = pa.lerp(pb, max(0.08, min(0.92, ff)))
                nrm = vlm.V(((pa.x + pb.x) / 2 - x, (pa.y + pb.y) / 2 - y, 0)).normalized()
                pt.z = z
                pts.append(pt)
                radii.append(95 - 60 * q)
            # Flat cords pressed to the plates (flat 0.3 along the face's normal, a third sunk in it).
            nrm0 = vlm.V(((vlm.V(base[i]).x + vlm.V(base[j]).x) / 2 - x, (vlm.V(base[i]).y + vlm.V(base[j]).y) / 2 - y, 0)).normalized()
            pts = [q_ + nrm0 * 12 for q_ in pts]
            vlm.bone(veins, pts, radii, flat=0.3, mat='hh_fleshcm', root=0.0, normal=(nrm0.x, nrm0.y, 0.0), sides=5,
                     bend=35, max_seg=420, tip=False)
            # A branch off the tendril's lower half, across the face (every other tendril).
            if t:
                continue
            k0 = rnd.randint(2, 3)
            b0 = pts[k0]
            side_dir = (vlm.V(base[j]) - vlm.V(base[i])).normalized() * rnd.choice((-1, 1))
            nrm = vlm.V((b0.x - x, b0.y - y, 0)).normalized()
            b0 = b0 + side_dir * 90 + vlm.V((0, 0, 60)) + nrm * 6     # off the parent cord (no faces on its faces)
            bpts = [b0, b0 + side_dir * 220 + vlm.V((0, 0, 200)), b0 + side_dir * 420 + vlm.V((0, 0, 520))]
            vlm.bone(veins, bpts, [50, 40, 26], flat=0.3, mat='hh_fleshcm', root=0.0, sides=5, bend=35, max_seg=420,
                     normal=(nrm.x, nrm.y, 0.0), tip=False)
    # Chitin blades leaning out from the foot.
    for k in range(3):
        a = a0 + rnd.uniform(0, 2 * math.pi)
        # V-L2 r-c: kept within the tower's old footprint (the route walks round tower 1: r-b's blades blocked it).
        bx, by = x + side * 0.5 * math.cos(a), y + side * 0.5 * math.sin(a)
        ox, oy = math.cos(a), math.sin(a)
        hgt = rnd.uniform(700, 1300)
        vlm.pyramid(veins, [(bx - 140 * oy, by + 140 * ox, -SKIRT), (bx + 140 * oy, by - 140 * ox, -SKIRT),
                            (bx - 120 * ox, by - 120 * oy, -SKIRT)],
                    (bx + ox * 160, by + oy * 160, hgt), 'hh_glascl')


def flesh(p, x, y, side, rnd):
    """Kept for the wall: a low root mass where the wall meets the ground (V-L2: no domes, they read as pink arches)."""
    return


def wall_flesh(p, rnd):
    # V-L2: tendrils over the wall's face and top instead of V-L's flesh domes (pink arches from l05's camera), and
    # chitin blades at its foot.
    for x in (-1280, 1024, 2304, 3200):
        pts = [(x - 300, -40, -100), (x - 120, -40, 300), (x + 80, -40, 560), (x + 200, 40, 760), (x + 340, 160, 820)]
        top = max(h for x0, x1, h in SEGMENTS if x0 <= x < x1)
        pts = [(px, py, min(pz, top - 40) if py < 0 else top + 30) for px, py, pz in pts]
        vlm.bone(p, pts, [70, 60, 48, 36, 0], flat=0.45, mat='hh_fleshcm', root=0.0, sides=5, bend=35, max_seg=420)
        vlm.pyramid(p, [(x - 180, -40, -SKIRT), (x + 180, -40, -SKIRT), (x, -260, -SKIRT)], (x + 60, -420, 700),
                    'hh_glascl')


def dome(p):
    # The facility's core (l05: the great stepped cone behind the towers, a ring of blue windows at its top), west of
    # the road beyond the doorway. 12-sided tiers of alloy plates (facets 512 at the foot), each stepping in.
    cx, cy = -896.0, 3328.0
    with scaled(['hh_alloywl', 'hh_alovgwl'], 2):
        levels = [(-SKIRT, 512.0), (1024, 500.0), (1088, 448.0), (2048, 430.0), (2112, 384.0), (3072, 360.0),
                  (3200, 352.0), (3328, 340.0)]
        bands = ['hh_alovgwl', 'hh_alloywl', 'hh_alloywl', 'hh_alloywl', 'hh_alloywl', 'hh_alwin', 'hh_alloywl']
        rings = vlm.tapered_tower(p, cx, cy, levels, 12, 'hh_alloywl', bands=bands)
        top = rings[-1]
        z = top[0][2]
        r1 = [(cx + (x - cx) * 0.6, cy + (y - cy) * 0.6, z + 256) for x, y, _ in top]
        vlm.loft(p, [top, r1], 'hh_alloywl', cap_top='hh_alloyfl')


def main():
    rnd = random.Random(5)
    body = vlm.Part('ruins_wall')
    wall(body, None)
    growth = vlm.Part('ruins_growth')
    wall_flesh(growth, rnd)
    growth2 = vlm.Part('ruins_growth_b')
    parts = [body, growth, growth2]
    for i, (x, y, side, h, rot) in enumerate(TOWERS):
        t = vlm.Part(f'ruins_tower_{i + 1}')
        tower(t, growth if i < 3 else growth2, x, y, side, h, rot, rnd)
        parts.append(t)
    core = vlm.Part('ruins_dome')
    dome(core)
    parts.append(core)
    vlm.export(vlm.out('ruins_core.glb'), parts)


main()
