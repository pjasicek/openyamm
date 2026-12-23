"""Motion gate on the real skinned mesh, every frame of every clip: hands against everything, forearms against the trunk, cloth against skin,
hair against shoulders, floor; wrist bends and turns; one-frame jumps.  gate.py [clip ...]"""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = [x for x in sys.argv[sys.argv.index('--') + 1:] if x != '--where'] if '--' in sys.argv else []; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; PT = np.array([str(x) for x in g['parts']]); V, W, T = g['v'], g['w'], g['f']; part = PT[g['part']]; fp = part[T[:, 0]]; inner = g['inner'][T].min(1) > 0
ws = lambda keys: W[:, [i for i, n in enumerate(N) if any(k in n for k in keys)]].sum(1)
HW = {s: ws([f'B_{s}_Hand', f'B_{s}_Finger']) for s in 'LR'}; AW = {s: ws([f'B_{s}_Hand', f'B_{s}_Finger', f'B_{s}_Forearm', f'B_{s}_UpperArm', f'B_{s}_Clavicle', f'B_{s}_Elbow']) for s in 'LR'}; FW = {s: ws([f'B_{s}_Hand', f'B_{s}_Finger', f'B_{s}_Forearm']) for s in 'LR'}
hand = {s: (fp == 'Skin') & (HW[s][T].min(1) > .7) for s in 'LR'}; fore = {s: (fp == 'Skin') & (FW[s][T].min(1) > .8) & ~hand[s] for s in 'LR'}; rest = {s: AW[s][T].max(1) < .25 for s in 'LR'}; rest = {s: rest[s] | ((fp == 'Vest') & (AW[s][T].max(1) < .6)) for s in 'LR'}
def tree(X, F): u, i = np.unique(F, return_inverse=True); return BVHTree.FromPolygons(X[u].tolist(), i.reshape(-1, 3).tolist())
def depth(tr, X, lim=.10):
    m = 0
    for x in X:
        h = tr.find_nearest(Vector(x), lim)
        if h[0] is not None and (Vector(x) - h[0]).dot(h[1]) < 0: m = max(m, h[3])
    return m
skin_f = (fp == 'Skin') & ~inner; vs = {n: np.unique(T[(fp == n) & ~inner]) for n in ('Vest', 'Trousers')}; hair_v = np.unique(T[fp == 'Hair']); sk_body = skin_f & (ws(['B_Head'])[T].max(1) < .3)
def open_faces(F):                                         # faces near an open border of the trimmed skin say nothing about inside and outside
    c = {}
    for f in F:
        for a, b in zip(f, np.roll(f, -1)): e = (min(a, b), max(a, b)); c[e] = c.get(e, 0) + 1
    bv = {v for e, k in c.items() if k == 1 for v in e}
    for _ in range(2): bv |= {v for f in F if any(x in bv for x in f) for v in f}
    return np.array([any(x in bv for x in f) for f in F])
def signed(tr, X, lim=.06, skip=None):
    d = np.full(len(X), 9.)
    for i, x in enumerate(X):
        h = tr.find_nearest(Vector(x), lim)
        if h[0] is not None and not (skip is not None and skip[h[2]]): d[i] = h[3] * (1 if (Vector(x) - h[0]).dot(h[1]) > 0 else -1)
    return d
base = {}; SKO, TRO = open_faces(T[skin_f]), open_faces(T[(fp == 'Trousers') & ~inner]); SKA = ws(['UpperArm', 'Elbow', 'Forearm'])[T[skin_f]].max(1) > .3      # the arm lying against the cloth is a touch, not skin through cloth
BDO = open_faces(T[sk_body | (fp == 'Vest') & ~inner])
def cloth(X):
    o = {}; ts = tree(X, T[skin_f]); o['skin through vest'] = signed(ts, X[vs['Vest']], skip=SKO | SKA); o['skin through trousers'] = signed(ts, X[vs['Trousers']], skip=SKO); tt = tree(X, T[(fp == 'Trousers') & ~inner]); o['trousers through vest'] = signed(tt, X[vs['Vest']], skip=TRO); o['hair in neck/shoulders'] = signed(tree(X, T[sk_body | (fp == 'Vest') & ~inner]), X[hair_v], skip=BDO); return o
