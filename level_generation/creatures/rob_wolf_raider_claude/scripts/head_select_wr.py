"""Widen the head set to the whole head and the neck (the first head set, B_Head >= 0.5, cut across the face below the
nose, so the jaw, cheeks and ears took the body paint and showed a seam). New head faces: rider faces (group 3) of the
current head set, plus those whose vertices all have B_Head + B_Neck weight >= 0.5 and whose centroid is above the
neck base (B_Neck head z + NECK_UP), pieces in KEEP_OUT excluded (the hair tail stays in the body set).
Args: <in blend> <out blend> <report json> [NECK_UP=0.03] [KEEP_OUT=comma list of pieces]"""
import json
import sys

import bpy
import numpy as np

a = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, REP = a[:3]
opts = dict(x.split('=', 1) for x in a[3:])
NECK_UP = float(opts.get('NECK_UP', 0.03))
KEEP_OUT = {int(x) for x in opts.get('KEEP_OUT', '').split(',') if x}
ONLY = {int(x) for x in opts.get('ONLY', '4').split(',') if x}
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']
rig = body.parent
me = body.data
nv, nf = len(me.vertices), len(me.polygons)
gi = {g.name: g.index for g in body.vertex_groups}
wh = np.zeros(nv)
for v in me.vertices:
    for g in v.groups:
        if g.group in (gi['B_Head'], gi['B_Neck']):
            wh[v.index] += g.weight


def vint(name):
    x = np.zeros(nv, np.int32)
    me.attributes[name].data.foreach_get('value', x)
    return x


grp, pc = vint('group'), vint('piece')
head = np.zeros(nf, np.int32)
me.attributes['head'].data.foreach_get('value', head)
co = np.array([v.co[:] for v in me.vertices])
neck_z = (rig.matrix_world @ rig.data.bones['B_Neck'].head_local).z
cut = neck_z + NECK_UP
tri = [p.vertices[:] for p in me.polygons]
new = head.copy()
for f, t in enumerate(tri):
    t = list(t)
    if head[f]:
        continue
    if np.all(grp[t] == 3) and np.all(wh[t] >= 0.5) and co[t, 2].mean() >= cut and \
            np.bincount(pc[t]).argmax() not in KEEP_OUT and np.bincount(pc[t]).argmax() in ONLY:
        new[f] = 1
added = np.nonzero(new & ~head.astype(bool))[0]
by_piece = {}
for f in added:
    p = int(np.bincount(pc[list(tri[f])]).argmax())
    by_piece[p] = by_piece.get(p, 0) + 1
me.attributes['head'].data.foreach_set('value', new.tolist())
bpy.ops.wm.save_as_mainfile(filepath=OUT)
rep = {'neck_z': round(neck_z, 4), 'cut': round(cut, 4), 'head_before': int(head.sum()), 'head_after': int(new.sum()),
       'added_by_piece': by_piece}
json.dump(rep, open(REP, 'w'), indent=1)
print('HEADSEL', json.dumps(rep))
