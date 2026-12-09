"""Wave 1 set pieces, third batch (route B; the Rind's big pieces; P_INVENTORY.md section 2):

- kr_antenna_dish (views/raw/rind_v4_antenna_field.png): a stepped alloy podium and drum against the Antenna Field's
  west wall, standing as two piers over the cleared way: an arch 2,048 wide and 1,472 at its crown from the drum's
  front to the wall (the Lock's hatch is lane D's wall face at its back), a cyan ring round the arch, a turntable and yoke, the bowl 4,096
  across tilted 50 degrees up toward the front, a quadripod feed, icicles on the low rim. Origin at the bottom
  centre 2,048 in front of the wall (lane D's placement), front -Y (glTF +Z): place it facing +x (gen.py facing 270).
  Collision by a proxy of boxes (kr_antenna_dish_collision.glb: podium and drum beside the tunnel, the column);
  the bowl is out of reach.
- kr_radiator_fin, kr_radiator_fin_door (views/raw/rind_v6_rimeworks_foot.png): the fin of wave1_rind2.py with the
  intended view's pale green edge glow (the view wins over r03's violet); the door row has a round-headed tunnel
  896 wide and 1,024 tall through its foot at x 0 (the Rimeworks' door is lane D's wall face behind it) and a cyan
  ring round the mouth. Both stand with their back face on the wall: place them facing -y (gen.py facing 180).
- kr_gate_ring (art/raw/r01_dock.png): a thick bone-white alloy ring 1,280 across on two stepped feet with cyan
  slits and verdigris trims, its inner face a band of ice-blue light (pulsing slowly; the row carries the light).
  Opening along the model's Y: place it with its front toward the arrival (+x, gen.py facing 270).
- kr_spill_arch (art/raw/r02_spill.png): the frozen river, a wave of translucent ice 1,536 across the canyon,
  2,560 tall, its crest curling forward with spray spikes, a tunnel 1,024 wide and 1,280 tall through it at the
  canyon floor. No collision.
Map units, origin at the bottom centre, front toward -Y (glTF +Z).
"""
import math
import os
import random
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sp  # noqa: E402
from wave1_rind import alloy_mat, box_uv, cone, from_bmesh, ice_mat  # noqa: E402
from wave1_rind2 import glow_mat  # noqa: E402

GREEN = (0.55, 1.0, 0.86)    # the fins' edge glow in rind_v6 (pale cyan-green)
CYAN = (0.35, 0.92, 1.0)
ICE_GLOW = (0.72, 0.9, 1.0)


def boolean(ob, cutter, op='DIFFERENCE'):
    solvers = [i.identifier for i in bpy.types.BooleanModifier.bl_rna.properties['solver'].enum_items]
    mod = ob.modifiers.new('cut', 'BOOLEAN')
    mod.operation = op
    mod.object = cutter
    mod.solver = 'EXACT' if 'EXACT' in solvers else solvers[0]
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def solid(name, verts, faces, mat):
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        bm.faces.new([vs[i] for i in f])
    return from_bmesh(name, bm, mat)


