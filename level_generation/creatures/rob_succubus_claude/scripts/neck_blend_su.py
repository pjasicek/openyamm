#!/usr/bin/env python3
"""The body paint's skin round the head set takes the head set's tone (Succubus head set v1, 2026-12-11: her Meshy body
skin is a light peach, median sRGB 0.93/0.59/0.48, the head masters' face a fair olive 0.69/0.47/0.39; a straight line
showed across the chin where the head set ends at the jaw plane, and peach strips beside the cheeks).

Body texels (UVMap) of skin triangles (part 1, not head-set faces; witch mesh, rob_witch_claude/work/head_tris.npz)
within D of the head set (3D distance to the nearest head-set triangle centre, rest pose) that look like skin (hue
5-45 deg, saturation 0.12-0.7, value > 0.3) are shifted in linear colour by w x (H - B): H the head set's skin median
on its border texels, B the body skin's median within 1.5 cm of the head set, w a smoothstep from 1 at the border to
0 at D. The paint's own detail stays (a shift, not a replacement). Run after hair_clean_su.py, before gutter_fill.py;
writes textures/su_basecolor.png in place (compose_su.py --stage final restores it).
Args: [D metres, default 0.07]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
D = float(sys.argv[1]) if len(sys.argv) > 1 else 0.07
Z = np.load(HERE.parent / 'rob_witch_claude' / 'work' / 'head_tris.npz')
P, BU, HU, PT, HD = Z['p'], Z['bu'], Z['hu'], Z['part'], Z['head'].astype(bool)


def lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def srgb(c): return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)


def skinlike(c):
    mx, mn = c.max(-1), c.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-6)
    hue = np.degrees(np.arctan2(np.sqrt(3) * (c[..., 1] - c[..., 2]), 2 * c[..., 0] - c[..., 1] - c[..., 2])) % 360
    return (hue > 5) & (hue < 45) & (sat > 0.12) & (sat < 0.7) & (mx > 0.3)


def texels(tris, uv, size):
    ys, xs, pos = [], [], []
    q = np.stack([uv[..., 0], 1 - uv[..., 1]], -1) * size
    for k in range(len(tris)):
        a, b, c = q[k]; T = tris[k]
        x0, y0 = np.maximum(np.floor(q[k].min(0)).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(q[k].max(0)).astype(int), size - 1)
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12: continue
        l0 = ((b[1] - c[1]) * (gx - c[0]) + (c[0] - b[0]) * (gy - c[1])) / den
        l1 = ((c[1] - a[1]) * (gx - c[0]) + (a[0] - c[0]) * (gy - c[1])) / den
        l2 = 1 - l0 - l1; m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        ys.append(gy[m].astype(int)); xs.append(gx[m].astype(int))
        pos.append(l0[m, None] * T[0] + l1[m, None] * T[1] + l2[m, None] * T[2])
    ys, xs, pos = np.concatenate(ys), np.concatenate(xs), np.concatenate(pos)
    _, u = np.unique(ys * size + xs, return_index=True)
    return ys[u], xs[u], pos[u]


body_path = HERE / 'textures' / 'su_basecolor.png'
body = np.asarray(Image.open(body_path).convert('RGB')).astype(np.float32) / 255
head = np.asarray(Image.open(HERE / 'textures' / 'su_head_a_basecolor.png').convert('RGB')).astype(np.float32) / 255
hsel = np.nonzero(HD & (PT == 1))[0]
htree = cKDTree(P[hsel].mean(1))
# the head set's border: head triangles within 1.5 cm of a body skin triangle
bsel = np.nonzero(~HD & (PT == 1))[0]
btree = cKDTree(P[bsel].mean(1))
border = hsel[btree.query(P[hsel].mean(1))[0] < 0.015]
hy, hx, _ = texels(P[border], HU[border], head.shape[0])
hc = head[hy, hx]; H = np.median(lin(hc[skinlike(hc)]), 0)
near = bsel[htree.query(P[bsel].mean(1))[0] < D + 0.02]
ys, xs, pos = texels(P[near], BU[near], body.shape[0])
d = htree.query(pos)[0]
c = body[ys, xs]; sk = skinlike(c) & (d < D)
B = np.median(lin(c[sk & (d < 0.015)]), 0)
t = np.clip(1 - d / D, 0, 1); w = (t * t * (3 - 2 * t)) * sk
out = body.copy()
out[ys, xs] = np.clip(srgb(np.clip(lin(c) + w[:, None] * (H - B)[None], 0, 1)), 0, 1)
Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(body_path)
print('NECKBLEND head border skin (lin)', H.round(3), 'body skin by the head', B.round(3), 'texels shifted', int((w > 0.01).sum()),
      'D', D)
