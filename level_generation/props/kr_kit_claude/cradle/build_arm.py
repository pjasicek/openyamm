"""The Cradle arm's two parts at rest (folded), in the rows' asset space (map units, Blender axes; the rows draw at
scale 1): export/kr_cradle_arm_upper.glb (shoulder ball, upper arm, elbow ball) and export/kr_cradle_arm_fore.glb
(forearm and shower nozzle); export/kr_cradle_arm_fore_water.glb is the forearm with the water stream (the sapling
row's, which idles in `water`), the stream authored so that it falls from the nozzle to the soil in the water pose.
arm_clips.py then adds the clips. Usage: blender -b --factory-startup --python build_arm.py"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'kr_structures_claude', 'setpieces'))
import _sp  # noqa: E402
import arm_kin as K  # noqa: E402

EXPORT = os.path.join(HERE, '..', 'export')


def mats():
    # Verdigris links with brass hinge discs (intended view first_v6).
    return {'link': _sp.material('kr_cradle_arm_verdigris', color=(0.22, 0.42, 0.33, 1.0), roughness=0.55,
                                 metallic=0.3),
            'brass': _sp.material('kr_cradle_arm_brass', color=(0.55, 0.42, 0.18, 1.0), roughness=0.4, metallic=0.8),
            'water': _sp.material('kr_cradle_water', color=(0.6, 0.8, 1.0, 0.45), blend=True, double=True,
                                  roughness=0.1, extras={'openyamm_uv_scroll': [0.0, -1.2]})}


def tube(name, p0, p1, r0, r1, mat, sides=10):
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a).normalized()
    bm = bmesh.new()
    rings = []
    for p, r in ((p0, r0), (p1, r1)):
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * i / sides) + b * math.sin(2 * math.pi * i / sides)) * r)
                      for i in range(sides)])
    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[1])
    return finish(name, bm, mat)


def ball(name, c, r, mat, subdiv=2):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    for v in bm.verts:
        v.co += Vector(c)
    return finish(name, bm, mat)


def finish(name, bm, mat):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    uv = me.uv_layers.new(name='UVMap')
    for li in range(len(uv.data)):
        uv.data[li].uv = (0.5, 0.5)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def join(name):
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    for o in bpy.context.scene.objects:
        o.select_set(o in obs)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    obs[0].name = name
    obs[0].data.name = name
    return obs[0]


def bar(name, p0, p1, h0, h1, thick, mat):
    """A flat link plate from p0 to p1 in the vertical plane through both (intended view first_v6): h across the
    link in that plane, `thick` across it; the ends rounded by the hinge discs."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    n = np.array([-d[1], d[0], 0.0])
    n = n / max(np.linalg.norm(n), 1e-6)
    u = np.cross(n, d)
    bm = bmesh.new()
    vs = []
    for p, h in ((p0, h0), (p1, h1)):
        for su, sn in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vs.append(bm.verts.new(tuple(p + u * su * h / 2 + n * sn * thick / 2)))
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([vs[i] for i in f])
    return finish(name, bm, mat)


def disc(name, c, axis_dir, r, width, mat, sides=16):
    a = np.array(axis_dir, float)
    a /= np.linalg.norm(a)
    c = np.array(c, float)
    return tube(name, tuple(c - a * width / 2), tuple(c + a * width / 2), r, r, mat, sides=sides)


def hinge_axis(p0, p1):
    d = np.array(p1, float) - np.array(p0, float)
    n = np.array([-d[1], d[0], 0.0])
    return n / max(np.linalg.norm(n), 1e-6)


def upper():
    _sp.reset()
    m = mats()
    e, _ = K.joints(K.FOLDED)
    ax = hinge_axis(K.B, e)
    disc('shoulder', K.B, ax, 27, 30, m['brass'])
    bar('upper', K.B, e, 40, 32, 16, m['link'])
    disc('elbow', e, ax, 22, 26, m['brass'])
    join('kr_cradle_arm_upper')
    _sp.export('kr_cradle_arm_upper', EXPORT)


def fore(with_water):
    _sp.reset()
    m = mats()
    e, t = K.joints(K.FOLDED)
    d = (t - e) / np.linalg.norm(t - e)
    side = hinge_axis(K.B, e) * 16.0      # beside the upper link, not in its plane
    bar('fore', e + side, t - d * 6 + side, 30, 22, 12, m['link'])
    # The shower head at the tip, its face turned down in the water pose.
    _, mf = K.transforms(K.WATER)
    down_rest = np.linalg.inv(mf)[:3, :3] @ np.array([0, 0, -1.0])
    tube('neck', t - d * 14 + side, t + d * 4 + side, 9, 10, m['brass'])
    head = t + d * 2 + side
    tube('head', head, head + down_rest * 12, 11, 19, m['brass'], sides=12)
    if with_water:
        # The stream in the water pose (nozzle face to the soil), carried back into rest space.
        ew, tw = K.joints(K.WATER)
        top = tw + np.array([0, 0, -14.0])
        foot = np.array([tw[0] * 0.75, tw[1] * 0.75, K.H_SOIL])
        inv = np.linalg.inv(mf)
        to_rest = lambda p: (inv @ np.append(p, 1.0))[:3]  # noqa: E731
        s = 8
        v, f, uv = [], [], []
        for (c, r) in ((top, 6.0), (foot, 24.0)):
            cr = to_rest(c)
            ax_up = inv[:3, :3] @ np.array([0, 0, 1.0])
            a = np.cross(ax_up, [1.0, 0, 0])
            a /= np.linalg.norm(a)
            b = np.cross(ax_up, a)
            for i in range(s):
                q = 2 * math.pi * i / s
                v.append(tuple(cr + (a * math.cos(q) + b * math.sin(q)) * r))
        for i in range(s):
            j = (i + 1) % s
            f.append((i, j, s + j, s + i))
            uv.append([(i / s, 0), ((i + 1) / s, 0), ((i + 1) / s, 3), (i / s, 3)])
        _sp.mesh_object('stream', v, f, uv, [m['water']])
    name = 'kr_cradle_arm_fore_water' if with_water else 'kr_cradle_arm_fore'
    join(name)
    _sp.export(name, EXPORT)


upper()
fore(False)
fore(True)
print('ARM_PARTS done; joints folded', [list(np.round(x, 1)) for x in K.joints(K.FOLDED)],
      'water', [list(np.round(x, 1)) for x in K.joints(K.WATER)])
