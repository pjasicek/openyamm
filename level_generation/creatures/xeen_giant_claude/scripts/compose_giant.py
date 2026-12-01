#!/usr/bin/env python3
"""Giant texture sets from meshy/retexture_v1 (ONE 4K paint on the uv_giant.py layout: body square in the lower-left
2048 quadrant, head square in the lower-right one). Each quadrant is cut out and downsampled ONCE (Lanczos) to its 1K
set (CLAUDE_CREATURE_TEXTURES.md "Head detail": body 1K + head 1K; merge_head_material.py joins them at runtime):
- colour 1K, normal 1K, ORM 1K (R baked AO from textures/giant_ao_2k.png's matching quadrant, G roughness clamped
  0.45-0.95, B 0) for the body (giant_*) and the head (giant_head_*);
- region masks (RGBA, the same four regions on both sets; the tiers in tier_ramps_giant.py):
    R trousers: the magenta-purple cloth (hue 255-345, saturation > 0.25) on the shell, the waist flaps and the hems;
    G skin: the orange skin (hue 5-50, saturation > 0.40, value > 0.30) on the shell and the head;
    B hair: every texel of the hair cards (garment 1: beard, eyebrows, ear tufts) and dark (value < 0.22) low-saturation
      texels on the head shell next to them;
    A arm bands: low-saturation grey (saturation < 0.20, value 0.22-0.85) on the shell's upper arms (centre 1.25-1.62 m,
      |x| > 0.27 m);
  the leather hand wraps, the rope belt, eyes, teeth and nails keep their paint in every tier.
- material classes (texture doc labels: 1 skin, 2 hair, 8 cloth/leather, 9 metal, 6 eye/teeth, 11 other).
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
N = 1024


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


def fill_rims(img):
    dist, (iy, ix) = ndimage.distance_transform_edt(img == 255, return_indices=True)
    return np.where((img == 255) & (dist <= 3), img[iy, ix], img)


def quad(path, which, mode='RGB'):
    im = Image.open(path).convert(mode); w, h = im.size; s = w // 2
    box = (0, h - s, s, h) if which == 'body' else (w - s, h - s, w, h)
    return im.crop(box)


base4 = Image.open(f'{SRC}_base_color.png'); print('COMPOSE Meshy colour', base4.size)
ao2 = Image.open(OUT / 'giant_ao_2k.png').convert('L')
for which, pre in (('body', 'giant'), ('head', 'giant_head')):
    col = quad(f'{SRC}_base_color.png', which).resize((N, N), Image.LANCZOS)
    col.save(OUT / f'{pre}_basecolor.png')
    quad(f'{SRC}_normal.png', which).resize((N, N), Image.LANCZOS).save(OUT / f'{pre}_normal_1k.png')
    rough = np.asarray(quad(f'{SRC}_roughness.png', which, 'L').resize((N, N), Image.LANCZOS)) / 255.0
    w2, h2 = ao2.size; s2 = w2 // 2
    ao = ao2.crop((0, h2 - s2, s2, h2) if which == 'body' else (w2 - s2, h2 - s2, w2, h2)).resize((N, N), Image.LANCZOS)
    ao.save(OUT / f'{pre}_ao_1k.png')
    ao = np.asarray(ao) / 255.0
    orm = np.stack([ao, np.clip(rough, 0.45, 0.95), np.zeros_like(ao)], -1)
    Image.fromarray((orm * 255 + 0.5).astype(np.uint8)).save(OUT / f'{pre}_mr_1k.png')
    rgb = np.asarray(col, np.float64) / 255.0
    mx = rgb.max(-1); mn = rgb.min(-1)
    sat = np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
    npz = ROOT / f'work/uv_{which}.npz'
    gar = fill_rims(raster(npz, 'garment', N)); zcm = fill_rims(raster(npz, 'zcm', N)); xcm = fill_rims(raster(npz, 'xcm', N))
    np.save(ROOT / f'work/garment_{which}_1k.npy', gar)
    isl = gar != 255
    cloth = isl & np.isin(gar, (0, 6, 8)) & (hue > 255) & (hue < 345) & (sat > 0.25)
    skin = isl & np.isin(gar, (0,)) & (hue > 5) & (hue < 50) & (sat > 0.40) & (mx > 0.30)
    hair = isl & (gar == 1)
    if which == 'head':
        hair |= isl & (gar == 0) & (mx < 0.22) & (sat < 0.5) & ndimage.binary_dilation(hair, iterations=4)
    band = isl & (gar == 0) & (sat < 0.20) & (mx > 0.22) & (mx < 0.85) & (zcm >= 125) & (zcm <= 162) & (xcm >= 27)
    band = ndimage.binary_closing(ndimage.binary_opening(band, iterations=1), iterations=2) & isl & (gar == 0)
    # a smooth one-texel edge so the tiers show no outline; regions never overlap (hair > band > cloth > skin)
    order = {'hair': hair, 'band': band & ~hair, 'cloth': cloth & ~hair & ~band, 'skin': skin & ~hair & ~band & ~cloth}
    soft = {k: ndimage.gaussian_filter(v.astype(np.float32), 0.8) * isl for k, v in order.items()}
    tot = np.maximum(sum(soft.values()), 1.0)
    chan = [soft['cloth'] / tot, soft['skin'] / tot, soft['hair'] / tot, soft['band'] / tot]
    Image.merge('RGBA', [Image.fromarray((np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8), 'L') for c in chan]).save(
        OUT / f'{pre}_region_mask.png')
    share = {k: round(float(v.sum() / max(isl.sum(), 1)), 3) for k, v in order.items()}
    print(f'COMPOSED {which}: region shares of the islands', share)
    cls = np.full(gar.shape, 11, np.uint8)
    cls[order['skin']] = 1; cls[order['hair']] = 2; cls[order['cloth']] = 8; cls[order['band']] = 9
    cls[isl & (gar == 0) & (hue > 5) & (hue < 50) & (sat > 0.2) & (mx < 0.5) & ~order['skin']] = 8   # leather wraps
    cls[isl & (gar == 6) & ~order['cloth']] = 8                                                     # rope belt
    cls[isl & (gar == 2)] = 6
    cls[~isl] = 0
    Image.fromarray(cls, 'L').save(OUT / f'{pre}_material_classes.png')
