#!/usr/bin/env python3
"""Point plot of a posed frame (LOD0 body grey, banners red, banner crescent attachment blue on Socket_Back) from the
side (world x left-right... z) and from above, for poses the review viewer frames badly (Death, Dead).
Usage: pose_plot.py <glb> <attachment glb> <clip> <time> <out png>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

g = Glb(Path(sys.argv[1]))
m = Model(g)
att = Glb(Path(sys.argv[2]))
clip, t, out = sys.argv[3], float(sys.argv[4]), sys.argv[5]
names = [n.get('name') for n in g.json['nodes']]
W = m.world(m.sample(clip, t))
posed = m.skinned_positions(W)
body, ban = posed[0][0], posed[1][0]
A = att.accessor(att.json['meshes'][0]['primitives'][0]['attributes']['POSITION']).astype(float)
A = (np.c_[A, np.ones(len(A))] @ W[names.index('Socket_Back')].T)[:, :3]
allp = np.concatenate([body, ban, A])
lo, hi = allp.min(0) - 0.1, allp.max(0) + 0.1
S = 500
img = Image.new('RGB', (2 * S + 20, S), (235, 235, 235))
d = ImageDraw.Draw(img)


def plot(P, col, ax, ox):
    span = max(hi[ax[0]] - lo[ax[0]], hi[ax[1]] - lo[ax[1]])
    for p in P:
        x = ox + (p[ax[0]] - lo[ax[0]]) / span * (S - 10) + 5
        y = S - 5 - (p[ax[1]] - lo[ax[1]]) / span * (S - 10)
        d.point((x, y), fill=col)


for P, col in ((body, (90, 90, 90)), (A, (40, 80, 220)), (ban, (220, 40, 40))):
    plot(P, col, (2, 1), 0)              # side: world z right, y up
    plot(P, col, (0, 2), S + 20)         # top: world x right, z up
d.line([(0, S - 5 - (0 - lo[1]) / max(hi[2] - lo[2], hi[1] - lo[1]) * (S - 10)),
        (S, S - 5 - (0 - lo[1]) / max(hi[2] - lo[2], hi[1] - lo[1]) * (S - 10))], fill=(0, 160, 0))
d.text((5, 5), f'{clip} {t:.2f}s side (z right, y up; green floor)', fill=(0, 0, 0))
d.text((S + 25, 5), 'top (x right, z up)', fill=(0, 0, 0))
img.save(out)
print('PLOT', out, 'banner y', round(float(ban[:, 1].min()), 3), round(float(ban[:, 1].max()), 3),
      'body y', round(float(body[:, 1].min()), 3), round(float(body[:, 1].max()), 3))
