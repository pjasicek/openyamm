"""Three paint fixes on the Fallen Angel's base colour (coordinator 2026-12-11, after Maestro's xm1001):
1. the chest shield's field black -> Maestro's royal blue, the griffin stays white (the dark texels connected to the
   shield chart's field, on the chest front), shading kept as a luma ratio;
2. the dark blue/black patches on the shoulder straps beside the neck -> the white robe (dark texels on the upper chest
   and shoulder front outside the shield), shading kept;
3. the forehead's centre line (the paint's hair parting) -> the skin either side of it (texels on the forehead centre
   darker than their neighbours at +-2.5 cm, replaced by those neighbours' mean, found by 3D position).
Regions come from the rest-pose position of every texel (posmap.py). Writes the fixed map and an overlay of what
changed. Usage: paint_fix.py <basecolor png> <posmap npz> <out png> <overlay png>"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

src, posf, out, overlay = sys.argv[1:5]
img = np.asarray(Image.open(src).convert('RGB'), np.float32) / 255
pos = np.load(posf)['pos']
ok = np.isfinite(pos[..., 0])
X, Y, Z = (np.where(ok, pos[..., i], 0) for i in range(3))
luma = img @ np.array([0.299, 0.587, 0.114], np.float32)
res = img.copy()
changed = np.zeros(luma.shape, np.uint8)

# 1. shield field: dark texels on the chest front, in the component(s) around the griffin
chest = ok & (Z > 0.09) & (Y > 1.10) & (Y < 1.46) & (np.abs(X + 0.02) < 0.20)
dark = chest & (luma < 0.16)
lab, n = ndimage.label(dark)
sizes = ndimage.sum(dark, lab, range(1, n + 1))
field = np.isin(lab, 1 + np.nonzero(sizes > 4000)[0])
field = ndimage.binary_dilation(field, iterations=2) & chest & (luma < 0.30)
blue = np.array([40, 42, 158], np.float32) / 255
ref = float(np.median(luma[field])) if field.any() else 0.03
k = np.clip(luma[field] / max(ref, 1e-3), 0.65, 1.5)
res[field] = blue[None] * k[:, None]
changed[field] = 1

# 2. strap patches: dark texels on the upper front (collar bones to shoulder tops) outside the shield field
robe_px = ok & (Z > 0.0) & (Y > 1.15) & (Y < 1.40) & (luma > 0.72)
white = np.median(img[robe_px], 0) if robe_px.any() else np.array([0.88, 0.88, 0.88], np.float32)
not_neck = ~((np.abs(X) < 0.10) & (Y > 1.43))
strap = (ok & ~field & not_neck & (Y > 1.24) & (Y < 1.52) & (Z > 0.03) & (np.abs(X) > 0.03) & (np.abs(X) < 0.26)
         & (luma < 0.32))
strap = (ndimage.binary_dilation(strap, iterations=3) & ok & ~field & not_neck & (Y > 1.22) & (Y < 1.53) & (Z > 0.02)
         & (np.abs(X) < 0.27) & (luma < 0.6))
# feathered: the edge texels blend into what was there, so the patch leaves no hard rim
alpha = ndimage.gaussian_filter(strap.astype(np.float32), 1.5)
alpha = np.where(ok & ~field, np.clip(alpha * 1.6, 0, 1), 0)
alpha[strap] = 1
res = res * (1 - alpha[..., None]) + white[None, None] * alpha[..., None]
changed[alpha > 0.5] = 2

# 3. forehead centre line (the paint's hair parting), on the forehead skin and up through the hair
fore = ok & (Y > 1.60) & (Y < 1.80) & (Z > -0.10) & (np.abs(X) < 0.014)
ring = ok & (Y > 1.58) & (Y < 1.80) & (Z > -0.12) & (np.abs(X) > 0.02) & (np.abs(X) < 0.045)
rp = np.stack([X[ring], Y[ring], Z[ring]], 1)
tree = cKDTree(rp)
fy, fx = np.nonzero(fore)
for side in (-1, 1):
    q = np.stack([np.full(len(fx), 0.028 * side), Y[fy, fx], Z[fy, fx]], 1)
    _, j = tree.query(q, k=4)
    col = img[ring][j].mean(1)
    if side == -1:
        acc = col
    else:
        acc = (acc + col) / 2
cur = img[fy, fx]
W = np.array([0.299, 0.587, 0.114], np.float32)
skin = (acc[:, 0] > acc[:, 1] + 0.06) & (acc[:, 0] > 0.35)   # both sides skin: the line is darker than them
# both sides hair: the parting is lighter than them. Only above the brows (rest y 1.645, brow_probe.py): at the brow
# line (y 1.60-1.61) both sides are the dark brows, and darkening the skin between them drew a unibrow (rob_fix_fa,
# 2026-12-12)
hair = (acc @ W < 0.2) & (Y[fy, fx] > 1.645)
fix = (skin & (cur @ W < acc @ W - 0.03)) | (hair & (cur @ W > acc @ W + 0.04))
res[fy[fix], fx[fix]] = acc[fix]
changed[fy[fix], fx[fix]] = 3
Image.fromarray((np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out)
ov = (img * 0.4 * 255).astype(np.uint8)
ov[changed == 1] = (60, 80, 255)
ov[changed == 2] = (255, 220, 60)
ov[changed == 3] = (255, 60, 60)
Image.fromarray(ov).save(overlay)
print('PAINT FIX shield', int((changed == 1).sum()), 'strap', int((changed == 2).sum()), 'forehead',
      int((changed == 3).sum()), 'white', (white * 255).round(), 'ref luma', round(ref, 3))
