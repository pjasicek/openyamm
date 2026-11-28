"""Graft gates (inside = nearest-face sign confirmed by an outward local surface crossing) on every clip: interpenetration between graft faces and host parts of other bones, and the floor.
-- <blend> <mesh name> <rig name> [json out]
For every clip, every second frame: deform the mesh; graft vertices inside host faces skinned to another bone, and host
vertices inside graft faces of another bone (signed distance by the nearest face normal, within 12 cm); the lowest
graft and host points. Depths are reported beyond the rest pose's own (a graft pressed into its socket at rest)."""
import bpy, json, os, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(__file__))
from common import args

a = args()
bpy.ops.wm.open_mainfile(filepath=a[0])
ob, rig = bpy.data.objects[a[1]], bpy.data.objects[a[2]]
out = a[3] if len(a) > 3 else None
me = ob.data
graft = np.zeros(len(me.polygons), int)
if 'graft' in me.attributes:
    me.attributes['graft'].data.foreach_get('value', graft)
nv = len(me.vertices)
dom = np.full(nv, -1)
best = np.zeros(nv)
for v in me.vertices:
    for g in v.groups:
        if g.weight > best[v.index]:
            best[v.index], dom[v.index] = g.weight, g.group
tri = [tuple(p.vertices) for p in me.polygons]
vg_graft = np.zeros(nv, bool)
for f, t in enumerate(tri):
    if graft[f]:
        vg_graft[list(t)] = True
face_bone = np.array([np.bincount(dom[list(t)], minlength=1).argmax() for t in tri])
bones = sorted(set(face_bone))
names = {g.index: g.name for g in ob.vertex_groups}


def positions():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    m = ev.to_mesh()
    co = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get('co', co)
    ev.to_mesh_clear()
    co = co.reshape(-1, 3)
    mw = np.array(ob.matrix_world)
    return co @ mw[:3, :3].T + mw[:3, 3]


def trees(co, faces_mask):
    out = {}
    for b in bones:
        sel = [tri[f] for f in np.nonzero(faces_mask & (face_bone == b))[0]]
        if sel:
            out[b] = BVHTree.FromPolygons([tuple(c) for c in co], sel, all_triangles=True)
    return out


def inside_depth(tree, point):
    """A point beneath the nearest face must cross an outward-facing sheet along its normal.
    
    The grafts have open roots. Counting crossings to infinity depends on where the open root
    falls along that ray. Limiting the ray to the local contact also rejects points beyond a rim.
    """
    loc, normal, _, distance = tree.find_nearest(point, 0.12)
    if loc is None or distance < 1e-8:
        return 0.0
    signed = (point - loc).dot(normal)
    if signed >= 0:
        return 0.0
    hit, hit_normal, _, _ = tree.ray_cast(point, normal, distance + 1e-5)
    return -signed if hit is not None and hit_normal.dot(normal) > 0 else 0.0


def depth_inside(co, verts, tree_map, vbone):
    worst = np.zeros(len(verts))
    global LAST_INTO
    LAST_INTO = np.full(len(verts), -1)
    for i, v in enumerate(verts):
        p = Vector(co[v])
        for b, t in tree_map.items():
            if b == vbone[v]:
                continue
            penetration = inside_depth(t, p)
            if penetration > worst[i]:
                worst[i] = penetration
                LAST_INTO[i] = b
    return worst


gv = np.nonzero(vg_graft)[0]
print('GRAFT_VERTS_BY_BONE', {names[b]: int((dom[gv] == b).sum()) for b in set(dom[gv])})
hv = np.nonzero(~vg_graft)[0]
host_faces = graft == 0


def measure():
    co = positions()
    ht, gt = trees(co, host_faces), trees(co, ~host_faces)
    d1 = depth_inside(co, gv, ht, dom)
    i1 = LAST_INTO.copy()
    d2 = depth_inside(co, hv[::2], gt, dom)
    measure.into = (i1, LAST_INTO.copy())
    return co, d1, d2


rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
co0, r1, r2 = measure()
# Witnesses 1.5 mm behind and in front of random graft faces exercise the same test as the clip measurements.
gt0 = trees(co0, ~host_faces)
rng = np.random.default_rng(1)
ok_in = ok_out = n_t = 0
for f in rng.choice(np.nonzero(~host_faces)[0], 200):
    t = gt0[face_bone[f]]
    pts = [Vector(co0[k]) for k in tri[f]]
    c = (pts[0] + pts[1] + pts[2]) / 3
    nn = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
    for sign, acc in ((-1, 'in'), (1, 'out')):
        q = c + nn * 0.0015 * sign
        inside = inside_depth(t, q) > 0
        if acc == 'in':
            ok_in += inside
        else:
            ok_out += not inside
    n_t += 1
print('SELFTEST inside detected %d/%d, outside clear %d/%d' % (ok_in, n_t, ok_out, n_t))
res = {'rest': {'graft_in_host_max_cm': round(float(r1.max()) * 100, 2), 'host_in_graft_max_cm': round(float(r2.max()) * 100, 2)}}
res['self_test'] = {'samples': n_t, 'inside': ok_in, 'outside': ok_out}
if min(ok_in, ok_out) < 0.95 * n_t:
    raise RuntimeError('local surface test missed over five percent of the witness points')
print('REST', res['rest'])
sc = bpy.context.scene
for act in sorted(bpy.data.actions, key=lambda x: x.name):
    rig.animation_data.action = act
    if len(act.slots):
        rig.animation_data.action_slot = act.slots[0]
    f0, f1 = [int(round(x)) for x in act.frame_range]
    w1 = w2 = 0.0
    wf1 = wf2 = None
    zg, zh = 9.0, 9.0
    for f in range(f0, f1 + 1, 2):
        sc.frame_set(f)
        co, d1, d2 = measure()
        n1 = np.maximum(d1 - r1, 0)
        n2 = np.maximum(d2 - r2, 0)
        if n1.max() > w1:
            w1, wf1 = float(n1.max()), (f, names.get(dom[gv[n1.argmax()]]), 'into', names.get(measure.into[0][n1.argmax()]),
                                        'rest_xyz', [round(float(x), 3) for x in co0[gv[n1.argmax()]]])
        if n2.max() > w2:
            w2, wf2 = float(n2.max()), (f, names.get(dom[hv[::2][n2.argmax()]]), 'into', names.get(measure.into[1][n2.argmax()]), 'rest_xyz', [round(float(x), 3) for x in co0[hv[::2][n2.argmax()]]])
        zg = min(zg, float(co[gv, 2].min()))
        zh = min(zh, float(co[hv, 2].min()))
    r = {'frames': [f0, f1], 'graft_into_host_cm': round(w1 * 100, 2), 'at': wf1, 'host_into_graft_cm': round(w2 * 100, 2),
         'at2': wf2, 'graft_min_z_cm': round(zg * 100, 2), 'host_min_z_cm': round(zh * 100, 2)}
    res[act.name] = r
    print('CLIP', act.name, r)
if out:
    json.dump(res, open(out, 'w'), indent=1)
