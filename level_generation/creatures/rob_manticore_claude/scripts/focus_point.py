"""Posed position (clip frame) of the wing triangles that hold given texels of the 2048 wing map, for viewer focuses.
Usage: focus_point.py <glb> <clip> <t> <px> <py> [...]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402

body = ecg.Body(sys.argv[1])
m = body.model
clip, t = sys.argv[2], float(sys.argv[3])
V = np.concatenate([p for p, _ in m.skinned_positions(m.world(m.sample(clip, t)))])
nb = len(m.primitives[0]['positions'])
wp = m.primitives[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
Gd = Glb(sys.argv[1])
uv = Gd.accessor(Gd.doc['meshes'][0]['primitives'][1]['attributes']['TEXCOORD_0']) * 2048
assert len(uv) == len(wp['positions'])
tri = wp['triangles']
a, b, c = uv[tri[:, 0]], uv[tri[:, 1]], uv[tri[:, 2]]
args = [float(x) for x in sys.argv[4:]]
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
    for k in hit[:1]:
        P = V[nb + tri[k]]
        n = np.cross(P[1] - P[0], P[2] - P[0])
        print(f'texel ({px:.0f},{py:.0f}) tri {k}: posed centre {P.mean(0).round(3).tolist()} normal '
              f'{(n / np.linalg.norm(n)).round(2).tolist()}')
