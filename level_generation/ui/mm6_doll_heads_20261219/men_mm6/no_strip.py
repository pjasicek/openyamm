"""Takes maleb's vest out of the other men's arms: python men_mm6/no_strip.py <letter>

MMerge cut every man's sword arm (rhd, rhu) out of maleb's doll: malea, malec, maled and maleh keep a grey-violet strip
of his vest at the inner edge, which Qwen painted as a leather strap. In Qwen's inputs (test_q/in_A.png, in_C.png) the
strip becomes what lies behind it: the man's own shirt, else his arm, below the raised arm the backdrop.
The unchanged inputs stay as in_<pose>.strip.png.
"""
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import poses  # noqa: E402

m = sys.argv[1]
row = dict(a=38, b=40, c=42, h=44, d=46, e=47, f=48, g=49)[m]
W = f'work/men_mm6/male{m}'
names, points = poses.assets(row), poses.geometry(row)


def canvas(key):
    return np.asarray(poses.placed(poses.layer(names, key, f'{W}/mmerge'), points[key], (350, 756))).astype(float)


body = canvas('bod')
for pose, key in (('A', 'rhd'), ('C', 'rhu')):
    arm = canvas(key)
    r, g, b, al = (arm[..., k] for k in range(4))
    right = points[key][0] * 2 + poses.layer(names, key, f'{W}/mmerge').width
    xx = np.arange(350)[None, :]
    dull = (al > 0) & (r < 85) & (g > 0.6 * r) & (b > 0.62 * r) & (r > 18) & (xx > right - 12)
    labels, n = ndimage.label(dull)
    strip = np.isin(labels, np.unique(labels[:, right - 2:right])[1:])
    skin = (al > 200) & ~strip & (r > 1.3 * g)
    _, (iy, ix) = ndimage.distance_transform_edt(~skin, return_indices=True)
    fill = arm[iy, ix, :3]
    if pose == 'C':
        low = np.arange(756)[:, None] > np.nonzero(skin.any(1))[0].max()
        fill = np.where(low[..., None], 128.0, fill)
    cover = body[..., 3:] / 255
    new = body[..., :3] * cover + fill * (1 - cover)
    old = arm[..., :3] * al[..., None] / 255 + new * (1 - al[..., None] / 255)
    change = np.where(strip[..., None], new - old, 0)
    x0, y0, x1, y1 = json.load(open(f'{W}/poses/poses.json'))[pose]
    path = f'{W}/test_q/in_{pose}.png'
    keep = path.replace('.png', '.strip.png')
    if not os.path.exists(keep):
        shutil.copy(path, keep)
    image = np.asarray(Image.open(keep).convert('RGB')).astype(float)
    big = np.zeros(image.shape)
    part = change[y0:y1, x0:x1].repeat(3, 0).repeat(3, 1)
    big[64:64 + part.shape[0], 32:32 + part.shape[1]] = part
    big = ndimage.gaussian_filter(big, (2.5, 2.5, 0))
    Image.fromarray((image + big).round().clip(0, 255).astype(np.uint8)).save(path)
    print(f'male{m} pose {pose}: {int(strip.sum())} px of the strip replaced')
