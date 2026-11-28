"""The Shelf camp (relay post) by the Gap mouth (painting l01, right of the road): two conical chitin huts with horn
crowns and glowing doorways, a horn fire bowl between them, on a low paved apron of chitin floor.

Origin: the apron's middle, ground line z = 0; the huts' doorways face -y. Apron 2048 x 1280 (8 x 5 tiles of
hh_chitfl), edge 64 high in hh_chitgir (256 x 64: one course), the floor's tiles anchored at the apron's corner.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402

SKIRT = 128.0
AW, AD, AH = 2048.0, 1280.0, 64.0


def apron(p):
    x0, y0, x1, y1 = -AW / 2, -AD / 2, AW / 2, AD / 2
    vlm.tiled_box(p, x0, y0, -SKIRT, x1, y1, AH, 'hh_chitgir')
    vlm.flat(p, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], AH, 'hh_chitfl', origin=(x0, y0))


def hut(p, cx, cy, seed):
    """An 8-sided chitin cone in three tapering bands (courses level, facets centred), horn crown, a doorway."""
    z = AH
    levels = [(z, 512.0), (z + 384, 384.0), (z + 768, 256.0), (z + 1088, 128.0)]
    vlm.tapered_tower(p, cx, cy, levels, 8, 'hh_chitpan', bands=['hh_chitpan', 'hh_chitpan', 'hh_chitpan'],
                      rot=-math.pi / 2 + math.pi / 8)
    top = levels[-1]
    r = top[1] / (2 * math.sin(math.pi / 8))
    # Crown horns: four, curling out and up.
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        bx, by = cx + r * math.cos(a), cy + r * math.sin(a)
        vlm.tusk2(p, (bx, by, top[0] - 40), (bx + 260 * math.cos(a), by + 260 * math.sin(a), top[0] + 180),
                  (bx + 120 * math.cos(a), by + 120 * math.sin(a), top[0] + 520), 46, steps=4)
    vlm.frustum(p, cx, cy, top[0], top[0] + 120, r * 1.05, r * 1.3, 8, 'hh_chitgir', top='hh_lavacrt')
    # The doorway: a glowing slit on the south facet (lava crust glow), whole picture once.
    rr = 512.0 / (2 * math.sin(math.pi / 8)) * math.cos(math.pi / 8)
    y = cy - rr - 4
    p.face([(cx - 96, y, z), (cx + 96, y, z), (cx + 64, y + 40, z + 320), (cx - 64, y + 40, z + 320)], 'hh_lavacrt',
           out=(0, -1, 0.1))
    # Ribs leaning on the cone.
    for k in range(3):
        a = -math.pi / 2 + (k - 1) * 0.9 + 0.3 * seed
        bx, by = cx + 360 * math.cos(a), cy + 360 * math.sin(a)
        vlm.tusk2(p, (bx, by, z - 20), (bx + 140 * math.cos(a), by + 140 * math.sin(a), z + 500),
                  (cx + 150 * math.cos(a), cy + 150 * math.sin(a), z + 900), 34, steps=4)


def bowl(p, cx, cy):
    vlm.frustum(p, cx, cy, AH, AH + 320, 80, 60, 6, 'hh_horn')
    vlm.frustum(p, cx, cy, AH + 320, AH + 460, 90, 220, 8, 'hh_chitgir', top='hh_lavacrt')


def main():
    body = vlm.Part('camp')
    apron(body)
    huts = vlm.Part('camp_huts')
    hut(huts, -560, 120, 0)
    hut(huts, 600, 160, 1)
    bowl(huts, 20, -260)
    vlm.export(vlm.out('shelf_camp.glb'), [body, huts])


main()
