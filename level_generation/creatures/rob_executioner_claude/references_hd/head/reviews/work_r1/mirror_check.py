"""Mirror check of 03_left and 04_right (reviewer 1): renders and masters, best integer shift and residuals."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')


def load(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert('RGBA')).astype(int)


def best_shift(a: np.ndarray, b: np.ndarray) -> tuple:
    best = None
    for dy in range(-6, 7):
        for dx in range(-12, 13):
            sb = np.roll(np.roll(b, dy, axis=0), dx, axis=1)
            iou = (a & sb).sum() / (a | sb).sum()
            if best is None or iou > best[0]:
                best = (iou, dx, dy)
    return best


for kind, folder in (('render', HEAD / 'input_renders'), ('master', HEAD)):
    left = load(folder / '03_left.png')
    right = load(folder / '04_right.png')
    flipped = right[:, ::-1]
    al, ar = left[..., 3] >= 128, flipped[..., 3] >= 128
    iou0 = (al & ar).sum() / (al | ar).sum()
    iou, dx, dy = best_shift(al, ar)
    sb = np.roll(np.roll(ar, dy, axis=0), dx, axis=1)
    bl = al & ~ndimage.binary_erosion(al)
    bf = sb & ~ndimage.binary_erosion(sb)
    d = np.concatenate([ndimage.distance_transform_edt(~bf)[bl], ndimage.distance_transform_edt(~bl)[bf]])
    print(f'{kind}: flipped 04 vs 03 alpha IoU {iou0:.4f}; best shift dx {dx} dy {dy} IoU {iou:.4f}; '
          f'boundary offset after shift p95 {np.percentile(d, 95):.1f} max {d.max():.1f}')
    if kind == 'master':
        both = (left[..., 3] == 255) & (flipped[..., 3] == 255)
        diff = np.abs(left[..., :3] - flipped[..., :3]).sum(axis=2)
        print(f'  master RGB identity where both opaque: mean abs diff {diff[both].mean():.2f}, '
              f'px with diff>30: {int((diff[both] > 30).sum())} of {int(both.sum())}')
