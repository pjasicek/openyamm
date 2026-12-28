"""Poses between the keys as the game makes them (each joint's own slerp and lerp against its parent). dense(c, clip): twice the keys; the body's new ones are just that, the freed staff's lie on its own smooth path in the world.
The staff hangs on the left hand, which turns 34 degrees a frame when it lets go: with plain keys the staff left its path by 27 mm between them (28 Dec). Every track of the clip gets the same number of keys: check tools count on it."""
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.interpolate import PchipInterpolator
def order(par): o = []; [o.append(i) for _ in par for i in range(len(par)) if i not in o and (par[i] < 0 or par[i] in o)]; return o
def fine(R, p, par, q):
    n = len(R); t = np.arange((n - 1) * q + 1) / q; a = np.minimum(t.astype(int), n - 2); u = t - a; A, b = np.empty((len(t),) + R.shape[1:]), np.empty((len(t),) + p.shape[1:])
    for i in order(par):
        k = par[i]; L = R[:, i] if k < 0 else np.einsum('nba,nbc->nac', R[:, k], R[:, i]); l = p[:, i] if k < 0 else np.einsum('nba,nb->na', R[:, k], p[:, i] - p[:, k]); d = Ro.from_matrix(np.einsum('nba,nbc->nac', L[:-1], L[1:])).as_rotvec()
        X = L[a] @ Ro.from_rotvec(d[a] * u[:, None]).as_matrix(); x = l[a] * (1 - u)[:, None] + l[a + 1] * u[:, None]; A[:, i], b[:, i] = (X, x) if k < 0 else (A[:, k] @ X, b[:, k] + np.einsum('nab,nb->na', A[:, k], x))
    return t, A, b
def dense(R, p, par, staff, q=2):
    t, A, b = fine(R, p, par, q); h = par[staff]; l = np.einsum('nba,nb->na', R[:, h], p[:, staff] - p[:, h]); go = max(int(np.nonzero(np.linalg.norm(l - l[0], axis=1) > 5e-4)[0][0]) - 1, 0); k = np.arange(go, len(R)); m = t >= go          # go: last key in the grip
    b[m, staff] = PchipInterpolator(k, p[go:, staff])(t[m]); A[m, staff] = Slerp(k, Ro.from_matrix(R[go:, staff]))(t[m]).as_matrix(); print('staff free from key', go); return A, b
