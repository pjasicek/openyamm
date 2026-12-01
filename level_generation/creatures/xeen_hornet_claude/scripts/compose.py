#!/usr/bin/env python3
"""Hell Hornet texture set from meshy/hornet_retexture_v1 (4K paint on the locked uv_atlas layout).

- colour 4K -> 2K once (Lanczos): textures/hornet_basecolor.png (graded afterwards by build_runtime.sh)
- normal 4K -> 1K; ORM 1K: R the rest AO, G roughness (Meshy, clipped 0.3-0.85: glossy chitin), B 0
- part classes rasterised from the UV triangles (work/uv_classes.npz: core, wings, legs, proboscis, antennae)
- region mask (1K RGBA, padded into the gutters by gutter_fill.py later):
    R chitin   = core and antennae texels in the teal paint (hue 140-230, saturation >= 0.12)
    G wings    = the wing triangles (leaf green and veins)
    B eyes     = core texels in the gold eye paint (hue 30-80, saturation >= 0.35)
    A legs     = the leg and claw triangles (black chitin)
  The red proboscis and anything else (mandible tips, dark crevices on the head) stay outside every channel.
Writes textures/hornet_classes_2k.png (class ids, review) and prints the region shares."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'meshy/hornet_retexture_v1/texture_urls_0'
OUT = ROOT / 'textures'; OUT.mkdir(exist_ok=True)
N = 2048
base = Image.open(f'{SRC}_base_color.png').convert('RGB').resize((N, N), Image.LANCZOS)
base.save(OUT / 'hornet_basecolor.png')
Image.open(f'{SRC}_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS).save(OUT / 'hornet_normal_1k.png')
rough = np.asarray(Image.open(f'{SRC}_roughness.png').convert('L').resize((1024, 1024), Image.LANCZOS)) / 255.0
ao = np.asarray(Image.open(OUT / 'hornet_ao_2k.png').convert('L').resize((1024, 1024), Image.LANCZOS)) / 255.0
orm = np.stack([ao, np.clip(rough, 0.3, 0.85), np.zeros_like(ao)], -1)
Image.fromarray((orm * 255 + 0.5).astype(np.uint8)).save(OUT / 'hornet_mr_1k.png')

d = np.load(ROOT / 'work/uv_classes.npz')
cls_img = Image.new('L', (N, N), 255)
dr = ImageDraw.Draw(cls_img)
for tri, c in zip(d['uv'], d['cls']):
    dr.polygon([(u * N, (1 - v) * N) for u, v in tri], fill=int(c))
cls = np.asarray(cls_img)
cls_img.save(OUT / 'hornet_classes_2k.png')

rgb = np.asarray(base, np.float64) / 255.0
mx = rgb.max(-1); mn = rgb.min(-1); c = mx - mn
sat = np.where(mx > 1e-4, c / np.maximum(mx, 1e-4), 0)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
body = (cls == 0) | (cls == 4)
chitin = body & (hue > 140) & (hue < 230) & (sat >= 0.12)
eyes = (cls == 0) & (hue > 30) & (hue < 80) & (sat >= 0.35)
chitin = ndimage.binary_opening(chitin, iterations=1)
eyes = ndimage.binary_opening(eyes, iterations=1)
wings = cls == 1
legs = cls == 2


def soft(m):
    return ndimage.gaussian_filter(m.astype(np.float32), 1.0)


chans = [Image.fromarray((np.clip(soft(m), 0, 1) * 255 + 0.5).astype(np.uint8), 'L').resize((1024, 1024), Image.LANCZOS)
         for m in (chitin, wings, eyes, legs)]
Image.merge('RGBA', chans).save(OUT / 'hornet_region_mask.png')
inside = cls != 255
print('COMPOSED shares of the islands: chitin %.3f wings %.3f eyes %.3f legs %.3f unmasked %.3f' % (
    chitin[inside].mean(), wings[inside].mean(), eyes[inside].mean(), legs[inside].mean(),
    (inside & ~(chitin | wings | eyes | legs))[inside].mean()))
