"""The Hellwyrm Roost's mouth, D09 (painting l04_wyrm_cliffs, camera (50, 44) looking at (44, 32); maps/d09/PLAN.md
"Outdoor entrance": a cave mouth in the Wyrm cliffs' black glass, opening about 1,024 x 640, surround 2 x 2 cells).

A rock surround of basalt courses (hh_basblk) with glass crags on its shoulders, a deep cave throat glowing at its back
(the back face is the door into hh_d09.blv), three great bone rib arches framing the mouth, a violet chitin crest of
plates over them. Origin: the mouth's sill middle, ground line z = 0, mouth facing -y.
Tiling: the surround's courses run whole (2048 x 1280, opening 1024 wide x 768 high at the jambs, on the 256 grid);
the throat's reveal swept round the arch, 1024 deep.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402

SKIRT = 256.0
HW = 1024.0       # surround half width
TOP = 1280.0      # surround height
OW = 512.0        # opening half width
SPRING, APEX = 512.0, 896.0
DEPTH = 1024.0


def surround(p, door):
    outline = vlm.arch_points(0, 0, OW, SPRING, APEX, steps=6, pointed=False)
    # Front face of rock with the round-headed opening (pieces convex), courses world-anchored.
    vlm.wall_with_opening(p, -HW, HW, 0, -SKIRT, TOP, outline, 'hh_basblk')
    # The throat: reveal swept round the arch, the glowing back is the door.
    # The throat's front half in basalt courses, its back half glowing crust (the painting's lit throat): the join
    # is a structural line (the depth 512 ring), both halves swept with the same u round the arch.
    vlm.sweep(p, outline, 0, DEPTH / 2, 'hh_basblk', 0, -1, inward=True)
    vlm.sweep(p, outline, DEPTH / 2, DEPTH, 'hh_lavacrt', 0, -1, inward=True)
    # A horn rib ring at the join hides it.
    ring = [(x * 0.97, z * 0.97) for x, z in outline]
    vlm.sweep(p, ring, DEPTH / 2 - 48, DEPTH / 2 + 48, 'hh_horn', 0, -1, inward=True)
    door.face([(x, DEPTH, z) for x, z in outline], 'hh_molten', out=(0, -1, 0))   # V-O2 r9: l04's glowing throat (was hh_lavacrt)
    # Sides and top of the block (back into the cliff).
    vlm.wall_y(p, 0, DEPTH + 256, -HW, -SKIRT, TOP, 'hh_basblk', facing=-1)
    vlm.wall_y(p, 0, DEPTH + 256, HW, -SKIRT, TOP, 'hh_basblk', facing=1)
    vlm.flat(p, [(-HW, 0), (HW, 0), (HW, DEPTH + 256), (-HW, DEPTH + 256)], TOP, 'hh_basblk', origin=(-HW, 0))


def crags(p):
    rnd = random.Random(7)
    for side in (-1, 1):
        for k in range(3):
            cx = side * (HW + 200 + k * 380)
            cy = 300 + k * 260
            h = 2100 - k * 380 + rnd.uniform(-120, 120)
            # V-L2: jagged eroded crags with lava-lit feet (vlm.crag), as the Gap mouth's.
            vlm.crag(p, cx, cy, h, 380, rnd, sides=6, lean=(side * 0.04, 0.0), z0=-SKIRT, cracks=1,
                     peaks=rnd.choice((1, 2)))
    # Rock over the block, stepping back toward the cliff.
    for k, (z0, z1, y0) in enumerate(((TOP, TOP + 256, 256), (TOP + 256, TOP + 512, 768))):
        x = HW - 256 * (k + 1)
        vlm.tiled_box(p, -x, y0, z0, x, DEPTH + 256, z1, 'hh_basblk', top='hh_glascl')


def ribs(p):
    # V-L2 (l04): two massive curved horns rise from the sill's ends and hook in over the mouth like mandibles, their
    # tips under the chitin crest; a lighter pair inside them; fangs hanging from the inner pair's heads.
    for k, (foot, out_, apex, y, r0) in enumerate(((OW + 420, 560, APEX + 760, -360, 230),
                                                   (OW + 200, 300, APEX + 420, -170, 150))):
        for s in (-1, 1):
            pts = vlm.bezier((s * foot, y, -80), (s * (foot + out_), y - 120, APEX * 0.9),
                             (s * (foot * 0.75), y - 160, apex + 60), (s * (90 + 60 * k), y - 120, apex - 60), 10)
            vlm.bone(p, pts, [r0, r0 * 0.96, r0 * 0.88, r0 * 0.75, r0 * 0.6, r0 * 0.45, r0 * 0.32, r0 * 0.2,
                              r0 * 0.12, 16, 0], root=0.14)
    for x in (-300, -150, 150, 300):
        z = APEX + 300 - abs(x) * 0.9
        vlm.tusk_b(p, (x, -175, z), (x * 0.95, -185, z - 150), (x * 0.85, -175, z - 320), 38, steps=4, root=0)


def crest(p):
    # A crest of violet chitin plates fanning over the arches (triangular plates leaning forward).
    for k in range(7):
        a = math.pi * (0.15 + 0.7 * k / 6)
        bx, bz = (OW + 420) * math.cos(a), APEX + 520 + 260 * math.sin(a)
        apex = (bx * 1.45, -520, bz + 420 + 160 * math.sin(a))
        vlm.pyramid(p, [(bx - 150, -200, bz), (bx + 150, -200, bz), (bx, -60, bz + 120)], apex, 'hh_chitpan')
    # V-L2: the crest's keystone over the horns' tips, a big plate pointing up and out (l04).
    vlm.pyramid(p, [(-260, -260, APEX + 640), (260, -260, APEX + 640), (0, -40, APEX + 560), (0, -480, APEX + 600)],
                (0, -560, APEX + 1350), 'hh_chitpan')


def main():
    body = vlm.Part('roost_rock')
    door = vlm.Part('door')
    surround(body, door)
    rocks = vlm.Part('roost_crags')
    crags(rocks)
    bones = vlm.Part('roost_ribs')
    ribs(bones)
    crest(bones)
    vlm.export(vlm.out('roost_mouth.glb'), [body, rocks, bones, door])


main()
