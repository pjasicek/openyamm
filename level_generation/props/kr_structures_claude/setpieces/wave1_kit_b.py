"""Wave 1 props modelled in Blender (route B; the orchestrator's note: modelled where Meshy adds nothing). Sizes are
wave1.py's rows (P_INVENTORY.md section 3); pictures lane T's finished faces (kore/art/textures/finished/).

- kr_scan_emitter (views/raw/d01_v2_pressure_hall.png): a squat bone-white dome 224 x 160 x 192 on a verdigris
  plinth, its back flat on the wall, a cyan lens at 108 with a twin barrel under it (the scan bar's source).
- kr_specimen_tube, kr_specimen_tube_broken (views/raw/d02_v2_tube_gallery.png): a stepped alloy plinth with a cyan
  ring, a glass tube 240 across of clear frosted glass with a cyan glow inside and a dark specimen in it, a frosted
  cap with icicles held by three slim posts; the broken row: the glass shattered to a jagged rim, shards on the
  plinth, no glow, no specimen. 320 x 320 x 768.
- kr_index_lamp (D02's drawer banks): a back plate 192 x 256 with a hooded housing and a square cyan lens.
- kr_spray_valve (D04): a green-painted iron pipe along the wall on two brackets, the valve body on it, a brass
  handwheel facing the room. 192 x 128 x 192.
- kr_signal_lamp (views/raw/first_v6_tree_halt.png): a verdigris post 640 tall on a plinth, a cyan globe in a cage
  under a cap (its row carries the light).
- kr_beacon_lamp, kr_beacon_lamp_lit: a bone-white column 768 tall with verdigris bands and a lantern of glass under
  a roof; unlit the glass is dark, lit it glows warm gold (its row carries the light).
Map units, origin at the bottom centre, front toward -Y (glTF +Z); wall-mounted ones have their back on y = +depth/2.
"""
import math
import os
import random
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sp  # noqa: E402
from wave1_rind import FIN, alloy_mat, cone, from_bmesh  # noqa: E402
from wave1_rind2 import glow_mat  # noqa: E402

CYAN = (0.35, 0.92, 1.0)
GOLD = (1.0, 0.82, 0.5)


def verdigris(name):
    return _sp.material(name, color=(0.27, 0.5, 0.42, 1.0), roughness=0.55, metallic=0.6)


def brass(name):
    return _sp.material(name, color=(0.66, 0.48, 0.18, 1.0), roughness=0.35, metallic=1.0)


def green_iron(name):
    return _sp.material(name, base=os.path.join(FIN, 'kr_ghtrim_x2.png'), roughness=0.5, metallic=0.4)


def glass(name, alpha, tint=(0.82, 0.92, 0.96)):
    m = _sp.material(name, base=os.path.join(FIN, 'kr_raglass_x2.png'), color=(*tint, 1.0), roughness=0.08, blend=True,
                     double=True, extras={'openyamm_translucency': 0.5, 'openyamm_specular': 0.8})
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Alpha'].default_value = alpha
    return m


def tcyl(name, mat, r0, z0, z1, r1=None, sides=12, cx=0.0, cy=0.0, caps=(True, True), ry_scale=1.0):
    """A tapered upright cylinder (r0 at z0, r1 at z1)."""
    r1 = r0 if r1 is None else r1
    bm = bmesh.new()
    rings = []
    for r, z in ((r0, z0), (r1, z1)):
        rings.append([bm.verts.new((cx + r * math.cos(2 * math.pi * i / sides + math.pi / sides),
                                    cy + ry_scale * r * math.sin(2 * math.pi * i / sides + math.pi / sides), z))
                      for i in range(sides)])
    if caps[0]:
        bm.faces.new(list(reversed(rings[0])))
    if caps[1]:
        bm.faces.new(rings[1])
    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    return from_bmesh(name, bm, mat)


def axis_cyl(name, mat, p0, p1, r, sides=10):
    """A cylinder from p0 to p1 (any axis)."""
    ax = [p1[i] - p0[i] for i in range(3)]
    ln = math.sqrt(sum(c * c for c in ax))
    ax = [c / ln for c in ax]
    ref = (0.0, 0.0, 1.0) if abs(ax[2]) < 0.9 else (1.0, 0.0, 0.0)
    s = [ax[1] * ref[2] - ax[2] * ref[1], ax[2] * ref[0] - ax[0] * ref[2], ax[0] * ref[1] - ax[1] * ref[0]]
    sl = math.sqrt(sum(c * c for c in s))
    s = [c / sl for c in s]
    u = [ax[1] * s[2] - ax[2] * s[1], ax[2] * s[0] - ax[0] * s[2], ax[0] * s[1] - ax[1] * s[0]]
    bm = bmesh.new()
    rings = []
    for p in (p0, p1):
        rings.append([bm.verts.new([p[i] + r * (math.cos(2 * math.pi * k / sides) * s[i] +
                                                math.sin(2 * math.pi * k / sides) * u[i]) for i in range(3)])
                      for k in range(sides)])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[1])
    for k in range(sides):
        j = (k + 1) % sides
        bm.faces.new((rings[0][k], rings[0][j], rings[1][j], rings[1][k]))
    return from_bmesh(name, bm, mat)


