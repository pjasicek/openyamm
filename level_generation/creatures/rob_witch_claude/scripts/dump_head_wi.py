"""Witch copy of rob_archpriest_claude dump_head_ap.py, in the head masters' camera space (the rest pose lifted onto the
floor as export_wi.py does; references_hd/head/base_views/cameras.json are Blender renders of that export). Head projection input (after mm6_gua_rebuild_claude/scripts/dump_head.py): every triangle of the Body at rest (world,
Blender space: front -y, up z) with its part and head flag, and per corner the smooth normal, HeadUV and UVMap.
Args: <blend> <out npz>"""
import bpy, sys
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
o = bpy.data.objects['Body']; me = o.data; rig = o.parent
if rig and rig.animation_data: rig.animation_data.action = None
if rig:
    for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
nf = len(me.polygons)
hd = np.zeros(nf, np.int32); me.attributes['head'].data.foreach_get('value', hd)
pt = np.zeros(nf, np.int32); me.attributes['part'].data.foreach_get('value', pt)
if 'hand' in me.attributes:
    hn = np.zeros(nf, np.int32); me.attributes['hand'].data.foreach_get('value', hn); pt[hn > 0] = 7
M = np.array(o.matrix_world); R = M[:3, :3]
co = np.array([tuple(v.co) for v in me.vertices]); co = co @ R.T + M[:3, 3]
co[:, 2] -= co[:, 2].min()   # export_wi.py's lift: the lowest vertex on the floor
vn = np.zeros((len(me.vertices), 3))
for p in me.polygons:
    for v in p.vertices: vn[v] += np.array(p.normal) * p.area
vn = vn @ R.T; vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
huv, buv = me.uv_layers['HeadUV'].data, me.uv_layers['UVMap'].data
me.calc_loop_triangles()
P, N, HU, BU, PT, HD = [], [], [], [], [], []
for t in me.loop_triangles:
    vs = list(t.vertices); ls = list(t.loops); f = t.polygon_index
    P.append(co[vs]); N.append(vn[vs]); HU.append([tuple(huv[l].uv) for l in ls]); BU.append([tuple(buv[l].uv) for l in ls])
    PT.append(pt[f]); HD.append(hd[f])
np.savez(a[1], p=np.array(P), n=np.array(N), hu=np.array(HU), bu=np.array(BU), part=np.array(PT), head=np.array(HD))
print('DUMPED', len(P), 'head tris', int(np.sum(HD)), 'head z', np.array(P)[np.array(HD) > 0][..., 2].min().round(3), np.array(P)[np.array(HD) > 0][..., 2].max().round(3))
