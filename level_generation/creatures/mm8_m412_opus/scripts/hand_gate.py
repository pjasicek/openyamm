"""Sword hand on every frame, real meshes: cutlass, hand, cuff and lower sleeve against the rest of the body; wrist bend by axis; jumps. blender -b -P hand_gate.py -- [clip ...]"""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; PT = np.array([str(x) for x in g['parts']]); V, W, T = g['v'], g['w'], g['f']; part = PT[g['part']]
bpy.ops.wm.read_factory_settings(use_empty=True); src = (P / 'scripts/view.py').read_text().split('\n'); i0 = next(i for i, l in enumerate(src) if 'mm8_m412_cutlass.glb' in l)
exec('\n'.join(src[i0:i0 + 4])); CT = np.array([t.vertices[:] for t in (cut.data.calc_loop_triangles() or cut.data.loop_triangles)]); print('cutlass', cv.min(0).round(3), cv.max(0).round(3))
Rj = [ix[x] for x in N if x.startswith('B_R_') and any(k in x for k in ('Forearm', 'Hand'))] + [ix['Sword']]; low = W[:, Rj].sum(1); up = W[:, [ix['B_R_UpperArm'], ix['B_R_UpperArmTwist'], ix['B_R_Clavicle']]].sum(1); fp = part[T[:, 0]]
arm_ = (low[T].min(1) > .85) | np.isin(fp, ('Cuff.R',)) | ((fp == 'Hand')); hand = (fp == 'Hand'); cuff = fp == 'Cuff.R'; sleeve = arm_ & ~hand & ~cuff
rest = ~arm_ & (low[T].max(1) < .02) & (up[T].max(1) < .25); inner = ~np.isin(fp, ('Hand', 'Cuff.R'))
ref = g['R'][ix['B_R_Forearm']].T @ g['R'][ix['B_R_Hand']]
def tree(X, F): u, i = np.unique(F, return_inverse=True); return BVHTree.FromPolygons(X[u].tolist(), i.reshape(-1, 3).tolist())
def depth(tr, X):
    m = 0
    for x in X:
        h = tr.find_nearest(Vector(x), .12)
        if h[0] is not None and (Vector(x) - h[0]).dot(h[1]) < 0: m = max(m, h[3])
    return m
for k in a or sorted({x.split('|')[0] for x in c.files}):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); out = {}
    rel = np.einsum('ji,fjk->fik', ref, R[:, ix['B_R_Forearm']].transpose(0, 2, 1) @ R[:, ix['B_R_Hand']])
    from mathutils import Matrix
    q = np.array([Matrix(r).to_quaternion()[:] for r in rel]); q[q[:, 0] < 0] *= -1; tw = np.degrees(2 * np.arctan2(q[:, 1], q[:, 0])); bx = np.degrees(np.arctan2(rel[:, 1, 0], rel[:, 0, 0])); bz = np.degrees(np.arctan2(-rel[:, 2, 0], np.hypot(rel[:, 0, 0], rel[:, 1, 0])))
    el = 180 - np.degrees(np.arccos(np.clip(np.einsum('fi,fi->f', R[:, ix['B_R_UpperArm']][:, :, 0], R[:, ix['B_R_Forearm']][:, :, 0]), -1, 1)))
    step = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1))); wv = step(rel)
    for f in range(len(R)):
        X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]; C = cv @ R[f, ix['Sword']].T + p[f, ix['Sword']]; body = tree(X, T[rest])
        for n, Y, F in (('blade+guard', C, CT), ('hand', X, T[hand]), ('cuff', X, T[cuff]), ('sleeve', X, T[sleeve])):
            o = body.overlap(tree(Y, F))
            if o: parts = sorted({str(fp[np.flatnonzero(rest)[i]]) for i, _ in o}); out.setdefault(n, []).append((f, len(o), round(1000 * depth(body, Y[np.unique(F)])), parts))
        tr_ = tree(X, T[fp == 'Trousers'])
        for n_ in ('Tail_long', 'Tail_short'):
            Y_ = X[np.unique(T[fp == n_])]; m_ = depth(tr_, Y_[Y_[:, 2] < Y_[:, 2].max() - .08])
            if m_ > .006: out.setdefault(n_ + ' in the trousers', []).append((f, 0, round(1000 * m_), []))
        z_ = C[:, 2].min()
        if z_ < -.004: out.setdefault('blade under the floor', []).append((f, 0, round(-1000 * z_), []))
        o = tree(X, T[(fp == 'Shirt') | (fp == 'Cuff.R')]).overlap(tree(C, CT)) if len(C) else []
        s = [x for x in o if True]
        if s and not any(z[0] == f for z in out.get('blade+guard', [])): out.setdefault('blade in own sleeve/cuff', []).append((f, len(s), 0, []))
    E = R[:, ix['B_R_Forearm']][:, :, 0]; U = R[:, ix['B_R_UpperArm']][:, :, 0]; nu = U - (U * E).sum(1)[:, None] * E; nu /= np.linalg.norm(nu, axis=1)[:, None]; bl = R[:, ix['Sword']][:, :, 1]; bl = bl - (bl * E).sum(1)[:, None] * E; bl /= np.linalg.norm(bl, axis=1)[:, None]; ro = np.degrees(np.arctan2((np.cross(nu, bl) * E).sum(1), (nu * bl).sum(1))); hv = step(R[:, ix['B_R_Hand']])
    print(f'== {k} ({len(R)} frames) wrist: side {bx.min():.0f}..{bx.max():.0f}, up/down {bz.min():.0f}..{bz.max():.0f}, twist {tw.min():.0f}..{tw.max():.0f}, turns up to {wv.max() if len(wv) else 0:.0f} deg/frame; roll from thumb-up {ro.min():.0f}..{ro.max():.0f}; hand in space up to {hv.max() if len(hv) else 0:.0f} deg/frame; blade at start {np.round(R[0, ix["Sword"]][:, 1], 2)} end {np.round(R[-1, ix["Sword"]][:, 1], 2)}; elbow {el.min():.0f}..{el.max():.0f}')
    for n, L in out.items(): w = max(L, key=lambda z: z[2]); print(f'   {n}: {len(L)} frames ({L[0][0]}..{L[-1][0]}), worst frame {w[0]} depth {w[2]} mm, {sorted(set(sum((z[3] for z in L), [])))}')
