"""How much atlas the fluke's UV islands take on LOD0 (UV bbox and covered area) against its surface share, and the
largest empty square left in the atlas (texels no LOD0 triangle covers, 4-texel margin), to see whether the fluke's
islands could be packed larger. Usage: fluke_uv_space.py <glb> [size]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from fluke_frame import fluke_vertices  # noqa: E402

G = Glb(sys.argv[1])
S = int(sys.argv[2]) if len(sys.argv) > 2 else 2048
pi, v = fluke_vertices(G, 0)
p = G.doc['meshes'][0]['primitives'][pi]
P = G.accessor(p['attributes']['POSITION']).astype(float)
UV = G.accessor(p['attributes']['TEXCOORD_0']).astype(float) * S
T = G.accessor(p['indices']).reshape(-1, 3)
vs = np.zeros(len(P), bool)
vs[v] = True
fl = vs[T].all(1)


def area3(t):
    a, b, c = P[t[:, 0]], P[t[:, 1]], P[t[:, 2]]
    return 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)


def area2(t):
    a, b, c = UV[t[:, 0]], UV[t[:, 1]], UV[t[:, 2]]
    return 0.5 * np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])


A3, A2 = area3(T), area2(T)
d_body = np.sqrt(A2[~fl].sum() / A3[~fl].sum())
d_fl = np.sqrt(A2[fl].sum() / A3[fl].sum())
print(f'surface: fluke {A3[fl].sum():.3f} m2 of {A3.sum():.3f} ({100 * A3[fl].sum() / A3.sum():.1f} %); atlas: fluke '
      f'{100 * A2[fl].sum() / S ** 2:.2f} % of the map; texels per m: body {d_body:.0f}, fluke {d_fl:.0f} '
      f'({d_fl / d_body:.2f} of the body)')
uvf = UV[np.unique(T[fl])]
print('fluke UV bbox', uvf.min(0).round(0).tolist(), uvf.max(0).round(0).tolist())
im = Image.new('L', (S, S), 0)
dr = ImageDraw.Draw(im)
for t in T:
    dr.polygon([tuple(UV[k]) for k in t], fill=255)
used = np.asarray(im) > 0
free = distance_transform_edt(~used)
print(f'free texels {100 * (~used).mean():.1f} %; largest empty square (margin 4) about {2 * (free.max() - 4):.0f} px')
