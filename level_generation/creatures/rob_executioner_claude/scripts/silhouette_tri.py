#!/usr/bin/env python3
"""Front silhouette of static GLBs (rasterised triangles, glTF y-up, front = +z towards the camera) over a master's
alpha. Registration: scale and offset from the two hands' and the two feet's lowest/outermost points would need
landmarks; here the scale is the master's sole-to-crown height over the mesh's (crown = highest point within 8 cm of
x = 0, so the horns do not count) and x is centred on the feet midpoint. Colours: master only blue, mesh only red, both
grey. Prints per-band edge gaps (master beyond mesh, cm; + = master wider) for the arm outer edges and leg outer edges.
Args: <out png> <master png> <glb> [<glb> ...]"""
import sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, __import__('os').path.dirname(__file__))
import glb_mesh
OUT, MASTER = sys.argv[1], sys.argv[2]
Vs, Fs, off = [], [], 0
for g in sys.argv[3:]:
    V, F = glb_mesh.load(g); Vs.append(V); Fs.append(F + off); off += len(V)
V, F = np.concatenate(Vs), np.concatenate(Fs)
X, Z = V[:, 0], V[:, 1]                      # front view: x right, y up
A = np.asarray(Image.open(MASTER).convert('RGBA'))[..., 3] > 128
ys, xs = np.nonzero(A); bot = ys.max()
# master crown: highest alpha row within the head's central column band
cols = np.nonzero(A[:, int(0.5 * (xs.min() + xs.max()))])[0]
crown_px = cols.min()
z0 = Z.min(); crown = Z[np.abs(X) < 0.08].max()
k = (bot - crown_px) / (crown - z0)
feet = V[Z < z0 + 0.05]; xmid = 0.5 * (feet[:, 0].min() + feet[:, 0].max())
af = np.nonzero(A[bot - 5])[0]; cx = 0.5 * (af.min() + af.max())
im = Image.new('1', (A.shape[1], A.shape[0]), 0); d = ImageDraw.Draw(im)
for f in F:
    d.polygon([(float(cx + (X[i] - xmid) * k), float(bot - (Z[i] - z0) * k)) for i in f], fill=1)
M = np.asarray(im).astype(bool)
img = np.full(A.shape + (3,), 255, np.uint8)
img[A & ~M] = (60, 110, 230); img[M & ~A] = (230, 60, 60); img[A & M] = (150, 150, 150)
Image.fromarray(img).crop((max(xs.min() - 30, 0), max(ys.min() - 30, 0), xs.max() + 30, bot + 20)).save(OUT)
print(f'px/unit {k:.0f}; IoU {(A & M).sum() / (A | M).sum():.3f}; master-only {int((A & ~M).sum())} px, mesh-only {int((M & ~A).sum())} px')


def band(zlo, zhi, outer=True):
    g = []
    for z in np.arange(zlo, zhi, 0.01):
        row = int(round(bot - (z - z0) * k))
        a = np.nonzero(A[row])[0]; m = np.nonzero(M[row])[0]
        if len(a) and len(m):
            g.append(((m.min() - a.min()) + (a.max() - m.max())) / 2 / k * 100)
    return np.median(g) if g else float('nan')


H = crown - z0
for name, lo, hi in (('upper arm (outer edge)', 0.62, 0.72), ('forearm (outer edge)', 0.48, 0.58),
                     ('thigh (outer edge)', 0.30, 0.40), ('calf (outer edge)', 0.10, 0.22)):
    print(f'{name:24s} {band(z0 + lo * H, z0 + hi * H):+.1f} cm')
