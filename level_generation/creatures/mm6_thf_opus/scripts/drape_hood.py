"""Step 1d2: the hood over head and hair: the cut of hoodlib.py, moved off skull and neck where it would touch, evened out a little. Writes work/hood.npz. Run with claude_shared/gltf_venv."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); import numpy as np
from clothlib import *; from hoodlib import *
R, S = 86, 161; C0 = 5; ps = np.r_[np.linspace(-.14, 0, C0)[:-1], np.linspace(0, 1, R - C0 + 1)]; qs = np.linspace(0, 1, S); Pp, Qq = np.meshgrid(ps, qs, indexing='ij'); X = shape(Pp, Qq); M = S // 2
idx = np.arange(R * S).reshape(R, S); idx[-1, M + 1:] = idx[-1, :M][::-1]; idx[:C0, -1] = idx[:C0, 0]; quads = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); used = np.unique(quads); X = X.reshape(-1, 3); X0 = X.copy()
ed = np.unique(np.sort(np.r_[quads[:, [0, 1]], quads[:, [1, 2]], quads[:, [2, 3]], quads[:, [3, 0]]], 1), axis=0); ed = ed[ed[:, 0] != ed[:, 1]]; n = len(X); cnt = np.bincount(ed.ravel(), minlength=n); free = np.ones(n); free[idx[:C0].ravel()] = 0; free[np.r_[idx[C0:, 0], idx[C0:, -1]]] = np.r_[ss(.86, .97, ps[C0:]), ss(.86, .97, ps[C0:])]
CN = [(np.array(a), ra + .012, np.array(b), rb + .012) for _, a, ra, _, b, rb, nm in cones() if nm in ('neck', 'head')]
for it in range(6):
    q = np.zeros_like(X); np.add.at(q, ed[:, 0], X[ed[:, 1]]); np.add.at(q, ed[:, 1], X[ed[:, 0]]); X += (q / np.maximum(cnt, 1)[:, None] - X) * .35 * (free * (cnt > 0))[:, None]
    for a, ra, b, rb in CN:
        ab = b - a; u = np.clip((X - a) @ ab / (ab @ ab), 0, 1); d = X - (a + u[:, None] * ab); l = np.linalg.norm(d, axis=1); r = ra + (rb - ra) * u; k = np.maximum(0, r - l) * free; X += d / np.maximum(l, 1e-9)[:, None] * k[:, None]
np.savez_compressed(P / 'work/hood.npz', x=X, x0=X0, idx=idx, ps=ps, qs=qs, quads=quads); print('hood', X[used].min(0).round(3), X[used].max(0).round(3), 'moved mm', (np.linalg.norm(X - X0, axis=1)[used].max() * 1000).round(1))
