"""T2R face graft, LOD1: how much of the Monk_LOD1 hood and plate (face_piece_labels_lod1.npy) round the face sits
exactly on LOD0 vertices (why the LOD1 gate's distances equal LOD0's). Prints the share of LOD1 hood/plate vertices
within 1 mm of the face that coincide (< 0.01 mm) with a LOD0 vertex."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
g = Glb(HERE / 'base' / 'mm6_mnk1.glb')
pr0, pr1 = g.doc['meshes'][0]['primitives'][0], g.doc['meshes'][1]['primitives'][0]
V0 = g.accessor(pr0['attributes']['POSITION']).astype(float)
V1 = g.accessor(pr1['attributes']['POSITION']).astype(float)
T1 = g.accessor(pr1['indices']).reshape(-1, 3)
pl = np.load(HERE / 'work' / 'face_piece_labels_lod1.npy')
F = np.load(HERE / 'work' / 'face_graft_lod1.npz')['V']
for name, lab in (('hood', 7), ('plate', 8)):
    vi = np.unique(T1[pl == lab])
    P = V1[vi]
    dface = np.sqrt(((P[:, None] - F[None]) ** 2).sum(-1)).min(1)
    near = P[dface < 0.03]
    d0 = np.sqrt(((near[:, None] - V0[None]) ** 2).sum(-1)).min(1)
    print(f'{name}: {len(vi)} verts, {len(near)} within 30 mm of the face, on a LOD0 vertex: '
          f'{int((d0 < 1e-5).sum())}, max offset {d0.max() * 1000:.2f} mm')
