"""Shape repair after STOP B, on the frozen UVs; run once after cords.py (does nothing the second time).
1. Leg sinews: both ends of a cord run 4 mm into the bone they belong to, instead of ending as a free spike. Vertex places and the weights of those rings only
   (at the knee cap half its weights: with all of them the last 18 mm stretched 2.85 times in the run).
2. Sleeves: a closed dark disc inside each sleeve, 3 to 4 cm below its top, because one looked through a raised sleeve. New triangles (part Plug.sleeve.L/R), both sides,
   on the darkest spot of the wound's lining in the atlas."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/rig.npz')); q = dict(np.load(P / 'work/geo_Body.npz')); N = [str(x) for x in g['parts']]; V, F, W = g['v'].copy(), g['f'], g['w'].copy(); fp = g['part'][F[:, 0]]; unit = lambda x: x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12)
if 'Plug.sleeve.L' in N: raise SystemExit('already done')
def closest(p, T):                                         # nearest point of the triangles T to p: place, triangle, barycentric
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; n = np.cross(b - a, c - a); A = (n * n).sum(1) + 1e-20; w = p - a; u = np.einsum('ij,ij->i', np.cross(w, c - a), n) / A; v = np.einsum('ij,ij->i', np.cross(b - a, w), n) / A; B = np.stack([1 - u - v, u, v], 1); bad = B.min(1) < 0
    E = []
    for i, j in ((0, 1), (1, 2), (2, 0)): d = T[:, j] - T[:, i]; t = np.clip(((p - T[:, i]) * d).sum(1) / ((d * d).sum(1) + 1e-20), 0, 1); e = np.zeros((len(T), 3)); e[:, i] = 1 - t; e[:, j] = t; E.append(e)
    E = np.array(E); D = np.linalg.norm(np.einsum('eti,tij->etj', E, T) - p, axis=2); k = D.argmin(0); B[bad] = E[k, np.arange(len(T))][bad]; X = np.einsum('ti,tij->tj', B, T); d = np.linalg.norm(X - p, axis=1); i = int(d.argmin()); return X[i], i, B[i], d[i]
moved = np.zeros(len(V), bool)
for s in 'LR':
    for part, bones in ((f'Sinew.thigh.{s}', (f'Bone.femur.{s}',)), (f'Sinew.shin.{s}', (f'Bone.tibia.{s}', f'Bone.fibula.{s}', f'Bone.patella.{s}'))):
        bf = F[np.isin(fp, [N.index(x) for x in bones])]; T = V[bf]; f = F[fp == N.index(part)]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3); _, c = connected_components(coo_matrix((np.ones(len(i) * 2), (np.r_[i[:, 0], i[:, 1]], np.r_[i[:, 1], i[:, 2]])), (len(u),) * 2), False)
        for j in range(c.max() + 1):
            r = u[c == j]; r = r[np.argsort(V[r, 2])]; assert len(r) == 12
            for e in (r[:3], r[-3:]):
                o = V[e].mean(0)
                if o[2] < .30: continue                    # inside the boot
                x, k, b, d = closest(o, T); n = unit(np.cross(T[k, 1] - T[k, 0], T[k, 2] - T[k, 0])); goal = x - n * .004; V[e] = goal + (V[e] - o) * .6; h = .5 if 'shin' in part else 1; W[e] = (1 - h) * g['w'][e] + h * (b @ g['w'][bf[k]]); moved[e] = True; print(part, 'end', o.round(3), 'moved mm', round(float(np.linalg.norm(goal - o)) * 1000, 1))
ri, f = q['ri'], q['f']; m = moved[ri]; q['v'][f[m]] = V[ri[m]]; g['v'], g['w'] = V, W
im = np.asarray(Image.open(P / 'work/maps/lch_basecolor.png').convert('L'), float); mask = np.asarray(Image.open(P / 'work/maps/lch_region_mask.png').convert('RGB'), float).max(2); H = im.shape[0]; best = None
for t in np.flatnonzero(np.isin(q['part'], [i for i, n in enumerate(N) if n in ('Inner', 'Plug.neck')])):
    uv = q['uv'][t]; w = np.random.default_rng(0).dirichlet((1, 1, 1), 60); px = w @ uv; x, y = (px[:, 0] * H).astype(int) % H, ((1 - px[:, 1]) * H).astype(int) % H; a_, b_ = uv[1] - uv[0], uv[2] - uv[0]; area = abs(a_[0] * b_[1] - a_[1] * b_[0]) * H * H
    if area > 300 and mask[y * mask.shape[0] // H, x * mask.shape[1] // H].max() < 8 and (best is None or im[y, x].mean() < best[0]): best = (im[y, x].mean(), t, area)
print('dark spot: grey', round(best[0], 1), 'triangle', best[1], 'texels', round(best[2])); D = q['uv'][best[1]]; D = D.mean(0) + (D - D.mean(0)) * .5
nv, nf, npart, nw, nn, nvq = [], [], [], [], [], []; K = 10
for s in 'LR':
    N.append(f'Plug.sleeve.{s}'); ids = [i for i, n in enumerate(N) if n in (f'Sleeve.outer.{s}', f'Sleeve.inner.{s}')]; sf = F[np.isin(fp, ids)]; T = V[sf]; h = V[np.unique(F[fp == N.index(f'Bone.humerus.{s}')])]; a, b = h[h[:, 2] > 1.46].mean(0), h[h[:, 2] < 1.24].mean(0); ax = unit(b - a); vs = V[np.unique(sf)]; e = unit(np.cross(ax, [0, 1., 0])); w_ = np.cross(ax, e); top = (vs - a) @ ax
    for depth in np.arange(.02, .12, .005):
        s0 = np.sort(top)[4] + depth; o = a + ax * s0; near = vs[np.abs((vs - o) @ ax) < .03]; o = o + (lambda d: d - (d @ ax) * ax)(near.mean(0) - o); ring = []
        for k in range(K):
            d = e * np.cos(2 * np.pi * k / K) + w_ * np.sin(2 * np.pi * k / K); e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; hh = np.cross(d, e2); det = (e1 * hh).sum(1); ok = np.abs(det) > 1e-14; det = np.where(ok, det, 1); r = o - T[:, 0]; u = (r * hh).sum(1) / det; c = np.cross(r, e1); v = (c @ d) / det; t = (e2 * c).sum(1) / det; hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > .005)
            if hit.any(): i = np.flatnonzero(hit)[np.argmax(t[hit])]; ring.append((o + d * (t[i] - .0015), np.array([1 - u[i] - v[i], u[i], v[i]]) @ W[sf[i]]))
        if len(ring) == K: break
    assert len(ring) == K, 'no full ring'; print('disc', s, 'depth', round(depth, 3), 'centre', o.round(3), 'radius mm', [round(float(np.linalg.norm(x - o)) * 1000) for x, _ in ring]); P_ = np.array([x for x, _ in ring] + [o]); w = np.array([w for _, w in ring]); w = np.r_[w, w.mean(0)[None]]; b0 = len(V) + sum(map(len, nv)); nv += [P_ + ax * .0008, P_ - ax * .0008]; nw += [w, w]; npart += [len(N) - 1] * 2 * len(P_)      # two sheets 1.6 mm apart: ray tests lose one of two faces in the same place
    for k in range(K):
        t = np.array([K, k, (k + 1) % K]); n = unit(np.cross(P_[t[1]] - P_[t[0]], P_[t[2]] - P_[t[0]]))
        t, n = (t, n) if n @ ax > 0 else (t[::-1], -n); nf += [t + b0, t[::-1] + b0 + K + 1]; nn += [[n] * 3, [-n] * 3]
nf = np.array(nf); M = len(nf); g['v'] = np.r_[V, np.concatenate(nv)]; g['w'] = np.r_[W, np.concatenate(nw)]; g['part'] = np.r_[g['part'], npart]; g['parts'] = np.array(N); g['mat'] = np.r_[g['mat'], [np.bincount(g['mat'][fp == N.index('Cuirass')]).argmax()] * M]; g['f'] = np.r_[F, nf]
off = len(q['v']) - len(V); q['v'] = np.r_[q['v'], np.concatenate(nv)]; q['f'] = np.r_[q['f'], nf + off]; q['ri'] = np.r_[q['ri'], nf]; q['uv'] = np.r_[q['uv'], np.repeat(D[None], M, 0)]; q['n'] = np.r_[q['n'], np.array(nn)]; q['part'] = np.r_[q['part'], g['part'][nf[:, 0]]]; q['fid'] = np.r_[q['fid'], np.arange(M) + len(F)]
assert np.abs(g['v'][q['ri']] - q['v'][q['f']]).max() < 1e-5; np.savez(P / 'work/rig.npz', **g); np.savez(P / 'work/geo_Body.npz', **q); print('moved', moved.sum(), 'new triangles', M, 'now', len(g['f']))
