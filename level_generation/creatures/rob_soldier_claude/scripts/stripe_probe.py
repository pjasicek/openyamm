"""Where are the trouser stripes in the 4K paint? Orange-yellow texels (hue 18-50, sat > 0.5, value > 0.45) on the legs
(bind-pose y 0.30-0.80) per layout chart: count, UV box. Writes review/paint_c/stripes_<chart>.png crops of the 4K
paint (stripe texels outlined in cyan) for the charts that hold stripes. Usage: stripe_probe.py <4K base colour png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import texlib  # noqa: E402

lay = np.load(HERE / 'work' / 'uv_rob1.npz')
img = Image.open(sys.argv[1]).convert('RGB')
S = img.width
cache = HERE / 'work' / f'raster{S}.npz'
if not cache.exists():
    tri_id, bary = texlib.raster(lay['uv'], S)
    np.savez_compressed(cache, tri_id=tri_id, bary=bary)
r = np.load(cache)
tri_id, bary = r['tri_id'], r['bary']
cov = tri_id >= 0
P = np.zeros(cov.shape + (3,), np.float32)
P[cov] = (lay['xyz'][tri_id[cov]] * bary[cov][:, :, None]).sum(1)
chart_of_tri = lay['chart'] if 'chart' in lay.files else None
print('layout keys', lay.files)
hsv = np.asarray(img.convert('HSV'), np.float32)
H, Sa, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
stripe = cov & (H >= 18) & (H <= 50) & (Sa > 0.5) & (V > 0.45) & (P[..., 1] > 0.30) & (P[..., 1] < 0.80)
lab, n = ndimage.label(cov)
arr = np.asarray(img).copy()
out = HERE / 'review' / 'paint_c'
for c in range(1, n + 1):
    s = stripe & (lab == c)
    if s.sum() < 2000:
        continue
    ys, xs = np.nonzero(lab == c)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    print(f'island {c}: stripe texels {s.sum()}, island box {box}, y {P[lab == c][:, 1].min():.2f}-{P[lab == c][:, 1].max():.2f}')
    crop = arr[box[1]:box[3], box[0]:box[2]].copy()
    edge = s[box[1]:box[3], box[0]:box[2]] & ~ndimage.binary_erosion(s[box[1]:box[3], box[0]:box[2]])
    crop[edge] = (0, 255, 255)
    Image.fromarray(crop).save(out / f'stripes_{c}.png')
