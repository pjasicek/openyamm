"""T2R face graft: triangles of work/lod0_before.npz that Blender's from_pydata would drop in uv.py's upload (welded
corners repeated, or two triangles on the same welded vertex set): index, whether it is a face-graft triangle
(index >= 7047), centroid."""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
wt = d['weld'][d['tri']]
cen = d['pos'][d['tri']].mean(1)
degen = np.nonzero((wt[:, 0] == wt[:, 1]) | (wt[:, 1] == wt[:, 2]) | (wt[:, 0] == wt[:, 2]))[0]
key = np.sort(wt, 1)
_, first, counts = np.unique(key, axis=0, return_index=True, return_counts=True)
seen = {}
dups = []
for i, k in enumerate(map(tuple, key)):
    if k in seen:
        dups.append((seen[k], i))
    else:
        seen[k] = i
print('triangles', len(wt), 'degenerate after weld', degen.tolist(), 'duplicate pairs', dups)
for i in list(degen) + [j for p in dups for j in p]:
    print(f'  {i} graft {i >= 7047} centroid {np.round(cen[i], 4).tolist()}')
