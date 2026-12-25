"""Lowest point of each part per frame of a clip (mm). python3 lows.py Death|Dead frame ..."""
import numpy as np, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); k = sys.argv[1]; fr = [int(x) for x in sys.argv[2:]] or range(0, len(c[k + '|R']), 5); pn = np.array([str(x) for x in g['parts']])[g['part']]; A = c[k + '|R'] @ g['R'].transpose(0, 2, 1); t = c[k + '|p'] - np.einsum('fjab,jb->fja', A, g['pos'])
print('frame', list(fr)); out = {}
for f in fr:
    X = np.einsum('vj,jab,vb->va', g['w'], A[f], g['v'], optimize=True) + g['w'] @ t[f]
    for q in sorted(set(pn)): out.setdefault(q, []).append(round(float(X[pn == q][:, 2].min()) * 1000))
for q, v in out.items(): print(f'{q:14s}', v)
