"""Flat silhouettes of a static GLB (front, left, back, right; glTF +z is the front, +y up), triangles filled by
depth-shaded grey, side by side. Args: <glb> <out png> [px]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); PX = int(sys.argv[3]) if len(sys.argv) > 3 else 400
P = np.concatenate([p['positions'] for p in m.primitives]); off = 0; T = []
for p in m.primitives:
    T.append(p['triangles'] + off); off += len(p['positions'])
T = np.concatenate(T)
lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; s = (hi - lo).max() * 1.05
views = {'front': (0, 1, 2, 1), 'left': (2, 1, 0, 1), 'back': (0, 1, 2, -1), 'right': (2, 1, 0, -1)}
out = Image.new('RGB', (PX * 4, PX), (0, 0, 0))
for k, (name, (a, b, d, sg)) in enumerate(views.items()):
    im = Image.new('RGB', (PX, PX)); dr = ImageDraw.Draw(im)
    x = (P[:, a] - c[a]) * (sg if name in ('front', 'back') else -sg) * (-1 if name == 'back' else 1)
    if name in ('left', 'right'):
        x = (P[:, a] - c[a]) * (-1 if name == 'left' else 1)
    if name == 'back':
        x = -(P[:, a] - c[a])
    y = -(P[:, b] - c[b]); z = (P[:, d] - c[d]) * sg * (1 if name in ('front', 'right') else -1)
    q = np.stack([x / s * PX + PX / 2, y / s * PX + PX / 2], 1)
    for t in T[np.argsort(z[T].mean(1))]:
        g = int(60 + 160 * (z[t].mean() / s + 0.5)); dr.polygon([tuple(q[i]) for i in t], fill=(g, g, g))
    out.paste(im, (k * PX, 0))
out.save(sys.argv[2]); print('SIL', sys.argv[2])
