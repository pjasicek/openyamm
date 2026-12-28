"""Shoulder wing against sleeve and arm bone (point 5). Edges of either part against triangles of the other, plate AND gold rim, also grazes at the rim itself: the old gate took only sleeve edges against the plate and measured the way to
the nearest rim point, so a cut at the lip counted as 0. Now: length of the cut line in mm, how deep sleeve points lie behind the plate, and the smallest gap when nothing cuts.
wingcut.py [clip ...] [state=folder]; import: cuts(X) -> {side: (length mm, crossings)}"""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; ST = Path(next((x[6:] for x in sys.argv if x.startswith('state=')), P / 'work')); g = np.load(ST / 'rig.npz'); PN = [str(x) for x in g['parts']]; F, part, V, W = g['f'], g['part'], g['v'], g['w']; fp = part[F[:, 0]]; I = lambda *n: np.isin(fp, [PN.index(x) for x in n if x in PN])
PL = {s: F[I(f'Wing.{s}', f'WingIn.{s}', f'Trim.wing.{s}', f'Under.wing.{s}')] for s in 'LR'}; SL = {s: F[I(f'Sleeve.{s}', f'SleeveEdge.{s}', f'Bone.humerus.{s}')] for s in 'LR'}
def ed(f): return np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0)
EP, ES = {s: ed(PL[s]) for s in 'LR'}, {s: ed(SL[s]) for s in 'LR'}
def hit(X, E, T):
    """points where edges E go through triangles T"""
    a, b = X[E[:, 0]], X[E[:, 1]]; t = X[T]; lo, hi = t.min(1), t.max(1); el, eh = np.minimum(a, b), np.maximum(a, b); i, j = np.nonzero(((el[:, None] <= hi[None]) & (eh[:, None] >= lo[None])).all(-1))
    if not len(i): return np.zeros((0, 3)), np.zeros(0, int)
    a, d, t = a[i], (b - a)[i], t[j]; e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; h = np.cross(d, e2); det = (h * e1).sum(1); ok = np.abs(det) > 1e-15; inv = 1 / np.where(ok, det, 1); q = a - t[:, 0]; u = (q * h).sum(1) * inv; r = np.cross(q, e1); v = (d * r).sum(1) * inv; w = (e2 * r).sum(1) * inv; m = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (w >= 0) & (w <= 1); return (a + d * w[:, None])[m], j[m]
def cuts(X):
    out = {}
    for s in 'LR': a, _ = hit(X, ES[s], PL[s]); b, _ = hit(X, EP[s], SL[s]); c = np.concatenate([a, b]); out[s] = (float(np.linalg.norm(np.ptp(c, axis=0)) * 1000) if len(c) else 0., len(c), c.mean(0) if len(c) else None)
    return out
USE = np.unique(np.concatenate([PL[s].ravel() for s in 'LR'] + [SL[s].ravel() for s in 'LR']))
def poses(c, cl):
    R, p = c[cl + '|R'], c[cl + '|p']; M = np.einsum('njab,jcb->njac', R, g['R']); T = p - np.einsum('njab,jb->nja', M, g['pos']); Y = np.zeros((len(R), len(V), 3)); Y[:, USE] = np.einsum('vj,njab,vb->nva', W[USE], M, V[USE], optimize=True) + np.einsum('vj,nja->nva', W[USE], T, optimize=True); return Y
def gap(X, s):
    B3 = np.random.default_rng(0).dirichlet([1, 1, 1], 24); p = np.einsum('kj,fjd->fkd', B3, X[PL[s]]).reshape(-1, 3); q = np.einsum('kj,fjd->fkd', B3, X[SL[s]]).reshape(-1, 3); return float(cKDTree(p).query(q)[0].min() * 1000)
if __name__ == '__main__':
    c = np.load(ST / 'clips.npz'); bad = 0
    for cl in [x for x in sys.argv[1:] if '=' not in x] or ['Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death']:
        Y = poses(c, cl); Q = [cuts(X) for X in Y]
        for s in 'LR':
            k = [i for i, q in enumerate(Q) if q[s][1]]; bad += len(k); print(f'{cl:9s}{s} frames cut {len(k):3d}', [(i, round(Q[i][s][0])) for i in k][:40], 'mm long' if k else f'smallest gap {min(gap(X, s) for X in Y[::2]):.1f} mm')
    print('WINGCUT', 'PASSED' if not bad else f'FAILED, {bad} frames')
