"""The Gap mouth (painting l01_gap_mouth, camera (30, 123) looking NE): the canyon from Kreegfall's Brimstone Gap opens
onto the Shelf between jagged crags of black volcanic glass with glowing lava seams.

Origin: the road's middle at the mouth, ground line z = 0; the canyon comes from +y and opens toward -y (turn 270
points it east along V-O's gap road, y 122). No crag stands more than 2.5 cells behind the origin: the canyon there
(V-O's terrain) holds the way-back gate thing:gap_return. Each side is a row of leaning faceted glass shards (hh_glascl, a rock picture: no
course grid), lava seams (hh_lavacrt) in the clefts between them, a broken Kreegan horn marker each side of the road.
V-O's terrain carries the canyon walls behind; these crags are the mouth's silhouette.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402

SKIRT = 256.0
ROAD = 896.0   # half the clear width at the mouth


def crags(p, side, seed):
    """V-L2 (l01): each place a cluster of jagged eroded glass crags (vlm.crag: broken faces, a crown of points, the
    foot banded with glowing crust and lava-lit cracks), tall at the mouth and falling away out onto the Shelf; the
    north row (side +1, the left of l01's camera) runs on two places further out to frame the view."""
    rnd = random.Random(seed)
    ys = [1024, 256, -512, -1280, -2048] + ([-2816, -3584] if side > 0 else [])
    hs = [3500, 3300, 2700, 2200, 1700, 1300, 900]
    for k, (y, h) in enumerate(zip(ys, hs)):
        x = side * (ROAD + 420 + (k - 1) ** 2 * 40 + rnd.uniform(-60, 60))
        vlm.crag(p, x, y, h * rnd.uniform(0.9, 1.1), rnd.uniform(420, 560), rnd, sides=7, lean=(side * 0.05, 0.01),
                 z0=-SKIRT, cracks=2, peaks=rnd.choice((2, 3)))
        # A lower spur leaning toward the road on the inner side.
        if k % 2 == 0:
            vlm.crag(p, x - side * 380, y + 220, h * 0.5, 240, rnd, sides=5, lean=(-side * 0.1, 0.0), z0=-SKIRT,
                     cracks=1, peaks=1)
        # The big back mass behind the row.
        vlm.crag(p, x + side * 820, min(y + 300, 1024), h * rnd.uniform(1.1, 1.25), 680, rnd, sides=8,
                 lean=(side * 0.03, 0.0), z0=-SKIRT, cracks=1, peaks=3)


def marker(p, side):
    # A broken horn marker at the road's edge (the Kreegan's way-sign), bone horn on a chitin plinth.
    x, y = side * ROAD, -896
    vlm.tiled_box(p, x - 128, y - 128, -SKIRT, x + 128, y + 128, 128, 'hh_chitgir', top='hh_chitfl')
    vlm.tusk2(p, (x, y, 100), (x + side * 220, y - 60, 700), (x - side * 60, y - 120, 1250), 80, steps=5)


def main():
    left, right = vlm.Part('gap_crags_w'), vlm.Part('gap_crags_e')   # model -x / +x (south / north on the map)
    crags(left, -1, 11)
    crags(right, 1, 23)
    signs = vlm.Part('gap_markers')
    marker(signs, -1)
    marker(signs, 1)
    vlm.export(vlm.out('gap_mouth.glb'), [left, right, signs])


main()
