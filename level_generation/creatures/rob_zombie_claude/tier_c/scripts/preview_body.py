"""Static preview GLB of the tier C body mesh (work/body_c_v1.npz) with the graded body paint on body faces and the
base head atlas on the head faces (two primitives). Usage: preview_body.py <out glb> [body png] [head png or 'atlas']"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbw
C = Path(__file__).resolve().parents[1]
b = np.load(C / 'work' / (sys.argv[4] if len(sys.argv) > 4 else 'body_c_v1.npz'))
body_png = sys.argv[2] if len(sys.argv) > 2 else str(C / 'textures' / 'body_c_raw_graded.png')
head_png = sys.argv[3] if len(sys.argv) > 3 else None
pos, uv, part = b['pos'], b['uv'], b['part']
# smooth-ish normals: face normals averaged per welded vertex
vp, tri = b['vpos'], b['tri']
fn = np.cross(vp[tri[:, 1]] - vp[tri[:, 0]], vp[tri[:, 2]] - vp[tri[:, 0]])
vn = np.zeros_like(vp)
for k in range(3):
    np.add.at(vn, tri[:, k], fn)
cn = vn[tri]
prims = []
for name, sel, img in (('Body', part != 1, Image.open(body_png).convert('RGB')), ('Head', part == 1, None)):
    u = uv[sel].copy()
    if name == 'Head':
        if head_png:
            u[..., 0] = (u[..., 0] * 2080 - 1056) / 1024
            img = Image.open(head_png).convert('RGB')
        else:
            import struct, json, io
            img = None
    (p, n, q), t = glbw.corners_to_vertices(pos[sel], cn[sel], u)
    prims.append(dict(name=name, pos=p, nrm=n, uv=q, tri=t, image=img or Image.new('RGB', (64, 64), (200, 150, 150))))
glbw.write(sys.argv[1], prims)
print('PREVIEW', sys.argv[1])
