#!/usr/bin/env python3
"""Head retexture inputs from L1's head turnaround (references_hd/head/, 04 = 03 mirrored, original in head/raw/):
- alpha >= 240 -> 255, < 8 -> 0, RGB 0 under transparent pixels;
- profiles (03, 04) scaled to the front by crown and chin (they are ~5 % larger: crown-chin 684 px against 650; the
  bounding box is set by the horn tips, so it is not used);
- one even skin tone: each view's skin (red-dominant, opaque) median scaled to the front's, and the glossy highlights
  on the skull compressed (luminance above the skin's 85th percentile kept at 35 %).
Args: <head masters dir> <out dir>"""
import os, sys
import numpy as np
from PIL import Image
SRC, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
VIEWS = {'front': '01_front.png', 'left': '03_left.png', 'back': '02_back.png', 'right': '04_right.png',
         'three_quarter': '00_three_quarter.png'}
FIT = {'left': (196, 880), 'right': (196, 880)}          # crown, chin y (measured) -> the front's (214, 864)
FRONT = (214, 864)


def load(name):
    a = np.array(Image.open(os.path.join(SRC, name)).convert('RGBA')).astype(np.float32)
    al = a[..., 3]; al[al >= 240] = 255; al[al < 8] = 0
    return a


def fit(a, crown, chin):
    s = (FRONT[1] - FRONT[0]) / (chin - crown)
    im = Image.fromarray(a.astype(np.uint8), 'RGBA')
    W, H = im.size
    big = im.resize((round(W * s), round(H * s)), Image.LANCZOS)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ox = round(W / 2 - W * s / 2); oy = round(FRONT[0] - crown * s)
    out.paste(big, (ox, oy))
    return np.array(out).astype(np.float32), s


def skin(a):
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    return (al == 255) & (r > 90) & (r > 1.6 * g) & (r > 1.6 * b)


arr = {k: load(v) for k, v in VIEWS.items()}
for k, (c0, c1) in FIT.items():
    arr[k], s = fit(arr[k], c0, c1); print('FIT', k, round(s, 3))
ref = np.median(arr['front'][skin(arr['front'])][:, :3], 0)
for k, a in arr.items():
    m = skin(a); med = np.median(a[m][:, :3], 0); gain = ref / med
    rgb = a[..., :3] * np.where(m[..., None], gain, 1.0)
    L = rgb.max(-1); t = np.percentile(L[m], 85)
    comp = np.where(m & (L > t), (t + (L - t) * 0.35) / np.maximum(L, 1), 1.0)
    rgb = np.clip(rgb * comp[..., None], 0, 255)
    a[..., :3] = rgb; a[a[..., 3] == 0, :3] = 0
    a[..., 3] = np.where(a[..., 3] >= 240, 255, a[..., 3])
    Image.fromarray(a.astype(np.uint8), 'RGBA').save(os.path.join(OUT, f'head_{k}.png'))
    print('HEADUP', k, 'skin median', med.round(0).tolist(), 'gain', gain.round(3).tolist(), 'hi t', round(float(t)))
