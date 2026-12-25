"""sash_poke.py [clips file] | fix: does the belly come through the sash? Rays outward from the sash's outer face that meet the belly within 30 mm. 'fix' draws the belly in under the sash (at most IN) and lifts the sash (at most UP),
positions only, on top of work/shape_fix_before_belly.npz (made on the first run), and writes work/shape_fix.npz."""
import shutil, sys
from pathlib import Path
import numpy as np
from geo import Tree
P = Path(__file__).resolve().parents[1]; A = sys.argv[1:]; do = A[:1] == ['fix']; FX, BK = P / 'work/shape_fix.npz', P / 'work/shape_fix_before_belly.npz'
g = np.load(P / 'work/frozen/rig.npz'); c = np.load(A[0] if A and not do else P / 'work/clips.npz'); PN = [str(x) for x in g['parts']]; v, f, part, W = g['v'], g['f'], g['part'], g['w']; fp = part[f[:, 0]]; ID = PN.index
if do and not BK.exists(): shutil.copy(FX, BK)
D = np.load(BK if do else FX)['d']; B = np.array([[a, b, 1 - a - b] for a, b in ((1/3, 1/3), (.6, .2), (.2, .6), (.2, .2), (.08, .46), (.46, .08), (.46, .46), (.9, .05), (.05, .9), (.05, .05))]); q = f[fp == ID('Sash')]; n = np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 2]] - v[q[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; e = (v[q].mean(1) - [0, -.03, 0]) * [1, 1, 0]; q = q[(n * e).sum(1) / np.linalg.norm(e, axis=1) > .3]; bf = f[fp == ID('Belly')]
def pose(v0, k, i): R, p = c[k + '|R'][i], c[k + '|p'][i]; M = np.einsum('jab,jcb->jac', R, g['R']); return np.einsum('ij,jab,ib->ia', W, M, v0) + W @ (p - np.einsum('jab,jb->ja', M, g['pos']))
def poke(x):
    n = np.cross(x[q[:, 1]] - x[q[:, 0]], x[q[:, 2]] - x[q[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; p = np.einsum('sk,tkc->tsc', B, x[q]).reshape(-1, 3); d = np.repeat(n, len(B), 0); H = .04; t = np.asarray(Tree(x, bf).ray(p + d * H, -d, H)[0]); t = np.where(np.isfinite(t) & (t > H - .022) & (t < H - 1e-4), H - t, 0); return t, p + d * t[:, None]      # from outside inwards: the ray does not see faces from behind
KS = [(k, i) for k in ('Standing', 'Attack', 'Hit', 'Fidget', 'Walk2', 'Jog', 'Sprint', 'Death') for i in range(0, len(c[k + '|R']), 1 if k in ('Attack', 'Hit') else 3)]
def scan(v0, tag):
    need_s, need_b = np.zeros(len(v)), np.zeros(len(v)); w = {}; bv = np.unique(bf)
    for k, i in KS:
        x = pose(v0, k, i); t, hit = poke(x); h = t > 0; w.setdefault(k, []).append((round(1000 * float(t.max()), 1), int(h.sum()), i)); m = t.reshape(len(q), -1).max(1); [np.maximum.at(need_s, q[:, j], m) for j in range(3)]
        if h.any(): near = np.linalg.norm(x[bv][:, None] - hit[h][None], axis=2); need_b[bv] = np.maximum(need_b[bv], (t[h][None] * (near < .035)).max(1))
    print(tag, 'of', len(q) * len(B), 'samples; worst (mm, samples, frame):', {k: max(z) for k, z in w.items()}); print('   Attack samples', [z[1] for z in w['Attack']]); return need_s, need_b
s_, b_ = scan(v + D, 'before' if do else 'now')
if do:
    IN, UP = .010, .006; fix = D.copy(); r_ = (v - [0, -.03, 0]) * [1, 1, 0]; r_ /= np.maximum(np.linalg.norm(r_, axis=1), 1e-9)[:, None]; sa = np.flatnonzero(part == ID('Sash')); bv = np.unique(bf); dn = np.zeros(len(v)); up = np.zeros(len(v)); DS = np.linalg.norm(v[sa][:, None] - v[sa][None], axis=2); DB = np.linalg.norm(v[bv][:, None] - v[bv][None], axis=2)
    seam = np.isin(np.round(v[bv], 5).view([('', v.dtype)] * 3).ravel(), np.round(v[np.setdiff1d(np.arange(len(v)), bv)], 5).view([('', v.dtype)] * 3).ravel()); print('belly vertices', len(bv), 'on a seam with other parts', int(seam.sum()))
    for it in range(5):
        a = b_[bv]; a = (a[None] * np.clip(1 - DB / .06, 0, 1)).max(1); a[seam] = 0; dn[bv] = np.minimum(dn[bv] + .8 * a, IN); a = s_[sa]; a = (a[None] * np.clip(1 - DS / .05, 0, 1)).max(1); up[sa] = np.minimum(up[sa] + .5 * a, UP); fix = D + r_ * up[:, None] - r_ * dn[:, None]; s_, b_ = scan(v + fix, f'round {it + 1}')
    np.savez(FX, d=fix); print('WROTE', FX.name, 'belly in, most mm', round(1000 * dn.max(), 1), 'sash out', round(1000 * up.max(), 1))
