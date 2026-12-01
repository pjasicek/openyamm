#!/usr/bin/env python3
"""Cape textures (make_cape.py, README "Cape"): the capelet's own leather, so the cape takes the capelet region's tier
ramps. The largest inner rectangle of the biggest capelet island (work/hood_swatch.json, 190 x 91 texels of the graded
body set) is mirror-tiled to cover the larger cape piece at the paint's texel size and resized once to 512 px: textures/cape_basecolor.png;
cape_region_mask.png = region R everywhere (the capelet channel); flat normal; ORM (AO 1, the crop's roughness, metal 0).
Run after compose_archer.py and the grade. Args: none"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
ROOT = Path(__file__).resolve().parents[1]; T = ROOT / 'textures'
r = json.load(open(ROOT / 'work/hood_swatch.json'))['rect']; N = 1024
x0, x1, y0, y1 = int(r[0] * N), int(r[2] * N), int((1 - r[3]) * N), int((1 - r[1]) * N)


# the crop keeps the paint's texel size (about 4.9 texels per cm): tiles across and down to cover the larger piece
EXT = json.load(open(ROOT / 'work/cape_frame.json'))['extent_m']
TPC = 4.9
nx = max(1, round(max(e[0] for e in EXT.values()) * 100 * TPC / (x1 - x0)))
ny = max(1, round(max(e[1] for e in EXT.values()) * 100 * TPC / (y1 - y0)))


def tile(img):
    a = img.crop((x0, y0, x1, y1)); w, h = a.size
    out = Image.new(img.mode, (nx * w, ny * h))
    for i in range(nx):
        for j in range(ny):
            t = a
            if i % 2: t = ImageOps.mirror(t)
            if j % 2: t = ImageOps.flip(t)
            out.paste(t, (i * w, j * h))
    return out.resize((512, 512), Image.LANCZOS)


tile(Image.open(T / 'archer_basecolor_graded.png').convert('RGB')).save(T / 'cape_basecolor.png')
rough = np.asarray(tile(Image.open(T / 'archer_mr_1k.png').convert('RGB')))[..., 1]
Image.fromarray(np.dstack([np.full_like(rough, 255), rough, np.zeros_like(rough)])).save(T / 'cape_mr.png')
Image.new('RGB', (64, 64), (128, 128, 255)).save(T / 'cape_normal.png')
Image.merge('RGBA', [Image.new('L', (64, 64), 255)] + [Image.new('L', (64, 64), 0)] * 3).save(T / 'cape_region_mask.png')
print('CAPETEX crop', (x1 - x0, y1 - y0), 'tiles', (nx, ny), '-> 512 px, mirror-tiled')
