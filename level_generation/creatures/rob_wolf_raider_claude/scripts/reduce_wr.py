"""Triangle budget after weighting (README item 6): the rider's head and neck, arms (faces all on B_Head/B_Neck or the
arm bones), the grafted hands, the saddle horn and the wolf's small parts (eyes, studs, teeth: group 1) are protected; everything else (wolf body, tack, the
rest of the rider) is collapsed (Blender Decimate, collapse, weights carried) to reach the target. Then degenerate
faces dissolved, triangulated, weights limited to 4 and normalised. Integer point attributes (group, piece,
graft_hand) are re-copied from the nearest original vertex of the same group so the labels stay exact.
Reports triangles per region, open and non-manifold edges of the wolf body, and saves the blend and a check GLB.
Args: <in blend> <out blend> <report json> <check glb> <target tris>"""
import json
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wr_common as W  # noqa: E402

IN, OUT, REP, GLB, TARGET = W.args()[:5]
TARGET = int(TARGET)
bpy.ops.wm.open_mainfile(filepath=IN)
sc = bpy.context.scene
rig = bpy.data.objects['MM9_Rig']
body = bpy.data.objects['Body']
me = body.data
if rig.animation_data:
    keep_action = rig.animation_data.action
    rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
rep = {}
BONES = set(rig.data.bones.keys())


def dominant(v, names):
    best = max((x for x in v.groups if names.get(x.group) in BONES), key=lambda x: x.weight, default=None)
    return names[best.group] if best else ''


def iattr(m, name):
    a = np.zeros(len(m.vertices), np.int32)
    m.attributes[name].data.foreach_get('value', a)
    return a


def tris(m):
    return sum(len(p.vertices) - 2 for p in m.polygons)


def region_counts(m):
    g = iattr(m, 'group')
    gh = iattr(m, 'graft_hand')
    names = {vg.index: vg.name for vg in body.vertex_groups}
    dom = np.array([dominant(v, names) for v in m.vertices])
    out = {'tris': tris(m)}
    T = []
    for p in m.polygons:
        v = list(p.vertices)
        for k in range(1, len(v) - 1):
            T.append((v[0], v[k], v[k + 1]))
    T = np.array(T)
    tg = g[T[:, 0]]
    for k, nm in enumerate(('wolf_body', 'wolf_small', 'tack', 'rider')):
        out[nm] = int((tg == k).sum())
    rid = tg == 3
    out['rider_head_neck'] = int((rid & np.isin(dom[T], ['B_Head', 'B_Neck']).all(1)).sum())
    out['rider_hands'] = int((rid & (gh[T] > 0).all(1)).sum())
    return out


rep['before'] = region_counts(me)
g0 = iattr(me, 'group')
co0 = np.array([v.co[:] for v in me.vertices])
labels0 = {nm: iattr(me, nm) for nm in ('group', 'piece', 'graft_hand')}
names = {vg.index: vg.name for vg in body.vertex_groups}
prot = np.zeros(len(me.vertices), bool)
pc0 = labels0['piece']
# kept whole: the rider's head and neck, both arms (the elbow and wrist skin rings of the arm gate), the hands, the
# wolf's small parts and the saddle horn (the left hand's grip surface)
ARM_KEEP = {'B_Head', 'B_Neck'} | {f'B_{s}_{b}' for s in 'LR' for b in ('UpperArm', 'Forearm', 'Hand')}
gh = labels0['graft_hand']
for v in me.vertices:
    nm = dominant(v, names)
    if (g0[v.index] == 3 and nm in ARM_KEEP) or gh[v.index] > 0 or g0[v.index] == 1 or \
            (g0[v.index] == 2 and pc0[v.index] == 2):
        prot[v.index] = True
