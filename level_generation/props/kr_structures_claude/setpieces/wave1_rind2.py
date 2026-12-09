"""Wave 1 set pieces, second batch (route B; P_INVENTORY.md section 2; painting kore/art/raw/r03_rimeworks.png):

- kr_radiator_fin: a fin 5,120 tall in bone-white alloy (lane T's kr_rawall), its base 2,560 long and 384 thick
  (tapering to 96 at the tip), the leading edge a concave sweep from the ground to the tip, the back edge almost
  upright; a thin pale-violet glowing strip runs along the whole leading edge (emission, no light: rule 15). The
  door side is -Y (the middle fin's foot frames D03's door, facing south). Solid.
- kr_antenna_mast (and _m, _s, the same model bound at 2,304 and 1,536): a square alloy mast tapering from 256 to 64
  over 3,072, three crossbars, a cyan tip lamp (emission, pulsing slowly).
- kr_typebed_plate: the type bed's brass plate (160 x 32 x 160 on its post).
- kr_door_lamp: a small wall lamp, back plate 96 x 160 on the wall (its back on y = 0), a cyan lens 48 across; its
  row carries the light.
Map units, origin at the bottom centre, front toward -Y (glTF +Z).
"""
import math
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sp  # noqa: E402
from wave1_rind import FIN, alloy_mat, box_uv, from_bmesh  # noqa: E402


def glow_mat(name, rgb, strength=4.0, pulse=None):
    extras = {'openyamm_pulse': pulse} if pulse else {}
    return _sp.material(name, color=(*rgb, 1.0), emit_color=(*rgb, 1.0), emit_strength=strength, roughness=0.3,
                        extras=extras)


def radiator_fin():
    _sp.reset()
    W, H, N = 2560.0, 5120.0, 14
    slices = []
    for k in range(N + 1):
        t = k / N
        xf = -W / 2 + (W - 320.0) * math.sqrt(t)
        xb = W / 2 - 160.0 * t
        hy = 192.0 * (1 - t) + 48.0 * t
        slices.append((xf, xb, hy, H * t))
    bm = bmesh.new()
    rows = [[bm.verts.new((xf, -hy, z)), bm.verts.new((xb, -hy, z)), bm.verts.new((xb, hy, z)),
             bm.verts.new((xf, hy, z))] for xf, xb, hy, z in slices]
    edge = bmesh.new()   # the glowing leading edge: a strip 24 wide just proud of the front edge
    erows = [(edge.verts.new((xf - 6, -hy * 0.4, z)), edge.verts.new((xf - 6, hy * 0.4, z)))
             for xf, xb, hy, z in slices]
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((a[i], a[j], b[j], b[i]))
    for a, b in zip(erows, erows[1:]):
        edge.faces.new((a[0], a[1], b[1], b[0]))
    from_bmesh('fin', bm, alloy_mat('kr_fin_alloy'))
    from_bmesh('fin_edge', edge, glow_mat('kr_fin_glow', (0.82, 0.72, 1.0), 3.0))
    _sp.export('kr_radiator_fin')


def mast(name):
    _sp.reset()
    H = 3072.0
    bm = bmesh.new()
    b0 = [bm.verts.new((sx * 128, sy * 128, 0.0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    b1 = [bm.verts.new((sx * 32, sy * 32, H - 96)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm.faces.new(list(reversed(b0)))
    bm.faces.new(b1)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((b0[i], b0[j], b1[j], b1[i]))
    from_bmesh('mast', bm, alloy_mat('kr_mast_alloy'))
    for k, f in enumerate((0.5, 0.7, 0.88)):
        bar = bmesh.new()
        bmesh.ops.create_cube(bar, size=1.0)
        half = 128 * (1 - f) + 32 * f
        for v in bar.verts:
            v.co.x *= half * 2 + 320
            v.co.y *= 48.0
            v.co.z = v.co.z * 48.0 + H * f
        from_bmesh(f'bar_{k}', bar, alloy_mat('kr_mast_trim', 'kr_ratrim_x2.png'))
    lamp = bmesh.new()
    bmesh.ops.create_icosphere(lamp, subdivisions=1, radius=48.0)
    for v in lamp.verts:
        v.co.z += H - 48.0
    from_bmesh('tip', lamp, glow_mat('kr_mast_tip', (0.35, 0.92, 1.0), 5.0, pulse=[0.5, 4.0]))
    _sp.export(name)


def typebed_plate():
    _sp.reset()
    post = bmesh.new()
    bmesh.ops.create_cube(post, size=1.0)
    for v in post.verts:
        v.co.x *= 24.0
        v.co.y *= 24.0
        v.co.z = (v.co.z + 0.5) * 96.0
    from_bmesh('post', post, alloy_mat('kr_plate_post'))
    plate = bmesh.new()
    bmesh.ops.create_cube(plate, size=1.0)
    for v in plate.verts:
        v.co.x *= 160.0
        v.co.y *= 32.0
        v.co.z = (v.co.z + 0.5) * 64.0 + 96.0
    brass = _sp.material('kr_typebed_brass', color=(0.62, 0.42, 0.14, 1.0), roughness=0.35, metallic=1.0)
    from_bmesh('plate', plate, brass)
    _sp.export('kr_typebed_plate')


def door_lamp():
    _sp.reset()
    back = bmesh.new()
    bmesh.ops.create_cube(back, size=1.0)
    for v in back.verts:
        v.co.x *= 96.0
        v.co.y = (v.co.y - 0.5) * 24.0
        v.co.z = (v.co.z + 0.5) * 160.0
    from_bmesh('back', back, alloy_mat('kr_lamp_alloy', 'kr_ratrim_x2.png'))
    hood = bmesh.new()
    bmesh.ops.create_cube(hood, size=1.0)
    for v in hood.verts:
        v.co.x *= 80.0
        v.co.y = (v.co.y - 0.5) * 56.0 - 24.0
        v.co.z = (v.co.z + 0.5) * 20.0 + 120.0
    from_bmesh('hood', hood, alloy_mat('kr_lamp_alloy2'))
    lens = bmesh.new()
    bmesh.ops.create_icosphere(lens, subdivisions=1, radius=24.0)
    for v in lens.verts:
        v.co.y = v.co.y * 0.6 - 36.0
        v.co.z += 84.0
    from_bmesh('lens', lens, glow_mat('kr_door_lens', (0.35, 0.92, 1.0), 4.0))
    _sp.export('kr_door_lamp')


if __name__ == '__main__':
    # kr_radiator_fin is built by wave1_rind3.py now (the intended view's green edge, and the door row).
    for n in ('kr_antenna_mast', 'kr_antenna_mast_m', 'kr_antenna_mast_s'):
        mast(n)
    typebed_plate()
    door_lamp()
