"""Body only, with its MakeHuman weights on our skeleton, for donor auditions -> work/aud_rig.npz."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import skel
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/body.blend')); body = bpy.data.objects['Body']; J, JT, add = skel.body(); names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}
def to(g):
    s = g[-1] if g[-2:] in ('.L', '.R') else ''; b = g[:-2] if s else g
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04', 'spine03'): return 'B_Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine1'
    if b.startswith('neck'): return 'B_Neck'
    if b.startswith('finger') and s: f, k = int(b[6]), int(b[8]); return f'B_{s}_Hand' if f == 1 and k == 1 else f'B_{s}_Finger{f}{min(2, k - 1 if f == 1 else k)}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p): return f'B_{s}_{t}' if s else None
    return 'B_Head' if g in J else None
gm = {g.index: to(g.name) for g in body.vertex_groups}; V = np.array([v.co[:] for v in body.data.vertices]); W = np.zeros((len(V), len(names)))
for v in body.data.vertices:
    for e in v.groups:
        if gm.get(e.group): W[v.index, ix[gm[e.group]]] += e.weight
W[W.sum(1) < 1e-6, ix['B_Head']] = 1; W /= W.sum(1)[:, None]; body.data.calc_loop_triangles()
np.savez_compressed(P / 'work/aud_rig.npz', v=V, w=W, f=np.array([t.vertices[:] for t in body.data.loop_triangles]), mat=np.zeros(len(body.data.loop_triangles), int), mats=np.array(['skin']), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] for x in JT])); print('AUD', len(names), 'joints')
