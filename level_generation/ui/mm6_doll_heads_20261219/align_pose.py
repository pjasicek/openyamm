"""Register Qwen's pose painting onto the input pose: python align_pose.py <poses dir> [poses...]

Qwen sometimes paints the figure a few percent smaller or shifted, and the background a different grey.
For each pose: keep qwen_pose<P>.png as qwen_pose<P>_raw.png, search scale x/y and shift that best overlay
the painted figure on the input figure, warp, and set the background back to grey 128.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage


def figure(image):
    a = np.asarray(image).astype(np.int32)
    corners = np.array([a[4, 4], a[4, -5], a[-5, -5]])
    bg = np.median(corners, axis=0)
    return np.abs(a - bg).max(axis=2) > 14, bg


def warp(mask_or_image, sx, sy, tx, ty, order, cval):
    # output (y, x) samples input at ((y - ty) / sy, (x - tx) / sx)
    matrix = np.diag([1 / sy, 1 / sx])
    offset = [-ty / sy, -tx / sx]
    if mask_or_image.ndim == 2:
        return ndimage.affine_transform(mask_or_image, matrix, offset, order=order, cval=cval)
    return np.dstack([ndimage.affine_transform(mask_or_image[..., c], matrix, offset, order=order, cval=cval)
                      for c in range(mask_or_image.shape[2])])


def iou(a, b):
    return (a & b).sum() / max((a | b).sum(), 1)


def align(folder, pose):
    raw_path = folder / f'qwen_pose{pose}_raw.png'
    path = folder / f'qwen_pose{pose}.png'
    if not raw_path.exists():
        path.replace(raw_path)
    qwen = Image.open(raw_path).convert('RGB')
    target, _ = figure(Image.open(folder / f'in_pose{pose}.png').convert('RGB'))
    painted, bg = figure(qwen)
    k = 4
    t = target[::k, ::k]
    p = painted[::k, ::k].astype(np.float64)
    best = (iou(t, p > 0.5), 1.0, 1.0, 0.0, 0.0)
    for step_s, step_t, span in ((0.01, 4, 0.06), (0.0025, 1, 0.012)):
        _, bsx, bsy, btx, bty = best
        for sx in np.arange(bsx - span, bsx + span + 1e-9, step_s):
            for sy in np.arange(bsy - span, bsy + span + 1e-9, step_s):
                for tx in np.arange(btx - 6 * step_t, btx + 6 * step_t + 1e-9, step_t):
                    for ty in np.arange(bty - 6 * step_t, bty + 6 * step_t + 1e-9, step_t):
                        score = iou(t, warp(p, sx, sy, tx, ty, 1, 0) > 0.5)
                        if score > best[0]:
                            best = (score, sx, sy, tx, ty)
    score, sx, sy, tx, ty = best
    image = np.asarray(qwen).astype(np.float64)
    image[~painted] = 128
    moved = warp(image, sx, sy, tx * k, ty * k, 1, 128)
    moved_mask = warp(painted.astype(np.float64), sx, sy, tx * k, ty * k, 1, 0) > 0.5
    moved[~moved_mask] = 128
    Image.fromarray(moved.round().clip(0, 255).astype(np.uint8)).save(path)
    print(pose, f'bg {bg} iou {iou(target, painted):.4f} -> {score:.4f}',
          f'scale {sx:.4f},{sy:.4f} shift {tx * k:.0f},{ty * k:.0f}')


folder = Path(sys.argv[1])
for pose in (sys.argv[2:] or 'ABC'):
    align(folder, pose)
