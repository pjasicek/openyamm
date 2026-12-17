"""T2R goatee split diagnostic and gate: shading normals around the chin cap. For the cap faces and the head faces
within --rings face rings of it (goatee excluded), per corner the dot of the vertex NORMAL with the face normal;
corners under --min would shade as dark wedges. Per LOD.
Usage: t2r_corner_normals.py <glb> <meta npz> [--rings 3] [--min 0.5] [--json out.json]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import sparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import t2r_goatee_split as S  # noqa: E402

g = Glb(sys.argv[1])
meta = np.load(sys.argv[2])
RINGS = int(sys.argv[sys.argv.index('--rings') + 1]) if '--rings' in sys.argv else 3
MIN = float(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 0.5
names = [m['name'] for m in g.doc['meshes']]
out = {}
for lv, name in (('0', 'Body.002'), ('1', 'Body_LOD1')):
    pr = g.doc['meshes'][names.index(name)]['primitives'][0]
    pos = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
    nrm = g.accessor(pr['attributes']['NORMAL']).astype(np.float64)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-15)
    tri = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    G = np.zeros(len(tri), bool)
    G[meta[f'lod{lv}_G']] = True
    c0 = int(meta[f'lod{lv}_cap_face_start'])
    w = S.weld_ids(pos)
    keep = sparse.diags((~G).astype(float))
    adj = (keep @ S.face_adj(w[tri]) @ keep).tocsr()
    mask = np.zeros(len(tri), bool)
    mask[c0:] = True
    for _ in range(RINGS):
        mask |= (adj @ mask.astype(float)) > 0
        mask &= ~G
    fn = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-15)
    f = np.nonzero(mask)[0]
    dots = (nrm[tri[f]] * fn[f][:, None]).sum(2)
    low = dots.min(1)
    bad = f[low < MIN]
    cen = pos[tri].mean(1)
    out[f'LOD{lv}'] = {'faces': int(len(f)), 'cap_faces': int((f >= c0).sum()),
                       'min_corner_dot': round(float(low.min()), 3),
                       'faces_below_min': int(len(bad)), 'cap_faces_below_min': int((bad >= c0).sum()),
                       'worst': [{'face': int(t), 'cap': bool(t >= c0), 'dot': round(float(low[f == t][0]), 3),
                                  'centre': cen[t].round(4).tolist()} for t in bad[np.argsort(low[np.isin(f, bad)])][:12]]}
print(json.dumps(out, indent=1))
if '--json' in sys.argv:
    Path(sys.argv[sys.argv.index('--json') + 1]).write_text(json.dumps(out, indent=1) + '\n')
