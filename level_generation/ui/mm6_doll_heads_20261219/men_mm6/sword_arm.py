"""The raised sword arm (rhu) and its finger layer (rhb) straight from Qwen's pose-C painting, along its own outline.

usage: python men_mm6/sword_arm.py <letter> <layer dir>
Cut on MMerge's outline the fist lost its edges and took flat bright pixels. The painted arm is moved and stretched
along its length so that fist and elbow lie where MMerge has them: own_outline.json "sword" = [frame x of the fist's
left end, canvas x for it, frame x of the elbow end, canvas x for it, frame y, canvas y for it] on C_frame.png. rhb
keeps MMerge's finger area (it is drawn over the weapon's grip), smoothed, with the painting's colours. In place.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import poses  # noqa: E402

m, folder = sys.argv[1], sys.argv[2]
row = dict(a=38, b=40, c=42, h=44, d=46, e=47, f=48, g=49)[m]
W = f'work/men_mm6/male{m}'
box = json.load(open(f'{W}/poses/poses.json'))['C']
conf = json.load(open('men_mm6/own_outline.json'))[m]
# Without "sword" the painting lies on the layers already (align.py).
fx0, cx0, fx1, cx1, fy, cy = conf.get('sword', [(56.5 - box[0]) * 3 + 32, 56.5, (143 - box[0]) * 3 + 32, 143,
                                                (240 - box[1]) * 3 + 64, 240])
rgb = np.asarray(Image.open(f'{W}/final/C_frame.png').convert('RGB')).astype(float)
mask = np.asarray(Image.open(f'{W}/poses/maskP_C.png').convert('L')) > 127
outside = ~ndimage.binary_dilation(mask, iterations=24)
weight = np.maximum(ndimage.gaussian_filter(outside * 1.0, 16), 1e-6)
backdrop = np.dstack([ndimage.gaussian_filter(rgb[..., k] * outside, 16) for k in range(3)]) / weight[..., None]
figure = np.abs(rgb - backdrop).max(2) > 20
# The backdrop seen through the bracelet is lit differently: grey pixels at the hand are no figure.
grey = (rgb.max(2) - rgb.min(2) < 26) & (rgb.mean(2) > 80)
grey[:, int(fx0 + 0.42 * (fx1 - fx0)):] = False
figure = ndimage.binary_opening(figure & ~ndimage.binary_dilation(grey), iterations=1)
if 'sword' not in conf:  # grey leather in the bracer is no backdrop
    solid = ndimage.binary_erosion(mask, iterations=4)
    solid[:, :int(fx0 + 0.42 * (fx1 - fx0))] = False
    figure |= solid
labels, n = ndimage.label(figure)
figure = labels == 1 + np.argmax(ndimage.sum(figure, labels, range(1, n + 1)))
core = ndimage.binary_erosion(figure, iterations=2 if 'sword' in conf else 4)
_, (iy, ix) = ndimage.distance_transform_edt(~core, return_indices=True)
rgb = rgb[iy, ix]
alpha = np.clip((ndimage.gaussian_filter(figure * 1.0, 1.5) - 0.5) * 3 + 0.5, 0, 1)

# Canvas pixels, 4x4 samples each.
S = 4
names, points = poses.assets(row), poses.geometry(row)
ys, xs = (np.mgrid[0:756 * S, 0:350 * S] + 0.5) / S
at = [fy + (ys - cy) * 3, fx0 + (xs - cx0) * (fx1 - fx0) / (cx1 - cx0)]
a = ndimage.map_coordinates(alpha, at, order=1)
c = [ndimage.map_coordinates(rgb[..., k], at, order=1, mode='nearest') for k in range(3)]


def small(v):
    return v.reshape(756, S, 350, S).mean((1, 3))


cover = small(a)
colour = np.dstack([small(v) for v in c])
for key in ('rhu', 'rhb'):
    old = poses.layer(names, key, f'{W}/mmerge')
    x, y = points[key][0] * 2, points[key][1] * 2
    part = (slice(y, y + old.height), slice(x, x + old.width))
    al = cover[part].copy()
    al[:, int(cx1) - 10 - x:] = np.where(al[:, int(cx1) - 10 - x:] > 0.35, 1, al[:, int(cx1) - 10 - x:])  # the elbow
    al[:max(int(cy) - y, 0), int(cx1) - 7 - x:] = 0  # a tuft of the armhole above the elbow
    al[int(cy) + 30 - y:, int(cx1) - (7 if 'sword' in conf else 9) - x:] = 0  # and a strap end below it
    if key == 'rhb':
        fingers = ndimage.binary_closing(np.pad(np.asarray(old)[..., 3] > 0, 4), iterations=2)[4:-4, 4:-4]
        al *= np.clip((ndimage.gaussian_filter(fingers * 1.0, 0.8) - 0.25) * 2, 0, 1)
    edge = [int((al[i] > 0.5).sum()) for i in (0, -1)] + [int((al[:, 0] > 0.5).sum())]
    out = np.dstack([colour[part], al * 255]).round().clip(0, 255).astype(np.uint8)
    out[out[..., 3] == 0] = 0
    Image.fromarray(out, 'RGBA').save(f'{folder}/{names[key]}.png')
    print(key, 'painted; pixels touching the top, bottom, left border:', *edge)
