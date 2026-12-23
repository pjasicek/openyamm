"""Belt and baldric of LOD2 and LOD3 (used by build_far.py): not collapsed but built from chosen rows of the LOD0 vertices, so the band stays whole all round (the collapse tore the back of the belt open).
Belt: 4 rings of 24 (inner low, outer low, outer up, inner up). Baldric: 34 rows of 4 (inner up, outer up, outer low, inner low), row 16 without its last."""
import numpy as np; from pathlib import Path; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[2]; g = np.load(P / 'work/rig.npz'); pn = np.array([str(x) for x in g['parts']])[g['part']][g['f'][:, 0]]
first = lambda n: int(np.unique(g['f'][pn == n])[0]); row = lambda k: 4 * k if k < 17 else 67 + 4 * (k - 17)
ROWS = [(0, 2, 4, 6, 8, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 23, 25, 27, 29, 31, 33), (0, 4, 9, 13, 15, 16, 17, 18, 20, 24, 29, 33)]
def strip(a, b, closed=True): n = len(a); return [t for i in range(n if closed else n - 1) for j in [(i + 1) % n] for t in ([a[i], a[j], b[j]], [a[i], b[j], b[i]])]
def band(points, own, pt, name, far, plan={}):
    o = first(name); st = plan.get('belt_step', 2)      # belt_step 3: 8 sides instead of 12
    if name == 'Belt': R = [[o + 24 * q + i for i in range(0, 24, st)] for q in range(4)]; T = strip(R[1], R[2])      # line.py gives it a back, so nobody looks through the gap above it
    else: K = plan.get('baldric_rows') or ROWS[far]; U, D = [o + row(k) + 1 for k in K], [o + row(k) + 2 for k in K]; T = strip(D, U)
    T = np.array(T); u = np.unique(own); d, i = cKDTree(points[u]).query(pt[np.unique(T)]); assert d.max() < 1e-4, (name, d.max()); m = np.zeros(T.max() + 1, int); m[np.unique(T)] = u[i]; T = m[T]
    f0 = points[own]; n0 = np.cross(f0[:, 1] - f0[:, 0], f0[:, 2] - f0[:, 0]); x = points[T]; n = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); k = cKDTree(f0.mean(1)).query(x.mean(1), k=6)[1]; s = np.einsum('fkc,fc->f', n0[k], n)
    if name == 'Belt': c = points[u].mean(0); q = x[:len(R[1]) * 2]; flip = np.einsum('fc,fc->f', n[:len(q)], q.mean(1) - c).sum() < 0
    else: flip = s.sum() < 0
    return T[:, ::-1] if flip else T      # turned as one body
def shaft_top(pt):
    """Points of the shaft's upper border (the gold rim is a body of its own and does not hold it up)."""
    out = []
    for s in 'LR': F = g['f'][pn == 'Boot.' + s]; e, c = np.unique(np.sort(np.r_[F[:, :2], F[:, 1:], F[:, [2, 0]]], 1), axis=0, return_counts=True); b = np.unique(e[c == 1]); rim = pt[np.unique(g['f'][pn == 'Boot_rim.' + s])]; out.append(b[cKDTree(rim).query(pt[b])[0] < .018])
    print('SHAFT TOP', [len(x) for x in out]); return pt[np.concatenate(out)]
def rims(points, own, pt, step=2):
    """The gold rims of LOD2: every second vertex of their two rings."""
    out = []
    for s in 'LR':
        o = first('Boot_rim.' + s); A, B = [[o + q + i for i in range(0, 28, step)] for q in (0, 28)]; T = np.array(strip(A, B)); x = pt[T]; n = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); r = x.mean(1) - pt[o:o + 56].mean(0); r[:, 1] = 0; out.append(T[:, ::-1] if np.einsum('fc,fc->f', n, r).sum() < 0 else T)
    T = np.vstack(out); u = np.unique(own); d, i = cKDTree(points[u]).query(pt[np.unique(T)]); assert d.max() < 1e-4, ('rims', d.max()); m = np.zeros(T.max() + 1, int); m[np.unique(T)] = u[i]; return m[T]
