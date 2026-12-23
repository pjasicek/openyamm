"""Motion check on the real meshes, every frame of every clip: both hands (with nails) and sleeves against the rest, banners against arms and gold,
shoes against the skirt, everything against the floor; wrist angles, jumps, start and end pose, hand speed. blender -b -P hand_gate.py -- [clip ...]"""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; V, W, T = g['v'], g['w'], g['f']; PT = np.array([str(x) for x in g['parts']])[g['part']]; fp = PT[T[:, 0]]
def tree(X, F): u, i = np.unique(F, return_inverse=True); return BVHTree.FromPolygons(X[u].tolist(), i.reshape(-1, 3).tolist(), epsilon=0.0)
def depth(tr, X, reach=.10):
    m = 0
    for x in X:
        h = tr.find_nearest(Vector(x), reach)
        if h[0] is not None and (Vector(x) - h[0]).dot(h[1]) < 0: m = max(m, h[3])
    return m
S = {}
for s in 'LR':
    lo = W[:, [i for i, n in enumerate(N) if n.startswith((f'B_{s}_Forearm', f'B_{s}_Hand', f'B_{s}_Finger', f'Sleeve{s}'))]].sum(1); arm = lo + W[:, [ix[f'B_{s}_UpperArm'], ix[f'B_{s}_UpperArmTwist'], ix[f'B_{s}_Clavicle']]].sum(1)
    hand = np.isin(fp, ['Hand.' + s] + [f'Nail{i}.{s}' for i in range(1, 6)]); sl = (fp == 'Tunic') & (lo[T].min(1) > .8); core = ~hand & (arm[T].max(1) < .30) & ~np.isin(fp, ('Eye.L', 'Eye.R', 'Shin.L', 'Shin.R', 'Shoe.L', 'Shoe.R')); hv = core & ~np.isin(fp, ('Skirt', 'Banner.L', 'Banner.R', 'Rope_end.L', 'Rope_end.R')); S[s] = (hand, sl, core, hv)
ban = np.isin(fp, ('Banner.L', 'Banner.R')); gold = np.isin(fp, ('Crescent', 'Plate')); body = np.isin(fp, ('Tunic', 'Collar', 'Hair', 'Skin', 'Skirt')); legs = np.char.startswith(fp, 'Shin') | np.char.startswith(fp, 'Shoe'); sk = fp == 'Skirt'
ref = {s: g['R'][ix[f'B_{s}_Forearm']].T @ g['R'][ix[f'B_{s}_Hand']] for s in 'LR'}; step = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1)))
for k in a or sorted({x.split('|')[0] for x in c.files}):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); out = {}; note = lambda n, f, o, d, parts='': out.setdefault(n, []).append((f, o, round(1000 * d), parts))
    for f in range(len(R)):
        X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]
        for s in 'LR':
            hand, sl, core, hv = S[s]; o_ = 'LR'['RL'.index(s)]; tc = tree(X, T[core]); H = tree(X, T[hand]); r = tc.overlap(H)
            if r: note(f'hand {s} in ' + '/'.join(sorted({str(fp[np.flatnonzero(core)[i]]) for i, _ in r})), f, len(r), depth(tc, X[np.unique(T[hand])]))
            th = tree(X, T[hv]); r = th.overlap(tree(X, T[sl]))
            if r: note(f'sleeve {s} in ' + '/'.join(sorted({str(fp[np.flatnonzero(hv)[i]]) for i, _ in r})), f, len(r), depth(th, X[np.unique(T[sl])]))
        r = tree(X, T[S['L'][0]]).overlap(tree(X, T[S['R'][0]]))
        if r: note('hand in hand', f, len(r), 0)
        for s in 'LR':
            q = tree(X, T[S[s][1] | S[s][0]]).overlap(tree(X, T[ban]))
            if q: note(f'banner in arm {s}', f, len(q), 0)
        q = tree(X, T[body]).overlap(tree(X, T[ban]))
        if q: note('banner in the body', f, len(q), 0, sorted({str(fp[np.flatnonzero(body)[i]]) for i, _ in q}))
        q = tree(X, T[sk]).overlap(tree(X, T[legs]))
        if q: ts = tree(X, T[sk]); note('shoe or shin through the skirt', f, len(q), 0)
        for n_ in ('Skirt', 'Tunic', 'Banner', 'Rod', 'Hand', 'Shoe', 'Cap', 'Band', 'Crescent', 'Hair', 'Rope', 'Plate'):
            z = X[np.char.startswith(PT, n_), 2].min()
            if z < -.004: note(f'{n_} under the floor', f, 0, -z)
    print(f'== {k} ({len(R)} frames) start/end from the standing pose: ' + ' / '.join('%.1f mm' % (1000 * np.abs(p[i, :45] - c['Standing|p'][0, :45]).max()) for i in (0, -1)))
    for s in 'LR':
        rel = np.einsum('ji,fjk->fik', ref[s], R[:, ix[f'B_{s}_Forearm']].transpose(0, 2, 1) @ R[:, ix[f'B_{s}_Hand']]); e = -R[:, ix[f'B_{s}_Forearm']][:, :, 0]; H = R[:, ix[f'B_{s}_Hand']]; bx = np.degrees(np.arcsin(np.clip((e * H[:, :, 1]).sum(1), -1, 1))); bz = np.degrees(np.arcsin(np.clip((e * H[:, :, 2]).sum(1), -1, 1))); sp = np.linalg.norm(np.diff(p[:, ix[f'B_{s}_Hand']], axis=0), axis=1) * 30 if len(R) > 1 else np.zeros(1); el = 180 - np.degrees(np.arccos(np.clip(np.einsum('fi,fi->f', R[:, ix[f'B_{s}_UpperArm']][:, :, 0], R[:, ix[f'B_{s}_Forearm']][:, :, 0]), -1, 1)))
        print(f'   {s} wrist sideways {bx.min():.0f}..{bx.max():.0f}, bent back/closed {bz.max():.0f}..{bz.min():.0f}, turns up to {step(rel).max() if len(R) > 1 else 0:.0f} deg/frame, in space {step(H).max() if len(R) > 1 else 0:.0f}; elbow {el.min():.0f}..{el.max():.0f}; hand speed peak {sp.max():.1f} m/s at {(sp.argmax() + .5) / 30:.2f} s, z {p[sp.argmax(), ix[f"B_{s}_Hand"], 2]:.2f}, y {p[sp.argmax(), ix[f"B_{s}_Hand"], 1]:.2f}')
    for n, L in sorted(out.items()): w = max(L, key=lambda z: (z[2], z[1])); print(f'   {n}: {len(L)} frames ({L[0][0]}..{L[-1][0]}), worst frame {w[0]}: {w[1]} triangle pairs, depth {w[2]} mm {w[3]}')
