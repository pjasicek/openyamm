"""T2R goatee split diagnostic: orthographic z-buffer render of the LOD0 chin with the goatee removed, from a view
direction (glTF axes, towards the camera), front faces shaded (head blue, cap green), back faces magenta, every
face's id written to an npy so dark spots can be traced to faces.
Usage: t2r_chin_diag.py <glb> <meta npz> <out png> <dx> <dy> <dz> [--span 0.08] [--center x y z]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
meta = np.load(sys.argv[2])
out = sys.argv[3]
d = np.array([float(x) for x in sys.argv[4:7]])
d /= np.linalg.norm(d)
span = float(sys.argv[sys.argv.index('--span') + 1]) if '--span' in sys.argv else 0.08
pr = g.doc['meshes'][0]['primitives'][0]
pos = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
tri = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
G = set(meta['lod0_G'].tolist())
c0 = int(meta['lod0_cap_face_start'])
mid = pos[tri[c0:]].reshape(-1, 3).mean(0)
if '--center' in sys.argv:
    i = sys.argv.index('--center')
    mid = np.array([float(x) for x in sys.argv[i + 1:i + 4]])
up = np.array([0.0, 1.0, 0.0])
right = np.cross(up, d)
right /= np.linalg.norm(right)
up2 = np.cross(d, right)
q = np.stack([(pos - mid) @ right, (pos - mid) @ up2, (pos - mid) @ d], 1)
PX = 600
sx = (q[:, 0] / (2 * span) + 0.5) * PX
sy = (0.5 - q[:, 1] / (2 * span)) * PX
depth = np.full((PX, PX), -np.inf)
who = np.full((PX, PX), -1)
img = np.full((PX, PX, 3), 60, np.uint8)
cen = pos[tri].mean(1)
sel = [t for t in np.nonzero(np.linalg.norm(cen - mid, axis=1) < 0.25)[0] if t not in G]
light = np.array([0.3, 0.6, 0.75])
light /= np.linalg.norm(light)
for t in sel:
    a, b, c = tri[t]
    xs, ys = np.array([sx[a], sx[b], sx[c]]), np.array([sy[a], sy[b], sy[c]])
    x0, x1 = max(int(xs.min()), 0), min(int(xs.max()) + 1, PX - 1)
    y0, y1 = max(int(ys.min()), 0), min(int(ys.max()) + 1, PX - 1)
    if x1 < x0 or y1 < y0:
        continue
    X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
    if abs(den) < 1e-12:
        continue
    l0 = ((ys[1] - ys[2]) * (X - xs[2]) + (xs[2] - xs[1]) * (Y - ys[2])) / den
    l1 = ((ys[2] - ys[0]) * (X - xs[2]) + (xs[0] - xs[2]) * (Y - ys[2])) / den
    l2 = 1 - l0 - l1
    inside = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
    zz = l0 * q[a, 2] + l1 * q[b, 2] + l2 * q[c, 2]
    sub = depth[y0:y1 + 1, x0:x1 + 1]
    m = inside & (zz > sub)
    sub[m] = zz[m]
    who[y0:y1 + 1, x0:x1 + 1][m] = t
fn = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-15)
vis = who >= 0
t = who[vis]
front = fn[t] @ d > 0
shade = np.clip(0.3 + 0.7 * np.abs(fn[t] @ light), 0, 1)
col = np.where((t >= c0)[:, None], np.array([90, 200, 110]), np.array([110, 140, 200])) * shade[:, None]
col[~front] = (230, 40, 230)
img[vis] = col.astype(np.uint8)
Image.fromarray(img).save(out)
np.save(out.replace('.png', '_ids.npy'), who)
back = np.unique(t[~front])
print('visible faces', len(np.unique(t)), 'back faces seen', len(back), 'of them cap', int((back >= c0).sum()))
for f in back[:30]:
    print('  back face', int(f), 'cap' if f >= c0 else 'head', 'px', int((t == f).sum()), 'centre', cen[f].round(4))
