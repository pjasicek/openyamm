"""head_same.py: the body the checks use (rig.body) is the frozen one, part by part"""
import numpy as np
from rig import *
b = np.load(P / 'work/frozen/body.npz'); parts, names = body(); fn = [str(x) for x in b['parts']]; bad = 0; n = 0
for (v, f, m, j, c), k in zip(parts, names):
    i = fn.index(k); q = b['part'] == i; w = np.eye(len(J))[j] * np.ones((len(v), 1)) if np.ndim(j) == 0 else j; ok = np.abs(b['v'][q] - v).max() < 1e-6 and np.abs(b['w'][q] - w).max() < 1e-6; bad += not ok; n += len(f); print('DIFFERENT', k, np.abs(b['v'][q] - v).max()) if not ok else None
print('parts', len(names), 'faces', n, 'frozen', len(b['f']), 'different parts', bad)
