"""Real meshes on every frame: dagger, hands, cuffs and sleeves against body, head and the other arm; dagger against its own sleeve; trousers through the skirt;
hair in the back; everything against the floor; wrist bend by axis and jumps. blender -b -P hand_gate.py -- [clip ...]"""
import sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; PT = np.array([str(x) for x in g['parts']]); V, W, T = g['v'], g['w'], g['f']; fp = PT[g['part']][T[:, 0]]; BR = g['R']
SETS = {}
for s in 'RL':
    low = W[:, [ix[x] for x in N if x.startswith(f'B_{s}_') and any(k in x for k in ('Forearm', 'Hand', 'Finger'))]].sum(1); up = W[:, [ix[f'B_{s}_{x}'] for x in ('UpperArm', 'UpperArmTwist', 'Clavicle')]].sum(1)
    hand = fp == f'Hand.{s}'; cuff = fp == f'Cuff.{s}'; sleeve = (fp == 'Shirt') & (low[T].min(1) > .85); own = hand | cuff | sleeve | (fp == 'Dagger'); rest = ~own & (low[T].max(1) < .02) & (up[T].max(1) < .25) & ~np.char.startswith(fp, f'Cap.{s}')
    SETS[s] = (rest, {f'hand {s}': hand, f'cuff {s}': cuff, f'sleeve {s}': sleeve, **({'dagger': fp == 'Dagger'} if s == 'R' else {})})
def tree(X, F): u, i = np.unique(F, return_inverse=True); return BVHTree.FromPolygons(X[u].tolist(), i.reshape(-1, 3).tolist())
def depth(tr, X, far=.12):
    m = 0
    for x in X:
        h = tr.find_nearest(Vector(x), far)
        if h[0] is not None and (Vector(x) - h[0]).dot(h[1]) < 0: m = max(m, h[3])
    return m
step = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1))) if len(M) > 1 else np.zeros(1)
front = np.isin(fp, ('Skirt_front', 'Skirt_back')); hair = (fp == 'Hair') & (W[T][:, :, [ix[x] for x in N if x.startswith('Hair')]].sum(2).min(1) > .5); back = np.isin(fp, ('Vest', 'Lapel', 'Shirt', 'Collar', 'Skin')) & ~np.isin(fp, ('Skin',)) | np.char.startswith(fp, 'Cap')
for k in a or sorted({x.split('|')[0] for x in c.files}):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); out = {}
    for f in range(len(R)):
        X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]; note = lambda n, cnt, d, pt=(): out.setdefault(n, []).append((f, cnt, round(1000 * d), list(pt)))
        for s, (rest, items) in SETS.items():
            body = tree(X, T[rest]); ri = np.flatnonzero(rest)
            for n, m in items.items():
                o = body.overlap(tree(X, T[m]))
                if o: note(n, len(o), depth(body, X[np.unique(T[m])]), sorted({str(fp[ri[i]]) for i, _ in o}))
        o = tree(X, T[(fp == 'Shirt') | (fp == 'Cuff.R')]).overlap(tree(X, T[fp == 'Dagger']))
        if o: note('dagger in own sleeve or cuff', len(o), 0)
        o = tree(X, T[(fp == 'Trousers') & (V[T][:, :, 2].max(1) < .955)]).overlap(tree(X, T[front]))
        if o: note('trousers cut the skirt', len(o), 0)
        o = tree(X, T[back]).overlap(tree(X, T[hair]))
        if o: note('hair cuts collar or back', len(o), 0)
        for n, m in (('dagger', fp == 'Dagger'), ('hands', np.char.startswith(fp, 'Hand')), ('body', ~np.char.startswith(fp, 'Hand') & (fp != 'Dagger'))):
            z = X[np.unique(T[m])][:, 2].min()
            if z < -.004: note(n + ' under the floor', 0, -z)
    print(f'== {k} ({len(R)} frames)')
    for s in 'RL':
        fo, ha = ix[f'B_{s}_Forearm'], ix[f'B_{s}_Hand']; ref = BR[fo].T @ BR[ha]; rel = np.einsum('ji,fjk->fik', ref, R[:, fo].transpose(0, 2, 1) @ R[:, ha]); q = np.array([Matrix(r).to_quaternion()[:] for r in rel]); q[q[:, 0] < 0] *= -1; tw = np.degrees(2 * np.arctan2(q[:, 1], q[:, 0])); bx = np.degrees(np.arctan2(rel[:, 1, 0], rel[:, 0, 0])); bz = np.degrees(np.arctan2(-rel[:, 2, 0], np.hypot(rel[:, 0, 0], rel[:, 1, 0])))
        el = 180 - np.degrees(np.arccos(np.clip(np.einsum('fi,fi->f', R[:, ix[f'B_{s}_UpperArm']][:, :, 0], R[:, fo][:, :, 0]), -1, 1))); print(f'   {s} wrist: in the plane of the blade {bx.min():.0f}..{bx.max():.0f}, to the palm or back {bz.min():.0f}..{bz.max():.0f}, twist {tw.min():.0f}..{tw.max():.0f}, turns {step(rel).max():.0f} deg/frame; hand in space {step(R[:, ha]).max():.0f} deg/frame; elbow {el.min():.0f}..{el.max():.0f}')
    print('   blade at start', np.round(R[0, ix['Dagger']][:, 1], 2), 'end', np.round(R[-1, ix['Dagger']][:, 1], 2))
    for n, L in out.items(): w = max(L, key=lambda z: z[2]); print(f'   {n}: {len(L)} frames ({L[0][0]}..{L[-1][0]}), worst frame {w[0]} depth {w[2]} mm, crossing triangles at most {max(z[1] for z in L)}, {sorted(set(sum((z[3] for z in L), [])))}')
