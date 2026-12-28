"""Rays against triangles in C (bvh.c): Tree(v, f).trace(o, d, reach, side) -> distance, triangle (-1 none), corner weights; .open(p, n, reach) -> share of open sky, cosine weighted. One tree at a time."""
import ctypes, os, subprocess
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; SO = Path(os.environ.get('BVH_SO', H.parents[1] / 'work/pt/bvh.so'))
if not SO.exists() or SO.stat().st_mtime < (H / 'bvh.c').stat().st_mtime: t = SO.with_suffix(f'.{os.getpid()}'); subprocess.run(['gcc', '-O3', '-ffast-math', '-march=native', '-fopenmp', '-shared', '-fPIC', '-o', str(t), str(H / 'bvh.c'), '-lm'], check=True); t.rename(SO)
C = ctypes.CDLL(str(SO)); p_ = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); i_ = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_int)); fl = lambda a: np.ascontiguousarray(a, 'f4'); C.threads(int(os.environ.get('OMP_NUM_THREADS', 6)))
class Tree:
    def __init__(s, v, f): s.v, s.f = np.asarray(v, float), np.asarray(f, int); s.t = fl(s.v[s.f].reshape(-1, 9)); C.build(len(s.f), p_(s.t))
    def trace(s, o, d, reach, side=0): o, d = fl(o), fl(d); n = len(o); t, h, u = np.empty(n, 'f4'), np.empty(n, 'i4'), np.zeros((n, 2), 'f4'); C.trace(n, p_(o), p_(d), ctypes.c_float(reach), side, p_(t), i_(h), p_(u)); return t, h, np.c_[1 - u.sum(1), u]
    def open(s, p, n, reach, m=96, lift=4e-4):
        k = np.arange(m) + .5; r, a = np.sqrt(k / m), k * 2.399963; D = fl(np.c_[r * np.cos(a), r * np.sin(a), np.sqrt(1 - k / m)]); p, n = fl(p), fl(n); o = np.empty(len(p), 'f4'); C.occlude(len(p), p_(p), p_(n), m, p_(D), ctypes.c_float(reach), ctypes.c_float(lift), p_(o)); return o
