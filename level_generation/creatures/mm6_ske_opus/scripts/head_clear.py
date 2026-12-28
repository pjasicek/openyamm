"""head_clear.py [before]: the head in every frame of every clip: lowest point over the floor (mm; body origin at z 0), nearest arm, hand, knee/shin, cutlass, trunk and neck bone to skull and jaw (mm, vertices to triangles, igl), with the head before for comparison"""
import sys, igl, numpy as np, cutlass
from rig import *
def tri(v, f, q): d, _, _ = igl.point_mesh_squared_distance(q, v, f); return np.sqrt(d)
R0 = {}; CL = np.load(P / 'work/before_head/clips.npz')
for tag, d in (('before', 'before_head/frozen'), ('new', 'frozen')):
    b = np.load(P / f'work/{d}/body.npz'); names = b['parts'].astype(str); pf = b['part'][b['f'][:, 0]]; j = b['w'].argmax(1); G = {}; hd = np.isin(names[pf], ('Skull', 'Jaw', 'Teeth.up', 'Teeth.low', 'Cheek.L', 'Cheek.R')); sel = dict(armR=('Humerus.R', 'Ulna.R', 'Radius.R'), armL=('Humerus.L', 'Ulna.L', 'Radius.L'), hands=('Meta.', 'Finger.', 'Carpus.'), legs=('Femur', 'Tibia', 'Kneecap', 'Fibula'), trunk=('Rib', 'Collar', 'Scapula', 'Sternum', 'Arch', 'Chestbone'), neck=('Neck.0', 'Neck.1', 'Neck.2', 'Neck.3', 'Neck.4'))
    blade = np.concatenate([x[0] for x in cutlass.parts])
    for k in ('Attack', 'Death', 'Dead', 'Hit', 'Fidget', 'Standing', 'Walking', 'Running', 'Sprint'):
        RR, pp = CL[k + '_R'], CL[k + '_p']; out = []
        for i in range(len(RR)):
            V = np.einsum('vab,vb->va', RR[i][j], b['v'] - JX[j]) + pp[i][j]; hv = V[np.unique(b['f'][hd])]; row = [hv[:, 2].min() * 1000]
            for n, w in sel.items(): m = np.array([str(x).startswith(w) for x in names])[pf]; vs = V[np.unique(b['f'][m])]; vs = vs[np.argsort(((vs[:, None] - hv[::12][None]) ** 2).sum(2).min(1))[:260]]; row.append(tri(V, b['f'][hd], vs).min() * 1000)
            s = blade @ RR[i][JI['Sword']].T + pp[i][JI['Sword']]; row.append(tri(V, b['f'][hd], s).min() * 1000); out.append(row)
        R0[tag, k] = np.array(out)
print('%-9s %-7s' % ('clip', ''), *['%13s' % n for n in ('floor', *sel, 'cutlass')])
for k in [k for t, k in R0 if t == 'new']:
    for t in ('before', 'new'): a = R0[t, k]; print('%-9s %-7s' % (k, t), *['%6.1f at %3d' % (a[:, c].min(), a[:, c].argmin()) for c in range(a.shape[1])])
