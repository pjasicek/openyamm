#!/usr/bin/env python3
"""Regrade a built prop's water surface (the dew basin's disc): its triangles (in the locked upload, those whose
corners all lie above `z_frac` of the height, inside `r_frac` of the radius, facing up) are rasterised in UV space; their
texels in maps/basecolor.png become a deep clear teal with a faint ripple, and their roughness in maps/mr.png drops to
glossy. Mode `soil` (the Cradle bed): the soil disc between z_frac and z_max becomes dark rich earth, matte.
Usage: water_grade.py <prop> <z_frac> <r_frac> [water|soil] [z_max_frac 0.96]"""
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KIT, '..', '..', 'creatures', 'claude_shared'))
from texture_quality import accessor, read_glb  # noqa: E402

name, z_frac, r_frac = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
mode = sys.argv[4] if len(sys.argv) > 4 else 'water'
z_max = float(sys.argv[5]) if len(sys.argv) > 5 else 0.96
work = os.path.join(KIT, 'work', name)
doc, binary = read_glb(os.path.join(KIT, 'meshy', name, 'upload_v1.glb'))
prim = doc['meshes'][0]['primitives'][0]
pos = accessor(doc, binary, prim['attributes']['POSITION'])
uv = accessor(doc, binary, prim['attributes']['TEXCOORD_0'])
idx = accessor(doc, binary, prim['indices']).astype(np.int64).reshape(-1, 3)
h = pos[:, 1].max() - pos[:, 1].min()
rmax = np.hypot(pos[:, 0], pos[:, 2]).max()
tri = pos[idx]
normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
up = normal[:, 1] / np.maximum(np.linalg.norm(normal, axis=1), 1e-9)
water = (tri[:, :, 1].min(1) > z_frac * h) & (tri[:, :, 1].max(1) < z_max * h) & (np.hypot(tri[:, :, 0], tri[:, :, 2]).max(1) < r_frac * rmax) & (up > 0.9)
print(mode.upper(), 'triangles', int(water.sum()), 'of', len(idx))
maps = os.path.join(work, 'maps')
for file in ('basecolor.png', 'mr.png'):
    keep = os.path.join(maps, file.replace('.png', f'_before_{mode}.png'))
    if not os.path.exists(keep):
        shutil.copy2(os.path.join(maps, file), keep)
    img = Image.open(keep)
    w, hh = img.size
    mask = Image.new('L', (w, hh), 0)
    d = ImageDraw.Draw(mask)
    for t in idx[water]:
        d.polygon([(uv[k][0] * w, uv[k][1] * hh) for k in t], fill=255)
    m = np.asarray(mask, np.float32)[..., None] / 255
    a = np.asarray(img.convert('RGB'), np.float32)
    if file == 'basecolor.png':
        yy, xx = np.mgrid[0:hh, 0:w]
        ripple = 0.5 + 0.5 * np.sin(xx * 0.05 + np.sin(yy * 0.03) * 3)
        if mode == 'soil':
            rng = np.random.default_rng(3)
            grain = rng.random((hh, w)) * 0.5 + 0.5 * np.asarray(Image.fromarray((rng.random((hh // 8, w // 8)) * 255).astype(np.uint8)).resize((w, hh), Image.BILINEAR), np.float32) / 255
            colour = np.stack([34 + 22 * grain, 24 + 14 * grain, 17 + 9 * grain], -1)
        else:
            colour = np.stack([40 + 4 * ripple, 96 + 7 * ripple, 108 + 8 * ripple], -1)
        out = a * (1 - m) + colour * m
    else:
        out = a.copy()
        out[..., 1:2] = a[..., 1:2] * (1 - m) + (245 if mode == 'soil' else 40) * m   # roughness
    Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(os.path.join(maps, file), optimize=True)
print('WATER_GRADE', name)
