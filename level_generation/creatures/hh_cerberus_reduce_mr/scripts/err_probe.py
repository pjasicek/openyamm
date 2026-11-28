"""Posed two-way error of one ladder candidate per decimation group, over every 2nd frame of every clip:
source vertex -> candidate surface (lost features) and candidate vertex -> source surface (bulges); per group p99/max
and the ten worst spots (clip:frame, rest position, group). Also writes work/err_<cand>.npz (per source vertex worst
distance) for err_lock-style keeps. Usage: REA_CAND=Cand_90 blender -b -P err_probe.py -- <ladder blend> <ratio tag>"""
import os, sys, bpy, bmesh, json, numpy as np
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
blend, tag = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, blend))
sc = bpy.context.scene; src = bpy.data.objects['Body']; rig = bpy.data.objects['Rig']
name = os.environ.get('REA_CAND', 'Cand_90'); cand = bpy.data.objects[name]
m = np.load(os.path.join(HERE, 'work/mesh_in.npz')); sg = np.load(os.path.join(HERE, 'work/groups.npy'))
c = np.load(os.path.join(HERE, f'work/mesh_r{tag}.npz'))
sfaces = m['faces']; vgrp = np.full(len(m['verts']), -9)
for k in range(3):
    vgrp[sfaces[:, k]] = sg
cg = np.full(len(c['verts']), -9)
for k in range(3):
    cg[c['faces'][:, k]] = c['group']
rest_s = np.array([v.co[:] for v in src.data.vertices]); rest_c = np.array([v.co[:] for v in cand.data.vertices])
ws = np.zeros(len(rest_s)); wsa = [''] * len(rest_s); wc = np.zeros(len(rest_c)); wca = [''] * len(rest_c)


def ev(o):
    b = bmesh.new(); b.from_object(o, bpy.context.evaluated_depsgraph_get()); b.transform(o.matrix_world); return b


for act in bpy.data.actions:
    rig.animation_data.action = act; f0, f1 = (int(x) for x in act.frame_range)
    for f in range(f0, f1 + 1, 2):
        sc.frame_set(f); bs, bc = ev(src), ev(cand); ts, tc = BVHTree.FromBMesh(bs), BVHTree.FromBMesh(bc)
        d = np.array([tc.find_nearest(v.co)[3] for v in bs.verts]); e = np.array([ts.find_nearest(v.co)[3] for v in bc.verts])
        for arr, val, at in ((ws, d, wsa), (wc, e, wca)):
            up = val > arr; arr[up] = val[up]
            for i in np.flatnonzero(up):
                at[i] = f'{act.name}:{f}'
        bs.free(); bc.free()
rep = {}
for lab in sorted(set(vgrp.tolist()) | set(cg.tolist())):
    a = ws[vgrp == lab] * 1000; b = wc[cg == lab] * 1000
    rep[int(lab)] = {'src_p99': round(float(np.percentile(a, 99)), 2) if len(a) else None, 'src_max': round(float(a.max()), 2) if len(a) else None,
                     'cand_p99': round(float(np.percentile(b, 99)), 2) if len(b) else None, 'cand_max': round(float(b.max()), 2) if len(b) else None}
    print('GROUP', lab, rep[int(lab)])
for label, arr, at, rest, grp in (('LOST', ws, wsa, rest_s, vgrp), ('BULGE', wc, wca, rest_c, cg)):
    for i in np.argsort(-arr)[:10]:
        print(label, round(arr[i] * 1000, 1), 'mm', at[i], 'rest', rest[i].round(3), 'group', grp[i])
np.savez(os.path.join(HERE, f'work/err_{name}.npz'), src=ws, cand=wc)
