"""T2R goatee split gate: folds in the chin cap. For every cap face (LOD0, LOD1), the dot of its unit normal with each
edge-neighbour's (cap or head; welded by position, the goatee excluded): min dot, and the faces under --min (0.3).
Also the head faces next to the cut line against their cap neighbours (the same edges seen from outside).
Usage: t2r_cap_folds.py <glb> <meta npz> [--min 0.3] [--json out.json]"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import t2r_goatee_split as S  # noqa: E402

g = Glb(sys.argv[1])
meta = np.load(sys.argv[2])
MIN = float(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 0.3
names = [m['name'] for m in g.doc['meshes']]
out = {}
for lv, name in (('0', 'Body.002'), ('1', 'Body_LOD1')):
    pr = g.doc['meshes'][names.index(name)]['primitives'][0]
    pos = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
    tri = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    G = set(meta[f'lod{lv}_G'].tolist())
    c0 = int(meta[f'lod{lv}_cap_face_start'])
    keep = np.array([f not in G for f in range(len(tri))])
    idx = np.nonzero(keep)[0]
    w = S.weld_ids(pos)
    wt = w[tri[idx]]
    fn = np.cross(pos[tri[idx, 1]] - pos[tri[idx, 0]], pos[tri[idx, 2]] - pos[tri[idx, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-15)
    e = np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]])
    e.sort(1)
    f = np.tile(np.arange(len(idx)), 3)
    order = np.lexsort((e[:, 1], e[:, 0]))
    e, f = e[order], f[order]
    same = (e[1:] == e[:-1]).all(1)
    a, b = f[:-1][same], f[1:][same]
    is_cap = idx >= c0
    involve = is_cap[a] | is_cap[b]
    a, b = a[involve], b[involve]
    dots = (fn[a] * fn[b]).sum(1)
    bad = dots < MIN
    bad_faces = sorted(set(idx[a[bad]].tolist()) | set(idx[b[bad]].tolist()))
    cen = pos[tri].mean(1)
    out[f'LOD{lv}'] = {'cap_faces': int(is_cap.sum()), 'edge_pairs_checked': int(len(dots)),
                       'min_dot': round(float(dots.min()), 3), 'pairs_below_min': int(bad.sum()),
                       'faces_below_min': [{'face': int(t), 'cap': bool(t >= c0), 'y': round(float(cen[t, 1]), 4),
                                            'x': round(float(cen[t, 0]), 4), 'z': round(float(cen[t, 2]), 4)}
                                           for t in bad_faces[:20]]}
print(json.dumps(out, indent=1))
if '--json' in sys.argv:
    Path(sys.argv[sys.argv.index('--json') + 1]).write_text(json.dumps(out, indent=1) + '\n')
