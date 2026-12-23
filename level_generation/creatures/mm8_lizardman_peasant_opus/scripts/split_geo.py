"""split_geo.py: the UV tool welds parts that share points (skirt and its cap). Every face takes its part back from rig.npz (face order is unchanged) and vertices are split by part again."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); names = [str(x) for x in g['parts']]; HEAD = ('Head', 'Eye', 'Fang', 'Tooth', 'Fin', 'FinRib', 'FinSpine'); hd = np.array([n.split('.')[0].rstrip('0123456789') in HEAD for n in names]); fp = g['part'][g['f'][:, 0]]
for w in ('Head', 'Body'):
    q = dict(np.load(P / f'work/geo_{w}.npz')); k = hd[fp] == (w == 'Head'); p = fp[k]; assert len(p) == len(q['f']); a = g['v'][g['f'][k]].mean(1); b = q['v'][q['f']].mean(1); d = np.linalg.norm(a - b, axis=1).max(); assert d < 2e-5, d
    key, inv = np.unique(np.c_[q['f'].ravel(), np.repeat(p, 3)], axis=0, return_inverse=True); q['v'] = q['v'][key[:, 0]]; q['part'] = key[:, 1]; q['f'] = inv.reshape(-1, 3); np.savez(P / f'work/geo_{w}.npz', **q); print(w, 'faces', len(p), 'verts', len(key), 'largest face shift mm', round(d * 1000, 4))
