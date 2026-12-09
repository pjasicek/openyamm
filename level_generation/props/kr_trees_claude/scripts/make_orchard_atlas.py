#!/usr/bin/env python3
"""Kore's orchard blossom atlas (shared/orchard_*), the blossom tree's second atlas until lane T's pink and white leaf
atlas: the first (make_blossom_atlas.py, kept for the cradle type trees) recoloured maple leaves pink and white, so
the crown read as pink maple foliage and its white cards as grey. Here the eight blossom cells are clusters of
five-petal flowers over a green leaf spray, as first_v5_apiary paints them:

- cells 4-7 pink: flowers soft pink, paler toward the petal tips, a deeper throat and a small yellow centre, about
  three quarters of the spray covered, a little green between;
- cells 8-11 white: warm white petals with a pink-cream throat, about three fifths covered, more fresh green showing
  (the white trees on the painting's right carry more leaf);
- cells 0-3 and 12-15: the leaf atlas's (green, autumn), unchanged.

The spray under the flowers is the leaf atlas's green cell (0-3) recoloured to fresh leaf green. Flowers are drawn at
twice the cell size and box-filtered; each flower's normals dome outward and its petals cup a little, so the
engine's light picks out the clusters. A cell spans one card (about 2.1 m), so a 9-13 px flower radius is 4-5 cm.
Colours are final in the atlas (the species' target_srgb is set to the cells' own mean, so the tint is about 1).
RGB and normals are filled into transparent texels from the nearest opaque one (no halo in mips or at the cutoff).
Writes orchard_basecolor.png, orchard_normal.png, orchard.json, then orchard_shell.png (make_shell_atlas.py).
Usage: make_orchard_atlas.py"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image
from scipy import ndimage
import common

S = common.SHARED
lin, srgb = common.lin, common.srgb
base = np.asarray(Image.open(os.path.join(S, 'leaves_basecolor.png')).convert('RGBA')).astype(np.float64) / 255
nrm = np.asarray(Image.open(os.path.join(S, 'leaves_normal.png')).convert('RGB')).astype(np.float64) / 255
meta = json.load(open(os.path.join(S, 'leaves.json')))
size = base.shape[0]
TWIG = np.array([61, 48, 31]) / 255.0
KINDS = {
    # petal tip, petal base, throat (sRGB); leaf green under the flowers; flower cover of the spray
    'pink': dict(tip=[250, 212, 216], base=[238, 150, 168], throat=[214, 102, 126], leaf=[112, 146, 58], cover=0.74,
                 jitter=[(1.0, 1.0, 1.0), (0.99, 0.95, 0.97), (1.0, 1.03, 1.02), (0.97, 0.9, 0.95)]),
    'white': dict(tip=[253, 250, 246], base=[246, 232, 230], throat=[232, 190, 196], leaf=[128, 164, 64], cover=0.6,
                  jitter=[(1.0, 1.0, 1.0), (1.0, 0.99, 0.97), (0.99, 0.99, 1.0), (1.0, 0.97, 0.97)]),
}
CENTRE = np.array([226, 196, 92]) / 255.0


def cell_box(ci):
    u0, v0, du, dv = meta['cells'][ci]['uv']
    x0, x1 = int(round(u0 * size)), int(round((u0 + du) * size))
    y0, y1 = int(round((1 - v0 - dv) * size)), int(round((1 - v0) * size))
    return y0, y1, x0, x1


def flower(acc_c, acc_a, acc_n, cx, cy, rf, kind, r):
    """One five-petal flower at (cx, cy) on the 2x canvas: colour by distance (throat -> base -> tip), petal edges a
    little darker, a yellow centre; normals domed with cupped petals."""
    k = KINDS[kind]
    jit = np.array(k['jitter'][int(r.integers(len(k['jitter'])))]) * r.uniform(0.94, 1.04)
    tip, pbase, throat = (lin(np.array(k[n]) / 255.0) * jit for n in ('tip', 'base', 'throat'))
    rot = r.uniform(0, 2 * math.pi)
    R = int(math.ceil(rf * 1.15)) + 1
    x0, x1 = max(int(cx) - R, 0), min(int(cx) + R + 1, acc_a.shape[1])
    y0, y1 = max(int(cy) - R, 0), min(int(cy) + R + 1, acc_a.shape[0])
    yy, xx = np.mgrid[y0:y1, x0:x1]
    dx, dy = xx - cx, yy - cy
    dist = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx) - rot
    kk = np.round(ang / (2 * math.pi / 5))
    local = ang - kk * 2 * math.pi / 5
    along, across = dist * np.cos(local), dist * np.sin(local)
    width = 0.4 * rf
    ell = (along - 0.56 * rf) ** 2 / (0.5 * rf) ** 2 + across ** 2 / width ** 2
    inside = (ell < 1) | (dist < 0.27 * rf)
    if not inside.any():
        return 0
    t = np.clip(dist / rf, 0, 1)
    c = np.where((t < 0.3)[..., None], throat + (pbase - throat) * (t / 0.3)[..., None],
                 pbase + (tip - pbase) * (np.clip((t - 0.3) / 0.7, 0, 1) ** 0.8)[..., None])
    edge = np.clip(ell, 0, 1) ** 3 * (dist > 0.27 * rf)
    c = c * (1 - 0.16 * edge)[..., None]
    c = np.where((dist < 0.15 * rf)[..., None], lin(CENTRE) * r.uniform(0.75, 1.0), c)
    n = np.stack([dx / rf * 0.55 + np.cos(local + rot) * 0, -dy / rf * 0.55, np.ones_like(dx)], -1)
    cup = np.clip(across / width, -1, 1) * 0.25                 # petals cup about their midline
    n[..., 0] += -np.sin(kk * 2 * math.pi / 5 + rot) * cup
    n[..., 1] += -np.cos(kk * 2 * math.pi / 5 + rot) * cup
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    sub = (slice(y0, y1), slice(x0, x1))
    acc_c[sub][inside] = srgb(np.clip(c[inside], 0, 1))
    acc_a[sub][inside] = 1.0
    acc_n[sub][inside] = n[inside] * 0.5 + 0.5
    return 1


def blossom_cell(ci, kind, seed):
    r = np.random.default_rng(seed)
    k = KINDS[kind]
    y0, y1, x0, x1 = cell_box((ci - 4) % 4)                     # the green spray under the flowers
    spray = base[y0:y1, x0:x1].copy(); spray_n = nrm[y0:y1, x0:x1].copy()
    C = spray.shape[0]
    twig = np.abs(spray[..., :3] - TWIG).max(-1) <= 8 / 255
    leaf = (spray[..., 3] > 0.5) & ~twig
    lum = spray[..., :3] @ np.array([0.2126, 0.7152, 0.0722])
    rel = lum / max(float(lum[leaf].mean()), 1e-6)
    green = lin(np.array(k['leaf']) / 255.0)
    spray[..., :3] = np.where(leaf[..., None], srgb(np.clip(green * rel[..., None] ** 1.2, 0, 1)), spray[..., :3])
    # flowers on a 2x canvas
    C2 = 2 * C
    acc_c = np.zeros((C2, C2, 3)); acc_a = np.zeros((C2, C2)); acc_n = np.zeros((C2, C2, 3)); acc_n[...] = (0.5, 0.5, 1)
    area = ndimage.binary_dilation(spray[..., 3] > 0.5, iterations=6)
    area[:16] = area[-16:] = False; area[:, :16] = area[:, -16:] = False
    ys, xs = np.nonzero(area)
    target = k['cover'] * (spray[..., 3] > 0.5).sum()
    flowers = 0
    for _ in range(4000):
        cov = acc_a.reshape(C, 2, C, 2).mean((1, 3)) > 0.5
        if (cov & (spray[..., 3] > 0.5)).sum() >= target:
            break
        i = int(r.integers(len(ys)))
        cx0, cy0 = 2 * xs[i] + 1, 2 * ys[i] + 1
        for _ in range(int(r.integers(4, 9))):                    # a cluster at a twig end
            rf = 2 * r.uniform(9, 13)
            cx, cy = np.array([cx0, cy0]) + r.normal(0, 2 * 13, 2)
            if not (rf + 20 < cx < C2 - rf - 20 and rf + 20 < cy < C2 - rf - 20):
                continue
            flowers += flower(acc_c, acc_a, acc_n, cx, cy, rf, kind, r)
    a = acc_a.reshape(C, 2, C, 2).mean((1, 3))
    c = (acc_c * acc_a[..., None]).reshape(C, 2, C, 2, 3).sum((1, 3)) / np.maximum(4 * a[..., None], 1e-6)
    n = (acc_n * acc_a[..., None]).reshape(C, 2, C, 2, 3).sum((1, 3)) / np.maximum(4 * a[..., None], 1e-6)
    out = spray.copy(); out_n = spray_n.copy()
    out[..., :3] = spray[..., :3] * (1 - a[..., None]) + c * a[..., None]
    out[..., 3] = np.maximum(spray[..., 3], a)
    out_n = spray_n * (1 - a[..., None]) + n * a[..., None]
    border = np.zeros((C, C)); border[6:-6, 6:-6] = 1
    out[..., 3] *= border
    return out, out_n, flowers


atlas = base.copy(); atlas_n = nrm.copy()
for ci in range(4, 12):
    kind = 'pink' if ci < 8 else 'white'
    cell, cell_n, count = blossom_cell(ci, kind, 9100 + ci)
    y0, y1, x0, x1 = cell_box(ci)
    atlas[y0:y1, x0:x1] = cell; atlas_n[y0:y1, x0:x1] = cell_n
    meta['cells'][ci]['group'] = kind
    meta['cells'][ci]['flowers'] = count
    print('CELL', ci, kind, 'flowers', count)
inside = atlas[..., 3] > 0.5
idx = ndimage.distance_transform_edt(~inside, return_distances=False, return_indices=True)
atlas[..., :3] = atlas[..., :3][idx[0], idx[1]]
atlas_n = np.where(inside[..., None], atlas_n, atlas_n[idx[0], idx[1]])
Image.fromarray((np.clip(atlas, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(S, 'orchard_basecolor.png'))
Image.fromarray((np.clip(atlas_n, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB').save(os.path.join(S, 'orchard_normal.png'))
linear = lin(atlas[..., :3])
for ci, c in enumerate(meta['cells']):
    y0, y1, x0, x1 = cell_box(ci)
    a = atlas[y0:y1, x0:x1, 3] > 0.5
    c['mean_linear'] = [round(float(v), 5) for v in linear[y0:y1, x0:x1][a].mean(0)]
    c['coverage'] = round(float(a.mean()), 4)
json.dump(meta, open(os.path.join(S, 'orchard.json'), 'w'), indent=1)
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_shell_atlas.py'), 'orchard'],
               check=True)
for ci in range(4, 12):
    m = np.array(meta['cells'][ci]['mean_linear'])
    print('MEAN', ci, meta['cells'][ci]['group'], 'srgb', (srgb(m) * 255).round(0).tolist(), 'coverage',
          meta['cells'][ci]['coverage'])
