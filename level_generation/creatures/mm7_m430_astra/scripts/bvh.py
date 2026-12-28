"""Mesh helpers in numpy for every step: polygons with parts, subdivision, tubes and sheets, nearest point and rays (bvh.c), smoothing, saving."""
import ctypes, json, math, subprocess
from pathlib import Path
import numpy as np
def ptr(a):return a.ctypes.data_as(ctypes.c_void_p)
def vnorm(v,f):
    norm=np.zeros_like(v)
    normals=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3):np.add.at(norm,f[:,i],normals)
    return norm/np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-10)
D = Path(__file__).resolve().parent; P = D.parent; SO = P / 'work/bvh.so'
if not SO.exists() or SO.stat().st_mtime < (D / 'bvh.c').stat().st_mtime: subprocess.run(['gcc', '-O3', '-fopenmp', '-shared', '-fPIC', '-o', str(SO), str(D / 'bvh.c'), '-lm'], check=True)
_b = ctypes.CDLL(str(SO)); _b.bvh_new.restype = ctypes.c_void_p; _b.bvh_near.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_float] + [ctypes.c_void_p] * 4; _b.bvh_ray.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_float] + [ctypes.c_void_p] * 3; _b.bvh_free.argtypes = [ctypes.c_void_p]
def c4(a): return np.ascontiguousarray(np.asarray(a), 'f4')
class Tree:
    def __init__(s, v, f): s.v = np.asarray(v, float); s.f = np.ascontiguousarray(f, 'i4'); vv = c4(s.v); s.h = _b.bvh_new(ptr(vv), len(vv), ptr(s.f), len(s.f)); s.fn = np.cross(s.v[s.f[:, 1]] - s.v[s.f[:, 0]], s.v[s.f[:, 2]] - s.v[s.f[:, 0]]); s.fn /= np.linalg.norm(s.fn, axis=1)[:, None] + 1e-20; s.vn = vnorm(s.v, s.f)
    def __del__(s): _b.bvh_free(s.h)
    def near(s, p, lim=9.):
        """distance, triangle, point, barycentrics (n,3), smooth normal there"""
        p = c4(p); n = len(p); d = np.empty(n, 'f4'); i = np.empty(n, 'i4'); q = np.zeros((n, 3), 'f4'); uv = np.zeros((n, 2), 'f4'); _b.bvh_near(s.h, ptr(p), n, lim, ptr(d), ptr(i), ptr(q), ptr(uv)); w = np.c_[1 - uv.sum(1), uv]; return d, i, q.astype(float), w, (s.vn[s.f[i]] * w[..., None]).sum(1)
    def signed(s, p, lim=9.):
        """distance, positive outside, by the normal at the nearest point"""
        d, i, q, w, n = s.near(p, lim); return np.where(((np.asarray(p) - q) * n).sum(1) < 0, -d, d)
    def ray(s, o, d, lim=9.):
        d = np.asarray(d, float); d = np.broadcast_to(d, np.shape(o)); o, r = c4(o), c4(d); n = len(o); t = np.empty(n, 'f4'); i = np.empty(n, 'i4'); h = np.empty(n, 'i4'); _b.bvh_ray(s.h, ptr(o), ptr(r), n, lim, ptr(t), ptr(i), ptr(h)); return np.where(i >= 0, t, np.nan), i, h
    def inside(s, p):
        """parity of three rays (closed meshes)"""
        k = sum((s.ray(p, x)[2] % 2).astype(int) for x in ((.31, .52, .79), (-.71, .22, .35), (.12, -.83, .41))); return k >= 2
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
un = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-20)
