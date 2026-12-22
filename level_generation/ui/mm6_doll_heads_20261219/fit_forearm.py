"""Fit a forearm layer to the upper arm it hangs from: skin tone, the colour across the elbow seam and the outline.

usage: python fit_forearm.py <character row> <layer dir> <out dir> <key> [<key> ...] [--taper 10] [--blend 6]
       [--body-point X,Y]

For each forearm key (lhd, lhu, ...) of the row: its skin is matched to the body's upper arm just above the seam
(mean and spread per channel), its top --blend rows ease into the body's colour at the seam, and over its top
--taper rows its outline narrows to the upper arm's width at the seam (cut inward only, nothing added).
Other files of <layer dir> are copied unchanged. --body-point: the body's table point when it differs from git main
(a free doll with extra rows on top, girlb: 60,35).
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import conform
import poses

args = sys.argv[1:]
taper, blend, body_point = 10, 6, None
if '--body-point' in args:
    i = args.index('--body-point'); body_point = tuple(int(v) for v in args[i + 1].split(',')); del args[i:i + 2]
if '--taper' in args:
    i = args.index('--taper'); taper = int(args[i + 1]); del args[i:i + 2]
if '--blend' in args:
    i = args.index('--blend'); blend = int(args[i + 1]); del args[i:i + 2]
row, layer_dir, out, keys = int(args[0]), Path(args[1]), Path(args[2]), args[3:]
out.mkdir(parents=True, exist_ok=True)
for path in layer_dir.glob('*.png'):
    shutil.copyfile(path, out / path.name)
names = poses.assets(row)
poses.BODY_POINT = body_point or conform.original_points(row)
points = poses.geometry(row)
body = np.asarray(Image.open(layer_dir / f"{names['bod']}.png").convert('RGBA')).astype(np.float64)
body = np.pad(body, ((0, 0), (0, 64), (0, 0)))  # forearms may reach past the body layer's right edge
bx, by = points['bod'][0] * 2, points['bod'][1] * 2
for key in keys:
    arm = np.asarray(Image.open(layer_dir / f'{names[key]}.png').convert('RGBA')).astype(np.float64)
    ax, ay = points[key][0] * 2, points[key][1] * 2
    h, w = arm.shape[:2]
    solid = arm[..., 3] == 255
    cols = np.nonzero(solid[:4].any(0))[0]
    # the body's upper arm in the columns over the forearm, in the rows just above the seam
    seam_row = ay - by  # the forearm's top row in body coordinates
    x0 = ax - bx + cols[0] - 4
    x1 = ax - bx + cols[-1] + 5
    above = body[seam_row - 20:seam_row, x0:x1]
    upper = above[..., 3] == 255
    sample_body = above[..., :3][upper]
    sample_arm = arm[:20, :, :3][solid[:20]]
    mb, sb = sample_body.mean(0), sample_body.std(0)
    ma, sa = sample_arm.mean(0), sample_arm.std(0)
    rgb = (arm[..., :3] - ma) * np.clip(sb / np.maximum(sa, 1), 0.7, 1.3) + mb
    print(key, 'body mean', mb.round(), 'forearm mean', ma.round())
    # across the seam: the top rows ease into the body colour of the seam row above (nearest solid body pixel)
    last = body[seam_row - 1, ax - bx: ax - bx + w]
    have = last[:, 3] == 255
    if have.any():
        idx = np.arange(w)
        nearest = np.interp(idx, idx[have], np.arange(have.sum())).round().astype(int)
        seam_colour = last[have][nearest, :3]
        for r in range(blend):
            weight = (1 - r / blend) * 0.7
            rgb[r] = rgb[r] * (1 - weight) + seam_colour * weight
    arm[..., :3] = rgb.clip(0, 255)
    # outline: the top rows narrow to the upper arm's width at the seam
    # the run of the upper arm in the seam row that contains the forearm's middle (not the torso beside it)
    line = body[seam_row - 1, :, 3] > 0
    runs, _ = ndimage.label(line)
    middle = ax - bx + (cols[0] + cols[-1]) // 2
    label = runs[middle] or runs[max(range(x0, x1), key=lambda x: line[x] * -abs(x - middle))]
    bspan = np.nonzero(runs == label)[0] - (ax - bx)
    fspan = np.nonzero(arm[taper, :, 3] > 0)[0]
    if len(bspan) and len(fspan):
        for r in range(taper):
            t = r / taper
            left = bspan[0] * (1 - t) + fspan[0] * t
            right = bspan[-1] * (1 - t) + fspan[-1] * t
            xs = np.arange(w)
            coverage = np.clip(np.minimum(xs + 1 - left, right + 1 - xs), 0, 1)
            arm[r, :, 3] = np.minimum(arm[r, :, 3], coverage * 255)
    arm[arm[..., 3] == 0] = 0
    Image.fromarray(arm.round().clip(0, 255).astype(np.uint8), 'RGBA').save(out / f'{names[key]}.png')
