"""The rib causeway across the Burning Sea to the Storm Spire (painting l07_rib_causeway, camera (110, 103) looking E;
layout: cells 108-128 along y 100-106).

A flat chitin deck 768 wide (3 tiles) running east from the origin for 19 cells (9,728 = 38 tiles), its edges
faced with chitin girders down into the lava, pairs of great bone ribs arching over it every 1,024, the nearest
tallest, plus two horn fire bowls at the landward end. Origin: the deck's west end, middle; z = 0 the deck top
(V-O's lava below at about -128). Tiling: deck tiles anchored at the origin, edge faces whole 64 courses.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402

SKIRT = 384.0
L = 9728.0
HW = 384.0


def deck(p):
    vlm.flat(p, [(0, -HW), (L, -HW), (L, HW), (0, HW)], 0, 'hh_chitfl', origin=(0, -HW))
    vlm.run(p, [(0, -HW), (L, -HW)], -SKIRT, 0, 'hh_chitgir', outward=1)
    vlm.run(p, [(L, HW), (0, HW)], -SKIRT, 0, 'hh_chitgir', outward=1)
    vlm.wall_y(p, -HW, HW, 0, -SKIRT, 0, 'hh_chitgir', facing=-1)
    # V-L2: the curbs read as rails from l07; the painting's deck is a plain slab.


def ribs(p):
    for k in range(9):
        x = 128 + 1024 * k
        scale = 1.0 - 0.06 * k
        h = 2700 * scale
        for s in (-1, 1):
            # From the lava beside the deck, up and curving in over it, the tips not meeting (V-L2: round tapered
            # bone, thicker, the tips hooking further in as in l07).
            base = (x, s * (HW + 300), -SKIRT)
            vlm.bone(p, vlm.bezier(base, (x, s * (HW + 900 * scale), h * 0.45), (x, s * (HW + 500 * scale), h * 0.95),
                                   (x + 80, s * (HW * 0.25), h), 10),
                     [215 * scale, 200 * scale, 175 * scale, 140 * scale, 105 * scale, 75 * scale, 50 * scale,
                      32 * scale, 20, 12, 0], root=0.16, sides=10, max_seg=420)


def bowls(p):
    for s in (-1, 1):
        cx, cy = 384, s * (HW + 256)
        vlm.tiled_box(p, cx - 128, cy - 128, -SKIRT, cx + 128, cy + 128, 128, 'hh_chitgir', top='hh_chitfl')
        vlm.frustum(p, cx, cy, 128, 448, 70, 50, 6, 'hh_horn')
        vlm.frustum(p, cx, cy, 448, 576, 80, 200, 8, 'hh_chitgir', top='hh_lavacrt')


def main():
    d = vlm.Part('causeway_deck')
    deck(d)
    bones = vlm.Part('causeway_ribs')
    ribs(bones)
    bowls(d)
    vlm.export(vlm.out('rib_causeway.glb'), [d, bones])


main()