tri_s = T[skin_f & (T_ARM := ws(['UpperArm', 'Elbow', 'Forearm', 'Hand', 'Finger', 'Head'])[T].max(1) < .3)]; CLO = {n: T[(fp == n) & ~inner] for n in ('Vest', 'Trousers')}
WHERE = None; q_ = V[tri_s]; RESTP = np.concatenate([q_.mean(1)] + [(q_ * np.array(b)[None, :, None]).sum(1) for b in ((.7, .15, .15), (.15, .7, .15), (.15, .15, .7))]); PRINTW = '--where' in sys.argv
def poke(X):                                               # skin points that have the outer side of a garment just behind them
    q = X[tri_s]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]; pts = np.concatenate([q.mean(1)] + [q @ np.eye(3)[0] * 0 + (q * np.array(b)[None, :, None]).sum(1) for b in ((.7, .15, .15), (.15, .7, .15), (.15, .15, .7))]); nn = np.tile(nn, (4, 1)); o = {}
    for n, F in CLO.items():
        tr = tree(X, F); d = []
        for j_, (p_, m_) in enumerate(zip(pts, nn)):
            h = tr.ray_cast(Vector(p_), Vector(-m_), .03)
            if h[0] is not None and h[1].dot(Vector(m_)) > .3: d.append(h[3]); WHERE.append((round(1000 * h[3]), np.round(RESTP[j_], 2).tolist())) if WHERE is not None else None
        o[n] = d
    return o
print('rest pose: skin showing through', {n: len(d) for n, d in poke(V).items()}); base = cloth(V); print('rest pose: verts inside >2 mm', {k: int((v < -.002).sum()) for k, v in base.items()}); ang = lambda M: np.degrees(np.arccos(np.clip((np.einsum('...ab,...ab->...', M[1:], M[:-1]) - 1) / 2, -1, 1)))
for k in a or sorted({x.split('|')[0] for x in c.files}):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); bad = {}; zl = []
    for f in range(len(R)):
        X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]; zl.append(X[:, 2].min())
        for s in 'LR':
            tr = tree(X, T[rest[s]])
            for n, F in (('hand', T[hand[s]]), ('forearm', T[fore[s]])):
                q = tr.overlap(tree(X, F))
                if q: bad.setdefault(f'{s} {n} in body', []).append((f, round(1000 * depth(tr, X[np.unique(F)])), sorted({str(fp[np.flatnonzero(rest[s])[i]]) for i, _ in q})))
        WHERE = [] if PRINTW else None; pk = poke(X); [print('  at', k, f, w) for w in (WHERE or [])]
        for n, d in pk.items():
            if d: bad.setdefault(f'skin seen through {n}', []).append((f, round(1000 * max(d)), [f'{len(d)} pts']))
        for n, d in cloth(X).items():
            m = (d < -.004) & (base[n] > -.002)
            if m.any(): bad.setdefault(n, []).append((f, round(-1000 * d[m].min()), [f'{int(m.sum())} verts']))
            if m.any() and PRINTW: vi = vs['Vest' if 'vest' in n.split()[-1] else 'Trousers']; print('  at', k, f, n, [(np.round(V[i], 2).tolist(), round(1000 * e), N[W[i].argmax()]) for i, e in zip(vi[m], d[m])])
    j = ang(R); jm = np.unravel_index(j.argmax(), j.shape); ac = np.abs(np.diff(j, axis=0)); am = np.unravel_index(ac.argmax(), ac.shape) if len(ac) else (0, 0)
    print(f'== {k} {len(R)} frames; lowest point {1000 * min(zl):.0f}..{1000 * max(zl):.0f} mm; fastest joint {j.max():.0f} deg/frame {N[jm[1]]} f{jm[0]}; biggest change of speed {ac.max() if len(ac) else 0:.0f} {N[am[1]]} f{am[0]}')
    for s in 'LR':
        f_, h_ = ix[f'B_{s}_Forearm'], ix[f'B_{s}_Hand']; ref = g['R'][f_].T @ g['R'][h_]; rel = np.einsum('ji,fjk->fik', ref, R[:, f_].transpose(0, 2, 1) @ R[:, h_]); rr = R[:, f_].transpose(0, 2, 1) @ R[:, h_]; sw = np.degrees(np.arccos(np.clip(rr[:, 0, 0], -1, 1))); u = R[:, ix[f'B_{s}_UpperArm']]; el = 180 - np.degrees(np.arccos(np.clip((u[:, :, 0] * R[:, f_][:, :, 0]).sum(1), -1, 1))); w = ang(rel); print(f'   {s}: wrist off straight {sw.min():.0f}..{sw.max():.0f}, turns up to {w.max():.0f} deg/frame, elbow {el.min():.0f}..{el.max():.0f}')
    for n, L in bad.items(): w = max(L, key=lambda z: z[1]); print(f'   {n}: {len(L)} frames ({L[0][0]}..{L[-1][0]}), worst f{w[0]} {w[1]} mm {sorted(set(sum((z[2] for z in L), [])))[:6]}')
    if not bad: print('   clean')
