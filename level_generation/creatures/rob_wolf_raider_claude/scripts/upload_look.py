"""Look at a Meshy upload (static GLB) before sending it: front, left, back, right renders beside the masters' order.
Usage: python3 upload_look.py <upload glb> <out png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
import softrender as SR  # noqa: E402
from glb_pose import Glb, Model  # noqa: E402

N = HERE.parent
m = Model(Glb(sys.argv[1]))
V, T, o = [], [], 0
for p in m.primitives:
    V.append(p['positions'])
    T.append(p['triangles'] + o)
    o += len(p['positions'])
V = np.vstack(V)
V = np.c_[V[:, 0], -V[:, 2], V[:, 1]]          # glTF Y up -> Z up
T = np.vstack(T)
tiles = []
for nm, d in (('front', (0, -1, 0.1)), ('left', (1, 0, 0.1)), ('back', (0, 1, 0.1)), ('right', (-1, 0, 0.1))):
    tmp = str(N / 'work' / f'_up_{nm}.png')
    SR.render(V, T, np.array(d, float), (0, 0, 1), tmp, size=500, frame_pts=V, margin=1.05, smooth=True)
    tiles.append(Image.open(tmp).convert('RGB'))
sheet = Image.new('RGB', (500 * len(tiles), 500))
for k, t in enumerate(tiles):
    sheet.paste(t, (500 * k, 0))
sheet.save(sys.argv[2])
print(sys.argv[2])
