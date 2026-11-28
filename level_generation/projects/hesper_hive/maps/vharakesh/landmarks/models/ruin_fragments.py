"""Ruin fragments for the Ruins of the Eaten's wider zone (layout's ruins polygon (50..100, 94..130)): broken alloy
tower stumps and fallen hull wall pieces, so the Ancient facility reads as a field round ruins_core and the Archive
spire. Three GLBs (ruin_frag_a..c), each origin at its middle, ground line z = 0; tiling as ruins_core (whole tiles,
window bands on whole 64 courses at the same heights as the core's towers).
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402

SKIRT = 256.0


def stump(p, x, y, side, h, rnd):
    levels = [(-SKIRT, side), (1024, side * 0.95)]
    mats = ['hh_alovgwl']
    if h > 1152:
        levels.append((1152, side * 0.945))     # V-O2 r7: hh_alwin 128 high
        mats.append('hh_alwin')
        levels.append((h, side * (0.95 - 0.04 * (h - 1152) / 1024)))
        mats.append('hh_alloywl')
    rings = vlm.tapered_tower(p, x, y, levels, 8, 'hh_alloywl', bands=mats, rot=math.pi / 8 + rnd.uniform(0, 0.4))
    # A broken top: a shallow sunken cap of alloy deck triangles.
    top = rings[-1]
    c = (x, y, top[0][2] - 128)
    for i in range(len(top)):
        a, b = top[i], top[(i + 1) % len(top)]
        p.face([a, b, c], 'hh_alloyfl', out=(0, 0, 1))
    vlm.blob(p, x + side * 0.6, y - side * 0.3, -64, side * 0.6, side * 0.5, rnd.uniform(300, 600), 'hh_fleshwl',
             sides=7, rings=2, seed=rnd.randint(0, 999))


def hull_piece(p, x, y, length, h, turn, rnd):
    # A fallen hull wall slab, half sunk and leaning: buried hull plates with a red-veined face.
    ca, sa = math.cos(turn), math.sin(turn)
    start = len(p.faces)
    vlm.wall_x(p, -length / 2, length / 2, 0, -SKIRT, h, 'hh_hullbur', facing=-1)
    vlm.wall_x(p, -length / 2, length / 2, 256, -SKIRT, h, 'hh_hullbur', facing=1)
    vlm.flat(p, [(-length / 2, 0), (length / 2, 0), (length / 2, 256), (-length / 2, 256)], h, 'hh_alloyfl')
    for xe, f in ((-length / 2, -1), (length / 2, 1)):
        vlm.wall_y(p, 0, 256, xe, -SKIRT, h, 'hh_hullbur', facing=f)
    lean = rnd.uniform(0.12, 0.25)

    def move(q):
        z = q.z
        yy = q.y + z * lean
        return vlm.Vector((x + q.x * ca - yy * sa, y + q.x * sa + yy * ca, z * math.cos(lean)))
    vlm.transform(p, move, start, replan=False)


def main():
    rnd = random.Random(17)
    a = vlm.Part('ruin_frag_a')
    stump(a, 0, 0, 512, 1792, rnd)
    stump(a, 1536, 768, 384, 1024, rnd)
    hull_piece(a, -1280, 1024, 1536, 768, 0.4, rnd)
    vlm.export(vlm.out('ruin_frag_a.glb'), [a])
    b = vlm.Part('ruin_frag_b')
    stump(b, 0, 0, 384, 2560, rnd)
    hull_piece(b, 1280, -512, 2048, 1024, -0.3, rnd)
    vlm.export(vlm.out('ruin_frag_b.glb'), [b])
    c = vlm.Part('ruin_frag_c')
    hull_piece(c, 0, 0, 2048, 768, 0.9, rnd)
    hull_piece(c, 1536, 1280, 1024, 512, -0.6, rnd)
    stump(c, -1280, 1024, 512, 1024, rnd)
    vlm.export(vlm.out('ruin_frag_c.glb'), [c])


main()
