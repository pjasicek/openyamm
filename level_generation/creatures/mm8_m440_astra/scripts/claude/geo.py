"""Small mesh kit for the gear: pieces with position, faces, material, weights. Millimetres, bind pose."""
import json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
P = Path(__file__).resolve().parents[2]; A = np.array; X, Y, Z = np.eye(3)
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def smooth(a, b, t): f = np.clip((t - a) / (b - a), 0, 1); return f * f * (3 - 2 * f)
def g(t, w): return np.exp(-(t / w) ** 2)
def c1(rows): r = A(rows, float); r = r[np.argsort(r[:, 0])]; c = PchipInterpolator(r[:, 0], r[:, 1]); return lambda t: c(np.clip(t, r[0, 0], r[-1, 0]))
def Rz(a): a = np.radians(a); return A([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
rig = json.loads((P / 'work/c/rig.json').read_text()); J = list(rig); ix = {k: i for i, k in enumerate(J)}; B = {k: A(v) * 1000 for k, (p, v) in rig.items()}; SPREAD = 36.
S = dict(np.load(P / 'work/c/skin.npz')); SV = S['vb']; SQ = S['f']; ST = np.vstack([SQ[:, [0, 1, 2]], SQ[:, [2, 3, 0]]]); SJ, SW = S['j'], S['w']; NJ = len(J)
def dense(j, w): W = np.zeros((len(j), NJ)); np.add.at(W, (np.arange(len(j))[:, None], j), w); return W
SWD = dense(SJ, SW)
def pack(W):
    o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w[w < .01] = 0; return o, w / w.sum(1, keepdims=True)
def fnormals(v, f): a, b, c = v[f].transpose(1, 0, 2); return np.cross(b - a, c - a)
def vnormals(v, f):
    n = fnormals(v, f); r = np.zeros_like(v)
    for k in range(3): np.add.at(r, f[:, k], n)
    return unit(r)
SN = vnormals(SV, ST); _tree = {}
def skinweights(p, k=6, mask=None, key=None):
    """weights of the skin under a point, averaged over its neighbours"""
    if key not in _tree: ids = np.arange(len(SV)) if mask is None else np.nonzero(mask)[0]; _tree[key] = (ids, cKDTree(SV[ids]))
    ids, t = _tree[key]; d, i = t.query(p, k); q = 1 / np.maximum(d, 4.) ** 2; q /= q.sum(1, keepdims=True); return np.einsum('ij,ijk->ik', q, SWD[ids[i]])
import ctypes
_so = ctypes.CDLL(str(P / 'work/c/rays.so')); _tc = {}          # gcc -O3 -march=native -shared -fPIC -o work/c/rays.so scripts/claude/rays.c
def rays(o, d, tri, far=True):
    """distance along unit d from o to the skin triangles tri (last or first hit); nan where nothing is met"""
    k = id(tri)
    if k not in _tc: a, b, c = SV[tri].transpose(1, 0, 2); _tc[k] = (tri, np.ascontiguousarray(np.hstack([a, b - a, c - a]), float))
    t = _tc[k][1]; o, d = np.ascontiguousarray(o, float), np.ascontiguousarray(d, float); out = np.empty(len(o)); q = lambda x: x.ctypes.data_as(ctypes.c_void_p); _so.rays(len(o), q(o), q(d), len(t), q(t), int(far), q(out)); return out
class Piece:
    def __init__(s, part, mat, v, f, W): s.part, s.mat, s.v, s.f, s.W = part, mat, A(v, float), A(f, int), W
def bone(name, n): W = np.zeros((n, NJ)); W[:, ix[name]] = 1; return W
def grid(rows, cols, wrap=True, start=0, flip=False):
    f = []
    for i in range(rows - 1):
        for j in range(cols if wrap else cols - 1):
            a, b, c, d = start + i * cols + j, start + i * cols + (j + 1) % cols, start + (i + 1) * cols + (j + 1) % cols, start + (i + 1) * cols + j; f += [(a, d, c), (a, c, b)] if (i + j) % 2 else [(a, d, b), (d, c, b)]
    f = A(f, int).reshape(-1, 3); return f[:, ::-1] if flip else f
def loft(part, mat, rings, W, capa=False, capb=False, out=None):
    """closed rings, rows from first to last; outward side found from the volume (or given). W: weights array, function of points, or a bone name"""
    r = A(rings, float); m, n = r.shape[:2]; v = r.reshape(-1, 3); f = grid(m, n)
    tail = []
    if capa: v = np.vstack([v, r[0].mean(0)]); k = len(v) - 1; tail += [(k, j, (j + 1) % n) for j in range(n)]
    if capb: v = np.vstack([v, r[-1].mean(0)]); k = len(v) - 1; tail += [(k, (m - 1) * n + (j + 1) % n, (m - 1) * n + j) for j in range(n)]
    if tail: f = np.vstack([f, A(tail)])
    c = v.mean(0); vol = (fnormals(v, f) * (v[f].mean(1) - c)).sum()
    if (vol < 0) if out is None else out: f = f[:, ::-1]
    W = bone(W, len(v)) if isinstance(W, str) else W(v) if callable(W) else W; return Piece(part, mat, v, f, W)
def tube(part, mat, pts, rad, W, n=6, up=X, loop=False, capped=True):
    p = A(pts, float); rings = []; u = up
    for i, o in enumerate(p):
        t = unit(p[(i + 1) % len(p) if loop else min(i + 1, len(p) - 1)] - p[i - 1 if loop or i else 0]); u = unit(u - t * (t @ u)); w = np.cross(t, u); a, b = np.broadcast_to(rad[i] if np.ndim(rad) else rad, 2); an = np.arange(n) * 2 * np.pi / n; rings.append(o + np.outer(np.cos(an) * a, u) + np.outer(np.sin(an) * b, w))
    if loop:
        r = A(rings); m = len(r); f = grid(m + 1, n) % (m * n); v = r.reshape(-1, 3); q = v[f].mean(1) - np.repeat(p, 2 * n, 0); f = f[:, ::-1] if (fnormals(v, f) * q).sum() < 0 else f; W = bone(W, len(v)) if isinstance(W, str) else W(v); return Piece(part, mat, v, f, W)
    q = loft(part, mat, rings, W, capped, capped); r = A(rings); c = np.repeat(p, n, 0)[:len(r) * n]; f = q.f[:2 * n * (len(p) - 1)]; mid = q.v[f].mean(1); ax = np.repeat((p[:-1] + p[1:]) / 2, 2 * n, 0)
    if (fnormals(q.v, f) * (mid - ax)).sum() < 0: q.f = q.f[:, ::-1]
    return q
def turned(piece, R, piv): piece.v = piv + (piece.v - piv) @ R.T; return piece
def join(ps):
    v, f, W, part, mat, n = [], [], [], [], [], 0
    for p in ps: v.append(p.v); f.append(p.f + n); W.append(p.W); part += [p.part] * len(p.v); mat += [p.mat] * len(p.f); n += len(p.v)
    W = np.vstack(W); j, w = pack(W); return dict(vb=np.vstack(v), f=np.vstack(f), j=j, w=w, parts=A(part, dtype='U24'), mat=A(mat, dtype='U12'))
def to_neutral(vb, j, w):
    out = vb.copy()
    for side, sg in (('R', -1.), ('L', 1.)):
        b = f'B_{side}_'; ids = [i for i, k in enumerate(J) if k.startswith(b) and any(q in k for q in ('Arm', 'Forearm', 'Hand', 'Finger'))]; u = (np.isin(j, ids) * w).sum(1)
        piv = B[b + 'UpperArm']; Q = np.eye(3) + u[:, None, None] * (Rz(sg * SPREAD) - np.eye(3)); k = u > 1e-6; out[k] = piv + np.linalg.solve(Q[k], (out[k] - piv)[:, :, None])[:, :, 0]
    return out
