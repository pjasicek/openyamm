#!/usr/bin/env python3
"""Ninja texture sets from meshy/retexture_v1 (ONE 4K paint on the uv_ninja.py layout: body square in the lower-left
2048 quadrant, head square in the lower-right one), the sorceress's route (compose_sorc.py). Each quadrant is cut out
and downsampled ONCE (Lanczos) to its 1K set: colour, normal, ORM (R baked AO from textures/ninja_ao_2k.png's matching
half, G roughness clamped 0.45-0.95, B 0) for the body (ninja_*) and the head (ninja_head_*).
Region masks (body AND head: the hood and mask carry the tier colour too; merge_head_material.py merges both masks,
and the head's ramps equal the body's):
- R = the blue cloth (hood, mask, jacket, sleeves, trousers, braided strap): blue hue 195-275 deg, saturation > 0.25;
- G = the black cloth (under-shirt panel, sash, front flap, wraps, tabi, gloves, the hood's crown): dark (max < 0.20)
  and unsaturated, not the scabbard (garment 6: its lacquer stays black in every tier), not the eyes, the stars or the
  skin; closed by 2 texels and blurred 1 texel so neither region leaves a native-coloured outline;
- B = the split-toe boots (black cloth on triangles centred below 14 cm; polish pass 2026-12-01), body only.
Skin (the eye band and fingers), yellow eyes, silver-gold stars and the scabbard keep their paint.
Material classes (texture doc labels): 1 skin, 8 cloth, 9 metal (stars), 6 eye, 11 other (scabbard lacquer).
Rasters per triangle from work/uv_body.npz / uv_head.npz (dump_uv_sets.py). Grading, ramps and the gutter fill follow
in build_runtime.sh."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'meshy/retexture_v1/texture_urls_0'
OUT = ROOT / 'textures'; OUT.mkdir(exist_ok=True)
Image.MAX_IMAGE_PIXELS = None
FOOT_Z = 14            # cm: the split-toe boots below the shin wraps (ankle joint 13.4 cm)


def raster(npz, values, n):
    """Per-texel label of the triangle covering it (255 = no triangle); corners, midpoints and centroid also land."""
    d = np.load(npz); uv = d['uv'] * n; lab = d[values]
    img = np.full((n, n), 255, np.uint8)
    for t, g in zip(uv, lab):
        A, B, C = t
        lo = np.floor(np.minimum(np.minimum(A, B), C)).astype(int); hi = np.ceil(np.maximum(np.maximum(A, B), C)).astype(int)
        x0, y0 = max(lo[0], 0), max(lo[1], 0); x1, y1 = min(hi[0], n - 1), min(hi[1], n - 1)
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        den = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
        if abs(den) > 1e-12:
            l1 = ((B[1] - C[1]) * (xs - C[0]) + (C[0] - B[0]) * (ys - C[1])) / den
            l2 = ((C[1] - A[1]) * (xs - C[0]) + (A[0] - C[0]) * (ys - C[1])) / den
            m = (l1 >= -1e-6) & (l2 >= -1e-6) & (1 - l1 - l2 >= -1e-6)
            img[ys[m].astype(int), xs[m].astype(int)] = g
        for p in (A, B, C, (A + B) / 2, (B + C) / 2, (C + A) / 2, (A + B + C) / 3):
            x, y = int(min(max(p[0], 0), n - 1)), int(min(max(p[1], 0), n - 1))
            img[y, x] = g
    return img


def quad(path, which, mode='RGB'):
    im = Image.open(path).convert(mode); w, h = im.size; s = w // 2
    box = (0, h - s, s, h) if which == 'body' else (w - s, h - s, w, h)
    return im.crop(box)


base4 = Image.open(f'{SRC}_base_color.png'); print('COMPOSE Meshy colour', base4.size)
ao2 = Image.open(OUT / 'ninja_ao_2k.png').convert('L')
for which, pre in (('body', 'ninja'), ('head', 'ninja_head')):
    col = quad(f'{SRC}_base_color.png', which).resize((1024, 1024), Image.LANCZOS)
    col.save(OUT / f'{pre}_basecolor.png')
    quad(f'{SRC}_normal.png', which).resize((1024, 1024), Image.LANCZOS).save(OUT / f'{pre}_normal_1k.png')
    rough = np.asarray(quad(f'{SRC}_roughness.png', which, 'L').resize((1024, 1024), Image.LANCZOS)) / 255.0
    w2, h2 = ao2.size; s2 = w2 // 2
    ao = ao2.crop((0, h2 - s2, s2, h2) if which == 'body' else (w2 - s2, h2 - s2, w2, h2)).resize((1024, 1024), Image.LANCZOS)
    ao.save(OUT / f'{pre}_ao_1k.png')
    ao = np.asarray(ao) / 255.0
    orm = np.stack([ao, np.clip(rough, 0.45, 0.95), np.zeros_like(ao)], -1)
    Image.fromarray((orm * 255 + 0.5).astype(np.uint8)).save(OUT / f'{pre}_mr_1k.png')
    rgb = np.asarray(col, np.float64) / 255.0
    mx = rgb.max(-1); mn = rgb.min(-1)
    sat = np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
    gar = raster(ROOT / f'work/uv_{which}.npz', 'garment', 1024)
    dist, (iy, ix) = ndimage.distance_transform_edt(gar == 255, return_indices=True)
    gar = np.where((gar == 255) & (dist <= 3), gar[iy, ix], gar)
    np.save(ROOT / f'work/garment_{which}_1k.npy', gar)
    isl = gar != 255
    skin = (hue > 5) & (hue < 50) & (sat > 0.25) & (mx > 0.25)
    yellow = (hue > 40) & (hue < 75) & (sat > 0.45) & (mx > 0.45)
    blue = (hue > 195) & (hue < 275) & (sat > 0.25) & isl
    black = (mx < 0.20) & (sat < 0.6) & isl & ~skin & ~np.isin(gar, (2, 5, 6)) & ~blue
    blue = ndimage.binary_closing(blue, iterations=2) & isl & ~skin & ~yellow & (gar != 6)
    black = ndimage.binary_closing(black, iterations=2) & isl & ~skin & ~yellow & ~blue & ~np.isin(gar, (2, 5, 6))
    # polish pass: the split-toe boots (black texels of triangles centred below FOOT_Z) are their own region B, so a
    # tier can colour the shin wraps without turning the feet into bare-looking red feet
    feet = np.zeros_like(black)
    if which == 'body':
        zcm = raster(ROOT / 'work/uv_body.npz', 'zcm', 1024)
        dz, (jy, jx) = ndimage.distance_transform_edt(zcm == 255, return_indices=True)
        zcm = np.where((zcm == 255) & (dz <= 3), zcm[jy, jx], zcm)
        feet = black & (zcm <= FOOT_Z)
        black = black & ~feet
    # edge texels mixing blue and black at 1K: grow each region one texel into the other's dark rim
    wr = ndimage.gaussian_filter(blue.astype(np.float32), 0.8)
    wb = ndimage.gaussian_filter(feet.astype(np.float32), 0.8) * (1 - wr)
    wg = ndimage.gaussian_filter(black.astype(np.float32), 0.8) * (1 - wr) * (1 - wb)
    Rm = Image.fromarray((np.clip(wr, 0, 1) * 255 + 0.5).astype(np.uint8), 'L')
    Gm = Image.fromarray((np.clip(wg, 0, 1) * 255 + 0.5).astype(np.uint8), 'L')
    Bm = Image.fromarray((np.clip(wb, 0, 1) * 255 + 0.5).astype(np.uint8), 'L')
    Image.merge('RGBA', [Rm, Gm, Bm, Image.new('L', Rm.size, 0)]).save(OUT / f'{pre}_region_mask.png')
    tot = max(isl.sum(), 1)
    print('COMPOSED', which, 'blue share', round(float(blue.sum() / tot), 3), 'black share', round(float(black.sum() / tot), 3),
          'feet share', round(float(feet.sum() / tot), 3),
          'skin share', round(float((skin & isl).sum() / tot), 3))
    cls = np.full(gar.shape, 8, np.uint8)
    cls[skin] = 1
    cls[np.isin(gar, (5,)) & ~skin] = 9
    cls[(gar == 2) & yellow] = 6
    cls[gar == 6] = 11
    cls[gar == 255] = 0
    Image.fromarray(cls, 'L').save(OUT / f'{pre}_material_classes.png')
