"""tree.py: ray casts against a triangle mesh (rays.c, copied from mm8_m432_opus)."""
import ctypes, os, subprocess; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; so = H.parents[1] / 'work/reduce/rays.so'; c = H / 'rays.c'
if not so.exists() or so.stat().st_mtime < c.stat().st_mtime: t = f'{so}.{os.getpid()}'; subprocess.run(['gcc', '-O3', '-march=native', '-shared', '-fPIC', '-o', t, str(c), '-lm', '-lpthread'], check=True); os.replace(t, so)
L = ctypes.CDLL(str(so)); L.tree_new.restype = ctypes.c_void_p; L.tree_new.argtypes = [ctypes.c_void_p, ctypes.c_int]; L.tree_free.argtypes = [ctypes.c_void_p]; L.batch.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int] + [ctypes.c_void_p] * 3 + [ctypes.c_int] + [ctypes.c_void_p] * 3
class Tree:
    def __init__(s, V, T): t = np.ascontiguousarray(np.asarray(V, float)[T].reshape(-1, 9)); s.t = t; s.h = L.tree_new(t.ctypes.data, len(t))
    def __del__(s): L.tree_free(s.h)
    def rays(s, o, d, far=1e3):
        o = np.ascontiguousarray(np.reshape(o, (-1, 3)), float); n = len(o); d = np.ascontiguousarray(np.broadcast_to(np.reshape(d, (-1, 3)), (n, 3)), float); m = np.full(n, float(far)); t = np.empty(n); i = np.empty(n, 'i4'); uv = np.zeros((n, 2)); L.batch(s.h, 0, n, o.ctypes.data, d.ctypes.data, m.ctypes.data, 0, t.ctypes.data, i.ctypes.data, uv.ctypes.data); return t, i, uv
