"""The mail between two keys, as the game blends it (turns by slerp, places linear) against the mean of the two keys: halfskirt.py [clips.npz ..] -> per clip the largest and the 99 % distance in mm, and where"""
import sys; from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[2]; g = np.load(P / 'work/rig.npz', allow_pickle=True); s = np.nonzero(g['part'] == [str(x) for x in g['parts']].index('Skirt'))[0]; V, W, B, C = g['v'][s], g['w'][s], g['R'].transpose(0, 2, 1), g['pos']; par = g['parent'].astype(int); J = len(par)
def skin(R, p): A = R @ B; return np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ (p - np.einsum('jab,jb->ja', A, C))
def local(R, p): k = np.maximum(par, 0); L = np.where((par < 0)[:, None, None], R, np.einsum('jba,jbc->jac', R[k], R)); return L, np.where((par < 0)[:, None], p, np.einsum('jba,jb->ja', R[k], p - p[k]))
def world(L, l):
    R, p = L.copy(), l.copy(); done = par < 0
    while not done.all(): k = ~done & done[np.maximum(par, 0)]; R[k] = R[par[k]] @ L[k]; p[k] = np.einsum('jab,jb->ja', R[par[k]], l[k]) + p[par[k]]; done |= k
    return R, p
for f in sys.argv[1:] or [str(P / 'work/clips.npz')]:
    c = np.load(f); print(f)
    for k in ('Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death'):
        R, p = c[k + '|R'], c[k + '|p']; d = []
        for i in range(len(R) - 1): (a, x), (b, y) = local(R[i], p[i]), local(R[i + 1], p[i + 1]); q = Ro.from_matrix(a); m = (q * Ro.from_rotvec((q.inv() * Ro.from_matrix(b)).as_rotvec() / 2)).as_matrix(); d.append(np.linalg.norm(skin(*world(m, (x + y) / 2)) - (skin(R[i], p[i]) + skin(R[i + 1], p[i + 1])) / 2, axis=1) * 1000)
        d = np.array(d); i, v = np.unravel_index(d.argmax(), d.shape); print(f'  {k:8s} most {d.max():5.1f} mm f{i} column {v // 10} row {v % 10}   99 % {np.percentile(d, 99):.1f}')
