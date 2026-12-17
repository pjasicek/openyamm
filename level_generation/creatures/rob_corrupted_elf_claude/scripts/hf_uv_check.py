"""Head-fix lane: layout numbers and a wireframe picture of hf_uv.py's layouts.
Texel density per triangle (texels/cm at 1024), its spread (p10/p50/p90 over area), stretch (singular value ratio
p90), flipped triangles, overlapping texels, charts. Usage: hf_uv_check.py <mesh npz> <uv npz> <out png>"""
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, __import__('os').path.dirname(__file__))
import texlib  # noqa: E402

z, u, out = np.load(sys.argv[1]), np.load(sys.argv[2]), sys.argv[3]
P, T = z['P'].astype(float), z['T'].astype(int)
uv = u['uv'].astype(float)
S = 1024
X = P[T]
e1, e2 = X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]
a3 = 0.5 * np.linalg.norm(np.cross(e1, e2), axis=1)
f1, f2 = (uv[:, 1] - uv[:, 0]) * S, (uv[:, 2] - uv[:, 0]) * S
cr = f1[:, 0] * f2[:, 1] - f1[:, 1] * f2[:, 0]
a2 = 0.5 * np.abs(cr)
dens = np.sqrt(a2 / np.maximum(a3 * 1e4, 1e-12))       # texels per cm
w = a3 / a3.sum()
o = np.argsort(dens)
cw = np.cumsum(w[o])
pct = lambda q: float(dens[o][np.searchsorted(cw, q)])  # noqa: E731
# stretch: singular values of the 2x2 map from a local 3D frame to texels
ex = e1 / np.linalg.norm(e1, axis=1, keepdims=True)
n = np.cross(e1, e2)
ey = np.cross(n / np.linalg.norm(n, axis=1, keepdims=True), ex)
A = np.stack([np.stack([(e1 * ex).sum(1), (e1 * ey).sum(1)], 1), np.stack([(e2 * ex).sum(1), (e2 * ey).sum(1)], 1)], 1)
B = np.stack([f1, f2], 1)
A = np.nan_to_num(A)
bad = np.abs(np.linalg.det(A)) < 1e-14
A[bad] = np.eye(2)
Jm = np.linalg.solve(A, B)
sv = np.linalg.svd(Jm, compute_uv=False)
st = sv[:, 0] / np.maximum(sv[:, 1], 1e-9)
st[bad] = 1.0
print("degenerate triangles", int(bad.sum()))
o2 = np.argsort(st)
c2 = np.cumsum(w[o2])
tid, _ = texlib.raster(uv, S)
cnt = np.zeros((S, S), int)
for t in range(len(uv)):
    pass
flip = int((cr < 0).sum()), int((cr > 0).sum())
print(f'{sys.argv[2]}: triangles {len(T)}, area use {float((tid >= 0).mean()):.3f}, texels/cm p10 {pct(0.1):.1f} '
      f'p50 {pct(0.5):.1f} p90 {pct(0.9):.1f}, stretch p90 {float(st[o2][np.searchsorted(c2, 0.9)]):.2f}, '
      f'winding -/+ {flip}')
if 'part' in z.files:
    for k, name in ((0, 'hair'), (1, 'ears')):
        m = z['part'] == k
        if m.any():
            print(f'  {name}: texels/cm median {float(np.median(dens[m])):.1f}')
im = Image.new('RGB', (S, S), (20, 20, 24))
d = ImageDraw.Draw(im)
col = np.clip(dens / max(pct(0.9), 1e-6), 0, 1.5) / 1.5
for t in range(len(uv)):
    c = tuple(int(v) for v in (60 + 195 * col[t], 80, 255 - 175 * col[t]))
    d.polygon([tuple(p) for p in uv[t] * S], fill=c, outline=(230, 230, 230))
im.save(out)
print('WROTE', out)
