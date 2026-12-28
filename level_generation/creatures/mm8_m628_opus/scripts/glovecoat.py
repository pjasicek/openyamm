"""Gate, panel 3 point 27: edges of the right glove that go through the coat, and edges of the coat through the glove; nearest distance in mm. glovecoat.py <glb|folder|fin> [step] [clips]"""
import sys
import numpy as np
from scipy.spatial import cKDTree
from glbpose import load, Fin
def edges(f): return np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0)
def pierce(v, e, f):                                       # which edges go through which faces, and how far the shorter end lies behind (mm)
    a, b, t = v[e[:, 0]], v[e[:, 1]], v[f]; lo, hi = np.minimum(a, b), np.maximum(a, b); tl, th = t.min(1), t.max(1); i, j = np.nonzero((lo[:, None] <= th[None]).all(2) & (hi[:, None] >= tl[None]).all(2))
    if not len(i): return 0, 0.
    o, d = a[i], b[i] - a[i]; e1, e2 = t[j, 1] - t[j, 0], t[j, 2] - t[j, 0]; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-14; iv = 1 / np.where(ok, det, 1); s = o - t[j, 0]; u = (s * h).sum(1) * iv; q = np.cross(s, e1); w = (d * q).sum(1) * iv; k = (e2 * q).sum(1) * iv; m = ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (k > 0) & (k < 1); L = np.linalg.norm(d, axis=1)
    return int(m.sum()), float((np.minimum(k, 1 - k) * L)[m].max() * 1000) if m.any() else 0.
def main():
    m = load(sys.argv[1]); st = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; G, C = m.fs('Glove'), m.fs('Coat', 'Lining.coat'); eg, ec = edges(G), edges(C); K = np.array([(a, b, 4 - a - b) for a in range(5) for b in range(5 - a)]) / 4; bad = 0
    for c in sys.argv[3:] or ('Standing', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead', 'Walk', 'Run'):
        r = []
        for f in np.arange(0, m.length(c) + 1e-6, max(1, st) if isinstance(m, Fin) else st): v = m.pose(c, f)[0]; x, y = pierce(v, eg, C), pierce(v, ec, G); r.append((float(f), x[0] + y[0], round(max(x[1], y[1]), 1), cKDTree(np.einsum('kc,fcx->fkx', K, v[C]).reshape(-1, 3)).query(np.einsum('kc,fcx->fkx', K, v[G]).reshape(-1, 3))[0].min() * 1000))
        x = [q[:3] for q in r if q[1]]; k = min(r, key=lambda q: q[3]); bad += len(x); print(f'{c:9} frames {len(r)}, glove through the coat on {len(x)}, up to {max([q[2] for q in x], default=0)} mm', [q[0] for q in x][:40], f'; nearest {k[3]:.1f} mm at f{k[0]:g}')
    print('GATE', 'ok' if not bad else 'FAILED')
if __name__ == '__main__': main()
