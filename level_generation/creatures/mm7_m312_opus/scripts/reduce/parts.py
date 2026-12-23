"""part_of(points): part of a LOD0 triangle (rig.npz labels of transfer_far.py, linings apart, 'Plug' for the cups behind the armholes) and whether no clip ever shows it (work/reduce/unseen0.npz, unseen.py on the installed file)."""
import sys; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'mm7_m246_opus/scripts/reduce')]; import glb, transfer_far as far
_d, _B = glb.load(P / 'work/reduce/before/mm7_m312.glb'); _c = np.concatenate([glb.acc(_d, _B, p['attributes']['POSITION'])[glb.acc(_d, _B, p['indices']).reshape(-1, 3).astype(int)].mean(1) for p in _d['meshes'][0]['primitives']]); _u = np.load(P / 'work/reduce/unseen0.npz'); _n = np.concatenate([_u['0_0'], _u['0_1']]); _t = cKDTree(_c)
def part_of(c):
    k, i = far.tree.query(c); lab = far.lab[i].copy(); lab[k > 2e-4] = 'Plug'; e, j = _t.query(c); assert e.max() < 1e-4, e.max(); return lab.astype(str), _n[j] == 0
g = dict(parts=far.g['parts'], part=far.g['part'], f=far.T); V = far.X; never = part_of(V[far.T].mean(1))[1]      # for fit.py
