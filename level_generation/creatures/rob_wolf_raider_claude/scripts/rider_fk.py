"""Offline forward kinematics of the master rig (from work/rig_dump_v4.npz, rig_dump.py), Blender's pose rule:
pose[b] = pose[parent] @ rest[parent]^-1 @ rest[b] @ basis[b] (armature space; the armature is at the world origin).
Wolf bones come from the dumped clip poses; the rider bones (B_*, Sword) are evaluated from basis matrices.
Imported by the rider clip solver and its checks."""
from pathlib import Path

import os

import numpy as np

N = Path(__file__).resolve().parent.parent


class Rig:
    def __init__(self, dump=None):
        D = np.load(dump or os.environ.get('RIG_DUMP') or N / 'work' / 'rig_dump_v4.npz', allow_pickle=True)
        self.D = D
        self.names = [str(x) for x in D['names']]
        self.idx = {n: i for i, n in enumerate(self.names)}
        self.parent = D['parent']
        self.rest = D['rest']
        self.rest_inv = np.linalg.inv(self.rest)
        self.carry = D['carry']
        self.rider = [i for i, n in enumerate(self.names) if n.startswith('B_') or n == 'Sword']
        # topological order of the rider bones (parents first)
        order, seen = [], set(i for i in range(len(self.names)) if i not in self.rider)
        while len(order) < len(self.rider):
            for i in self.rider:
                if i not in seen and self.parent[i] in seen:
                    order.append(i)
                    seen.add(i)
        self.order = order
        self.rel = {i: self.rest_inv[self.parent[i]] @ self.rest[i] for i in self.rider}
        self.co = D['co']
        self.tris = D['tris']
        self.W = D['W'].astype(np.float64)
        self.group = D['group']
        self.piece = D['piece']
        self.actions = [str(a) for a in D['actions']]
        self.fps = float(D['fps'])
        self.coh = np.c_[self.co, np.ones(len(self.co))]

    def i(self, n):
        return self.idx[n]

    def wolf_pose(self, clip, f):
        return self.D['pose_' + clip][f]

    def nframes(self, clip):
        return len(self.D['pose_' + clip])

    def fk(self, wolf, basis):
        """wolf: (nb, 4, 4) pose mats (rider entries ignored); basis: (nb, 4, 4) (wolf entries ignored)."""
        P = wolf.copy()
        for i in self.order:
            P[i] = P[self.parent[i]] @ self.rel[i] @ basis[i]
        return P

    def parent_frame(self, P, i):
        """Pose matrix bone i would have with an identity basis (its parent's pose carried to it)."""
        return P[self.parent[i]] @ self.rel[i]

    def set_world_rot(self, P, basis, i, Rw):
        """Basis of bone i so that its pose rotation becomes Rw (3x3); returns the new basis (copy of row)."""
        F = self.parent_frame(P, i)
        b = basis[i].copy()
        b[:3, :3] = F[:3, :3].T @ Rw
        return b

    def skin(self, P, rows=None):
        S = P @ self.rest_inv
        rows = np.arange(len(self.co)) if rows is None else rows
        W = self.W[rows]
        nz = np.nonzero(W.any(0))[0]
        M = np.einsum('vj,jab->vab', W[:, nz], S[nz])
        return np.einsum('vab,vb->va', M, self.coh[rows])[:, :3]


def rot(axis, ang):
    k = np.asarray(axis, float)
    k = k / np.linalg.norm(k)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def quat(R):
    m = R
    t = np.trace(m)
    if t > 0:
        s = np.sqrt(t + 1.0) * 2
        q = [0.25 * s, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = np.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        q = [(m[2, 1] - m[1, 2]) / s, 0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s]
    elif m[1, 1] > m[2, 2]:
        s = np.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        q = [(m[0, 2] - m[2, 0]) / s, (m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s]
    else:
        s = np.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
        q = [(m[1, 0] - m[0, 1]) / s, (m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s]
    q = np.array(q)
    return q / np.linalg.norm(q)


def qmat(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def slerp_R(A, B, t):
    """Rotation t of the way from A to B."""
    q0, q1 = quat(A), quat(B)
    if q0 @ q1 < 0:
        q1 = -q1
    d = np.clip(q0 @ q1, -1, 1)
    if d > 0.9995:
        q = q0 + t * (q1 - q0)
    else:
        th = np.arccos(d)
        q = (np.sin((1 - t) * th) * q0 + np.sin(t * th) * q1) / np.sin(th)
    return qmat(q)


def pow_R(R, t):
    return slerp_R(np.eye(3), R, t)


def swing(a, b):
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    v = np.cross(a, b)
    s, c = np.linalg.norm(v), float(a @ b)
    if s < 1e-9:
        if c > 0:
            return np.eye(3)
        p = np.cross(a, [1, 0, 0] if abs(a[0]) < 0.9 else [0, 1, 0])
        return rot(p, np.pi)
    return rot(v / s, np.arctan2(s, c))


def orthonormal(M):
    U, _, Vt = np.linalg.svd(M)
    R = U @ Vt
    if np.linalg.det(R) < 0:
        U[:, -1] *= -1
        R = U @ Vt
    return R


def smooth_step(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def keyed(t, keys):
    """Piecewise smooth (smoothstep between keys) interpolation of values (scalars or arrays) at time t.
    keys: list of (time, value) sorted by time."""
    if t <= keys[0][0]:
        return np.asarray(keys[0][1], float)
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = smooth_step((t - t0) / max(t1 - t0, 1e-9))
            return (1 - u) * np.asarray(v0, float) + u * np.asarray(v1, float)
    return np.asarray(keys[-1][1], float)


def cr_keyed(t, keys):
    """C1 interpolation through the keys: cubic Hermite with Catmull-Rom tangents for uneven key times
    ((v[i+1] - v[i-1]) / (t[i+1] - t[i-1])), zero tangents at the first and last key. Unlike keyed() the motion does
    not stop at every key (the AttackMelee downswing carries its speed into the blow)."""
    ts = [k[0] for k in keys]
    vs = [np.asarray(k[1], float) for k in keys]
    if t <= ts[0]:
        return vs[0]
    if t >= ts[-1]:
        return vs[-1]
    n = len(keys)
    m = [np.zeros_like(vs[0]) if i in (0, n - 1) else (vs[i + 1] - vs[i - 1]) / (ts[i + 1] - ts[i - 1])
         for i in range(n)]
    i = max(j for j in range(n - 1) if ts[j] <= t)
    h = ts[i + 1] - ts[i]
    u = (t - ts[i]) / h
    h00, h10, h01, h11 = 2 * u**3 - 3 * u**2 + 1, u**3 - 2 * u**2 + u, -2 * u**3 + 3 * u**2, u**3 - u**2
    return h00 * vs[i] + h10 * h * m[i] + h01 * vs[i + 1] + h11 * h * m[i + 1]
