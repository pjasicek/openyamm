"""Quick point plot of the base LOD0 (no Blender): vertices in a box, projected on two axes, coloured by dominant joint
(a hash colour), with joint names at their rest positions. Usage:
plot_points.py <glb> <out png> <axis u: x|y|z> <axis v> <umin> <umax> <vmin> <vmax> [joint prefix ...]"""
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rob_manticore_claude' / 'scripts'))
from glb import Glb  # noqa: E402

G = Glb(sys.argv[1])
out = sys.argv[2]
ax = {'x': 0, 'y': 1, 'z': 2}
u, v = ax[sys.argv[3]], ax[sys.argv[4]]
umin, umax, vmin, vmax = map(float, sys.argv[5:9])
prefixes = sys.argv[9:]
gd = G.doc
names = [n.get('name') for n in gd['nodes']]
joints = [names[j] for j in gd['skins'][0]['joints']]
ibm = G.accessor(gd['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4)
p = gd['meshes'][0]['primitives'][0]
pos = G.accessor(p['attributes']['POSITION'])
J = G.accessor(p['attributes']['JOINTS_0'])
W = G.accessor(p['attributes']['WEIGHTS_0']).astype(float)
dom = J[np.arange(len(J)), W.argmax(1)]
S = 1000
scale = S / max(umax - umin, vmax - vmin)
img = Image.new('RGB', (int((umax - umin) * scale) + 1, int((vmax - vmin) * scale) + 1), (255, 255, 255))
d = ImageDraw.Draw(img)
for k in np.argsort(pos[:, 3 - u - v]):
    pu, pv = pos[k, u], pos[k, v]
    if umin <= pu <= umax and vmin <= pv <= vmax:
        h = zlib.crc32(joints[dom[k]].encode())
        c = (h & 255, (h >> 8) & 255, (h >> 16) & 255)
        x, y = (pu - umin) * scale, (vmax - pv) * scale
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=c)
for i, n in enumerate(joints):
    if prefixes and not any(n.startswith(pf) for pf in prefixes):
        continue
    w = np.linalg.inv(ibm[i].T)[:3, 3]
    if umin <= w[u] <= umax and vmin <= w[v] <= vmax:
        x, y = (w[u] - umin) * scale, (vmax - w[v]) * scale
        d.rectangle((x - 3, y - 3, x + 3, y + 3), fill=(0, 0, 0))
        d.text((x + 4, y - 10), n, fill=(0, 0, 0))
img.save(out)
print(out, img.size)
