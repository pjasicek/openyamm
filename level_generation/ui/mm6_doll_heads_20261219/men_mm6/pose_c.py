"""Poses B and C of a man: the pose-C painting (final/C2_s<seed>.png, from men_mm6/flat_backdrop.py) bent onto the pose-C
mask, as RGBA paintings for poses.py cut. Only maleb is built this way.

usage: python men_mm6/pose_c.py <letter> <seed>
fit_warp keeps the face, the raised forearm with its fist, the left hand and the feet rigid
(work/men_mm6/parts_rigid_c.json). The alpha is the mask cut to the painting's own silhouette, and in the forearm's
and the hand's ellipses the painting's silhouette alone (poses.py cut never lets
a layer grow past its original alpha). Pose B differs only in the left hand, which is pose A's layer, so
qwen_poseB.png is the same painting (the boxes of B and C must be equal). Only the arms and the body that pose A's
hanging arm hides are taken from it.
"""
import json
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

from gaps import finger_gaps

m, seed = sys.argv[1], sys.argv[2]
W = f'work/men_mm6/male{m}'
F = f'{W}/final'
boxes = json.load(open(f'{W}/poses/poses.json'))
assert boxes['B'] == boxes['C'], 'poses B and C need the same box'
parts = json.load(open('work/men_mm6/parts_rigid_c.json'))[m]
rigid = []
for e in parts:
    rigid += ['--rigid', ','.join(map(str, e))]
fit, free = f'{F}/fitC_s{seed}.png', f'{F}/freeC_s{seed}.png'
if not (os.path.exists(fit) and os.path.exists(free)):  # the fit only depends on the painting and the mask
    subprocess.run([sys.executable, 'fit_warp.py', f'{F}/C2_s{seed}.png', f'{W}/poses/maskP_C.png', fit, '--grey',
                    '--no-shadow', *rigid, '--free-out', free], check=True)
rgb = np.asarray(Image.open(fit).convert('RGB')).astype(float)
mask = np.asarray(Image.open(f'{W}/poses/maskP_C.png').convert('L')).astype(float)
f = np.asarray(Image.open(free).convert('RGBA')).astype(float)
own = f[..., 3]
yy, xx = np.mgrid[0:mask.shape[0], 0:mask.shape[1]]


def ellipse(x, y, rx, ry):
    return np.clip((1.3 - np.hypot((xx - x) / (rx * 1.1), (yy - y) / (ry * 1.1))) / 0.3, 0, 1)


share = np.zeros_like(mask)
for k, (x, y, rx, ry) in enumerate(parts[1:3]):  # the raised forearm with its fist, the left hand (later pose A's,
    zone = ellipse(x, y, rx, ry)                    # lhd_from_lhu.py); a clenched fist has no gaps, only a bracer
    if k == 1:
        own = np.where(finger_gaps(f[..., :3], (zone > 0) & (yy > y - 0.1 * ry)), 0, own)
    share = np.maximum(share, zone)
alpha = np.minimum(mask, own) * (1 - share) + own * share
w = (share * own / 255)[..., None]
rgb = rgb * (1 - w) + f[..., :3] * w
out = np.dstack([rgb, alpha]).clip(0, 255).astype(np.uint8)
Image.fromarray(out, 'RGBA').crop((32, 64, out.shape[1] - 32, out.shape[0] - 64)).save(f'{F}/qwen_poseC.png')
shutil.copy(f'{F}/qwen_poseC.png', f'{F}/qwen_poseB.png')
print('pose B/C', m, 'seed', seed)