def frustum(name, x0, x1, y0, y1, z0, z1, mat, inset=(0, 0, 0, 0)):
    """A box whose top is pulled in by (left, right, front, back): battered walls."""
    il, ir, ifr, ib = inset
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0 + il, y0 + ifr, z1), (x1 - ir, y0 + ifr, z1), (x1 - ir, y1 - ib, z1), (x0 + il, y1 - ib, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return solid(name, v, f, mat)


def arch_cutter(name, half_w, rect_h, y0, y1, sides=16):
    """A round-headed tunnel along Y: a rectangle 2 half_w wide and rect_h tall under a half circle."""
    prof = [(-half_w, -64.0), (half_w, -64.0), (half_w, rect_h)]
    for i in range(1, sides):
        a = math.pi * i / sides
        prof.append((half_w * math.cos(a), rect_h + half_w * math.sin(a)))
    prof.append((-half_w, rect_h))
    n = len(prof)
    verts = [(x, y0, z) for x, z in prof] + [(x, y1, z) for x, z in prof]
    faces = [tuple(range(n)), tuple(n + i for i in reversed(range(n)))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def mouth_ring(name, half_w, rect_h, y, width=40.0, depth=24.0, sides=16, mat=None):
    """A glowing frame round a round-headed opening, just proud of a face at `y` (the front is -Y)."""
    path = [(half_w, 0.0), (half_w, rect_h)]
    for i in range(1, sides):
        a = math.pi * i / sides
        path.append((half_w * math.cos(a), rect_h + half_w * math.sin(a)))
    path += [(-half_w, rect_h), (-half_w, 0.0)]
    bm = bmesh.new()
    prev = None
    for k, (x, z) in enumerate(path):
        # outward normal in the XZ plane
        if k == 0 or k == len(path) - 1:
            nx, nz = (1.0 if x > 0 else -1.0), 0.0
        else:
            cx, cz = 0.0, (rect_h if z > rect_h - 1 else z)
            nx, nz = x - cx, z - cz
            ln = math.hypot(nx, nz) or 1.0
            nx, nz = nx / ln, nz / ln
        ring = [bm.verts.new((x, y, z)), bm.verts.new((x + nx * width, y, z + nz * width)),
                bm.verts.new((x + nx * width, y - depth, z + nz * width)), bm.verts.new((x, y - depth, z))]
        if prev:
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new((prev[i], prev[j], ring[j], ring[i]))
        prev = ring
    return from_bmesh(name, bm, mat or glow_mat(name + '_glow', CYAN, 4.0))


# ---------------------------------------------------------------------------------------------------- the dish
DISH_BACK = 2000.0      # the wall is 2,048 behind the origin: keep 48 off it
# Lane D (14:25): the cleared way, 2,048 wide, runs under the dish to the Lock's hatch with the feet off it: two piers
# straddle a round-headed arch 2,048 wide (1,472 at its crown); the drum and everything above it stand 384 higher.
ARCH_W, ARCH_RECT = 1024.0, 448.0
LIFT = 384.0
DRUM_TOP = 1664.0


def dish_tiers(collision=False):
    """The collision proxy: the piers (podium and drum beside the way) and the bridge over it from 1,152."""
    out = []
    m = _sp.material('c')
    for side in (-1, 1):
        xa, xb = (-1792.0, -ARCH_W) if side < 0 else (ARCH_W, 1792.0)
        out.append(frustum(f'podium_{side}', xa, xb, -1280, DISH_BACK, 0, 384, m))
        xa2, xb2 = (-1408.0, -ARCH_W) if side < 0 else (ARCH_W, 1408.0)
        out.append(frustum(f'drum_{side}', xa2, xb2, -768, DISH_BACK - 64, 384, DRUM_TOP, m))
    out.append(frustum('bridge', -ARCH_W, ARCH_W, -768, DISH_BACK - 64, 1152, DRUM_TOP, m))
    return out


def dish_tiers_visual():
    """Podium and drum as solid blocks (battered sides; the drum's front upright so the arch's ring sits on it), cut
    through by the round-headed arch over the way (2,048 wide, 1,472 at its crown) from the front to the wall."""
    podium = frustum('podium', -1792, 1792, -1280, DISH_BACK, 0, 384, alloy_mat('kr_dish_podium', 'kr_rahull_x2.png'),
                     (96, 96, 96, 0))
    drum = frustum('drum', -1408, 1408, -768, DISH_BACK - 64, 384, DRUM_TOP, alloy_mat('kr_dish_drum'),
                   (160, 160, 0, 0))
    for ob in (podium, drum):
        boolean(ob, arch_cutter('arch', ARCH_W, ARCH_RECT, -1500, DISH_BACK + 200, sides=20))
        box_uv(ob)


def antenna_dish():
    _sp.reset()
    dish_tiers_visual()
    trim = alloy_mat('kr_dish_trim', 'kr_ratrim_x2.png')
    # trims along the podium's and the drum's top front edges
    for side in (-1, 1):       # the podium's top front edge, either side of the arch
        x0, x1 = sorted((side * (ARCH_W + 64), side * 1696))
        frustum(f'trim_384_{side}', x0, x1, -1184 - 24, -1184 + 8, 384 - 32, 384 + 16, trim)
    frustum('trim_top', -1216, 1216, -768 - 24, -768 + 8, DRUM_TOP - 40, DRUM_TOP + 16, trim)
    # the arch's cyan ring on the drum's upright front
    mouth_ring('dish_mouth', ARCH_W, ARCH_RECT, -768 - 1, width=64, sides=20)
    # turntable (octagon r 640 at y 400) and the yoke column
    tt = _sp.prism_object('turntable', 8, 640.0, DRUM_TOP, DRUM_TOP + 256.0, alloy_mat('kr_dish_tt', 'kr_rahull_x2.png'))
    tt.location = (0, 400, 0)
    bpy.context.view_layer.objects.active = tt
    bpy.ops.object.transform_apply(location=True)
    box_uv(tt)
    ring = _sp.prism_object('tt_band', 8, 664.0, DRUM_TOP + 128.0, DRUM_TOP + 192.0, trim)
    ring.location = (0, 400, 0)
    bpy.context.view_layer.objects.active = ring
    bpy.ops.object.transform_apply(location=True)
    frustum('yoke_column', -288, 288, 400 - 288, 400 + 288, DRUM_TOP + 256, 2240 + LIFT, alloy_mat('kr_dish_col'), (64, 64, 64, 64))
    # bowl: rim centre C, axis d (front and up at 50 degrees), paraboloid depth 640, shell 48
    el = math.radians(50.0)
    d = (0.0, -math.cos(el), math.sin(el))
    C = (0.0, 400.0, 2700.0 + LIFT)
    R, DEPTH, SHELL = 2048.0, 640.0, 48.0
    u = (1.0, 0.0, 0.0)
    w = (0.0, math.sin(el), math.cos(el))      # in the rim plane, up the dish
    rings, segs = 8, 32
    bm = bmesh.new()

    def pt(r_frac, ang, off):
        r = R * r_frac
        depth = DEPTH * (1 - r_frac * r_frac)   # 0 at the rim, DEPTH at the middle
        a = ang
        p = [C[i] + r * (math.cos(a) * u[i] + math.sin(a) * w[i]) - (depth + off) * d[i] for i in range(3)]
        return p

    inner, outer = [], []
    for ri in range(rings + 1):
        rf = ri / rings
        inner.append([bm.verts.new(pt(rf, 2 * math.pi * s / segs, 0.0)) for s in range(segs)] if ri else
                     [bm.verts.new(pt(0.0, 0.0, 0.0))])
        outer.append([bm.verts.new(pt(rf, 2 * math.pi * s / segs, SHELL)) for s in range(segs)] if ri else
                     [bm.verts.new(pt(0.0, 0.0, SHELL))])
    for layer, flip in ((inner, False), (outer, True)):
        for s in range(segs):
            t = (s + 1) % segs
            f = (layer[0][0], layer[1][s], layer[1][t])
            bm.faces.new(tuple(reversed(f)) if flip else f)
        for ri in range(1, rings):
            for s in range(segs):
                t = (s + 1) % segs
                f = (layer[ri][s], layer[ri + 1][s], layer[ri + 1][t], layer[ri][t])
                bm.faces.new(tuple(reversed(f)) if flip else f)
    for s in range(segs):       # the rim
        t = (s + 1) % segs
        bm.faces.new((inner[rings][t], inner[rings][s], outer[rings][s], outer[rings][t]))
    from_bmesh('bowl', bm, alloy_mat('kr_dish_bowl', 'kr_racalm_x2.png'))
    # bowl back cradle: a box from the column top to the bowl's back
    back = [C[i] - (DEPTH + SHELL) * d[i] for i in range(3)]
    frustum('cradle', -448, 448, back[1] - 192, back[1] + 256, 2200 + LIFT, back[2] + 64, alloy_mat('kr_dish_cradle'),
            (96, 96, 64, 64))
    # quadripod feed: four struts from the rim to the focus, a feed housing
    F = [C[i] + 1400.0 * d[i] for i in range(3)]
    strut_mat = alloy_mat('kr_dish_strut', 'kr_ratrim_x2.png')
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        p0 = [C[i] + 0.96 * R * (math.cos(a) * u[i] + math.sin(a) * w[i]) for i in range(3)]
        bm = bmesh.new()
        ax = [F[i] - p0[i] for i in range(3)]
        ln = math.sqrt(sum(c * c for c in ax))
        ax = [c / ln for c in ax]
        side = [ax[1] * 0 - ax[2] * 1, ax[2] * 0 - ax[0] * 0, ax[0] * 1 - ax[1] * 0]   # ax x (0,1,0)... any normal
        side = [ax[1] * 1 - ax[2] * 0, ax[2] * 0 - ax[0] * 1, 0.0]
        sl = math.sqrt(sum(c * c for c in side)) or 1.0
        side = [c / sl for c in side]
        up = [ax[1] * side[2] - ax[2] * side[1], ax[2] * side[0] - ax[0] * side[2], ax[0] * side[1] - ax[1] * side[0]]
        hw = 40.0
        quad = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
        r0 = [bm.verts.new([p0[i] + hw * (sx * side[i] + sy * up[i]) for i in range(3)]) for sx, sy in quad]
        r1 = [bm.verts.new([F[i] + hw * (sx * side[i] + sy * up[i]) for i in range(3)]) for sx, sy in quad]
        bm.faces.new(r0)
        bm.faces.new(list(reversed(r1)))
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((r0[i], r1[i], r1[j], r0[j]))
        from_bmesh(f'strut_{k}', bm, strut_mat)
    bm = bmesh.new()
    housing = []
    for e, off in ((0, -200.0), (1, 260.0)):
        rr = 170.0 if e == 0 else 120.0
        housing.append([bm.verts.new([F[i] + off * d[i] + rr * (math.cos(2 * math.pi * s / 10) * u[i] +
                                                                math.sin(2 * math.pi * s / 10) * w[i])
                                      for i in range(3)]) for s in range(10)])
    bm.faces.new(list(reversed(housing[0])))
    bm.faces.new(housing[1])
    for s in range(10):
        t = (s + 1) % 10
        bm.faces.new((housing[0][s], housing[0][t], housing[1][t], housing[1][s]))
    from_bmesh('feed', bm, alloy_mat('kr_dish_feed', 'kr_rahull_x2.png'))
    lamp = bmesh.new()
    bmesh.ops.create_icosphere(lamp, subdivisions=1, radius=56.0)
    for v in lamp.verts:
        v.co.x += F[0] + 290 * d[0]
        v.co.y += F[1] + 290 * d[1]
        v.co.z += F[2] + 290 * d[2]
    from_bmesh('feed_lamp', lamp, glow_mat('kr_dish_lamp', CYAN, 5.0, pulse=[0.5, 4.0]))
    # icicles on the low half of the rim
    bm = bmesh.new()
    rng = random.Random(41)
    for s in range(48):
        a = 2 * math.pi * s / 48
        if math.sin(a) > -0.2:
            continue
        p = [C[i] + (R + 8) * (math.cos(a) * u[i] + math.sin(a) * w[i]) for i in range(3)]
        cone(bm, p[0], p[1], p[2] + 8, rng.uniform(120, 300), rng.uniform(22, 40), sides=5, seed=s)
    from_bmesh('icicles', bm, ice_mat('kr_dish_ice', 0.75))
    _sp.export('kr_antenna_dish')


def antenna_dish_collision():
    _sp.reset()
    dish_tiers(collision=True)
    frustum('column', -640, 640, 400 - 640, 400 + 640, DRUM_TOP, 2240 + LIFT, _sp.material('c'))
    _sp.export('kr_antenna_dish_collision')


# ------------------------------------------------------------------------------------------------------ the fins
def fin_body():
    """The fin of rind_v6 (stint 3, after the contact sheet): a hexagonal section, flat back on the wall line (y +192),
    its front 576 proud at the foot and both ends flaring; it tapers to 96 deep and 320 long at the tip. The glowing
    strip runs up the leading (-x) edge."""
    W, H, N = 2560.0, 5120.0, 14
    slices = []
    for k in range(N + 1):
        t = k / N
        xf = -W / 2 + (W - 320.0) * math.sqrt(t)
        xb = W / 2 - 160.0 * t - 520.0 * (1 - (1 - t) ** 3) * (t < 1)
        xb = max(xb, xf + 320.0)
        front = 576.0 * (1 - t) ** 1.6 + 48.0 * t
        back = 192.0 * (1 - t) + 48.0 * t
        slices.append((xf, xb, front, back, H * t))
    bm = bmesh.new()
    rows = []
    for xf, xb, front, back, z in slices:
        w = xb - xf
        ym = (back - front) / 2
        rows.append([bm.verts.new(p) for p in ((xf, ym, z), (xf + 0.28 * w, -front, z), (xb - 0.28 * w, -front, z),
                                               (xb, ym, z), (xb - 0.2 * w, back, z), (xf + 0.2 * w, back, z))])
    n = 6
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    # the glowing edges (lane T, 18:2x: the strip must read from the front too): a slim three-sided prism wrapped
    # round the leading and the trailing edge, 72 across, so it shows from the front, the side and above
    edge = bmesh.new()
    for lead in (True, False):
        rows = []
        for xf, xb, front, back, z in slices:
            x0, ym, s = (xf, (back - front) / 2, 1.0) if lead else (xb, (back - front) / 2, -1.0)
            rows.append([edge.verts.new((x0 - s * 14, ym, z)), edge.verts.new((x0 + s * 30, ym - 36, z)),
                         edge.verts.new((x0 + s * 30, ym + 36, z))])
        for a, b in zip(rows, rows[1:]):
            for i in range(3):
                j = (i + 1) % 3
                edge.faces.new((a[i], a[j], b[j], b[i]))
    return bm, edge


def radiator_fin(door=False):
    _sp.reset()
    bm, edge = fin_body()
    fin = from_bmesh('fin', bm, alloy_mat('kr_fin_alloy'))
    # open prisms: drawn from both sides, so the strip lights whichever way its faces came out
    from_bmesh('fin_edge', edge, _sp.material('kr_fin_glow', color=(*GREEN, 1.0), emit_color=(*GREEN, 1.0),
                                              emit_strength=4.0, roughness=0.3, double=True))
    name = 'kr_radiator_fin'
    if door:
        hw, rect = 448.0, 576.0
        # a portal block at the foot (the round door bulges from the fin in rind_v6), the tunnel through both
        portal = frustum('portal', -576, 576, -640, 0, 0, 1216, alloy_mat('kr_fin_portal'))
        for ob in (fin, portal):
            boolean(ob, arch_cutter('door_cut', hw, rect, -900, 400))
            box_uv(ob)
        mouth_ring('fin_mouth', hw, rect, -641.0, width=56)
        name = 'kr_radiator_fin_door'
    _sp.export(name)


# ------------------------------------------------------------------------------------------------- the gate ring
def gate_ring():
    _sp.reset()
    ZC, R1, R0, DY = 720.0, 640.0, 448.0, 160.0
    a0, a1, segs = math.radians(-52), math.radians(232), 36
    alloy = alloy_mat('kr_gate_alloy', 'kr_racalm_x2.png')
    bm = bmesh.new()
    rows = []
    for s in range(segs + 1):
        a = a0 + (a1 - a0) * s / segs
        c, sn = math.cos(a), math.sin(a)
        rows.append([bm.verts.new((R1 * c, -DY, ZC + R1 * sn)), bm.verts.new((R1 * c, DY, ZC + R1 * sn)),
                     bm.verts.new((R0 * c, DY, ZC + R0 * sn)), bm.verts.new((R0 * c, -DY, ZC + R0 * sn))])
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((a[i], b[i], b[j], a[j]))
    from_bmesh('ring', bm, alloy)
    # the glowing inner band, segmented (gaps every sixth step) as in r01
    band = bmesh.new()
    for s in range(segs):
        if s % 6 == 5:
            continue
        aa = a0 + (a1 - a0) * s / segs
        bb = a0 + (a1 - a0) * (s + 1) / segs
        r = R0 - 6
        q = [band.verts.new((r * math.cos(aa), -96, ZC + r * math.sin(aa))),
             band.verts.new((r * math.cos(aa), 96, ZC + r * math.sin(aa))),
             band.verts.new((r * math.cos(bb), 96, ZC + r * math.sin(bb))),
             band.verts.new((r * math.cos(bb), -96, ZC + r * math.sin(bb)))]
        band.faces.new(q)
    from_bmesh('band', band, glow_mat('kr_gate_band', ICE_GLOW, 4.5, pulse=[0.75, 3.0]))
    # feet: a pier under each end of the ring, a lower step outside it, verdigris trims, cyan slits
    pier = alloy_mat('kr_gate_pier')
    trim = alloy_mat('kr_gate_trim', 'kr_ratrim_x2.png')
    slit = glow_mat('kr_gate_slit', CYAN, 4.0)
    for side in (-1, 1):
        x0, x1 = sorted((side * 300.0, side * 760.0))
        frustum(f'pier_{side}', x0, x1, -288, 288, 0, 560, pier, (24, 24, 48, 48))
        xs0, xs1 = sorted((side * 760.0, side * 960.0))
        frustum(f'step_{side}', xs0, xs1, -224, 224, 0, 224, pier, (0, 0, 32, 32) if side < 0 else (0, 0, 32, 32))
        frustum(f'trim_{side}', x0 + 8, x1 - 8, -296, 296, 300, 340, trim)
        for y in (-292.0, 292.0):
            xm = side * 600.0
            sy = -1 if y < 0 else 1
            frustum(f'slit_{side}_{sy}', xm - 18, xm + 18, y - 6 if sy < 0 else y - 2, y + 2 if sy < 0 else y + 6,
                    96, 260, slit)
    _sp.export('kr_gate_ring')


# -------------------------------------------------------------------------------------------- the frozen river
def spill_arch():
    _sp.reset()
    rng = random.Random(7)
    TOP = 2560.0
    # the wave's cross-section in (y, z), counter-clockwise seen from +x: back foot, back, crest, the curl, its
    # underside, the hollow front face, the front foot (the last edge, foot to foot, is the underside)
    prof = [(384, 0), (360, 900), (300, 1600), (160, 2150), (-40, 2470), (-220, 2560), (-372, 2420), (-330, 2250),
            (-210, 2200), (-170, 1700), (-230, 900), (-330, 300), (-384, 0)]
    # stations across the canyon; the tunnel (an ellipse 1,024 wide and 1,280 tall) is the sections' foot rising
    xs = [-768, -700, -620, -560, -524, -512, -508, -496, -470, -430, -370, -290, -190, -95, 0]
    xs = xs + [-x for x in reversed(xs[:-1])]

    def foot(x):
        return 1280.0 * math.sqrt(max(0.0, 1 - (x / 512.0) ** 2)) if abs(x) < 512 else 0.0

    bm = bmesh.new()
    rows = []
    jit = {}
    for k, x in enumerate(xs):
        f = 1.0 - 0.14 * (x / 768.0) ** 2
        lean = 40.0 * math.sin(k * 0.7)
        zb = foot(x)
        row = []
        for i, (y, z) in enumerate(prof):
            key = (round(x), i)
            if key not in jit:
                jit[key] = (rng.uniform(-24, 24) if 0 < i < len(prof) - 1 else 0.0,
                            rng.uniform(-36, 36) if 0 < z < 2500 else 0.0)
            jy, jz = jit[key]
            top = TOP * f
            zz = zb + (z * f + jz) * (top - zb) / top
            yy = y + jy + (lean if z > 1800 else 0.0)
            row.append(bm.verts.new((x, yy, max(zb, min(TOP, zz)))))
        rows.append(row)
    n = len(prof)
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    from_bmesh('wave', bm, ice_mat('kr_spill_ice', 0.55, double=True))
    # spray: cones along the curl's lip, pointing forward and up
    sp = bmesh.new()
    for k in range(26):
        x = -720 + 1440 * k / 25 + rng.uniform(-30, 30)
        f = 1.0 - 0.14 * (x / 768.0) ** 2
        zb = foot(x)
        top = TOP * f
        y, z = -300 + rng.uniform(-40, 40), zb + 2420 * f * (top - zb) / top + rng.uniform(-60, 40)
        length = rng.uniform(140, 320)
        tip = (x + rng.uniform(-60, 60), y - length * 0.7, min(TOP + 120, z + length * 0.6))
        ring = []
        r = rng.uniform(28, 52)
        for i in range(5):
            a = 2 * math.pi * i / 5
            ring.append(sp.verts.new((x + r * math.cos(a), y + r * math.sin(a) * 0.6, z + r * math.sin(a) * 0.8)))
        tv = sp.verts.new(tip)
        sp.faces.new(list(reversed(ring)))
        for i in range(5):
            sp.faces.new((ring[i], ring[(i + 1) % 5], tv))
    from_bmesh('spray', sp, ice_mat('kr_spill_spray', 0.7))
    _sp.export('kr_spill_arch')


if __name__ == '__main__':
    which = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    jobs = {'dish': lambda: (antenna_dish(), antenna_dish_collision()),
            'fin': lambda: (radiator_fin(False), radiator_fin(True)),
            'gate': gate_ring, 'spill': spill_arch}
    for key in which or list(jobs):
        jobs[key]()
