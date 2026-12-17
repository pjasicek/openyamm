"""Cleans the bald scalp in a tier's base colour (texture space): Meshy drew thin contour lines on the skull (left
over from the masters' hair/crescent edges) and a hard line where the white face paint meets the scalp skin
(the masters fade it). Texels are located in 3D by rasterising LOD0's triangles (bind pose) into the texture; on
scalp texels the colour becomes a 7 px median (thin lines out) blended back with the original by a 3D weight, and in
a band above the face paint's top edge a wider Gaussian softens the edge into a fade. Face, ears, neck and the rest
of the body are untouched. Writes the image in place unless --out is given; run gutter_fill.py after it.
Usage: scalp_clean.py <glb> <basecolor.png> [--out out.png] [--debug mask.png]"""
import argparse, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb

ap = argparse.ArgumentParser()
ap.add_argument('glb'); ap.add_argument('image')
ap.add_argument('--out'); ap.add_argument('--debug')
o = ap.parse_args()
G = Glb(o.glb)
node = next(n for n in G.doc['nodes'] if 'mesh' in n and 'skin' in n)
prim = G.doc['meshes'][node['mesh']]['primitives'][0]
P = G.accessor(prim['attributes']['POSITION']).astype(np.float64)
UV = G.accessor(prim['attributes']['TEXCOORD_0']).astype(np.float64)
F = G.accessor(prim['indices']).astype(np.int64).reshape(-1, 3)
img = np.asarray(Image.open(o.image).convert('RGB')).astype(np.float32)
H, W = img.shape[:2]
# glTF (x, y up, z forward) -> the authoring frame (x, -z, y) used by make_bald.py's ellipsoid
B = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
C = np.array([0.006, -0.080, 1.452]); R = np.array([0.076, 0.092, 0.112])
rr = np.sqrt((((B - C) / R) ** 2).sum(1))
x, y, z = B[:, 0], B[:, 1], B[:, 2]
front = y < C[1] - 0.045
face = front & (z < 1.508)
ears = (np.abs(x - C[0]) > 0.062) & (z < 1.495) & (y > -0.115) & (y < -0.02)
head = (rr > 0.75) & (rr < 1.3) & (z > 1.40)
w_scalp = (head & ~face & ~ears).astype(np.float64)
# band above the face paint's top edge (front of the head, z 1.500-1.545): the fade zone
band = head & front & (z > 1.495) & (z < 1.545)
w_band = np.where(band, 1.0 - np.abs(z - 1.52) / 0.025, 0.0).clip(0, 1)
# rasterise per-vertex weights into texture space
ws = np.zeros((H, W), np.float32); wb = np.zeros((H, W), np.float32); cov = np.zeros((H, W), bool)
tuv = UV[F] * [W, H]
for t in np.nonzero(w_scalp[F].max(1) + w_band[F].max(1) > 0)[0]:
    a, b, c = tuv[t]
    x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int)
    x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
    if x1 < x0 or y1 < y0:
        continue
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    v0, v1 = b - a, c - a
    den = v0[0] * v1[1] - v1[0] * v0[1]
    if abs(den) < 1e-12:
        continue
    px, py = gx - a[0], gy - a[1]
    l1 = (px * v1[1] - v1[0] * py) / den
    l2 = (v0[0] * py - px * v0[1]) / den
    l0 = 1 - l1 - l2
    inside = (l0 >= -0.02) & (l1 >= -0.02) & (l2 >= -0.02)
    if not inside.any():
        continue
    iy, ix = np.nonzero(inside)
    lam = np.stack([l0[inside], l1[inside], l2[inside]], 1)
    ws[y0 + iy, x0 + ix] = np.maximum(ws[y0 + iy, x0 + ix], lam @ w_scalp[F[t]])
    wb[y0 + iy, x0 + ix] = np.maximum(wb[y0 + iy, x0 + ix], lam @ w_band[F[t]])
    cov[y0 + iy, x0 + ix] = True
ws = ndimage.gaussian_filter(ws, 2.0); wb = ndimage.gaussian_filter(wb, 3.0)
med = np.stack([ndimage.median_filter(img[..., k], size=7) for k in range(3)], -1)
med = np.stack([ndimage.gaussian_filter(med[..., k], 1.2) for k in range(3)], -1)
soft = np.stack([ndimage.gaussian_filter(img[..., k], 7.0) for k in range(3)], -1)
out = img * (1 - ws[..., None]) + med * ws[..., None]
out = out * (1 - wb[..., None]) + soft * wb[..., None]
Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(o.out or o.image)
if o.debug:
    dbg = np.zeros((H, W, 3), np.uint8); dbg[..., 0] = (ws * 255).astype(np.uint8); dbg[..., 1] = (wb * 255).astype(np.uint8)
    dbg[..., 2] = cov * 80
    Image.fromarray(dbg).save(o.debug)
print('SCALP', o.out or o.image, 'scalp texels', int((ws > 0.5).sum()), 'band texels', int((wb > 0.5).sum()),
      'vertices scalp', int(w_scalp.sum()), 'band', int((w_band > 0).sum()))
