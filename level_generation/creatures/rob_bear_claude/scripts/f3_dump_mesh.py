"""F3 audit lane (2026-12-12): dump a blend's Bear mesh for the forearm graft probe: rest positions (world), polygons
(flat loop vertex list + loop starts), per face part / hand / fpart / head attributes, UVMap per loop, vertex weights
(dense over the deform bones) and the armature's bone heads/tails (world). Args: <blend> <out npz>"""
import bpy, sys
import numpy as np
IN, OUT = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
b = bpy.data.objects['Bear']; me = b.data; rig = bpy.data.objects['Bear_Rig']
M = np.array(b.matrix_world)
P = np.array([v.co[:] for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]
nf = len(me.polygons)
loops = np.array([v for p in me.polygons for v in p.vertices], np.int64)
start = np.array([p.loop_start for p in me.polygons], np.int64)
total = np.array([p.loop_total for p in me.polygons], np.int64)
attrs = {}
for nm in ('part', 'hand', 'fpart', 'head', 'graft_side', 'vpart'):
    if nm in me.attributes and me.attributes[nm].domain == 'FACE':
        a = np.zeros(nf, np.int64); me.attributes[nm].data.foreach_get('value', a); attrs['f_' + nm] = a
uvs = {}
for uv in me.uv_layers:
    a = np.zeros(len(me.loops) * 2); uv.data.foreach_get('uv', a); uvs['uv_' + uv.name] = a.reshape(-1, 2)
bones = [bb.name for bb in rig.data.bones]
bid = {n: i for i, n in enumerate(bones)}
W = np.zeros((len(P), len(bones)), np.float32)
gname = {g.index: g.name for g in b.vertex_groups}
for v in me.vertices:
    for g in v.groups:
        nm = gname[g.group]
        if nm in bid: W[v.index, bid[nm]] = g.weight
RM = np.array(rig.matrix_world)
H = np.array([(RM @ np.r_[np.array(bb.head_local), 1])[:3] for bb in rig.data.bones])
Tl = np.array([(RM @ np.r_[np.array(bb.tail_local), 1])[:3] for bb in rig.data.bones])
np.savez(OUT, P=P, loops=loops, start=start, total=total, W=W, bones=np.array(bones), H=H, T=Tl,
         mats=np.array([p.material_index for p in me.polygons]), **attrs, **uvs)
print('DUMP', OUT, P.shape, nf, list(attrs), list(uvs), len(bones))
