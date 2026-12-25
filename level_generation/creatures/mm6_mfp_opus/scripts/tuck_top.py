"""tuck_top.py [apply]: the skirt's top row stood level with the middle fold of the waistband and came through it. Moves only positions (work/shape_fix.npz, added by export.py); topology, UVs, weights and the paint raster stay frozen.
Prints for rest and all clips how many samples of band and sash have skirt cloth in front of them (within 15 mm outward)."""
import sys
from pathlib import Path
import numpy as np
from geo import Tree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/frozen/rig.npz'); c = np.load(P / 'work/clips.npz'); PN = [str(x) for x in g['parts']]; v, f, part, W = g['v'], g['f'], g['part'], g['w']; fp = part[f[:, 0]]; ID = PN.index
def radial(p, n):
    d = n.copy(); d[:, 2] = 0; e = p - [0, -.03, 0]; e = e * [1, 1, 0]; return (d * e).sum(1) / np.maximum(np.linalg.norm(e, axis=1), 1e-9)
B = np.array([[a, b, 1 - a - b] for a, b in ((1/3, 1/3), (.6, .2), (.2, .6), (.2, .2), (.08, .46), (.46, .08), (.46, .46))])
def outer(name):
    q = f[fp == ID(name)]; n = np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 2]] - v[q[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; m = v[q].mean(1); return q[(radial(m, n) > .3) & (m[:, 2] < 1.0)]
OUT = {k: outer(k) for k in ('Waistband', 'Sash')}; SK = f[np.isin(fp, [ID('Skirt'), ID('Skirt.edge')])]
def pokes(x):
    T = Tree(x, SK); r = {}
    for k, q in OUT.items():
        n = np.cross(x[q[:, 1]] - x[q[:, 0]], x[q[:, 2]] - x[q[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; p = np.einsum('sk,tkc->tsc', B, x[q]).reshape(-1, 3); d = np.repeat(n, len(B), 0); t = np.asarray(T.ray(p + d * 1e-5, d, .015)[0]); h = np.isfinite(t) & (t < .015); r[k] = (int(h.sum()), len(h), round(1000 * float(t[h].max()), 1) if h.any() else 0.)
    return r
def pose(v0, clip, i):
    R, p = c[clip + '|R'][i], c[clip + '|p'][i]; M = np.einsum('jab,jcb->jac', R, g['R']); return np.einsum('ij,jab,ib->ia', W, M, v0) + W @ (p - np.einsum('jab,jb->ja', M, g['pos']))
def report(v0, tag):
    print(tag, 'rest', pokes(v0))
    for k in sorted({x.split('|')[0] for x in c.files if x.endswith('|R')}):
        r = [pokes(pose(v0, k, i)) for i in range(0, len(c[k + '|R']), 4)]; print(tag, k, {n: ('mean', round(np.mean([x[n][0] for x in r]), 1), 'worst', max(x[n][0] for x in r), 'of', r[0][n][1], 'mm', max(x[n][2] for x in r)) for n in OUT})
top = np.isin(part, [ID('Skirt'), ID('Skirt.edge')]) & (v[:, 2] > .925); print('top row', top.sum())
fix = np.zeros_like(v); e = (v[top] - [0, -.03, 0]) * [1, 1, 0]; e /= np.linalg.norm(e, axis=1)[:, None]; IN, DOWN = (float(x) for x in (sys.argv[2:4] or (.010, .020))); fix[top] = -e * IN - [0, 0, DOWN]
HIP = float(sys.argv[4]) if len(sys.argv) > 4 else .010; sk = np.flatnonzero(np.isin(part, [ID('Skirt'), ID('Skirt.edge')]) & (v[:, 2] > .78) & ~top); r_ = (v[sk] - [0, -.03, 0]) * [1, 1, 0]; r_ /= np.linalg.norm(r_, axis=1)[:, None]; S_ = Tree(v, OUT['Sash'])
cov = np.mean([np.isfinite(t) & (t < .04) for t in (np.asarray(S_.ray(v[sk] + [0, 0, dz], r_, .04)[0]) for dz in (-.012, 0, .012))], 0); fix[sk] = -r_ * HIP * (cov > .99)[:, None]; print('skirt vertices wholly under the sash', int((cov > .99).sum()), 'of', len(sk))
if 'quiet' not in sys.argv: report(v, 'before'); 
CAP = .008; sa = np.flatnonzero(part == ID('Sash')); q = OUT['Sash']; rs = (v[sa] - [0, -.03, 0]) * [1, 1, 0]; rs /= np.linalg.norm(rs, axis=1)[:, None]; lift = np.zeros(len(v)); D2 = np.linalg.norm(v[sa][:, None] - v[sa][None], axis=2); KEYS = [(k, i) for k in sorted({x.split('|')[0] for x in c.files if x.endswith('|R')}) for i in range(0, len(c[k + '|R']), 5)]
for it in range(4):                                                      # the sash's edge over the moving hip: lifted by what the cloth under it needs in any frame, whole cross-section together
    need = np.zeros(len(v)); x0 = v + fix; x0[sa] += rs * lift[sa][:, None]
    for k, i in KEYS:
        x = pose(x0, k, i); T = Tree(x, SK); n = np.cross(x[q[:, 1]] - x[q[:, 0]], x[q[:, 2]] - x[q[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; p = np.einsum('sk,tkc->tsc', B, x[q]).reshape(-1, 3); d = np.repeat(n, len(B), 0); t = np.asarray(T.ray(p + d * 1e-5, d, .010)[0]).reshape(len(q), -1); t = np.where(np.isfinite(t) & (t < .010), t + .001, 0).max(1)
        for j in range(3): np.maximum.at(need, q[:, j], t)
    a_ = need[sa]; a_ = (a_[None] * np.clip(1 - D2 / .045, 0, 1)).max(1); lift[sa] = np.minimum(lift[sa] + .7 * a_, CAP)
fix[sa] = rs * lift[sa][:, None]; print('sash lifted: vertices', int((lift > .0005).sum()), 'of', len(sa), 'most mm', round(1000 * lift.max(), 1))
report(v + fix, 'after')
if sys.argv[1:2] == ['apply']: np.savez(P / 'work/shape_fix.npz', d=fix); print('WROTE work/shape_fix.npz')
