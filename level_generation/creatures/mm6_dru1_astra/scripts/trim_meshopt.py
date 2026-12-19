"""meshoptimizer's simplifier (0.25, from the bgfx build tree) through ctypes: vertex removal only, so every kept
vertex keeps its position, normal, UV and skin weights; UV seams are kept by its position remap; locked vertices stay."""
import ctypes
import subprocess
from pathlib import Path

import numpy as np

from trim_common import PROJECT, ROOT

SOURCE = ROOT / 'build' / '_deps' / 'bgfx-src' / '3rdparty' / 'meshoptimizer' / 'src'
LIBRARY = PROJECT / 'work' / 's6' / 'libmeshopt_simplify.so'

LOCK_BORDER, SPARSE, ERROR_ABSOLUTE, PRUNE = 1, 2, 4, 8


def library():
    if not LIBRARY.exists():
        LIBRARY.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['g++', '-O2', '-shared', '-fPIC', '-o', str(LIBRARY), str(SOURCE / 'simplifier.cpp'),
                        str(SOURCE / 'allocator.cpp')], check=True)
    lib = ctypes.CDLL(str(LIBRARY))
    f = lib.meshopt_simplifyWithAttributes
    f.restype = ctypes.c_size_t
    f.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t,
                  ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t,
                  ctypes.c_float, ctypes.c_uint, ctypes.POINTER(ctypes.c_float)]
    return f


def simplify(positions, tri, target_triangles, attributes=None, weights=None, lock=None, target_error=1.0, options=0):
    """Returns (triangles (m, 3) of original vertex indices, result error)."""
    f = library()
    pos = np.ascontiguousarray(positions, np.float32)
    idx = np.ascontiguousarray(tri.reshape(-1), np.uint32)
    out = np.zeros_like(idx)
    if attributes is None:
        attributes = np.zeros((len(pos), 0), np.float32)
        weights = np.zeros(0, np.float32)
    attr = np.ascontiguousarray(attributes, np.float32)
    wts = np.ascontiguousarray(weights, np.float32)
    locked = None if lock is None else np.ascontiguousarray(lock, np.uint8)
    error = ctypes.c_float(0)
    count = f(out.ctypes.data, idx.ctypes.data, len(idx), pos.ctypes.data, len(pos), 12,
              attr.ctypes.data if attr.shape[1] else None, attr.shape[1] * 4, wts.ctypes.data if len(wts) else None,
              attr.shape[1], None if locked is None else locked.ctypes.data, target_triangles * 3,
              ctypes.c_float(target_error), options, ctypes.byref(error))
    return out[:count].reshape(-1, 3).astype(np.int64), float(error.value)
