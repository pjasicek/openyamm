"""Lays a Qwen repaint back onto the picture it was painted from:
python men_mm6/align.py <input> <painting> <mask> <out>

Qwen's quality-only repaint keeps the pose, but whole figures sit a few px lower or smaller (maleg) and arms a little
nearer to the body; cut into MMerge's layers they lost fingertips and shoes. Patches of the input are looked for in the
painting (normalised cross-correlation of the brightness inside the figure and a narrow rim), first coarse for one
affine map of the figure, then fine around it; the found shifts are smoothed into one soft field (sigma --stiff frame
px), so nothing bends visibly. Prints the shift's range and what is left over after it.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument('input')
ap.add_argument('painting')
ap.add_argument('mask')
ap.add_argument('out')
ap.add_argument('--stiff', type=float, default=45)
ap.add_argument('--tint', default='', help='x0,y0,x1,y1: there, what Qwen lit grey keeps the colour of the input')
a = ap.parse_args()
wish = np.asarray(Image.open(a.input).convert('RGB')).astype(float)
got = np.asarray(Image.open(a.painting).convert('RGB')).astype(float)
mask = np.asarray(Image.open(a.mask).convert('L')) > 127
H, W = mask.shape
rim = ndimage.binary_dilation(mask, iterations=8)


def shrink(v, f):
    v = ndimage.gaussian_filter(v.astype(float), f / 2)
    return v[f // 2::f, f // 2::f]


def match(f, half, reach, step, warp):
    """Shifts (painting minus input, frame px) of patches 2*half wide on a grid, looked for within reach."""
    A, B, M = shrink(wish.mean(2), f), shrink(warp.mean(2), f), shrink(rim, f)
    h, r = half // f, reach // f
    pad = h + r + 1
    A, M = np.pad(A, pad, mode='edge'), np.pad(M, pad)
    B = np.pad(B, pad, mode='edge')
    found = []
    for y in range(step // 2, H, step):
        for x in range(step // 2, W, step):
            if not ndimage.binary_dilation(mask[max(y - half // 2, 0):y + half // 2,
                                                max(x - half // 2, 0):x + half // 2]).any():
                continue
            cy, cx = y // f + pad, x // f + pad
            t, m = A[cy - h:cy + h, cx - h:cx + h], M[cy - h:cy + h, cx - h:cx + h]
            if m.sum() < 0.12 * m.size:
                continue
            m = m / m.sum()
            t = t - (t * m).sum()
            var_t = (t * t * m).sum()
            if var_t < 20:
                continue
            area = B[cy - h - r:cy + h + r, cx - h - r:cx + h + r]
            win = np.lib.stride_tricks.sliding_window_view(area, (2 * h, 2 * h))
            mean = np.einsum('ijkl,kl->ij', win, m)
            var = np.einsum('ijkl,ijkl,kl->ij', win, win, m, optimize=True) - mean ** 2
            cor = np.einsum('ijkl,kl->ij', win, t * m) / np.sqrt(np.maximum(var, 1) * var_t)
            j, i = np.unravel_index(np.argmax(cor), cor.shape)
            best = cor[j, i]
            dy, dx = float(j - r), float(i - r)
            if 0 < j < 2 * r and 0 < i < 2 * r:
                cy2 = cor[j - 1, i] - 2 * best + cor[j + 1, i]
                cx2 = cor[j, i - 1] - 2 * best + cor[j, i + 1]
                dy += 0.5 * (cor[j - 1, i] - cor[j + 1, i]) / min(cy2, -1e-6)
                dx += 0.5 * (cor[j, i - 1] - cor[j, i + 1]) / min(cx2, -1e-6)
            else:
                best = 0  # at the border of the search: not found
            found.append((x, y, dx * f, dy * f, best))
    return np.array(found)


yy, xx = np.mgrid[0:H, 0:W].astype(float)


def pull(dx, dy):
    return np.dstack([ndimage.map_coordinates(got[..., k], [yy + dy, xx + dx], order=1, mode='nearest')
                      for k in range(3)])


p = match(4, 96, 72, 72, got)
w = np.maximum(p[:, 4] - 0.5, 0) ** 2
base = np.c_[np.ones(len(p)), p[:, 0] / W, p[:, 1] / H]
for _ in range(12):  # robust affine fit
    s = np.sqrt(w)[:, None]
    fit = np.linalg.lstsq(base * s, p[:, 2:4] * s, rcond=None)[0]
    off = np.hypot(*(p[:, 2:4] - base @ fit).T)
    w = np.maximum(p[:, 4] - 0.5, 0) ** 2 / (1 + (off / 5) ** 2)
full = np.dstack([np.ones((H, W)), xx / W, yy / H]) @ fit
dx, dy = full[..., 0], full[..., 1]
print(f'whole figure: shift {dx[mask].mean():.1f},{dy[mask].mean():.1f} px, across {dx[mask].min():.1f}..'
      f'{dx[mask].max():.1f} down {dy[mask].min():.1f}..{dy[mask].max():.1f}')
for reach in (32, 16):
    p = match(2, 40, reach, 28, pull(dx, dy))
    d = p[:, 2:4].copy()
    for i in range(len(p)):  # median of the neighbours against single wrong matches
        near = np.hypot(p[:, 0] - p[i, 0], p[:, 1] - p[i, 1]) < 60
        good = near & (p[:, 4] > 0.6)
        if good.sum() >= 3:
            d[i] = np.median(p[good, 2:4], 0)
    v, wx, wy = np.zeros((H, W)), np.zeros((H, W)), np.zeros((H, W))
    k = np.maximum(p[:, 4] - 0.5, 0) ** 2
    X, Y = p[:, 0].astype(int), p[:, 1].astype(int)
    v[Y, X], wx[Y, X], wy[Y, X] = k, k * d[:, 0], k * d[:, 1]
    v, wx, wy = (ndimage.gaussian_filter(q, a.stiff) for q in (v, wx, wy))
    floor = v[mask].max() * 1e-3
    dx, dy = dx + wx / (v + floor), dy + wy / (v + floor)
    left = np.hypot(p[:, 2], p[:, 3])[p[:, 4] > 0.6]
    print(f'fine: {len(p)} patches, shift found median {np.median(left):.1f}, 90 % {np.percentile(left, 90):.1f} px')
p = match(2, 40, 16, 28, pull(dx, dy))
left = np.hypot(p[:, 2], p[:, 3])
ok = p[:, 4] > 0.6
print(f'left over: median {np.median(left[ok]):.1f}, 90 % {np.percentile(left[ok], 90):.1f} px; worst',
      [(int(q[0]), int(q[1]), round(q[2]), round(q[3])) for q in p[ok][np.argsort(-left[ok])[:4]]])
out = pull(dx, dy)
if a.tint:
    x0, y0, x1, y1 = (int(v) for v in a.tint.split(','))
    m = mask * 1.0
    n = np.maximum(ndimage.gaussian_filter(m, 14), 1e-3)
    soft = [np.dstack([ndimage.gaussian_filter(v[..., k] * m, 14) / n for k in range(3)]) for v in (wish, out)]
    base, lit = (v.mean(2, keepdims=True) for v in soft)
    pair = soft[0], ndimage.gaussian_filter(out, (2, 2, 0))
    colour = [(v.max(2) - v.min(2)) / np.maximum(v.mean(2), 1) for v in pair]
    lost = np.clip((colour[0] - colour[1]) / np.maximum(colour[0], 0.05) * 1.6, 0, 1)
    box = np.zeros((H, W))
    box[y0:y1, x0:x1] = 1
    figure = ndimage.gaussian_filter(mask * 1.0, 1) * ndimage.binary_erosion(mask, iterations=2)  # not the backdrop
    lost = (ndimage.gaussian_filter(lost, 2) * ndimage.gaussian_filter(box, 8) * figure)[..., None]
    grey = out.mean(2, keepdims=True)
    warm = grey * soft[0] / np.maximum(base, 1) * np.minimum(1, base / np.maximum(lit, 1)) ** 0.6
    out = out * (1 - lost) + warm * lost
    print(f'tint: {int((lost > 0.3).sum())} px took the colour of the input')
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(a.out)
