"""between.py: what the game shows between two keys. half(R, p) -> the poses half way between neighbouring keys, blended joint by joint against the parent as the engine does (turn: shortest way, place: straight), n-1 poses."""
import numpy as np
from rig import *
def local(R, p):
    r, t = R.copy(), p.copy()
    for j, q in enumerate(JP):
        if q >= 0: r[:, j] = np.swapaxes(R[:, q], 1, 2) @ R[:, j]; t[:, j] = np.einsum('fba,fb->fa', R[:, q], p[:, j] - p[:, q])
    return r, t
def world(r, t):
    R, p = r.copy(), t.copy()
    for j, q in enumerate(JP):
        if q >= 0: R[:, j] = R[:, q] @ r[:, j]; p[:, j] = p[:, q] + np.einsum('fab,fb->fa', R[:, q], t[:, j])
    return R, p
def half(R, p, u=.5):
    r, t = local(R, p); n = len(R) - 1; d = Ro.from_matrix((np.swapaxes(r[:-1], 2, 3) @ r[1:]).reshape(-1, 3, 3)).as_rotvec() * u
    return world(r[:-1] @ Ro.from_rotvec(d).as_matrix().reshape(n, len(JP), 3, 3), t[:-1] * (1 - u) + t[1:] * u)
def both(R, p):
    """keys and half keys in turn: 0, .5, 1, ... (2n-1 poses)"""
    H, h = half(R, p); n = len(R); A = np.empty((2 * n - 1,) + R.shape[1:]); a = np.empty((2 * n - 1,) + p.shape[1:]); A[::2], a[::2], A[1::2], a[1::2] = R, p, H, h; return A, a
