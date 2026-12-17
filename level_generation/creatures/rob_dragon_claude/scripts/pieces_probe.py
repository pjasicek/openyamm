"""rob_dragon T2R (lane B3): connected pieces of a set's dump (welded), with triangle count, bind-pose bbox, mean
normal and top joints, to cut the frill, back spines and belly regions by mesh location (orchestrator r3 ruling).
Usage: pieces_probe.py <dump npz in work/, e.g. lod0_before or head_before>"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parents[1]
d = np.load(HERE / 'work' / f'{sys.argv[1]}.npz', allow_pickle=True)
tri, pos, weld = d['tri'], d['pos'], d['weld']
names = [str(x) for x in d['joint_names']]
wt = weld[tri]
n = int(weld.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
k, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
piece = lab[wt[:, 0]]
xyz = pos[tri]
nr = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
dom = d['joints'][np.arange(len(pos)), np.argmax(d['weights'], 1)]
for p in np.unique(piece):
    sel = piece == p
    pts = xyz[sel].reshape(-1, 3)
    mn = nr[sel].sum(0)
    mn = mn / max(np.linalg.norm(mn), 1e-12)
    top = Counter(names[j] for j in dom[tri[sel]].ravel()).most_common(3)
    print(f'piece {p}: tris {sel.sum()} x {pts[:, 0].min():.2f}..{pts[:, 0].max():.2f} '
          f'y {pts[:, 1].min():.2f}..{pts[:, 1].max():.2f} z {pts[:, 2].min():.2f}..{pts[:, 2].max():.2f} '
          f'mean normal {mn.round(2).tolist()} joints {top}')
