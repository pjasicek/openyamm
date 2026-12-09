#!/usr/bin/env python3
"""Kore's blossom atlas (shared/blossom_*), a first version until lane T's pink and white leaf atlas: the shared leaf
atlas (shared/leaves_*, MM8's maple sprays) with its eight autumn cells (4-11) recoloured leaf by leaf into blossom,
white and pale pink to deep pink by luminance, each leaf's own shade; the green cells (0-3) and the rest kept, so a
species mixes blossom cells with a few green ones. Normals are the leaf atlas's; the crown shell is made from it by make_shell_atlas.py.
Writes blossom_basecolor.png, blossom_normal.png, blossom_shell.png, blossom.json. Usage: make_blossom_atlas.py"""
import json, os, shutil
import numpy as np
from PIL import Image
from scipy import ndimage
import common

S = common.SHARED
img = np.asarray(Image.open(os.path.join(S, 'leaves_basecolor.png')).convert('RGBA')).astype(np.float32) / 255
meta = json.load(open(os.path.join(S, 'leaves.json')))
size = img.shape[0]
rng = np.random.default_rng(7001)
WHITE = np.array([0.97, 0.94, 0.95]); PALE = np.array([0.96, 0.80, 0.86]); DEEP = np.array([0.86, 0.46, 0.62])
out = img.copy()
for ci in range(4, 12):
    u0, v0, du, dv = meta['cells'][ci]['uv']
    x0, x1 = int(u0 * size), int((u0 + du) * size)
    y0, y1 = int((1 - v0 - dv) * size), int((1 - v0) * size)      # image rows from the top
    cell = img[y0:y1, x0:x1]
    twig = np.abs(cell[..., :3] * 255 - np.array([61, 48, 31])).max(-1) <= 8   # the leaf atlas's twig colour
    a = (cell[..., 3] > 0.5) & ~twig
    lab, n = ndimage.label(a)
    lum = cell[..., :3] @ np.array([0.2126, 0.7152, 0.0722])
    lum_n = np.clip((lum - lum[a].min()) / max(np.ptp(lum[a]), 1e-6), 0, 1)
    res = cell.copy()
    for k in range(1, n + 1):
        m = lab == k
        pick = rng.random()
        hi = WHITE if pick < 0.45 else PALE
        lo = PALE * 0.82 if pick < 0.45 else DEEP
        t = lum_n[m][:, None] ** 0.8
        res[m, :3] = lo * (1 - t) + hi * t
    out[y0:y1, x0:x1] = res
    meta['cells'][ci]['group'] = 'blossom'
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), 'RGBA').save(os.path.join(S, 'blossom_basecolor.png'))
# Means in linear light over opaque texels (as leaves.json), for common.tints.
lin = common.lin(out[..., :3].astype(np.float64))
for ci, c in enumerate(meta['cells']):
    u0, v0, du, dv = c['uv']
    x0, x1 = int(u0 * size), int((u0 + du) * size)
    y0, y1 = int((1 - v0 - dv) * size), int((1 - v0) * size)
    a = out[y0:y1, x0:x1, 3] > 0.5
    c['mean_linear'] = [round(float(v), 5) for v in lin[y0:y1, x0:x1][a].mean(0)]
json.dump(meta, open(os.path.join(S, 'blossom.json'), 'w'), indent=1)
shutil.copyfile(os.path.join(S, 'leaves_normal.png'), os.path.join(S, 'blossom_normal.png'))
import subprocess, sys
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_shell_atlas.py'), 'blossom'],
               check=True)
print('BLOSSOM atlas', [(i, c['group'], c['mean_linear']) for i, c in enumerate(meta['cells'][:12])])
