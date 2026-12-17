"""Body layout of the paint: the one-headed hound upload Meshy painted (texturing/hound_repacked_upload.glb, hh_hound's
repacked uv_atlas layout, which Hesper's Cerberus body shares texel for texel: layout_probe.py IoU 0.996, the extra
heads reuse the head's texels). Writes work/layout.npz (uv (T,3,2), tri (T,3), xyz (T,3,3) in the upload's pose, metres,
y up) and work/raster2048.npz, work/raster1024.npz (texel -> triangle id and barycentrics).
Usage: make_layout.py"""
from pathlib import Path

import numpy as np

import texlib
from glb import Glb

HERE = Path(__file__).resolve().parents[1]
g = Glb(HERE / 'texturing' / 'hound_repacked_upload.glb')
p = g.doc['meshes'][0]['primitives'][0]
uv = g.accessor(p['attributes']['TEXCOORD_0']).astype(np.float64)
pos = g.accessor(p['attributes']['POSITION']).astype(np.float64)
tri = g.accessor(p['indices']).reshape(-1, 3).astype(np.int64)
# the upload's node transform, if any
node = next(n for n in g.doc['nodes'] if n.get('mesh') == 0)
if 'matrix' in node:
    M = np.array(node['matrix']).reshape(4, 4).T
    pos = pos @ M[:3, :3].T + M[:3, 3]
elif 'scale' in node or 'rotation' in node or 'translation' in node:
    print('node TRS', {k: node[k] for k in ('translation', 'rotation', 'scale') if k in node})
np.savez_compressed(HERE / 'work' / 'layout.npz', uv=uv[tri], tri=tri, xyz=pos[tri])
print('tris', len(tri), 'bbox', pos.min(0).round(3), pos.max(0).round(3))
for S in (2048, 1024):
    tri_id, bary = texlib.raster(uv[tri], S)
    np.savez_compressed(HERE / 'work' / f'raster{S}.npz', tri_id=tri_id, bary=bary)
    print('raster', S, 'covered', round(float((tri_id >= 0).mean()), 4))
