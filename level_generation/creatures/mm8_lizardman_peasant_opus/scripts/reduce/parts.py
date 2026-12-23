"""parts.py: part of every LOD0 triangle -> work/reduce/lod0/parts.npz (for lod0.py), and lim.json, the budget of the LOD0 limit test (2 mm, 15 degrees)."""
import json, sys, numpy as np; from pathlib import Path; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'mm8_m464_opus/scripts/reduce')]; import glb as G; from sets import fam
g = np.load(P / 'work/rig.npz'); b = G.Glb(P / 'work/reduce/before/source/mm8_lizardman_peasant.glb'); V, F, _, _, _ = b.geo(b.lod(0)); X = V[F].mean(1); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); d, i = cKDTree(g['v'][g['f']].mean(1) @ C.T).query(X); assert d.max() < 1e-4
n = np.array([fam(str(x)) for x in g['parts']])[g['part'][g['f'][:, 0]]][i].astype('<U20'); u, c = np.unique(n, return_counts=True); print(dict(zip(u.tolist(), c.tolist()))); np.savez(P / 'work/reduce/lod0/parts.npz', centre=X, name=n)
json.dump({**{k: .7 for k in u.tolist() if k not in ('Head', 'Eye', 'Fang', 'Tooth')}, '_mm': 2., '_norm': .966, '_texel': .5, '_rims': True}, open(P / 'work/reduce/lod0/lim.json', 'w'))
