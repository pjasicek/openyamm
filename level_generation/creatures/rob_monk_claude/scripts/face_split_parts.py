"""T2R face graft: the dump pieces (l6_head_split.py numbering) of the hood, the face plate and the grafted face in
the re-staged dump work/lod0_before.npz, for scripts/head_split.json "parts". The base's first triangles keep their
order, so the old hood (7) and plate (8) are found through work/face_piece_labels.npy (pre-graft numbering)."""
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parents[1]
d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
tri, weld = d['tri'], d['weld']
wt = weld[tri]
n = int(weld.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
old = np.load(HERE / 'work' / 'face_piece_labels.npy')
n0 = len(old)
for name, sel in (('hood (old 7)', np.r_[old == 7, np.zeros(len(tl) - n0, bool)]),
                  ('plate (old 8)', np.r_[old == 8, np.zeros(len(tl) - n0, bool)]),
                  ('face (appended)', np.r_[np.zeros(n0, bool), np.ones(len(tl) - n0, bool)])):
    ids, cnt = np.unique(tl[sel], return_counts=True)
    whole = [int(i) for i in ids if (tl == i).sum() == (tl[sel] == i).sum()]
    print(f'{name}: pieces {dict(zip(ids.tolist(), cnt.tolist()))}, whole pieces {whole}')
changed = any(np.unique(tl[:n0][old == p]).tolist() != [p] for p in np.unique(old))
print('base piece numbering unchanged:', not changed, '; pieces', len(np.unique(tl)))
