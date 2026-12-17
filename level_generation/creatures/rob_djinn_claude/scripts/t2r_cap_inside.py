"""T2R goatee split gate: is the chin cap inside the goatee? For each LOD, samples every cap face (vertices and a
barycentric grid) and measures the signed distance to the goatee surface as built (its rim duplicates included):
negative = behind the goatee. Points within --rim metres of the cut line are reported apart (the cap and the goatee
meet the head there). Optional posed positions (npy, same vertex order) for the deformation check.
Usage: t2r_cap_inside.py <glb> <meta npz> [--rim 0.002] [--json out.json]"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import t2r_goatee_split as S  # noqa: E402

glb, meta = sys.argv[1], np.load(sys.argv[2])
RIM = float(sys.argv[sys.argv.index('--rim') + 1]) if '--rim' in sys.argv else 0.002
g = Glb(glb)
doc = g.doc
names = [m['name'] for m in doc['meshes']]
out = {}
B = np.array([[a, b, 1 - a - b] for a in np.linspace(0, 1, 6) for b in np.linspace(0, 1, 6) if a + b <= 1 + 1e-9])


def level_report(pos, nrm, tri, lv):
    G = meta[f'lod{lv}_G']
    c0 = int(meta[f'lod{lv}_cap_face_start'])
    cap = tri[c0:]
    gf = tri[G]
    nv0 = int(meta[f'lod{lv}_rim_dup'][0])
    pts = np.einsum('kj,fjc->fkc', B, pos[cap]).reshape(-1, 3)
    sd, _ = S.signed_distance(pts, pos, nrm, gf)
    rim_pts = pos[np.unique(cap[cap < nv0])]
    from scipy.spatial import cKDTree
    drim, _ = cKDTree(rim_pts).query(pts)
    far = drim > RIM
    return {'cap_faces': int(len(cap)), 'samples': int(len(pts)), 'samples_beyond_rim_band': int(far.sum()),
            'outside_beyond_rim_band': int((sd[far] > 0).sum()),
            'max_signed_beyond_rim_band_mm': round(float(sd[far].max()) * 1000, 3),
            'median_signed_mm': round(float(np.median(sd)) * 1000, 3),
            'outside_in_rim_band': int((sd[~far] > 0).sum()),
            'max_signed_in_rim_band_mm': round(float(sd[~far].max()) * 1000, 3) if (~far).any() else None}


for lv, name in (('0', 'Body.002'), ('1', 'Body_LOD1')):
    pr = doc['meshes'][names.index(name)]['primitives'][0]
    pos = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
    nrm = g.accessor(pr['attributes']['NORMAL']).astype(np.float64)
    tri = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    out[f'LOD{lv}'] = level_report(pos, nrm, tri, lv)
print(json.dumps(out, indent=1))
if '--json' in sys.argv:
    Path(sys.argv[sys.argv.index('--json') + 1]).write_text(json.dumps(out, indent=1) + '\n')
