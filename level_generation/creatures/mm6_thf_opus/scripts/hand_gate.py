"""Real meshes on every frame: daggers (while they are out), hands, bracers and sleeves against body, head and the other arm; daggers against the cloak, the hood and their own sleeve; trousers through tunic
and skirt; everything against the floor; wrist bend by axis and jumps. blender -b -P hand_gate.py -- [clip ...]. The cloak over the body is measured by cloak_push.py check."""
import sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; PT = np.array([str(x) for x in g['parts']]); V, W, T = g['v'], g['w'], g['f']; B = 'Bip01 '
fp = PT[g['part']][T[:, 0]]; BR = g['R']; cloth = np.isin(fp, ('Cloak', 'Hood')); BL = {'R': ix['Ybasesword'], 'L': ix['Ybasedagger']}; dag = {s: fp == f'Dagger.{s}' for s in 'LR'}; SETS = {}
for s in 'RL':
    o_ = 'L' if s == 'R' else 'R'; low = W[:, [i for x, i in ix.items() if x.startswith(f'{B}{s} ') and any(k in x for k in ('Forearm', 'Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky'))]].sum(1); up = W[:, [ix[f'{B}{s} {x}'] for x in ('UpperArm', 'UpperArmTwist', 'Clavicle')]].sum(1)
    hand = fp == f'Hand.{s}'; br = fp == f'Bracer.{s}'; sl = (fp == f'Sleeve.{s}') & (low[T].min(1) > .85); rest = ~cloth & ~dag['L'] & ~dag['R'] & ~hand & ~br & (fp != f'Sleeve.{s}') & (fp != 'Under') & (low[T].max(1) < .02) & (up[T].max(1) < .25); SETS[s] = (rest, {f'hand {s}': hand, f'bracer {s}': br, f'sleeve {s}': sl, f'dagger {s}': dag[s]})
def tree(X, F): u, i = np.unique(F, return_inverse=True); return BVHTree.FromPolygons(X[u].tolist(), i.reshape(-1, 3).tolist())
def depth(tr, X, far=.12):
    m = 0
    for x in X:
        h = tr.find_nearest(Vector(x), far)
        if h[0] is not None and (Vector(x) - h[0]).dot(h[1]) < 0: m = max(m, h[3])
    return m
step = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1))) if len(M) > 1 else np.zeros(1)
legs = np.isin(fp, ('Trousers',)); print('parts', sorted(set(fp)))
for k in a or sorted({x.split('|')[0] for x in c.files if '|' in x}):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); out = {}
    for f in range(len(R)):
        X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]; note = lambda n, cnt, d, pt=(): out.setdefault(n, []).append((f, cnt, round(1000 * d), list(pt))); seen = {s: c[k + '|S'][f, BL[s]] > .5 for s in 'LR'}
        for s, (rest, items) in SETS.items():
            body = tree(X, T[rest]); ri = np.flatnonzero(rest)
            for n, m in items.items():
                if n.startswith('dagger') and not seen[s]: continue
                o = body.overlap(tree(X, T[m]))
                if o: note(n, len(o), depth(body, X[np.unique(T[m])]), sorted({str(fp[ri[i]]) for i, _ in o}))
            if seen[s]:
                D = tree(X, T[dag[s]])
                for n, m in (('own sleeve or bracer', (fp == f'Sleeve.{s}') | (fp == f'Bracer.{s}')), ('cloak', fp == 'Cloak'), ('hood', fp == 'Hood')):
                    o = tree(X, T[m]).overlap(D)
                    if o: note(f'dagger {s} in {n}', len(o), 0)
                if s == 'R' and seen['L']:
                    o = tree(X, T[dag['L']]).overlap(D)
                    if o: note('daggers cross', len(o), 0)
        for n, m in (('daggers', (dag['L'] & seen['L']) | (dag['R'] & seen['R'])), ('hands', np.char.startswith(fp, 'Hand')), ('cloak', cloth), ('body', ~cloth & ~np.char.startswith(fp, 'Hand') & ~dag['L'] & ~dag['R'])):
            if not m.any(): continue
            z = X[T[m]][:, :, 2].min(1); i = z.argmin(); z = z[i]
            if z < -.004: note(n + ' under the floor', 0, -z, [str(fp[np.flatnonzero(m)[i]])])
    print(f'== {k} ({len(R)} frames)')
    for s in 'RL':
        fo, ha = ix[f'{B}{s} Forearm'], ix[f'{B}{s} Hand']; ref = BR[fo].T @ BR[ha]; rel = np.einsum('ji,fjk->fik', ref, R[:, fo].transpose(0, 2, 1) @ R[:, ha]); q = np.array([Matrix(r).to_quaternion()[:] for r in rel]); q[q[:, 0] < 0] *= -1; tw = np.degrees(2 * np.arctan2(q[:, 1], q[:, 0])); bx = np.degrees(np.arctan2(rel[:, 1, 0], rel[:, 0, 0])); bz = np.degrees(np.arctan2(-rel[:, 2, 0], np.hypot(rel[:, 0, 0], rel[:, 1, 0])))
        el = 180 - np.degrees(np.arccos(np.clip(np.einsum('fi,fi->f', R[:, ix[f'{B}{s} UpperArm']][:, :, 0], R[:, fo][:, :, 0]), -1, 1))); print(f'   {s} wrist: in the plane of the blade {bx.min():.0f}..{bx.max():.0f}, to the palm or back {bz.min():.0f}..{bz.max():.0f}, twist {tw.min():.0f}..{tw.max():.0f}, turns {step(rel).max():.0f} deg/frame; hand in space {step(R[:, ha]).max():.0f} deg/frame; elbow {el.min():.0f}..{el.max():.0f}')
    for n, L in out.items(): w = max(L, key=lambda z: z[2]); print(f'   {n}: {len(L)} frames ({L[0][0]}..{L[-1][0]}), worst frame {w[0]} depth {w[2]} mm, crossing triangles at most {max(z[1] for z in L)}, {sorted(set(sum((z[3] for z in L), [])))}')
