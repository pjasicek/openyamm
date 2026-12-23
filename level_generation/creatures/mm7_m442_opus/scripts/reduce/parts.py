"""part_of(points): part of a LOD0 triangle (work/rig.npz) and whether no clip ever shows it (work/reduce/unseen0.npz, unseen.py on the installed file). g, V, never: for fit.py."""
import sys; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(P.parent / 'mm7_m246_opus/scripts/reduce')); import glb
g = np.load(P / 'work/rig.npz'); V = g['v'].astype(float) @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float).T; _t = cKDTree(V[g['f']].mean(1)); names = np.array([str(x) for x in g['parts']])[g['part']][g['f'][:, 0]]
_d, _B = glb.load(P / 'work/reduce/before/mm7_m442.glb'); _c = np.concatenate([glb.acc(_d, _B, p['attributes']['POSITION'])[glb.acc(_d, _B, p['indices']).reshape(-1, 3).astype(int)].mean(1) for p in _d['meshes'][0]['primitives']]); _u = np.load(P / 'work/reduce/unseen0.npz'); _n = np.concatenate([_u['0_0'], _u['0_1']]); _s = cKDTree(_c)
def part_of(c): k, i = _t.query(c); assert k.max() < 2e-4, k.max(); return names[i], _n[_s.query(c)[1]] == 0
never = part_of(V[g['f']].mean(1))[1]
