"""Debug: which rider arm/hand vertices go inside the wolf in a clip, and which wolf bones they meet.
Usage: python3 rider_dbg_wolfhit.py <clip> <t> [<clip> <t> ...]   (uses rider_gates.py's loaders without its gates)"""
import sys
from collections import Counter

import numpy as np
from scipy.spatial import cKDTree

sys.argv = [sys.argv[0], '--skip-grip'] + sys.argv[1:]
ARGS = sys.argv[2:]
src = open(__file__.replace('rider_dbg_wolfhit.py', 'rider_gates.py')).read()
src = src.split('# ------------------------------------------------------------------ static contacts')[0]
exec(compile(src, 'rider_gates_head', 'exec'))

WOLF = np.where(np.isin(group, [0, 1]))[0]
T_W = tris(np.isin(group, [0, 1]))
sel = np.where(BARM)[0] if "--horn" in sys.argv[0:1] + [__import__("os").environ.get("WHICH", "")] else np.where(LOW["L"] | LOW["R"])[0]
for k in range(0, len(ARGS), 2):
    clip, t = ARGS[k], float(ARGS[k + 1])
    W, X, S = posed(clip, t)
    V = X[WOLF]
    vn = np.zeros_like(X)
    fn = np.cross(X[T_W[:, 1]] - X[T_W[:, 0]], X[T_W[:, 2]] - X[T_W[:, 0]])
    for c in range(3):
        np.add.at(vn, T_W[:, c], fn)
    vn = vn[WOLF] / np.maximum(np.linalg.norm(vn[WOLF], axis=1, keepdims=True), 1e-12)
    d, j = cKDTree(V).query(X[sel])
    sd = np.einsum('ij,ij->i', X[sel] - V[j], vn[j])
    bad = (d < 0.06) & (sd < 0)
    wn = np.winding = None
    print(clip, t, 'bad', int(bad.sum()), 'rider bones', Counter(DOM[sel[bad]]).most_common(6),
          'wolf bones', Counter(DOM[WOLF[j[bad]]]).most_common(4), 'wolf groups', Counter(group[WOLF[j[bad]]]))
    if bad.any():
        print('   depth cm', np.round(-sd[bad].min() * 100, 2), 'mean pos (glTF)', np.round(X[sel[bad]].mean(0), 3))
        w = np.abs(G.winding(X[sel[bad]], X, T_W))
        print('   winding against the wolf: inside', int((w > 0.5).sum()), 'of', int(bad.sum()))
