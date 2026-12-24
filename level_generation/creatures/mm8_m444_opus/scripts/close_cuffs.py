"""close_cuffs.py: work/frozen/ -> work/closed/ (rig.npz, geo_Body.npz, geo_Head.npz), the files export.py, lods.py and verify_glb.py read. Closes each cuff against the background with two shallow cones of 14 triangles: one in the hole of the
floor round the wrist, facing the hand, one in the rear edge round the sleeve, facing the elbow. They hang on the cuff's own rim vertices and one new vertex on the axis, rigid with the cuff, and use the dark texels of the cuff's
floor: the frozen UVs, the paint and all old vertices and triangles stay as they are."""
from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; O = P / 'work/closed'; O.mkdir(exist_ok=True); g = dict(np.load(P / 'work/frozen/rig.npz')); q = dict(np.load(P / 'work/frozen/geo_Body.npz')); PN = [str(x) for x in g['parts']]; nm = [str(x) for x in g['names']]
# the ledge under the right armpit (a step of the back panel that read as a hard vertical line): its vertices are relaxed, their normals smoothed; ledge() also calms the baked normals there (compose.py)
from ledge import ledge
J = PN.index('Jumper'); f = q['ri'][q['part'] == J]; u, ix = np.unique(np.round(g['v'], 6), axis=0, return_inverse=True); ix = ix.ravel(); t = ix[f]; e = np.unique(np.sort(np.r_[t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]], 1), axis=0); X = u.copy(); k = ledge(X)[:, None] * np.isin(np.arange(len(u)), t)[:, None]
def mean(Y): s = np.zeros_like(Y); c = np.zeros(len(Y)); [(np.add.at(s, e[:, i], Y[e[:, 1 - i]]), np.add.at(c, e[:, i], 1)) for i in (0, 1)]; return s / np.maximum(c, 1)[:, None]
for _ in range(8): X = X + .5 * k * (mean(X) - X)
mv = np.linalg.norm(X - u, axis=1); jv = np.unique(f); g['v'] = g['v'].copy(); g['v'][jv] = X[ix[jv]]; N = np.zeros_like(X); fn = np.cross(X[t[:, 1]] - X[t[:, 0]], X[t[:, 2]] - X[t[:, 0]]); [np.add.at(N, t[:, i], fn) for i in range(3)]; nz = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9); N = nz(N)
for _ in range(3): N = nz(N + k * mean(N))
qn = q['n'].reshape(-1, 3, 3); w = k[t]; r = q['part'] == J; qn[r] = nz(qn[r] * (1 - w) + N[t] * w); q['n'] = qn.reshape(q['n'].shape); q['v'] = q['v'].copy(); q['v'] = g['v'][:len(q['v'])] if len(q['v']) == len(g['v']) and (q['f'] == q['ri']).all() else q['v']; print('ledge:', int((mv > 1e-4).sum()), 'vertices moved, at most', round(float(mv.max() * 1000), 1), 'mm')
new = {k: [] for k in q}; V, Wt, Pt = [], [], []; n0 = len(g['v'])
for s in 'LR':
    pid = PN.index('Cuff.' + s); a, b = (g['pos'][nm.index(f'B_{s}_{x}')] for x in ('Forearm', 'Hand')); d = (b - a) / np.linalg.norm(b - a); T = np.flatnonzero(q['part'] == pid); F = q['ri'][T]; E = {(t[i], t[(i + 1) % 3]): (k, i) for k, t in zip(T, F) for i in range(3)}; B = {u: v for u, v in E if (v, u) not in E}; loops = []
    while B:
        u = next(iter(B)); L = [u]; w = B.pop(u)
        while w != u: L.append(w); w = B.pop(w)
        loops.append(L)
    assert len(loops) == 2; loops.sort(key=lambda L: ((g['v'][L] - a) @ d).mean()); rear, front = loops
    src = []                                               # the floor triangle at each edge of the front loop: its UVs serve both cones
    for i, u in enumerate(front): k, c = E[u, front[(i + 1) % 14]]; src.append((k, c))
    for L, depth, face in ((front, -.004, d), (rear, .040, -d)):      # the middle lies behind the floor, or deep in the sleeve
        X = g['v'][L]; m = X.mean(0) + d * depth; ci = n0 + len(V); V.append(m); w = np.zeros(g['w'].shape[1], g['w'].dtype); w[nm.index(f'B_{s}_ForearmTwist')] = 1; Wt.append(w); Pt.append(pid)
        for i in range(len(L)):
            u, v = L[i], L[(i + 1) % len(L)]; tri = [v, u, ci]; x = np.array([g['v'][v], g['v'][u], m]); n = np.cross(x[1] - x[0], x[2] - x[0]); n /= np.linalg.norm(n); assert n @ face > .3, (s, depth, n @ face)
            k, c = src[i]; uv = q['uv'].reshape(-1, 3, 2)[k]; new['uv'].append(uv[[(c + 1) % 3, c, (c + 2) % 3]]); new['n'].append(np.tile(n, (3, 1))); new['ri'].append(tri); new['f'].append(tri)
            for z in ('part', 'mat', 'lin', 'fid'): new[z].append(q[z][k])
g['v'] = np.r_[g['v'], V]; g['w'] = np.r_[g['w'], Wt]; g['part'] = np.r_[g['part'], np.array(Pt, g['part'].dtype)]
same = np.abs(g['v'][q['ri'].ravel()] - q['v'][q['f'].ravel()]).max() < 5e-5; assert same; q['f'] = q['ri']; q['v'] = g['v']; k = len(q['part'])
for z in new:
    if z != 'v': q[z] = np.concatenate([q[z], np.array(new[z], q[z].dtype).reshape(-1, *q[z].shape[1:])])
# between the brows the skin faces down and turned into one dark row with them at ten steps: the normals there look forward
h = dict(np.load(P / 'work/frozen/geo_Head.npz')); n = h['n'].reshape(-1, 3, 3); r = h['part'] == PN.index('Skin'); x = g['v'][h['ri'][r]]; ax = np.abs(x[..., 0]); st = lambda a, b, y: (lambda t: t * t * (3 - 2 * t))(np.clip((y - a) / (b - a), 0, 1)); w = ((1 - st(.0085, .0165, ax)) * st(1.622, 1.632, x[..., 2]) * (1 - st(1.650, 1.664, x[..., 2])) * (x[..., 1] < -.12))[..., None] * .9
n[r] = nz(n[r] * (1 - w) + nz(np.stack([x[..., 0] * 22, np.full(ax.shape, -.95), np.full(ax.shape, .24)], -1)) * w); h['n'] = n.reshape(h['n'].shape); np.savez(O / 'geo_Head.npz', **h); print('between the brows:', int((w > .1).sum()), 'corners turned')
np.savez(O / 'rig.npz', **g); np.savez(O / 'geo_Body.npz', **q); print('cuffs closed:', len(q['part']) - k, 'triangles,', len(V), 'vertices')
