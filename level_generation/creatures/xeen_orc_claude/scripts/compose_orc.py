#!/usr/bin/env python3
"""Orc texture sets from meshy/retexture_v1 (ONE 4K paint on the uv_orc.py layout: body square in the lower-left 2048
quadrant, head square in the lower-right one). Each quadrant is cut out and downsampled ONCE (Lanczos) to its 1K set
(CLAUDE_CREATURE_TEXTURES.md "Head detail"; merge_head_material.py joins them at runtime):
- colour 1K, normal 1K, ORM 1K (R baked AO from textures/orc_ao_2k.png's matching half, G roughness clamped 0.45-0.95,
  B 0) for the body (orc_*) and the head (orc_head_*);
- region mask (RGBA, both sets, the same channels so the head shares the body's ramps):
  R = the leotard (garment 1), G = the "trousers": skin with thigh+calf+foot weight (the thighs and knees above the
  boots: D40's green trousers, D43's leggings), B = the rest of the skin, A = the "gloves": skin with forearm+hand+finger weight (the shaman's blue gloves, D43; every other skin takes
  the skin's own ramp there). Eyes, tusks, teeth and the boots are in no region (every tier keeps them).
  The glove border is soft (the weight ramp over the forearm), and B + A = 1 on the skin, so tiers without gloves show
  no seam. The jaw stubble (skin texels with saturation < 0.2) stays out of every region. The helmet has no channel (four
  is the engine's limit and the D40/D43 tiers needed trousers and gloves more than a tinted cap): steel in every tier. Masks are padded into the island rims (3 texels) before a 1-texel blur.
- material classes (texture doc labels: 1 skin, 8 cloth/leather, 9 metal, 6 eye, 10 teeth/horn).
Rasters per triangle from work/uv_body.npz / uv_head.npz (dump_uv_orc.py). Grading, ramps and the gutter fill follow
in build_runtime.sh."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'meshy/retexture_v1/texture_urls_0'
OUT = ROOT / 'textures'; OUT.mkdir(exist_ok=True)
Image.MAX_IMAGE_PIXELS = None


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


def padded(npz, key):
    img = raster(npz, key, 1024)
    dist, (iy, ix) = ndimage.distance_transform_edt(img == 255, return_indices=True)
    return np.where((img == 255) & (dist <= 3), img[iy, ix], img)


def quad(path, which, mode='RGB'):
    im = Image.open(path).convert(mode); w, h = im.size; s = w // 2
    box = (0, h - s, s, h) if which == 'body' else (w - s, h - s, w, h)
    return im.crop(box)


base4 = Image.open(f'{SRC}_base_color.png'); print('COMPOSE Meshy colour', base4.size)
ao2 = Image.open(OUT / 'orc_ao_2k.png').convert('L')
share = {}
for which, pre in (('body', 'orc'), ('head', 'orc_head')):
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
    npz = ROOT / f'work/uv_{which}.npz'
    gar = padded(npz, 'garment'); pie = padded(npz, 'piece'); glv = padded(npz, 'glove'); lgv = padded(npz, 'leg')
    np.save(ROOT / f'work/garment_{which}_1k.npy', gar)
    skin = (gar == 0)
    rgb = np.asarray(col, np.float64) / 255.0
    mx = rgb.max(-1); mn = rgb.min(-1); sat = np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0)
    stubble = skin & (sat < 0.2)                     # the grey-white jaw stubble stays out of every region
    sk = (skin & ~stubble).astype(np.float32)
    # gloves: forearm+hand weight 0.35 -> 0.75 (the cuff on the forearm, D43's gauntlets); trousers: leg weight
    # 0.35 -> 0.75 (the thighs and knees above the boots; the hip border lies under the leotard)
    gw = np.where(skin, np.clip((glv.astype(np.float32) - 35) / 40.0, 0, 1), 0)
    lw = np.where(skin, np.clip((lgv.astype(np.float32) - 35) / 40.0, 0, 1), 0)
    gw, lw = [ndimage.gaussian_filter(x, 1.0) * skin for x in (gw, lw)]
    skb = ndimage.gaussian_filter(sk, 1.0)
    R = ndimage.gaussian_filter((gar == 1).astype(np.float32), 1.0)
    G = skb * lw; A = skb * gw * (1 - lw); B = skb * np.clip(1 - lw - gw * (1 - lw), 0, 1)
    mask = np.stack([R, G, B, A], -1)
    Image.fromarray((np.clip(mask, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(OUT / f'{pre}_region_mask.png')
    isl = gar != 255
    share[which] = {k: round(float((v > 0.5).sum() / max(isl.sum(), 1)), 3) for k, v in zip('RGBA', (R, G, B, A))}
    cls = np.zeros(gar.shape, np.uint8)
    cls[skin] = 1; cls[gar == 1] = 8; cls[gar == 3] = 8; cls[pie == 4] = 9
    cls[np.isin(pie, (7, 8))] = 6; cls[np.isin(pie, (5, 6, 9, 10, 11, 12, 13, 14, 15))] = 10
    cls[~isl] = 0
    Image.fromarray(cls, 'L').save(OUT / f'{pre}_material_classes.png')
print('COMPOSED region shares of the islands (R leotard, G trousers, B skin, A gloves)', share)
