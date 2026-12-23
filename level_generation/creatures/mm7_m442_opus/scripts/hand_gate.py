"""Real meshes on every frame of every clip: sickle, both hands and both sleeves against the body, head, hair and the other arm; hanging sleeves and hair against
body and legs; everything against the floor; wrist angles, forearm roll, turns per frame, foot slide. b.sh "hand_gate.py [clip ...]" """
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; PT = np.array([str(x) for x in g['parts']]); V, W, T = g['v'], g['w'], g['f']; fp = PT[g['part']][T[:, 0]]
s_ = np.load(P / 'work/sickle_low.npz'); cv, CT = s_['v'], s_['f']; is_ = lambda *n: np.array([x.startswith(n) for x in fp])
arm = {s: W[:, [i for i, x in enumerate(N) if x.startswith(f'B_{s}_') and any(k in x for k in ('Arm', 'arm', 'Hand', '_F')) or x.startswith('Sleeve' + s)]].sum(1) for s in 'LR'}; low = {s: W[:, [i for i, x in enumerate(N) if x.startswith(f'B_{s}_') and any(k in x for k in ('Forearm', 'Hand', '_F')) or x.startswith('Sleeve' + s)]].sum(1) for s in 'LR'}
body = is_('Skin', 'Vest', 'Blouse', 'Collar', 'Sash', 'Trousers', 'Hem', 'Boot', 'Toggle'); head = is_('Skin') & (W[:, ix['B_Head']][T].min(1) > .9); hair = is_('Hair', 'Lock', 'Tail', 'Ribbon')
def tree(X, F): u, i = np.unique(F, return_inverse=True); return BVHTree.FromPolygons(X[u].tolist(), i.reshape(-1, 3).tolist())
def depth(tr, X):
    m = 0; D_ = [Vector(d).normalized() for d in ((1, .13, .07), (-.9, .2, -.1), (.1, 1, .12), (.07, -1, .1), (.1, .1, 1))]
    for x in X:                                            # inside = most rays meet the back of a face first
        h = tr.find_nearest(Vector(x), .10)
        if h[0] is None or h[3] <= m or (Vector(x) - h[0]).dot(h[1]) >= 0: continue
        k = [tr.ray_cast(Vector(x), d) for d in D_]
        if sum(r[0] is not None and r[1].dot(d) > 0 for r, d in zip(k, D_)) >= 4: m = h[3]
    return m
ref = {s: g['R'][ix[f'B_{s}_Forearm']].T @ g['R'][ix[f'B_{s}_Hand']] for s in 'LR'}; step = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1)))
for k in a or sorted({x.split('|')[0] for x in c.files if not x.startswith('Dead')}):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); out = {}; txt = []; S0 = None
    for s in 'RL':
        fo, h, u = (R[:, ix[f'B_{s}_{x}']] for x in ('Forearm', 'Hand', 'UpperArm')); rel = np.einsum('ji,fjk->fik', ref[s], fo.transpose(0, 2, 1) @ h); bx = np.degrees(np.arctan2(rel[:, 1, 0], rel[:, 0, 0])); bz = np.degrees(np.arctan2(-rel[:, 2, 0], np.hypot(rel[:, 0, 0], rel[:, 1, 0]))); el = 180 - np.degrees(np.arccos(np.clip((u[:, :, 0] * fo[:, :, 0]).sum(1), -1, 1)))
        E, U = fo[:, :, 0], u[:, :, 0]; nu = U - (U * E).sum(1)[:, None] * E; y = h[:, :, 1] * (1 if s == 'R' else -1); y = y - (y * E).sum(1)[:, None] * E; ro = np.degrees(np.arctan2((np.cross(nu, y) * E).sum(1), (nu * y).sum(1))); ro = ro[np.linalg.norm(nu, axis=1) > .3] if (np.linalg.norm(nu, axis=1) > .3).any() else ro * 0; w = step(rel)
        txt.append(f'{s}: wrist in line {bx.min():.0f}..{bx.max():.0f}, sideways {bz.min():.0f}..{bz.max():.0f}, {w.max() if len(w) else 0:.0f}/frame; roll from thumb-up {ro.min():.0f}..{ro.max():.0f}; elbow {el.min():.0f}..{el.max():.0f}; hand in space {step(h).max() if len(h) > 1 else 0:.0f}/frame')
    for f in range(len(R)):
        X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]; C = cv @ R[f, ix['Sword']].T + p[f, ix['Sword']]; note = lambda n, L, d: out.setdefault(n, []).append((f, L, round(1000 * d)))
        SOL = {'body': body & (np.maximum(arm['L'], arm['R'])[T].max(1) < .25), 'head': head, 'hair': hair, 'left arm': is_('Hand.L', 'Sleeve.L') & (low['L'][T].min(1) > .8), 'right arm': is_('Hand.R', 'Sleeve.R') & (low['R'][T].min(1) > .8), 'right upper sleeve': is_('Sleeve.R') & (low['R'][T].max(1) < .1)}
        tr = {n: tree(X, T[m]) for n, m in SOL.items() if m.any()}
        THING = {'sickle': (C, CT, ('body', 'head', 'hair', 'left arm', 'right arm', 'right upper sleeve')), 'hand R': (X, T[is_('Hand.R')], ('body', 'head', 'hair', 'left arm')), 'hand L': (X, T[is_('Hand.L')], ('body', 'head', 'hair', 'right arm')), 'sleeve R': (X, T[SOL['right arm'] & is_('Sleeve')], ('body', 'head', 'left arm')), 'sleeve L': (X, T[SOL['left arm'] & is_('Sleeve')], ('body', 'head', 'right arm')), 'pony tail': (X, T[is_('Tail')], ('body',)), 'locks': (X, T[is_('Lock_')], ('body',)), 'ribbon end': (X, T[is_('Ribbon_end')], ('body',))}
        for n, (Y, F, vs) in THING.items():
            q = tree(Y, F)
            for v in vs:
                if n == 'sickle' and v == 'right arm':      # the fist holds the handle: only the blade counts
                    Fb = F[cv[F][:, :, 1].min(1) > .075]; o = tr[v].overlap(tree(Y, Fb)); pts = Y[np.unique(Fb)]
                else: o = tr[v].overlap(q); pts = Y[np.unique(F)]
                if o: note(f'{n} in {v}', len(o), depth(tr[v], pts))
        for n, z in (('sickle', C[:, 2]), ('boots', X[np.unique(T[is_('Boot')]), 2]), ('hands', X[np.unique(T[is_('Hand')]), 2]), ('sleeves', X[np.unique(T[is_('Sleeve')]), 2]), ('hair and ribbon', X[np.unique(T[hair]), 2]), ('body', X[np.unique(T[body]), 2]), ('head', X[np.unique(T[head]), 2])):
            if z.min() < -.004: note(n + ' under the floor', 0, -z.min())
    print(f'== {k} ({len(R)} frames) ' + ' | '.join(txt) + f'; end = start: {np.abs(R[0] - R[-1]).max():.3f}')
    for n, L in out.items(): w = max(L, key=lambda z: z[2]); print(f'   {n}: {len(L)} frames ({L[0][0]}..{L[-1][0]}), worst {w[0]} depth {w[2]} mm')
