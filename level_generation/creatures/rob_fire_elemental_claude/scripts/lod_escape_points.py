"""Adds protected points for lods_fe.py from a reduction_uv_audit.py JSON: every escaping face of the body material
(Rob_FE_*) on LOD1 and LOD2 becomes a point [x, y, z, r] in the mesh frame (centroid, radius = its bounding sphere
plus 5 mm), so the next collapse keeps the LOD0 triangulation there. glTF -> mesh frame with the splice's scale and
offset (to_g(p) = S (x, z, -y) + T). Accumulates into <points json>.
Usage: lod_escape_points.py <audit json> <splice json> <points json> [--level N]   (only that LOD; default 1 and 2)"""
import json
import os
import sys
import numpy as np

audit = json.load(open(sys.argv[1])); sp = json.load(open(sys.argv[2]))
only = int(sys.argv[sys.argv.index("--level") + 1]) if "--level" in sys.argv else None
S = sp['scale']; T = np.array(sp['offset'])
pts = json.load(open(sys.argv[3])) if os.path.exists(sys.argv[3]) else []
added = 0
for level, prims in enumerate(list(audit['nodes'].values())[0]):
    if level == 0 or (only is not None and level != only):
        continue
    for prim in prims:
        if not prim['material'].startswith('Rob_FE'):
            continue
        for f in prim.get('faces_list', []):
            tri = (np.array(f['tri']) - T) / S
            tri = np.c_[tri[:, 0], -tri[:, 2], tri[:, 1]]
            c = tri.mean(0); r = np.linalg.norm(tri - c, axis=1).max() + 0.005 / S
            pts.append([float(c[0]), float(c[1]), float(c[2]), float(r)]); added += 1
json.dump(pts, open(sys.argv[3], 'w'))
print('ESCAPE points added', added, 'total', len(pts))
