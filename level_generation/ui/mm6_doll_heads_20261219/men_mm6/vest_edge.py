"""The body's edge that only shows once the sword arm is raised: python men_mm6/vest_edge.py <letter> <layer dir>

In pose A the hanging arm covers a strip a few px wide there, so pose A's painting has skin in it, not cloth. The strip
takes the cloth edge of the pose-C painting (final/C_frame.png), eased into pose A's cloth further in. own_outline.json
"vest" = [frame x of the painted cloth edge, canvas x where the body ends, canvas rows y0, y1]. In place.

Without "vest" and "edge" (paintings laid onto the layers by align.py) the edge is the one painted in pose C, read off
row by row over the canvas rows "side", straight across the rows where the raised arm covers it. build.sh draws it a
second time at the end (--again): elbow_seam.py and underlap.py put single skin pixels of the arm back beside it.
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
conf = json.load(open('men_mm6/own_outline.json'))[m]
if '--again' in sys.argv and 'vest' in conf:
    sys.exit()
names, points = poses.assets(row), poses.geometry(row)
path = f"{folder}/{names['bod']}.png"
body = np.asarray(Image.open(path).convert('RGBA')).astype(float)
box = json.load(open(f'{W}/poses/poses.json'))['C']
rgb = np.asarray(Image.open(f'{W}/final/C_frame.png').convert('RGB')).astype(float)
rgb = np.dstack([ndimage.uniform_filter(rgb[..., k], 3) for k in range(3)])
bx, by = points['bod'][0] * 2, points['bod'][1] * 2
h, w = body.shape[:2]
yy, xx = np.mgrid[0:h, 0:w]
cx_, cy_ = xx + bx, yy + by
if 'vest' in conf:
    fx, cx, y0, y1 = conf['vest']
    ly, lx = conf['edge']
    limit = np.interp(np.arange(h) + by, ly, lx)
    limit = ndimage.gaussian_filter1d(limit, 2, mode='nearest')[:, None]
else:
    mask = np.asarray(Image.open(f'{W}/poses/maskP_C.png').convert('L')) > 127
    outside = ~ndimage.binary_dilation(mask, iterations=22)
    weight = np.maximum(ndimage.gaussian_filter(outside * 1.0, 16), 1e-6)
    backdrop = np.dstack([ndimage.gaussian_filter(rgb[..., k] * outside, 16) for k in range(3)]) / weight[..., None]
    figure = ndimage.binary_opening(np.abs(rgb - backdrop).max(2) > 20, iterations=2)
    y0, y1 = conf.get('side', [216, 330])
    arm = conf.get('arm', [232, 288])  # the raised arm with its bracer
    ly, lx = [], []
    for y in range(y0, y1 + 1):
        if arm[0] <= y <= arm[1]:
            continue
        r = (y - box[1]) * 3 + 64 + 1
        x = (np.nonzero(figure[r - 1:r + 2, 200:400].all(0))[0][0] + 200 - 32) / 3 + box[0]
        if abs(x - 138) < 14:
            ly.append(y)
            lx.append(x)
    limit = np.interp(np.arange(h) + by, ly, ndimage.median_filter(lx, 7, mode='nearest'))
    limit = ndimage.gaussian_filter1d(limit, 4, mode='nearest')
    # MMerge's hanging arm layer ends at canvas x 141: a body narrower than that leaves a slit beside the arm.
    limit = np.minimum(limit, 141 + np.maximum(np.arange(h) + by - 304, 0) / 4)[:, None]
    print('edge of the body, canvas x:', [round(float(v), 1) for v in limit[y0 - by:y1 - by:16, 0]])
    cx, fx = limit, (limit - box[0]) * 3 + 32
    # The lit backdrop in the notch between bracer and shirt left pale pixels: colours only from inside the figure.
    core = ndimage.binary_erosion(figure, iterations=4)
    _, (iy, ix) = ndimage.distance_transform_edt(~core, return_indices=True)
    rgb = rgb[iy, ix]
    ly = [y0, y1]
at = [(cy_ - box[1]) * 3 + 64 + 1, np.maximum((cx_ - cx) * 3 + fx, fx + 2)]
strip = np.dstack([ndimage.map_coordinates(rgb[..., k], at, order=1) for k in range(3)])
if 'vest' in conf:
    weight = np.clip((cx + 11 - cx_) / 4, 0, 1) * (cy_ >= y0) * (cy_ < y1)
    weight *= np.clip((cy_ - y0 + 1) / 3, 0, 1) * np.clip((y1 - cy_) / 3, 0, 1)
else:
    # Only as wide as the arm covers (to canvas x 142), in the tone of pose A's cloth beside it: the two paintings are
    # lit differently, a wide strip cut malec's white stripe off and stood as a dark block on maleg's cuirass.
    weight = np.clip((np.maximum(cx + 6, 145.5) - cx_) / 3.5, 0, 1)
    weight = weight * np.clip((cy_ - y0) / 8, 0, 1) * np.clip((y1 - cy_) / 8, 0, 1)
    beside = (cx_ >= 145) & (cx_ < 151)
    tone = [ndimage.gaussian_filter1d((v[..., :3] * beside[..., None]).sum(1), 6, axis=0) for v in (body, strip)]
    gain = np.clip(tone[0].sum(1) / np.maximum(tone[1].sum(1), 1), 0.6, 1.6)[:, None]
    gain = np.clip(tone[0] / np.maximum(tone[1], 1), 0.93 * gain, 1.07 * gain)  # the brightness, hardly the hue
    strip = np.clip(strip * gain[:, None], 0, 255)
body[..., :3] = body[..., :3] * (1 - weight[..., None]) + strip * weight[..., None]
# The outline there is MMerge's hanging arm in pixel steps: a drawn line instead, from the shoulder to the hip
# ("edge": canvas y, x of its points), anti-aliased by its fraction of a pixel.
rows = (cy_ >= ly[0]) & (cy_ <= ly[-1])
near = rows & (cx_ < limit + 8)
line = 255 * np.clip(cx_ + 1 - limit, 0, 1)
ease = np.ones(body.shape[:2]) if 'vest' in conf else np.clip(np.minimum(cy_ - y0, y1 - cy_) / 8, 0, 1)
body[..., 3] = np.where(near, body[..., 3] * (1 - ease) + line * ease, body[..., 3])
Image.fromarray(body.round().clip(0, 255).astype(np.uint8), 'RGBA').save(path)
print('vest edge from pose C')
