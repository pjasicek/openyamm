"""Gate and upload GLBs of the parts layout: work/<layout>_gate.glb (helmet+boot, blank 1024 base colour) for
texture_quality.py, and texturing/<layout>_<sel>_upload.glb per part selection (helmet: parts 10-13, boot: 14) for
the Meshy retextures (the other part's UVs parked at a corner texel outside every chart).
Usage: python3 parts_gate.py <layout name>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbw  # noqa: E402

C = Path(__file__).resolve().parents[1]
name = sys.argv[1]
p = np.load(C / 'work' / 'parts_v1.npz')
uv = np.load(C / 'work' / f'{name}.npz')['uv']
P, tri, part = p['vpos'], p['tri'], p['part']
cpos = P[tri]
fn = np.cross(cpos[:, 1] - cpos[:, 0], cpos[:, 2] - cpos[:, 0])
cn = np.repeat(fn[:, None, :], 3, 1)
(vp, vn, vu), t = glbw.corners_to_vertices(cpos, cn, uv)
glbw.write(C / 'work' / f'{name}_gate.glb', [dict(name='Parts', pos=vp, nrm=vn, uv=vu, tri=t,
                                                  image=Image.new('RGB', (1024, 1024), (128, 128, 128)))])
(C / 'texturing').mkdir(exist_ok=True)
for sel, parts in (('helmet', (10, 11, 12, 13)), ('boot', (14,))):
    keep = np.isin(part, parts)
    u2 = uv.copy()
    u2[~keep] = 0.0005                                     # parked
    (vp, vn, vu), t = glbw.corners_to_vertices(cpos[keep], cn[keep], u2[keep])
    glbw.write(C / 'texturing' / f'{name}_{sel}_upload.glb', [dict(name=sel, pos=vp, nrm=vn, uv=vu, tri=t)])
print('GATE', name, int(len(tri)))
