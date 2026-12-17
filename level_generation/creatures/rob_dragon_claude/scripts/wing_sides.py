"""rob_dragon T2R (lane B3, orchestrator ruling 2026-12-12): side of each wings-set triangle, so the wings material's
region mask splits the membrane into left and right channels (Ashen's ramp blackens one wing, the other tiers give
both channels the same ramp). Side = the mesh side whose wing bones (LWing* / RWing*) weight the triangle most;
checked against the welded connected piece and the sign of x. Writes work/wings_side.npz (side per triangle of the
wings dump work/wings_before.npz, in the layout's order: 0 left, 1 right) and prints the agreement.
Usage: wing_sides.py"""
import json
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parents[1]
d = np.load(HERE / 'work' / 'wings_before.npz', allow_pickle=True)
tri, pos, weld = d['tri'], d['pos'], d['weld']
names = [str(x) for x in d['joint_names']]
left = [i for i, n in enumerate(names) if n.startswith('LWing')]
right = [i for i, n in enumerate(names) if n.startswith('RWing')]
wl = np.where(np.isin(d['joints'], left), d['weights'], 0).sum(1)
wr = np.where(np.isin(d['joints'], right), d['weights'], 0).sum(1)
bone_side = (wr[tri].sum(1) > wl[tri].sum(1)).astype(np.int8)
wt = weld[tri]
n = int(weld.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
k, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
piece = lab[wt[:, 0]]
x = pos[tri][:, :, 0].mean(1)
piece_side = {int(p): int(np.round(bone_side[piece == p].mean())) for p in np.unique(piece)}
report = {
    'joints_left': [names[i] for i in left], 'joints_right': [names[i] for i in right],
    'pieces': k, 'piece_tris': {int(p): int((piece == p).sum()) for p in np.unique(piece)},
    'piece_side_by_bones': piece_side,
    'piece_mean_x': {int(p): round(float(x[piece == p].mean()), 3) for p in np.unique(piece)},
    'tris_left_right': [int((bone_side == 0).sum()), int((bone_side == 1).sum())],
    'bone_side_vs_piece_disagree': int((bone_side != np.array([piece_side[int(p)] for p in piece])).sum()),
    'triangles_without_wing_weight': int(((wl + wr)[tri].sum(1) < 1e-6).sum()),
}
np.savez(HERE / 'work' / 'wings_side.npz', side=bone_side, piece=piece)
print(json.dumps(report, indent=1))
