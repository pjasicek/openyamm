"""Where are the orange/pink flecks left on the lower legs of a fixed paint? Texels with hue 0-40, saturation > 0.5,
value > 0.55 under 0.7 m (bind pose): counts by height band, dominant joint and side. Usage: fleck_probe.py <4K png>"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
img = Image.open(sys.argv[1]).convert('RGB')
hsv = np.asarray(img.convert('HSV'), np.float32) / 255
S = hsv.shape[0]
r = np.load(HERE / 'work' / f'raster{S}.npz')
tri, bary = r['tri_id'], r['bary']
lay = np.load(HERE / 'work' / 'uv_rob1.npz')
d0 = np.load(HERE / 'work' / 'lod0_before.npz')
jn = [str(x) for x in d0['joint_names']]
wsum = np.zeros((len(d0['tri']), len(jn)))
for c in range(3):
    v = d0['tri'][:, c]
    for k in range(4):
        np.add.at(wsum, (np.arange(len(v)), d0['joints'][v, k]), d0['weights'][v, k])
dom = np.array([jn[j] for j in wsum.argmax(1)])
cov = tri >= 0
H, Sa, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
sel = cov & ((H <= 45) | (H >= 330)) & (Sa > 0.45) & (V > 0.4)
ys, xs = np.nonzero(sel)
P = (lay['xyz'][tri[ys, xs]] * bary[ys, xs][:, :, None]).sum(1)
low = P[:, 1] < 0.7
print('texels', int(low.sum()))
print('height bands', Counter((np.round(P[low, 1] / 0.05) * 0.05).round(2).tolist()).most_common(12))
print('joints', Counter(dom[tri[ys, xs]][low].tolist()).most_common(8))
print('z sign (back < 0 if facing +z)', Counter(np.sign(P[low, 2]).tolist()))
lo = low & (P[:, 1] > 0.15) & (P[:, 1] < 0.45)
ys2, xs2 = ys[lo], xs[lo]
print('calf texels', int(lo.sum()), 'joints', Counter(dom[tri[ys2, xs2]].tolist()).most_common(6))
h, sa, v = H[ys2, xs2], Sa[ys2, xs2], V[ys2, xs2]
leather = (h >= 8) & (h <= 45) & (v <= 0.6)
print('leather-classed', int(leather.sum()), 'hue pct', np.percentile(h, [10, 50, 90]).round(0),
      'sat pct', np.percentile(sa, [10, 50, 90]).round(2), 'val pct', np.percentile(v, [10, 50, 90]).round(2))
print('height bands', Counter((np.round(P[lo, 1] / 0.02) * 0.02).round(2).tolist()).most_common(14))
