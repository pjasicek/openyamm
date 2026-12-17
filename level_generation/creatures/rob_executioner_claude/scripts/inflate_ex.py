"""Executioner: the heavier build of the masters (coordinator: keep the heavier body). Meshy's figure came out at the
devil's girth (compare_bodies.py after the centreline warp: torso -0.1 cm, upper arm +0.1, thigh +0.8), while L1's
gate measured the masters' arms, shoulders and legs 20-40 px (3-6 cm) outside the devil's outline. In the bind pose,
on the UV'd body (UVs kept: a centimetre or two changes chart areas little), every skin vertex (part 1; not the
grafted hands, the head or the feet) moves out along its normal by the weighted sum of per-bone amounts (AMT, metres),
faded to 0 within FADE of the grafted hand pieces and of the ankle; the armour and skirt pieces move with the
displacement of their nearest skin vertex. Then the two Meshy uploads are written again from the new positions
(body: every face on UVMap; head: the head faces on HeadUV, as uv_ad.py).
Args: <uv blend> <out blend> <body upload glb> <head upload glb> <report json>"""
import bpy, bmesh, sys, os, json
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
IN, OUT, UP_BODY, UP_HEAD, REP = sys.argv[sys.argv.index('--') + 1:]
B = 'Bip01 '
AMT = {'UpperArm': 0.015, 'Clavicle': 0.010, 'Forearm': 0.010, 'Spine2': 0.008, 'Spine1': 0.006, 'Spine': 0.005,
       'Pelvis': 0.004, 'Thigh': 0.014, 'Calf': 0.010, 'Neck': 0.002}
FADE = 0.08
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data; n = len(me.vertices)
assert np.allclose(np.array(body.matrix_world), np.eye(4), atol=1e-6), 'Body not at identity'
P = np.array([v.co[:] for v in me.vertices]); N = np.array([v.normal[:] for v in me.vertices])


def face_attr(name):
    a = np.zeros(len(me.polygons), np.int64); me.attributes[name].data.foreach_get('value', a); return a


part = face_attr('part'); hand = face_attr('hand'); headf = face_attr('head')
vpart = np.zeros(n, int); vhand = np.zeros(n, bool); vhead = np.zeros(n, bool)
for p in me.polygons:
    for v in p.vertices:
        vpart[v] = part[p.index]
        vhand[v] |= bool(hand[p.index]); vhead[v] |= bool(headf[p.index])
gname = {g.index: g.name for g in body.vertex_groups}
amt = np.zeros(n); footw = np.zeros(n)
for v in me.vertices:
    for g in v.groups:
        nm = gname[g.group]
        if not nm.startswith(B):
            continue
        key = nm[len(B):].split(' ', 1)[-1] if nm[len(B):][:2] in ('L ', 'R ') else nm[len(B):]
        if key in AMT: amt[v.index] += g.weight * AMT[key]
        if key.startswith('Foot') or key.startswith('Toe'): footw[v.index] += g.weight
J = {b.name: np.array(rig.matrix_world @ b.head_local) for b in rig.data.bones}
skin = (vpart == 1) & ~vhand & ~vhead
# fades: near the grafted hands and the ankles, and wherever the foot holds weight
hv = P[vhand]
kd = KDTree(len(hv))
for i, p in enumerate(hv): kd.insert(Vector(p), i)
kd.balance()
dh = np.array([kd.find(Vector(p))[2] for p in P])
s = np.clip(dh / FADE, 0, 1); fade = s * s * (3 - 2 * s)
ank = np.minimum(np.linalg.norm(P - J[B + 'L Foot'], axis=1), np.linalg.norm(P - J[B + 'R Foot'], axis=1))
s = np.clip((ank - 0.04) / FADE, 0, 1); fade *= s * s * (3 - 2 * s)
fade *= np.clip(1 - footw, 0, 1)
D = np.zeros_like(P)
D[skin] = (N[skin] * (amt[skin] * fade[skin])[:, None])
# smooth the skin displacement once over 2.5 cm (normals of a low-poly mesh are noisy)
ks = KDTree(int(skin.sum())); sid = np.nonzero(skin)[0]
for i, j in enumerate(sid): ks.insert(Vector(P[j]), i)
ks.balance()
D2 = D.copy()
for j in sid:
    nb = [sid[k] for (_, k, _) in ks.find_range(Vector(P[j]), 0.025)]
    D2[j] = D[nb].mean(0)
D = D2
# armour, skirt, horns-excluded pieces ride with their nearest skin vertex (horns and head pieces stay)
rid = np.nonzero((vpart != 1) & ~np.isin(vpart, (2, 8)) & ~vhand)[0]
for j in rid:
    _, k, _ = ks.find(Vector(P[j])); D[j] = D[sid[k]]
NP = P + D
me.vertices.foreach_set('co', NP.astype(np.float32).ravel()); me.update()
mv = np.linalg.norm(D, axis=1)
rep = {'skin_vertices': int(skin.sum()), 'moved_cm_skin': {'median': round(float(np.median(mv[skin])) * 100, 2),
                                                           'p90': round(float(np.quantile(mv[skin], 0.9)) * 100, 2),
                                                           'max': round(float(mv.max()) * 100, 2)},
       'riders': int(len(rid)), 'amounts_m': AMT}


def single(mask, uvname):
    d = body.copy(); d.data = me.copy(); d.modifiers.clear(); d.parent = None; d.matrix_world = body.matrix_world
    bpy.context.scene.collection.objects.link(d)
    bm = bmesh.new(); bm.from_mesh(d.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not mask[f.index]], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(d.data); bm.free(); d.data.update()
    d.vertex_groups.clear()
    for u in [u.name for u in d.data.uv_layers if u.name != uvname]:
        d.data.uv_layers.remove(d.data.uv_layers[u])
    d.data.uv_layers[uvname].name = 'UVMap'
    return d


def export(d, path):
    for o in bpy.data.objects: o.select_set(o == d)
    bpy.context.view_layer.objects.active = d
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_yup=True, export_skins=False,
                              export_animations=False, export_materials='NONE', export_attributes=False)


dh_ = single(headf.astype(bool), 'HeadUV'); export(dh_, UP_HEAD); bpy.data.objects.remove(dh_)
db = single(np.ones(len(me.polygons), bool), 'UVMap'); export(db, UP_BODY); bpy.data.objects.remove(db)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('INFLATE', json.dumps(rep))
