"""Which wing triangles cover given texels (LOD0 wings primitive): their count, 3D centre and normal, and the UV area,
to tell a painted patch on the membrane from a texel of another surface. Usage: texel_faces.py <glb> <px> <py> [...]
(pixel coords on the 2048 map)"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

G = Glb(sys.argv[1])
wp = next(p for p in G.doc['meshes'][0]['primitives'] if 'Wings' in G.doc['materials'][p['material']]['name'])
uv = G.accessor(wp['attributes']['TEXCOORD_0']) * 2048
pos = G.accessor(wp['attributes']['POSITION'])
nrm = G.accessor(wp['attributes']['NORMAL'])
tri = G.accessor(wp['indices']).reshape(-1, 3)
a, b, c = uv[tri[:, 0]], uv[tri[:, 1]], uv[tri[:, 2]]
args = [float(x) for x in sys.argv[2:]]
for px, py in zip(args[::2], args[1::2]):
    p = np.array([px, py])
    v0, v1, v2 = c - a, b - a, p - a
    d00 = (v0 * v0).sum(1); d01 = (v0 * v1).sum(1); d11 = (v1 * v1).sum(1)
    d20 = (v2 * v0).sum(1); d21 = (v2 * v1).sum(1)
    den = d00 * d11 - d01 * d01
    with np.errstate(divide='ignore', invalid='ignore'):
        u = (d11 * d20 - d01 * d21) / den
        v = (d00 * d21 - d01 * d20) / den
    hit = np.nonzero((u >= 0) & (v >= 0) & (u + v <= 1))[0]
    print(f'texel ({px:.0f},{py:.0f}): {len(hit)} triangles', end='')
    for t in hit[:3]:
        cen = pos[tri[t]].mean(0)
        n = nrm[tri[t]].mean(0)
        area = 0.5 * abs(np.cross(np.append(b[t] - a[t], 0), np.append(c[t] - a[t], 0))[2])
        print(f' | tri {t} centre {cen.round(3)} normal {(n / np.linalg.norm(n)).round(2)} uv area {area:.0f}px', end='')
    print()
