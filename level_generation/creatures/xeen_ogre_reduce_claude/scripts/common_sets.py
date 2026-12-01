"""Shared helpers for the per-model set scripts: GLB LOD0 primitive, topological vertices (position + weights, as
mpqem.py), connected pieces, dominant joints, ray hits (Moller-Trumbore, numpy)."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, str(Path(__file__).parent))
import bglbio  # noqa: E402


def load(path, node_name):
    doc, binary = bglbio.read(path)
    node = next(n for n in doc['nodes'] if n.get('name') == node_name and 'mesh' in n)
    pr = bglbio.prims(doc, binary, node['mesh'])[0]
    jn = [doc['nodes'][j]['name'] for j in doc['skins'][node['skin']]['joints']]
    pr['joint_names'] = jn
    P = pr['POSITION'].astype(float); T = pr['T']
    key = np.round(P, 5); _, tp = np.unique(key, axis=0, return_inverse=True); tp = tp.reshape(-1)
    tt = tp[T]; nv = tp.max() + 1
    e = np.r_[tt[:, [0, 1]], tt[:, [1, 2]], tt[:, [2, 0]]]
    nc, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(nv, nv)), directed=False)
    pr['piece'] = lab[tt[:, 0]]
    pr['dom'] = np.array([jn[pr['JOINTS_0'][i][pr['WEIGHTS_0'][i].argmax()]] for i in range(len(P))])
    W = pr['WEIGHTS_0'].astype(float); J = pr['JOINTS_0']
    pr['wsum'] = lambda keys: np.array([sum(W[i][k] for k in range(4) if any(x in jn[J[i][k]] for x in keys)) for i in range(len(P))])
    return doc, pr


def piece_sizes(pr):
    return Counter(pr['piece'].tolist())


def ray_hits(orig, dirs, V, F, tmax):
    """first hit distance per ray against triangles V[F] (inf if none within tmax); chunks of rays."""
    out = np.full(len(orig), np.inf)
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    e1, e2 = B - A, C - A
    for s in range(0, len(orig), 256):
        o = orig[s:s + 256, None]; d = dirs[s:s + 256, None]
        p = np.cross(d, e2[None]); det = (e1[None] * p).sum(-1)
        ok = np.abs(det) > 1e-12; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        tv = o - A[None]; u = (tv * p).sum(-1) * inv
        q = np.cross(tv, e1[None]); v = (d * q).sum(-1) * inv; t = (e2[None] * q).sum(-1) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-5) & (t < tmax)
        out[s:s + 256] = np.where(hit, t, np.inf).min(1)
    return out


def face_normals(P, T):
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
