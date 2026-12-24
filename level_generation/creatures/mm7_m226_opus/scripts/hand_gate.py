"""Every frame on the real meshes: falchion, right hand with bracer and left hand with bracer against the rest of the body; wrist bend; and what comes out through what covers it (arms and
shoulders through the plate and its rim, jaw and neck through the roll collar, ponytail into plate, collar and back, trousers through the boot tops, jerkin through the belt).
hand_gate.py -- [clip ...]"""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); ix = {str(n): i for i, n in enumerate(g['names'])}; V, W, T = g['v'], g['w'], g['f']; PT = np.array([str(x) for x in g['parts']]); fp = PT[g['part']][T[:, 0]]; base = np.array([x.split('.')[0].split('_')[0].rstrip('0123456789') for x in fp])
arm = {k: W[:, [i for n, i in ix.items() if n.startswith(f'B_{k}_') and any(q in n for q in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]].sum(1) for k in 'LR'}; fore = {k: W[:, [i for n, i in ix.items() if n.startswith(f'B_{k}_') and any(q in n for q in ('Forearm', 'Hand', 'Finger'))]].sum(1) for k in 'LR'}
own = {k: arm[k][T].max(1) > .05 for k in 'LR'}; hair = np.isin(base, ('Tail',)); sword = fp == 'Sword'; hand = {k: np.isin(fp, (f'Hand.{k}', f'Bracer.{k}')) | np.char.startswith(fp, f'Spike.{k}') for k in 'LR'}
TESTS = {'falchion': (sword, ~sword & ~hair & ~hand['R'] & ~(own['R'] & (fore['R'][T].min(1) > .6))), 'falchion against hair and ponytail': (sword, np.isin(base, ('Hair', 'HairBurn', 'Tail', 'Lock', 'Tie'))), 'R hand': (hand['R'], ~sword & ~hair & ~own['R']), 'L hand': (hand['L'], ~hair & ~own['L'])}
def tree(X, F): u, i = np.unique(F, return_inverse=True); return BVHTree.FromPolygons(X[u].tolist(), i.reshape(-1, 3).tolist())
def depth(tr, X):
    m = 0
    for x in X:
        h = tr.find_nearest(Vector(x), .12)
        if h[0] is not None and (Vector(x) - h[0]).dot(h[1]) < 0: m = max(m, h[3])
    return m
fc = V[T].mean(1); fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12
def outer(m, axis):
    """Only the faces of a closed part that look away from its axis: x, y of the axis, or a point below for the plate."""
    d = fc - axis(fc); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-12; return T[m & ((fn * d).sum(1) > .25)]
SM = np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (1/3, 1/3, 1/3)])
def pts(m): F = T[m]; return np.repeat(F, len(SM), 0), np.tile(SM, (len(F), 1))      # corners, edge middles and centres of the covered part's triangles
trunk = lambda c: np.c_[np.zeros(len(c)), np.full(len(c), -.03), c[:, 2]]; below = lambda c: c * [.55, .4, 0] + [0, 0, 1.05]; leg = lambda c: np.c_[np.sign(c[:, 0]) * .150, np.full(len(c), .008), c[:, 2]]; tie = np.array(__import__('json').loads((P / 'work/tail.json').read_text())['path'][0]); hw = W[:, ix['B_Head']] + W[:, ix['B_Neck']]
arms = np.isin(base, ('Jerkin', 'Bracer', 'Spike', 'Hand')); far = np.linalg.norm(fc - tie, axis=1) > .07
yk = np.load(P / 'work/yoke.npz')['SF']; from mathutils.kdtree import KDTree
kd = KDTree(yk.shape[0] * yk.shape[1]); [kd.insert(q, i) for i, q in enumerate(yk.reshape(-1, 3))]; kd.balance()
rt = np.array([kd.find(q)[1] // yk.shape[1] for q in fc]) / 40; d_ = fc - below(fc); d_ /= np.linalg.norm(d_, axis=1)[:, None] + 1e-12; RIMF = T[(base == 'Rim') & ((fn * d_).sum(1) > .25) & (rt > .89)]      # the rim's outside, without the strip that closes it under the plate
POKE = {'arm or shoulder through plate': (pts(arms), outer(base == 'Yoke', below), 1, .06), 'arm or shoulder through rim': (pts(arms), RIMF, 1, .03), 'jaw or neck through roll collar': (pts((base == 'Skin') & (hw[T].min(1) > .5)), outer(base == 'Cowl', lambda c: np.c_[np.zeros(len(c)), np.full(len(c), -.035), c[:, 2]]), 1, .03),
        'ponytail into plate/collar/back': (pts((base == 'Tail') & far), T[np.isin(base, ('Yoke', 'Rim', 'Cowl', 'Jerkin'))], -1, .05), 'trousers through boot top': (pts(base == 'Trousers'), outer(np.isin(fp, ('Boot.L_cuff', 'Boot.R_cuff')), leg), 1, .03), 'cloth through belt': (pts(np.isin(base, ('Jerkin', 'Trousers')) & (np.abs(fc[:, 0]) < .24)), outer(np.isin(base, ('Belt',)), trunk), 1, .03), 'cloth through hanging belt': (pts(base == 'Trousers'), outer(base == 'Hangbelt', trunk), 1, .03), 'sheath into trousers': (pts(base == 'Sheath'), T[base == 'Trousers'], -1, .05), 'knife into trousers': (pts(base == 'Knife'), T[base == 'Trousers'], -1, .05), 'ear, jaw or hair into plate': (pts(np.isin(base, ('Hair', 'Lock')) | ((base == 'Skin') & (W[:, ix['B_Head']][T].min(1) > .9))), T[np.isin(base, ('Yoke', 'Rim'))], -1, .05)}
def out_of(X, ids, F, sign, lim, tr):
    """sign 1: how far vertices stand outside a cover they belong under (nearest face looks at them, close to it); -1: how deep vertices are inside a solid."""
    Q = np.einsum('nc,ncd->nd', ids[1], X[ids[0]]); r = np.zeros(len(Q))
    for k, q in enumerate(Q):
        x = Vector(q); h = tr.find_nearest(x, lim)
        if h[0] is None: continue
        d = (x - h[0]).dot(h[1])
        if sign * d > 0 and abs(d) > .8 * h[3]: r[k] = abs(d)
    return r
REST = {n: out_of(V, i, F, s, l, BVHTree.FromPolygons(V.tolist(), F.tolist())) for n, (i, F, s, l) in POKE.items()}
print('in the rest pose, mm:', {n: round(1000 * float(r.max()), 1) for n, r in REST.items()})
H, FO, SW = ix['B_R_Hand'], ix['B_R_Forearm'], ix['Sword']; ref = g['R'][FO].T @ g['R'][H]
for k in a or sorted({x.split('|')[0] for x in c.files if '|' in x}):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); out = {}
    rel = np.einsum('ji,fjk->fik', ref, R[:, FO].transpose(0, 2, 1) @ R[:, H]); bx = np.degrees(np.arctan2(rel[:, 1, 0], rel[:, 0, 0])); bz = np.degrees(np.arctan2(-rel[:, 2, 0], np.hypot(rel[:, 0, 0], rel[:, 1, 0]))); step = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1)))
    for f in range(0, len(R), 3 if k == 'Standing' else 1):
        X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]
        for n, (m, rest) in TESTS.items():
            B_ = tree(X, T[rest]); o = B_.overlap(tree(X, T[m]))
            if o: out.setdefault(n, []).append((f, len(o), round(1000 * depth(B_, X[np.unique(T[m])])), sorted({str(base[np.flatnonzero(rest)[i]]) for i, _ in o})))
        for n, (ids, F, s, l) in POKE.items():
            r = out_of(X, ids, F, s, l, BVHTree.FromPolygons(X.tolist(), F.tolist())); r = np.where(REST[n] > .0005, np.maximum(0, r - REST[n]), r); j = int(r.argmax())
            if r[j] > .002: out.setdefault(n, []).append((f, int((r > .002).sum()), round(1000 * r[j], 1), [str((ids[1][j] @ V[ids[0][j]]).round(2).tolist())]))
        z = X[np.unique(T[sword])][:, 2].min()
        if z < -.004: out.setdefault('blade under the floor', []).append((f, 0, round(-1000 * z), []))
    el = 180 - np.degrees(np.arccos(np.clip((R[:, ix['B_R_UpperArm']][:, :, 0] * R[:, FO][:, :, 0]).sum(1), -1, 1))); up = {q: np.degrees(np.arcsin(np.clip(-(np.einsum('nij,nj->ni', (R[:, ix['B_Spine1']] @ g['R'][ix['B_Spine1']].T).transpose(0, 2, 1), R[:, ix[f'B_{q}_UpperArm']][:, :, 0])[:, 2]), -1, 1))).max().round() for q in 'LR'}
    print(f'== {k} ({len(R)} frames) wrist: side {bx.min():.0f}..{bx.max():.0f}, up/down {bz.min():.0f}..{bz.max():.0f}, turns up to {step(rel).max() if len(rel) > 1 else 0:.0f} deg/frame; hand in space up to {step(R[:, H]).max() if len(R) > 1 else 0:.0f}; elbow {el.min():.0f}..{el.max():.0f}; upper arm above level at most L {up["L"]} R {up["R"]} deg')
    for n, L in out.items(): w = max(L, key=lambda z: z[2]); print(f'   {n}: {len(L)} frames ({L[0][0]}..{L[-1][0]}), worst frame {w[0]}: {w[2]} mm, {w[1]} faces/points, {w[3] if n not in TESTS else sorted(set(sum((z[3] for z in L), [])))}')
