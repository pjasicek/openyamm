"""Blooddrinker body paint views for the Meshy retexture (reviewer and coordinator notes, 2026-12-11):
1. alpha < 16 -> 0, faint islands not connected to the figure cleared, RGB zeroed under alpha 0;
2. hands: the scaly red is repainted as smooth blood-red skin: inside the hand mask (saturated red below HAND_Y) the
   colour becomes a broad blur (sigma HAND_SIGMA) plus DETAIL of the original's luminance detail (the scale relief
   mostly goes, the shading stays); the ivory claws are not red and stay;
3. eyes: the glowing red-orange irises inside each view's eye box become a pale human eye (luminance kept, tinted
   grey-brown, darkened by EYE_DARK), toward Maestro's pale face.
Usage: prep_views.py <masters dir> <out dir>"""
import sys
import os
import numpy as np
from PIL import Image
from scipy import ndimage

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
HAND_Y, HAND_SIGMA, DETAIL = 400, 6.0, 0.25
EYE_DARK = 0.75
EYES = {'01_front.png': [(455, 112, 575, 152)], '03_left.png': [(330, 112, 385, 152)],
        '04_right.png': [(605, 112, 660, 152)], '02_back.png': []}


def hsv(rgb):
    mx = rgb.max(-1)
    mn = rgb.min(-1)
    d = mx - mn
    s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    dd = np.maximum(d, 1e-6)
    h = np.where(r == mx, (g - b) / dd, np.where(g == mx, 2 + (b - r) / dd, 4 + (r - g) / dd))
    h = (h / 6) % 1.0
    return h, s, mx


for name in ('01_front.png', '02_back.png', '03_left.png', '04_right.png'):
    im = np.asarray(Image.open(f'{src}/{name}').convert('RGBA')).astype(np.float32)
    a = im[..., 3].copy()
    a[a < 16] = 0
    core = a >= 128
    lab, _ = ndimage.label(core)
    sizes = np.bincount(lab.ravel())[1:]
    big = np.isin(lab, np.where(sizes >= 0.01 * sizes.max())[0] + 1)
    lab2, _ = ndimage.label(a > 0, structure=np.ones((3, 3)))
    ids = np.unique(lab2[big])
    keep = np.isin(lab2, ids[ids > 0])
    a[~keep] = 0
    rgb = im[..., :3] / 255.0
    h, s, v = hsv(rgb)
    red = ((h < 0.045) | (h > 0.95)) & (s > 0.42) & (v > 0.12) & (a > 0)
    yy = np.arange(rgb.shape[0])[:, None]
    hand = red & (yy > HAND_Y)
    hand = ndimage.binary_closing(hand, iterations=2) & (a > 0)
    hand = ndimage.binary_opening(hand, iterations=1)
    lab3, n3 = ndimage.label(hand)
    if n3:
        sz = np.bincount(lab3.ravel())[1:]
        hand = np.isin(lab3, np.where(sz >= 400)[0] + 1)
    soft = ndimage.gaussian_filter(hand.astype(np.float32), 1.5)
    wsum = ndimage.gaussian_filter(hand.astype(np.float32), HAND_SIGMA)
    blur = np.stack([ndimage.gaussian_filter(rgb[..., c] * hand, HAND_SIGMA) for c in range(3)], -1) / \
        np.maximum(wsum, 1e-4)[..., None]
    lum = rgb.mean(-1)
    lum_b = ndimage.gaussian_filter(lum * hand, HAND_SIGMA) / np.maximum(wsum, 1e-4)
    smooth = np.clip(blur + DETAIL * (lum - lum_b)[..., None], 0, 1)
    rgb = rgb * (1 - soft[..., None]) + smooth * soft[..., None]
    eye_px = 0
    for (x0, y0, x1, y1) in EYES[name]:
        box = np.zeros(a.shape, bool)
        box[y0:y1, x0:x1] = True
        e = box & (((h < 0.11) | (h > 0.93)) & (s > 0.62) & (v > 0.3))
        e = ndimage.binary_closing(e, iterations=1) & box
        es = ndimage.gaussian_filter(e.astype(np.float32), 0.8)
        l = rgb.mean(-1, keepdims=True)
        pale = np.clip(l * EYE_DARK * np.array([1.0, 0.93, 0.86]), 0, 1)
        rgb = rgb * (1 - es[..., None]) + pale * es[..., None]
        eye_px += int(e.sum())
    rgb8 = np.clip(rgb * 255 + 0.5, 0, 255).astype(np.uint8)
    rgb8[a == 0] = 0
    Image.fromarray(np.dstack([rgb8, a.astype(np.uint8)])).save(f'{out}/{name}')
    print(name, 'hand px', int(hand.sum()), 'eye px', eye_px, 'cleared', int(((im[..., 3] > 0) & (a == 0)).sum()))
