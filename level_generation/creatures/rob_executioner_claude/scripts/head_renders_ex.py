#!/usr/bin/env python3
"""Head renders for L1's Executioner head master set (coordinator, 2026-12-11: masters painted on our head renders
with the pointed ears already in, the outline kept). The head-set upload mesh (rest pose, glTF) textured with the
current head paint, faces turned away left out (the neck opening shows nothing), orthographic, soft light, 2x supersampled, true alpha, one scale for all five views, the head
and horns about 80 % of the canvas: 01_front, 00_three_quarter (turned 45 deg toward image right, his left),
03_left (his left side, facing image left), 02_back, 04_right (facing image right); plus a contact sheet.
Args: <head upload glb> <head basecolor png> <out dir> [size, default 1024]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from head_raster import render, axes
from glb_mesh import read_mesh

src, texp, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
SIZE = int(sys.argv[4]) if len(sys.argv) > 4 else 1024
P, _, UV, T = read_mesh(src)
B = np.c_[P[:, 0], -P[:, 2], P[:, 1]]                  # glTF (Y up, front +Z) -> Blender world (Z up, front -Y)
tex = Image.open(texp)
VIEWS = [('01_front', 'front'), ('00_three_quarter', 'yaw:-45'), ('03_left', 'right'), ('02_back', 'back'),
         ('04_right', 'left')]
ext = {}
for name, v in VIEWS:
    ax, ay, _ = axes(v); S = np.c_[B @ ax, B @ ay]
    ext[name] = (S.min(0), S.max(0))
span = max(max(hi - lo) for lo, hi in ext.values()) / 0.8     # the widest view at 80 % of the canvas
SS = 2 * SIZE
ims = []
for name, v in VIEWS:
    lo, hi = ext[name]; c = (lo + hi) / 2
    box = (c[0] - span / 2, c[1] - span / 2, c[0] + span / 2, c[1] + span / 2)
    im = render(B, T, v, px=SS + 20, box=box, UV=UV, tex=tex, bg=(1.0, 0.0, 1.0), cull=True)
    a = np.asarray(im).astype(int)
    alpha = ~((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255))
    rgba = np.dstack([a, alpha * 255]).astype(np.uint8)
    rgba[~alpha, :3] = 0
    img = Image.fromarray(rgba, 'RGBA').crop((10, 10, 10 + SS, 10 + SS)).resize((SIZE, SIZE), Image.LANCZOS)
    img.save(out / f'{name}.png'); ims.append(img)
sheet = Image.new('RGBA', (SIZE * 5, SIZE), (70, 70, 70, 255))
for i, im in enumerate(ims):
    sheet.alpha_composite(im, (SIZE * i, 0))
sheet.convert('RGB').resize((SIZE * 5 // 2, SIZE // 2)).save(out / 'sheet.png')
print('HEADRENDERS', out, [n for n, _ in VIEWS], 'span m', round(float(span), 3))
