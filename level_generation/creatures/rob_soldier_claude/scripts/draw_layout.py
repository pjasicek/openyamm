"""Draw a layout npz (corner UVs, glTF v down) as a 1024 px wireframe image coloured per island, and compare the
bounding box of the new upload GLB with the base's upload GLB (same frame and size expected).
Usage: draw_layout.py <layout.npz> <out.png> [<new upload glb> <base upload glb>]"""
import sys

import numpy as np
from PIL import Image, ImageDraw

import texture_quality as TQ
from glb import Glb

lay = np.load(sys.argv[1])
uv, xyz = lay['uv'], lay['xyz']
isl = TQ.islands(uv, xyz)
S = 1024
im = Image.new('RGB', (S, S), (20, 20, 20))
d = ImageDraw.Draw(im)
rng = np.random.default_rng(3)
cols = rng.integers(70, 255, (int(isl.max()) + 1, 3))
for t in range(len(uv)):
    d.polygon([(float(u * S), float(v * S)) for u, v in uv[t]], fill=tuple(int(c) for c in cols[isl[t]]))
im.save(sys.argv[2])
print('islands', int(isl.max()) + 1)
if len(sys.argv) > 4:
    for path in sys.argv[3:5]:
        g = Glb(path)
        p = np.concatenate([g.accessor(pr['attributes']['POSITION']) for m in g.doc['meshes'] for pr in m['primitives']])
        print(path.split('/')[-1], 'min', p.min(0).round(4), 'max', p.max(0).round(4), 'verts', len(p))
