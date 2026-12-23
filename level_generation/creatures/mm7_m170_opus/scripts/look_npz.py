"""Head turned as the game does it (neck and head share the turn), before there is a GLB: cap, hair and face against collar, crescent, rods and banners.
blender -b -P look_npz.py ; writes work/look.npz for strip.py"""
import math, numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; par = g['parent']; V, W, F = g['v'], g['w'], g['f']; PT = np.array([str(x) for x in g['parts']])[g['part']][F[:, 0]]
R0, p0 = c['Standing|R'][0], c['Standing|p'][0]; T = [(0, 0), (20, 0), (-20, 0), (30, 0), (-30, 0), (40, 0), (-40, 0), (40, 15), (-40, 15), (40, -15), (-40, -15), (0, 15), (0, -15)]
def rot(y, x): a, b = math.radians(y), math.radians(x); return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
loc = {i: R0[par[i]].T @ (p0[i] - p0[par[i]]) for i in range(len(N)) if par[i] >= 0}; RR, PP = [], []
up = [ix['B_Neck'], ix['B_Head']] + [i for i, n in enumerate(N) if n.startswith('Hair')]
head = np.isin(PT, ('Skin', 'Hair', 'Cap', 'Band', 'Stem', 'Moon')); hw = W[:, up].sum(1); m1 = head & (hw[F].min(1) > .6)
for y, x in T:
    R, p = R0.copy(), p0.copy()
    for i in up: k = .5 if i == ix['B_Neck'] else 1; R[i] = rot(y * k, x * k) @ R0[i]; p[i] = p[par[i]] + R[par[i]] @ loc[i]
    RR.append(R); PP.append(p); A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, g['pos']); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; o = {}
    H = BVHTree.FromPolygons(X.tolist(), F[m1].tolist()); hp = PT[m1]
    for q in ('Collar', 'Crescent', 'Rod.L', 'Rod.R', 'Banner.L', 'Banner.R', 'Neck_ring'):
        k = BVHTree.FromPolygons(X.tolist(), F[PT == q].tolist()).overlap(H)
        if k: o[q] = (len(k), sorted({str(hp[j]) for _, j in k}))
    print('GATE look yaw', y, 'pitch', x, o)
np.savez(P / 'work/look.npz', **{'Look|R': np.array(RR), 'Look|p': np.array(PP)})