def blob(name, mat, centre, radii, subdiv=2):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    for v in bm.verts:
        v.co.x = centre[0] + v.co.x * radii[0]
        v.co.y = centre[1] + v.co.y * radii[1]
        v.co.z = centre[2] + v.co.z * radii[2]
    return from_bmesh(name, bm, mat, smooth=True)


def box(name, mat, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                    (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([v[i] for i in f])
    return from_bmesh(name, bm, mat)


def torus(name, mat, centre, R, r, axis='y', seg=20, sides=6):
    bm = bmesh.new()
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ring = []
        for k in range(sides):
            b = 2 * math.pi * k / sides
            rr = R + r * math.cos(b)
            h = r * math.sin(b)
            if axis == 'y':      # the wheel in the XZ plane, facing -Y
                p = (centre[0] + rr * math.cos(a), centre[1] + h, centre[2] + rr * math.sin(a))
            else:                # in the XY plane
                p = (centre[0] + rr * math.cos(a), centre[1] + rr * math.sin(a), centre[2] + h)
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for i in range(seg):
        a, b = rings[i], rings[(i + 1) % seg]
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((a[k], b[k], b[j], a[j]))
    return from_bmesh(name, bm, mat, smooth=True)


# ------------------------------------------------------------------------------------------------ D01, D02, D04
def scan_emitter():
    _sp.reset()
    box('plinth', verdigris('kr_scan_base'), -112, 112, -72, 80, 0, 40)
    rx, ry, rz, zb, yb = 104.0, 140.0, 148.0, 40.0, 80.0
    bm = bmesh.new()
    nu, nv = 10, 5
    grid = []
    for j in range(nv + 1):
        v = (math.pi / 2) * j / nv
        row = []
        for i in range(nu + 1):
            u = math.pi * i / nu
            row.append(bm.verts.new((rx * math.cos(u) * math.cos(v), yb - ry * math.sin(u) * math.cos(v),
                                     zb + rz * math.sin(v))) if j < nv or i == 0 else row[0])
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            a, b, c, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            vs = []
            for vv in (a, b, c, d):
                if vv not in vs:
                    vs.append(vv)
            if len(vs) >= 3:
                bm.faces.new(vs)
    bottom = [grid[0][i] for i in range(nu + 1)]
    bm.faces.new(bottom)
    back = [grid[j][0] for j in range(nv + 1)] + [grid[j][nu] for j in reversed(range(nv))]
    seen = []
    for vv in back:
        if vv not in seen:
            seen.append(vv)
    bm.faces.new(seen)
    from_bmesh('dome', bm, alloy_mat('kr_scan_body'), smooth=True)
    torus('lens_ring', verdigris('kr_scan_ring'), (0, -62, 112), 34, 7)
    blob('lens', glow_mat('kr_scan_lens', CYAN, 5.0, pulse=[0.6, 2.0]), (0, -64, 112), (28, 14, 28), subdiv=1)
    for x in (-22.0, 22.0):
        axis_cyl(f'barrel_{x:+.0f}', verdigris('kr_scan_barrel'), (x, -40, 66), (x, -112, 66), 10, sides=8)
    _sp.export('kr_scan_emitter')


def specimen_tube(broken=False):
    _sp.reset()
    rng = random.Random(5)
    alloy = alloy_mat('kr_tube_alloy')
    tcyl('plinth_a', alloy, 160, 0, 48, 150, sides=16)
    tcyl('plinth_b', alloy_mat('kr_tube_trim', 'kr_ratrim_x2.png'), 140, 48, 112, 132, sides=16)
    tcyl('ring', glow_mat('kr_tube_ring', (0.3, 0.7, 0.72), 1.0 if not broken else 0.5), 126, 112, 128, sides=16)
    for k in range(3):        # the three posts that hold the cap
        a = math.pi / 2 + 2 * math.pi * k / 3
        tcyl(f'post_{k}', verdigris('kr_tube_post'), 12, 128, 648, sides=6, cx=128 * math.cos(a), cy=128 * math.sin(a))
    tcyl('cap_a', alloy, 148, 640, 696, 148, sides=16)
    tcyl('cap_b', alloy_mat('kr_tube_frost', 'kr_rafrost_x2.png'), 140, 696, 768, 70, sides=16)
    bm = bmesh.new()
    for k in range(14):
        a = 2 * math.pi * k / 14 + rng.uniform(-0.1, 0.1)
        cone(bm, 150 * math.cos(a), 150 * math.sin(a), 642, rng.uniform(30, 90), rng.uniform(8, 14), sides=5, seed=k)
    from_bmesh('icicles', bm, _sp.material('kr_tube_ice', color=(0.8, 0.9, 1.0, 1.0), roughness=0.1,
                                           extras={'openyamm_specular': 0.6}))
    sides = 20
    if not broken:
        tcyl('glass', glass('kr_tube_glass', 0.32), 120, 128, 640, sides=sides, caps=(False, False))
        # lane T (18:2x): the glow read near white in the game: a cool cyan-white, weaker
        # lane D (19:00, d02_r4 v2: 10.8 % of the frame over 215 against the painting's 1.5 %): a teal, dimmer glow
        gm = _sp.material('kr_tube_glow', color=(0.36, 0.66, 0.66, 1.0), emit_color=(0.22, 0.58, 0.58, 1.0),
                          emit_strength=0.28, roughness=0.3, blend=True)
        next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha'].default_value = 0.3
        tcyl('glow', gm, 108, 132, 632, sides=sides)
        dark = _sp.material('kr_tube_specimen', color=(0.08, 0.16, 0.18, 1.0), roughness=0.7)
        blob('specimen', dark, (0, 0, 400), (34, 26, 150), subdiv=2)
        blob('specimen_head', dark, (0, -10, 540), (40, 32, 44), subdiv=1)
        for s in (-1, 1):
            blob(f'fin_{s}', dark, (s * 44, 0, 420), (36, 10, 60), subdiv=1)
    else:
        # the shattered glass: a ring from 128 to a jagged rim, as one open band
        bm = bmesh.new()
        lo, hi = [], []
        for i in range(sides):
            a = 2 * math.pi * i / sides + math.pi / sides
            x, y = 120 * math.cos(a), 120 * math.sin(a)
            lo.append(bm.verts.new((x, y, 128)))
            hi.append(bm.verts.new((x, y, rng.uniform(170, 400))))
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        from_bmesh('glass_broken', bm, glass('kr_tube_glass', 0.32))
        top = bmesh.new()      # jagged teeth hanging from the cap
        for i in range(0, sides, 2):
            a = 2 * math.pi * i / sides
            b = 2 * math.pi * (i + 1.6) / sides
            m = (a + b) / 2
            p = [top.verts.new((120 * math.cos(a), 120 * math.sin(a), 640)),
                 top.verts.new((120 * math.cos(b), 120 * math.sin(b), 640)),
                 top.verts.new((120 * math.cos(m), 120 * math.sin(m), 640 - rng.uniform(40, 150)))]
            top.faces.new(p)
        from_bmesh('glass_teeth', top, glass('kr_tube_glass_t', 0.32))
        sh = bmesh.new()       # shards on the plinth and the floor round it
        for k in range(16):
            a = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(60, 150)
            z = 128.5 if r < 132 else 48.5
            if r >= 132 and r < 150:
                z = 48.5
            cx, cy = r * math.cos(a), r * math.sin(a)
            s = rng.uniform(14, 34)
            b = rng.uniform(0, 2 * math.pi)
            p = [sh.verts.new((cx + s * math.cos(b + t), cy + s * math.sin(b + t), z + rng.uniform(0, 4)))
                 for t in (0, 2.2, 4.1)]
            sh.faces.new(p)
        from_bmesh('shards', sh, glass('kr_tube_shard', 0.5))
    _sp.export('kr_specimen_tube_broken' if broken else 'kr_specimen_tube')


def index_lamp():
    _sp.reset()
    box('plate', alloy_mat('kr_index_plate'), -96, 96, 40, 64, 0, 256)
    box('housing', alloy_mat('kr_index_housing', 'kr_rahull_x2.png'), -64, 64, -16, 40, 72, 216)
    box('hood', alloy_mat('kr_index_hood', 'kr_ratrim_x2.png'), -76, 76, -44, 40, 216, 236)
    box('lens', glow_mat('kr_index_lens', CYAN, 4.5, pulse=[0.4, 3.0]), -44, 44, -22, -16, 104, 196)
    box('tag', brass('kr_index_brass'), -40, 40, -20, -16, 80, 98)
    _sp.export('kr_index_lamp')


def spray_valve():
    _sp.reset()
    iron = green_iron('kr_valve_iron')
    axis_cyl('pipe', iron, (-96, 20, 96), (96, 20, 96), 26, sides=10)
    for x in (-72.0, 72.0):
        box(f'bracket_{x:+.0f}', iron, x - 10, x + 10, 20, 64, 70, 122)
    box('body', iron, -36, 36, -28, 30, 60, 132)
    axis_cyl('stem', brass('kr_valve_stem'), (0, -28, 96), (0, -52, 96), 8, sides=8)
    torus('wheel', brass('kr_valve_wheel'), (0, -56, 96), 44, 7, seg=18)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        axis_cyl(f'spoke_{k}', brass('kr_valve_spoke'), (0, -56, 96),
                 (44 * math.cos(a), -56, 96 + 44 * math.sin(a)), 4, sides=6)
    axis_cyl('nozzle', iron, (0, 0, 60), (0, 0, 8), 14, sides=8)
    _sp.export('kr_spray_valve')


# ------------------------------------------------------------------------------------------- halts and beacons
def signal_lamp():
    _sp.reset()
    v = verdigris('kr_signal_post')
    tcyl('plinth', alloy_mat('kr_signal_plinth'), 60, 0, 40, 52, sides=8)
    tcyl('post', v, 20, 40, 540, 16, sides=8)
    tcyl('band', brass('kr_signal_brass'), 26, 300, 320, sides=8)
    tcyl('seat', v, 44, 520, 540, 40, sides=8)
    blob('globe', glow_mat('kr_signal_globe', CYAN, 5.0, pulse=[0.5, 2.0]), (0, 0, 580), (38, 38, 38), subdiv=2)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        axis_cyl(f'cage_{k}', v, (44 * math.cos(a), 44 * math.sin(a), 536), (44 * math.cos(a), 44 * math.sin(a), 620),
                 5, sides=5)
    tcyl('cap', v, 54, 616, 632, 30, sides=8)
    tcyl('finial', brass('kr_signal_finial'), 8, 632, 640, 2, sides=6)
    _sp.export('kr_signal_lamp')


def beacon_lamp(lit=False):
    _sp.reset()
    tcyl('plinth', alloy_mat('kr_beacon_plinth', 'kr_rahull_x2.png'), 128, 0, 96, 112, sides=8)
    tcyl('column', alloy_mat('kr_beacon_column'), 64, 96, 576, 48, sides=8)
    v = verdigris('kr_beacon_band')
    for z in (180, 420):
        tcyl(f'band_{z}', v, 64 - 16 * (z - 96) / 480 + 6, z, z + 24, sides=8)
    tcyl('seat', v, 96, 576, 600, 104, sides=8)
    if lit:
        core = glow_mat('kr_beacon_core', GOLD, 6.0)
        lantern = _sp.material('kr_beacon_glass_lit', color=(1.0, 0.9, 0.7, 1.0), emit_color=(*GOLD, 1.0),
                               emit_strength=2.5, roughness=0.1)
    else:
        core = _sp.material('kr_beacon_core_dark', color=(0.35, 0.3, 0.22, 1.0), roughness=0.4, metallic=0.5)
        lantern = _sp.material('kr_beacon_glass', color=(0.42, 0.52, 0.58, 1.0), roughness=0.1, metallic=0.2,
                               extras={'openyamm_specular': 0.8})
    tcyl('lantern', lantern, 80, 600, 712, 84, sides=8)
    blob('core', core, (0, 0, 656), (36, 36, 44), subdiv=1)
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        axis_cyl(f'mullion_{k}', v, (86 * math.cos(a), 86 * math.sin(a), 600), (88 * math.cos(a), 88 * math.sin(a), 712),
                 6, sides=4)
    tcyl('roof', v, 112, 712, 752, 24, sides=8)
    tcyl('finial', brass('kr_beacon_finial'), 14, 752, 768, 4, sides=6)
    _sp.export('kr_beacon_lamp_lit' if lit else 'kr_beacon_lamp')


if __name__ == '__main__':
    which = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    jobs = {'scan': scan_emitter, 'tube': lambda: (specimen_tube(False), specimen_tube(True)),
            'index': index_lamp, 'valve': spray_valve, 'signal': signal_lamp,
            'beacon': lambda: (beacon_lamp(False), beacon_lamp(True))}
    for key in which or list(jobs):
        jobs[key]()
