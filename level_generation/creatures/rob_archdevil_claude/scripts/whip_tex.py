#!/usr/bin/env python3
"""Whip paint (0 credits): every whip texel of the body atlas samples the straight-strand prop master
(references_hd/prop_whip/03_strand.png) by its place on the whip: wp_s along (the lash tiles the even braid with a
cross-fade, the grip takes the master's wrapped binding), wp_phi around (the strand's visible half, mirrored behind).
Writes an RGBA layer (alpha = coverage) and an emission mask (the glowing cracks).
Args: <whip npz> <strand png> <size> <out base png> <out emission png>"""
import sys
import numpy as np
from PIL import Image
NPZ, STRAND, SIZE, OUT_BASE, OUT_EMIT = sys.argv[1:6]
SIZE = int(SIZE)
d = np.load(NPZ)
src = np.asarray(Image.open(STRAND).convert('RGBA')).astype(np.float32)
al = src[..., 3]
H, W = al.shape
yc = np.zeros(W); hw = np.zeros(W)
for x in range(W):
    col = np.nonzero(al[:, x] > 128)[0]
    if len(col):
        yc[x] = (col.min() + col.max()) / 2; hw[x] = (col.max() - col.min()) / 2
X0, X1, PERIOD, FADE = 330.0, 900.0, 0.30, 0.14
G0, G1 = 66.0, 245.0                              # the grip's wrapped binding
s_min = float(d['s'].min())


def bilinear(x, y):
    x = np.clip(x, 0, W - 1.001); y = np.clip(y, 0, H - 1.001)
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = (x - x0)[:, None]; fy = (y - y0)[:, None]
    a = src[y0, x0] * (1 - fx) + src[y0, x0 + 1] * fx
    b = src[y0 + 1, x0] * (1 - fx) + src[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


def sample_at(xs, phi):
    xi = np.clip(np.round(xs).astype(int), 0, W - 1)
    ys = yc[xi] + hw[xi] * 0.86 * np.sin(2 * np.pi * phi)
    return bilinear(xs, ys)


def shade(s, phi):
    out = np.zeros((len(s), 4), np.float32)
    g = s < 0
    if g.any():
        xs = G0 + (s[g] - s_min) / (-s_min) * (G1 - G0)
        out[g] = sample_at(xs, phi[g])
    l = ~g
    if l.any():
        u = (s[l] % PERIOD) / PERIOD
        xs = X0 + u * (X1 - X0)
        c = sample_at(xs, phi[l])
        w = np.clip((u - (1 - FADE)) / FADE, 0, 1)[:, None]
        if (w > 0).any():
            c2 = sample_at(X0 + (u - 1) * (X1 - X0), phi[l])
            c = c * (1 - w) + c2 * w
        out[l] = c
    return out


img = np.zeros((SIZE, SIZE, 4), np.float32); cov = np.zeros((SIZE, SIZE), bool)
for uv, s3, p3 in zip(d['uv'], d['s'], d['phi']):
    P = np.stack([uv[:, 0] * SIZE - 0.5, (1 - uv[:, 1]) * SIZE - 0.5], 1)
    x0, y0 = np.floor(P.min(0)).astype(int) - 1; x1, y1 = np.ceil(P.max(0)).astype(int) + 1
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, SIZE - 1), min(y1, SIZE - 1)
    if x1 < x0 or y1 < y0:
        continue
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    q = np.stack([xs.ravel(), ys.ravel()], 1).astype(float)
    a, b, c = P
    den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(den) < 1e-12:
        continue
    l1 = ((b[1] - c[1]) * (q[:, 0] - c[0]) + (c[0] - b[0]) * (q[:, 1] - c[1])) / den
    l2 = ((c[1] - a[1]) * (q[:, 0] - c[0]) + (a[0] - c[0]) * (q[:, 1] - c[1])) / den
    l3 = 1 - l1 - l2
    tol = -0.6 / max(np.linalg.norm(b - a), np.linalg.norm(c - a), 1.0)      # about half a texel outside the edge
    ok = (l1 >= tol) & (l2 >= tol) & (l3 >= tol)
    if not ok.any():
        continue
    L = np.clip(np.stack([l1, l2, l3], 1)[ok], 0, None); L /= L.sum(1, keepdims=True)
    s = L @ s3; ph = L @ p3
    col = shade(s, ph)
    qi = q[ok].astype(int)
    img[qi[:, 1], qi[:, 0]] = col; cov[qi[:, 1], qi[:, 0]] = True
rgb = img[..., :3]
emit = np.clip((rgb[..., 1] - 105.0) / 95.0, 0, 1) * np.clip((rgb[..., 0] - 170.0) / 60.0, 0, 1) * cov
base = np.dstack([rgb, cov * 255.0])
Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'RGBA').save(OUT_BASE)
Image.fromarray((emit * 255).astype(np.uint8), 'L').save(OUT_EMIT)
print('WHIPTEX texels', int(cov.sum()), 'emissive', int((emit > 0.2).sum()))
