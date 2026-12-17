"""Look at the projected scimitar paint: the textured prop GLB rendered by softrender with every triangle coloured
from the texture at its centroid UV (flat-on both sides and the edge), beside the master.
Usage: python3 scimitar_look.py <textured prop glb> <out png>"""
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import softrender as SR  # noqa: E402

N = HERE.parent
raw = open(sys.argv[1], 'rb').read()
jl = struct.unpack('<I', raw[12:16])[0]
J = json.loads(raw[20:20 + jl])
BIN = raw[20 + jl + 8:]


def acc(i, dt, k):
    a = J['accessors'][i]
    bv = J['bufferViews'][a['bufferView']]
    o = bv.get('byteOffset', 0)
    return np.frombuffer(BIN[o:o + a['count'] * k * np.dtype(dt).itemsize], dt).reshape(a['count'], k)


pr = J['meshes'][0]['primitives'][0]
P = acc(pr['attributes']['POSITION'], np.float32, 3).astype(float)
UV = acc(pr['attributes']['TEXCOORD_0'], np.float32, 2).astype(float)
T = acc(pr['indices'], np.uint16, 1).reshape(-1, 3).astype(int)
bv = J['bufferViews'][J['images'][0]['bufferView']]
tex = np.array(Image.open(io.BytesIO(BIN[bv['byteOffset']:bv['byteOffset'] + bv['byteLength']])).convert('RGB'))
c = UV[T].mean(1)
h, w = tex.shape[:2]
cols = tex[np.clip((c[:, 1] * (h - 1)).astype(int), 0, h - 1), np.clip((c[:, 0] * (w - 1)).astype(int), 0, w - 1)]
cols = cols / 255.0
tiles = []
for nm, d in (('front', (0, 0, 1)), ('back', (0, 0, -1)), ('edge', (1, 0, 0.05))):
    tmp = str(N / 'work' / f'_scim_{nm}.png')
    SR.render(P, T, np.array(d, float), (0, 1, 0), tmp, colours=cols, size=700, frame_pts=P, margin=1.05, smooth=True)
    tiles.append(Image.open(tmp).convert('RGB'))
m = Image.open(N / 'uploads' / 'prop_scimitar' / '01_profile.png').convert('RGB')
m.thumbnail((700, 700))
tiles.append(m)
sheet = Image.new('RGB', (700 * len(tiles), 700), (40, 40, 44))
for k, t in enumerate(tiles):
    sheet.paste(t, (700 * k, 0))
sheet.save(sys.argv[2])
print(sys.argv[2])
