"""hem.py <folder with the frozen files>: straight lower edge of the arm band. Its hem corners are moved along the arm onto one plane (at most 8 mm); UVs, triangles, normals and weights stay. Running it twice changes nothing more."""
import hashlib, sys
from pathlib import Path
import numpy as np
D = Path(sys.argv[1]); r = dict(np.load(D / 'rig.npz')); V = r['V'].copy(); J = [str(x) for x in r['joints']]; q = {s: dict(np.load(D / f'geo_{s}.npz')) for s in ('Head', 'Body')}; i = [str(x) for x in r['parts']].index('rag'); vi = np.unique(q['Body']['f'][q['Body']['part'] == i])
a, b = (r['head'][J.index(x)] for x in ('B_L_UpperArm', 'B_L_Forearm')); ax = (b - a) / np.linalg.norm(b - a); t = (V[vi] - a) @ ax; p = V[vi] - a - t[:, None] * ax; e1 = np.cross(ax, [0, 1., 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); A = np.c_[np.ones(len(vi)), p @ e1, p @ e2]
hem = (t > .1685) & (vi < 2628); inner = vi >= 2628; assert hem.sum() == 47 or hem.sum() > 30; c = np.linalg.lstsq(A[hem], t[hem], rcond=None)[0]; new = t.copy(); new[hem] = (A @ c)[hem]; new[inner] = (A @ c)[inner] - .012; print('hem corners', int(hem.sum()), 'moved at most mm', round(1000 * float(np.abs(new - t).max()), 1), 'edge at', c.round(4)); V[vi] += (new - t)[:, None] * ax
# the bare arm must not show through the band between two of its corners: samples on every outer triangle against the arm under them
import bvh
P_ = [str(x) for x in r['parts']]; arm = r['F'][(r['part'][r['F']] == P_.index('arm_L')).all(1)]; T = bvh.Tree(V, arm); f = r['F'][(r['part'][r['F']] == i).all(1)]; n6 = [np.array([x, y, 6 - x - y]) / 6 for x in range(7) for y in range(7 - x)]; start = V.copy()
def radial(q): s = (q - a) @ ax; w = q - a - s[:, None] * ax; l = np.linalg.norm(w, axis=1); return s, w / np.maximum(l, 1e-9)[:, None], l
_, d0, _ = radial(V[f].mean(1)); fn = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]; f = f[(fn * d0).sum(1) > .3]; o = np.unique(f); key = {}
for v in o: key.setdefault(tuple(np.round(V[v], 5)), []).append(v)
same = {v: k for k in key.values() for v in k}; worst = []
for step in range(12):
    up = np.zeros(len(V)); m = 0.
    for w in n6:
        at = (V[f] * w[None, :, None]).sum(1); s, d, l = radial(at); h = T.trace(a + s[:, None] * ax + .09 * d, -d, .09, 1); lack = np.where(h[1] >= 0, .09 - h[0] + .0012 - l, 0).clip(0); m = max(m, float(lack.max()))
        for j in range(3): np.maximum.at(up, f[:, j], lack * (w[j] > .15))
    worst.append(round(1000 * m, 2))
    if m < 2e-4: break
    for v in o: up[v] = max(up[u] for u in same[v])
    _, d, _ = radial(V[o]); V[o] += (np.minimum(up[o], .003) * 1.05)[:, None] * d
mv = np.linalg.norm(V[o] - start[o], axis=1); rest = np.setdiff1d(vi, o)
for v in rest:                                             # edge and lining follow the outer corner they belong to
    k = o[np.linalg.norm(start[o] - start[v], axis=1).argmin()]; V[v] += (V[k] - start[k]) if np.linalg.norm(start[k] - start[v]) < .016 else 0
print('arm over the band before each step, mm', worst, 'corners raised', int((mv > 1e-5).sum()), 'at most mm', round(1000 * float(mv.max()), 1)); r['V'] = V; np.savez(D / 'rig.npz', **r)
for s, x in q.items(): x['v'] = V; np.savez(D / f'geo_{s}.npz', **x)
(D / 'sums.txt').write_text(''.join(f'{hashlib.sha256((D / f).read_bytes()).hexdigest()}  {f}\n' for f in ('rig.npz', 'clips.npz', 'geo_Head.npz', 'geo_Body.npz')))
