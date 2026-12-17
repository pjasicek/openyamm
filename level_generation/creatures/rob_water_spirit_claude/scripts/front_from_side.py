"""Front fit from the side fit: the refitted masters share one scale and floor row per tier (L1 refit to the base
masters), and the torso IoU search on the front view is thrown off by the tail coil in front of the body. The front's
dx is the centre of the master's columns in the torso band (model y 1.0-1.5), the sign +1 (the creature's left, +X, on
the image right); an overlay of the body's front projection shows the result.
Usage: front_from_side.py <side json> <front master png> <out json> <overlay png> <body glb>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import glb_pose as gp  # noqa: E402

side, master, out, overlay, glb = sys.argv[1:6]
f = json.load(open(side))
A = np.asarray(Image.open(master).convert('RGBA'))[..., 3] > 16
H, W = A.shape
s, dy = f['scale'], f['dy']
r0, r1 = int(dy - s * 1.5), int(dy - s * 1.0)
cols = np.nonzero(A[r0:r1].any(0))[0]
dx = float((cols.min() + cols.max()) / 2)
fit = {'view': 'front', 'scale': s, 'dx': dx, 'dy': dy, 'sign': 1.0, 'axis': 'x', 'from': 'side fit',
       'map': 'px = dx + sign*scale*model[axis]; py = dy - scale*model_y'}
m = gp.Model(gp.Glb(glb))
P = np.concatenate([p['positions'] for p in m.primitives])
T = np.concatenate([p['triangles'] + sum(len(q['positions']) for q in m.primitives[:i])
                    for i, p in enumerate(m.primitives)])
img = Image.new('L', (W, H), 0)
d = ImageDraw.Draw(img)
u, v = dx + s * P[:, 0], dy - s * P[:, 1]
for t in T:
    d.polygon([(u[i], v[i]) for i in t], fill=255)
sil = np.asarray(img) > 0
band = slice(r0, r1)
fit['band_iou'] = round(float((sil[band] & A[band]).sum() / max((sil[band] | A[band]).sum(), 1)), 4)
json.dump(fit, open(out, 'w'), indent=1)
ov = np.zeros((H, W, 3), np.uint8)
ov[A] = (90, 160, 220)
ov[sil] = (230, 120, 60)
ov[A & sil] = (200, 200, 200)
Image.fromarray(ov).save(overlay)
print('FRONT FIT', fit)
