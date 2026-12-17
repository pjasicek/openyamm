"""A skinned GLB posed at a clip time as a static textured GLB (for render_glb.py), with an optional attachment drawn
in a node's world matrix. Usage: pose_static.py <glb> <clip> <time|blow|end|frac:x> <out glb> [<attachment glb> <node>]"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import glbw  # noqa: E402
from glb import Glb as G2  # noqa: E402
from glb_pose import Glb, Model  # noqa: E402

src, clip, when, out = sys.argv[1:5]
g = Glb(src)
m = Model(g)
times = m.clip_times(clip)
if when == 'end':
    t = times[-1]
elif when.startswith('frac:'):
    t = times[-1] * float(when[5:])
else:
    t = float(when)
W = m.world(m.sample(clip, t))
g2 = G2(src)
doc = g2.doc
posed = m.skinned_positions(W)
mesh0 = doc['meshes'][next(n for n in doc['nodes'] if 'mesh' in n and 'skin' in n)['mesh']]
prims = []
for k, ((pts, tri), pr) in enumerate(zip(posed, mesh0['primitives'])):
    uv = g2.accessor(pr['attributes']['TEXCOORD_0'])
    img = None
    if 'material' in pr:
        mat = doc['materials'][pr['material']]
        tex = mat.get('pbrMetallicRoughness', {}).get('baseColorTexture')
        if tex is not None:
            img = g2.image(doc['textures'][tex['index']]['source']).convert('RGB')
    fn = np.cross(pts[tri[:, 1]] - pts[tri[:, 0]], pts[tri[:, 2]] - pts[tri[:, 0]])
    vn = np.zeros_like(pts)
    for c in range(3):
        np.add.at(vn, tri[:, c], fn)
    prims.append(dict(name=f'p{k}', pos=pts, nrm=vn, uv=uv, tri=tri, image=img))
if len(sys.argv) > 6:
    a = G2(sys.argv[5])
    node = [n.get('name') for n in doc['nodes']].index(sys.argv[6])
    M = W[node]
    pr = a.doc['meshes'][a.doc['nodes'][0]['mesh']]['primitives'][0]
    pos = a.accessor(pr['attributes']['POSITION'])
    pts = pos @ M[:3, :3].T + M[:3, 3]
    nrm = a.accessor(pr['attributes']['NORMAL']) @ M[:3, :3].T
    tri = a.accessor(pr['indices']).reshape(-1, 3)
    img = a.image(a.doc['textures'][0]['source']).convert('RGB')
    prims.append(dict(name='att', pos=pts, nrm=nrm, uv=a.accessor(pr['attributes']['TEXCOORD_0']), tri=tri, image=img))
glbw.write(out, prims)
print('POSED', clip, round(t, 3), out)
