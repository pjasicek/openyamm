#!/usr/bin/env python3
"""Ogre texture sets from meshy/retexture_v1 (ONE 4K paint on the uv_ogre.py layout: body square in the lower-left
2048 quadrant, head square in the lower-right one; the giant's compose_giant.py). Each quadrant is cut out and
downsampled ONCE (Lanczos) to its 1K set (body 1K + head 1K; merge_head_material.py joins them at runtime):
- colour 1K, normal 1K, ORM 1K (R baked AO from textures/ogre_ao_2k.png's matching quadrant, G roughness clamped
  0.45-0.95, B 0) for the body (ogre_*) and the head (ogre_head_*);
- region masks (RGBA, the same four regions on both sets; the tiers in tier_ramps_ogre.py):
    R fur: every texel of the fur tunic (garment 1);
    G skin: the skin shell (garment 0) apart from the claws and the lips;
    B claws: the yellow nails and toe claws on the skin shell (hue 35-75, saturation > 0.45, value > 0.40);
    A eyes: the coloured iris texels of the two eye pieces (P02/P03: saturation > 0.12, value < 0.85);
  the red lips (hue < 20 or > 330, saturation > 0.40 on the head), the eye whites and the teeth keep their paint.
- material classes (texture doc labels: 1 skin, 2 fur, 4 claw, 5 tooth, 6 eye, 11 other).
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
ao2 = Image.open(OUT / 'ogre_ao_2k.png').convert('L')
EYES = (2, 3)
for which, pre in (('body', 'ogre'), ('head', 'ogre_head')):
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
    gar = fill_rims(raster(npz, 'garment', N)); pie = fill_rims(raster(npz, 'piece', N))
    np.save(ROOT / f'work/garment_{which}_1k.npy', gar)
    isl = gar != 255
    fur = isl & (gar == 1)
    claw = isl & (gar == 0) & (hue > 35) & (hue < 75) & (sat > 0.45) & (mx > 0.40)
    claw = ndimage.binary_closing(ndimage.binary_opening(claw, iterations=1), iterations=1) & isl & (gar == 0)
    lips = isl & (gar == 0) & ((hue < 20) | (hue > 330)) & (sat > 0.40) if which == 'head' else np.zeros_like(isl)
    eye = isl & (gar == 2) & np.isin(pie, EYES) & (sat > 0.12) & (mx < 0.85)
    skin = isl & (gar == 0) & ~claw & ~lips
    order = {'fur': fur, 'claw': claw, 'eye': eye & ~claw, 'skin': skin & ~claw}
    soft = {k: ndimage.gaussian_filter(v.astype(np.float32), 0.8) * isl for k, v in order.items()}
    tot = np.maximum(sum(soft.values()), 1.0)
    chan = [soft['fur'] / tot, soft['skin'] / tot, soft['claw'] / tot, soft['eye'] / tot]
    Image.merge('RGBA', [Image.fromarray((np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8), 'L') for c in chan]).save(
        OUT / f'{pre}_region_mask.png')
    share = {k: round(float(v.sum() / max(isl.sum(), 1)), 3) for k, v in order.items()}
    share['lips'] = round(float(lips.sum() / max(isl.sum(), 1)), 3)
    print(f'COMPOSED {which}: region shares of the islands', share)
    cls = np.full(gar.shape, 11, np.uint8)
    cls[order['skin'] | lips] = 1; cls[fur] = 2; cls[claw] = 4
    cls[isl & (gar == 2)] = 5; cls[isl & (gar == 2) & np.isin(pie, EYES)] = 6
    cls[~isl] = 0
    Image.fromarray(cls, 'L').save(OUT / f'{pre}_material_classes.png')
