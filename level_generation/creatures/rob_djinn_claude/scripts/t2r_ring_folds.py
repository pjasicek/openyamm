"""T2R goatee split diagnostic: sharp folds in the head surface around the chin cap (LOD0). Faces within --rings face
rings of the cap (goatee excluded), each edge pair's normal dot; prints the pairs under --min with positions, and
writes the face ids to an npy for t2r_chin_zoom.py --hl.
Usage: t2r_ring_folds.py <glb> <meta npz> <out npy> [--rings 3] [--min 0.3]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import t2r_goatee_split as S  # noqa: E402

g = Glb(sys.argv[1])
meta = np.load(sys.argv[2])
RINGS = int(sys.argv[sys.argv.index('--rings') + 1]) if '--rings' in sys.argv else 3
MIN = float(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 0.3
pr = g.doc['meshes'][0]['primitives'][0]
pos = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
tri = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
G = np.zeros(len(tri), bool)
G[meta['lod0_G']] = True
c0 = int(meta['lod0_cap_face_start'])
w = S.weld_ids(pos)
wt = w[tri]
adj = S.face_adj(wt)
from scipy import sparse
keepd = sparse.diags((~G).astype(float))
adj = (keepd @ adj @ keepd).tocsr()
mask = np.zeros(len(tri), bool)
mask[c0:] = True
for _ in range(RINGS):
    mask |= (adj @ mask.astype(float)) > 0
    mask &= ~G
fn = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
area = np.linalg.norm(fn, axis=1) / 2
fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-15)
coo = adj.tocoo()
a, b = coo.row, coo.col
m = mask[a] & mask[b] & (a < b) & ~G[a] & ~G[b]
a, b = a[m], b[m]
dots = (fn[a] * fn[b]).sum(1)
cen = pos[tri].mean(1)
bad = dots < MIN
faces = np.unique(np.r_[a[bad], b[bad]])
print('faces in rings', int(mask.sum()), 'pairs', len(dots), 'below', MIN, int(bad.sum()), 'faces', len(faces),
      'of them cap', int((faces >= c0).sum()))
for i in np.argsort(dots)[:25]:
    print(f'  {a[i]:5d}{"c" if a[i] >= c0 else "h"} {b[i]:5d}{"c" if b[i] >= c0 else "h"} dot {dots[i]:+.2f} '
          f'at {cen[a[i]].round(3)} areas {area[a[i]] * 1e6:.1f} {area[b[i]] * 1e6:.1f} mm2')
np.save(sys.argv[3], faces)
