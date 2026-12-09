"""The fault tag (K-25, breakables.md; P_INVENTORY.md section 2): Kore's one sign for "this breaks". An enamel
plate 96 wide and 128 tall, bone white with a verdigris rim, a stamped broken ring and one cyan lamp 16 across whose
emission pulses every 2 s (openyamm_pulse [1.0, 2.0]; no decoration light, rule 15). One material, one draw.

GLBs (export/), one plate mesh in four mounts; the scales are binding rows (binding.yml):
- kr_fault_tag: the plate alone, its back on y = 0 (a wall, a pane, a panel, a prop), 0..128 tall;
- kr_fault_tag_stake128 / _stake160: on a post 128 / 160 tall, the plate's middle at the post's top (floor plates
  and crusts / hedge panels), 0..192 / 0..224;
- kr_fault_tag_hung: under a cord of 64 (icicles, hives, pods, lamps), plate 0..128, cord to 192: place it 192 under
  the hang point;
- kr_fault_tag_slab: under a cord of 48, bound at twice the size (ceiling slabs: 192 by 256, hanging 96 under the
  slab), 0..176 at 1x, 352 bound: place it 352 under the slab's edge.
Pictures: lane T's T0-7 (kore/art/ui/fault_tag/fault_tag_base.png and _emit.png, 512 x 640, the lamp at 18 %
from the top), since stint 2.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sp  # noqa: E402

W, H, T = 96.0, 128.0, 6.0
LAMP_V = 0.82      # lamp centre, fraction of the plate height (the texture's lamp at v 0.18 from the top)
CUT = 10.0         # corner chamfer


def plate_mat():
    art = os.path.join(_sp.KORE_ART, 'ui', 'fault_tag')
    return _sp.material('kr_fault_tag', base=os.path.join(art, 'fault_tag_base.png'),
                        emit=os.path.join(art, 'fault_tag_emit.png'), emit_strength=2.0, roughness=0.45,
                        extras={'openyamm_pulse': [1.0, 2.0]})


def plate(mat, z0, y_back=0.0):
    """The chamfered plate: front face at y_back - T (facing -Y), back on y_back; the lamp a disc 16 across."""
    outline = [(-W / 2 + CUT, 0), (W / 2 - CUT, 0), (W / 2, CUT), (W / 2, H - CUT), (W / 2 - CUT, H),
               (-W / 2 + CUT, H), (-W / 2, H - CUT), (-W / 2, CUT)]
    yf = y_back - T
    v, f, uv = [], [], []
    for x, z in outline:
        v.append((x, yf, z0 + z))
    for x, z in outline:
        v.append((x, y_back, z0 + z))
    n = len(outline)
    to_uv = [((x + W / 2) / W, z / H) for x, z in outline]
    f.append(tuple(range(n)))                   # front (-Y): the outline runs counter-clockwise seen from -Y
    uv.append([to_uv[i] for i in range(n)])
    f.append(tuple(n + i for i in reversed(range(n))))   # back (+Y)
    uv.append([(1 - to_uv[i][0], to_uv[i][1]) for i in reversed(range(n))])
    for i in range(n):
        j = (i + 1) % n
        f.append((i, n + i, n + j, j))
        uv.append([(0.04, 0.5)] * 4)          # the rim's verdigris
    _sp.mesh_object('plate', v, f, uv, [mat])
    # Lamp: an 8-sided disc 16 across, 3 proud, its faces on the emissive spot of the texture.
    lz, r, s = z0 + H * LAMP_V, 8.0, 8
    lv, lf, luv = [], [], []
    for y in (yf, yf - 3.0):
        for i in range(s):
            a = 2 * math.pi * i / s
            lv.append((r * math.cos(a), y, lz + r * math.sin(a)))
    lu = [(0.5 + 0.08 * math.cos(2 * math.pi * i / s), LAMP_V + 0.06 * math.sin(2 * math.pi * i / s)) for i in range(s)]
    lf.append(tuple(s + i for i in range(s)))
    luv.append([lu[i] for i in range(s)])
    for i in range(s):
        j = (i + 1) % s
        lf.append((i, j, s + j, s + i))
        luv.append([lu[i], lu[j], lu[j], lu[i]])
    _sp.mesh_object('lamp', lv, lf, luv, [mat])


def post(mat, height, y):
    _sp.box_object('post', -10, y, 0, 10, y + 20, height, mat)


def cord(mat, z0, z1):
    _sp.box_object('cord', -1.5, -T / 2 - 1.5, z0, 1.5, -T / 2 + 1.5, z1, mat)


def build(name, mount):
    _sp.reset()
    mat = plate_mat()
    iron = _sp.material('kr_fault_tag_iron', color=(0.16, 0.2, 0.19, 1.0), roughness=0.6, metallic=1.0)
    if mount == 'wall':
        plate(mat, 0.0)
    elif mount.startswith('stake'):
        h = float(mount[5:])
        post(iron, h, 0.0)
        plate(mat, h - H / 2, y_back=0.0)
    elif mount == 'hung':
        plate(mat, 0.0, y_back=T / 2)
        cord(iron, H, H + 64)
    elif mount == 'slab':
        plate(mat, 0.0, y_back=T / 2)
        cord(iron, H, H + 48)
    _sp.export(name)


build('kr_fault_tag', 'wall')
build('kr_fault_tag_stake128', 'stake128')
build('kr_fault_tag_stake160', 'stake160')
build('kr_fault_tag_hung', 'hung')
build('kr_fault_tag_slab', 'slab')
