"""Body upload and layout gate GLBs from work/base_lod0.npz + work/<layout>.npz:
- texturing/<layout>_body_upload.glb: the whole base LOD0 in bind pose (static, smooth normals from the base), body
  faces on the new layout; head-set faces and the stump bone shafts are in the upload so the silhouette matches the
  outline-fitted masters, but their UVs are one point (UV_PARK) so Meshy paints nothing of them into the body atlas;
- work/<layout>_gate.glb: body faces only with a blank 2048 base colour, for texture_quality.py.
Usage: python3 make_upload.py <layout name>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbw  # noqa: E402

C = Path(__file__).resolve().parents[1]
UV_PARK = (0.9995, 0.9995)
name = sys.argv[1]
d = np.load(C / 'work' / 'base_lod0.npz')
L = np.load(C / 'work' / f'{name}.npz')
pos, nrm, tri = d['pos'], d['nrm'], d['tri']
cuv = np.zeros((len(tri), 3, 2))
cuv[:] = UV_PARK
cuv[L['faces']] = L['uv']
# park inside an empty texel? check the park point is not inside a body island
a, b, c = L['uv'][:, 0], L['uv'][:, 1], L['uv'][:, 2]
p = np.array(UV_PARK)


def cross(u, v):
    return u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]


s1, s2, s3 = cross(b - a, p - a), cross(c - b, p - b), cross(a - c, p - c)
inside = bool((((s1 >= 0) & (s2 >= 0) & (s3 >= 0)) | ((s1 <= 0) & (s2 <= 0) & (s3 <= 0))).any())
print('park point inside a body triangle:', inside)
(C / 'texturing').mkdir(exist_ok=True)
(vp, vn, vu), t = glbw.corners_to_vertices(pos[tri], nrm[tri], cuv)
glbw.write(C / 'texturing' / f'{name}_body_upload.glb', [dict(name='Body', pos=vp, nrm=vn, uv=vu, tri=t)])
f = L['faces']
(vp, vn, vu), t = glbw.corners_to_vertices(pos[tri[f]], nrm[tri[f]], L['uv'])
glbw.write(C / 'work' / f'{name}_gate.glb', [dict(name='Body', pos=vp, nrm=vn, uv=vu, tri=t,
                                                   image=Image.new('RGB', (2048, 2048), (128, 128, 128)))])
print('UPLOAD', name, 'faces', len(tri), 'body', len(f))