# protected faces: every vertex protected; their count is kept
pf = sum(len(p.vertices) - 2 for p in me.polygons if prot[list(p.vertices)].all())
free = tris(me) - pf
vg = body.vertex_groups.new(name='protect')
vg.add([int(i) for i in np.nonzero(prot)[0]], 1.0, 'REPLACE')
ratio = max(0.05, min(1.0, (TARGET - pf) / free))
rep['protected_tris'] = int(pf)
rep['ratio'] = round(ratio, 4)
bpy.context.view_layer.objects.active = body
for o in bpy.data.objects:
    o.select_set(o is body)
m = body.modifiers.new('dec', 'DECIMATE')
m.decimate_type = 'COLLAPSE'
m.ratio = ratio
m.use_collapse_triangulate = True
m.vertex_group = 'protect'
m.invert_vertex_group = True
m.vertex_group_factor = 1.0
bpy.ops.object.modifier_move_to_index(modifier='dec', index=0)
bpy.ops.object.modifier_apply(modifier='dec')
body.vertex_groups.remove(body.vertex_groups['protect'])
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-4)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.to_mesh(me)
bm.free()
for p in me.polygons:
    p.use_smooth = True
# labels: decimation never joins two connected pieces, so group and piece are voted per connected component from
# the nearest original vertices; graft_hand from the nearest original vertex of the same group
kd = KDTree(len(co0))
for i, c in enumerate(co0):
    kd.insert(c, i)
kd.balance()
n = len(me.vertices)
fd = [kd.find(v.co) for v in me.vertices]
near = np.array([x[1] for x in fd])
dist = np.array([x[2] for x in fd])
parent = np.arange(n)


def root(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


for e in me.edges:
    a_, b_ = root(e.vertices[0]), root(e.vertices[1])
    if a_ != b_:
        parent[a_] = b_
comp = np.array([root(i) for i in range(n)])
newg = np.zeros(n, np.int32)
newp = np.zeros(n, np.int32)
for c in np.unique(comp):
    idx = np.nonzero(comp == c)[0]
    newg[idx] = np.bincount(labels0['group'][near[idx]]).argmax()
    newp[idx] = np.bincount(labels0['piece'][near[idx]]).argmax()
newh = np.zeros(n, np.int32)
for k in np.unique(newg):
    src = np.nonzero(labels0['group'] == k)[0]
    kk = KDTree(len(src))
    for j, i in enumerate(src):
        kk.insert(co0[i], j)
    kk.balance()
    for i in np.nonzero(newg == k)[0]:
        newh[i] = labels0['graft_hand'][src[kk.find(me.vertices[int(i)].co)[1]]]
me.attributes['group'].data.foreach_set('value', newg)
me.attributes['piece'].data.foreach_set('value', newp)
me.attributes['graft_hand'].data.foreach_set('value', newh)
rep['label_nearest_max_cm'] = round(float(dist.max()) * 100, 2)
rep['label_vote_disagree'] = int((newg != labels0['group'][near]).sum())
rep['components'] = int(len(np.unique(comp)))
# weights: at most 4, normalised
bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
bpy.ops.object.mode_set(mode='OBJECT')
rep['after'] = region_counts(me)
# wolf body topology
g1 = iattr(me, 'group')
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
op, nmf = 0, 0
for e in bm.edges:
    if all(g1[v.index] == 0 for v in e.verts):
        lf = [f for f in e.link_faces if all(g1[v.index] == 0 for v in f.verts)]
        if len(lf) == 1:
            op += 1
        elif len(lf) > 2:
            nmf += 1
bm.free()
rep['wolf_body_open_edges'] = op
rep['wolf_body_nonmanifold_edges'] = nmf
unw = sum(1 for v in me.vertices if not v.groups)
rep['unweighted'] = unw
rep['max_influences'] = max(len(v.groups) for v in me.vertices)
rep['verts'] = n
if rig.animation_data:
    rig.animation_data.action = bpy.data.actions['Standing']
sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
for o in bpy.data.objects:
    o.select_set(o in (body, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=GLB, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_materials='NONE',
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True)
print('EXPORTED', GLB)
json.dump(rep, open(REP, 'w'), indent=1)
print('REDUCE', json.dumps(rep))
