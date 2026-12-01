#!/usr/bin/env python3
"""Evil Archer texture sets from meshy/retexture_v1 (ONE 4K paint on the uv_archer.py layout: body square in the
lower-left 2048 quadrant, head square in the lower-right one; xeen_sorc_claude/scripts/compose_sorc.py's route). Each
quadrant is cut out and downsampled ONCE (Lanczos) to its 1K set (body 1K + head 1K; merge_head_material.py joins
them at runtime):
- colour 1K, normal 1K, ORM 1K (R baked AO from textures/archer_ao_2k.png's matching quadrant, G roughness clamped
  0.45-0.95, B 0) for the body (archer_*) and the head (archer_head_*);
- region mask (body only), one channel per tier region (CLAUDE_CREATURE_TEXTURES.md; tier_ramps_archer.py):
  R = the capelet (garment 7, the whole shell: the tan suede, B purple, C near-black violet),
  G = the jerkin (torso shell P00 without the bare arms: triangles whose mean arm weight is under 50 %, and without
  the belt band (buckle height +-3.5 cm) and the teal hem trim (hue 150-200)),
  B = the breeches (legs shell P02, dark texels (value < 0.32) above 0.38 m, so the bare shins stay skin);
  the head set has no region (face, hair and eyes are kept in every tier);
- material classes (texture doc labels: 1 skin, 2 hair, 8 cloth/leather, 9 metal, 6 eye, 11 other);
- bow and arrow normal/ORM (flat normal, roughness 0.6/0.5; their colour is make_bow.py's);
- textures/archer_swatches.json: the bowstring texel (the palest low-saturation texel of the quiver's fletching) and
- work/hood_swatch.json: the largest axis-aligned rectangle of clean suede (no strap shadow, no dark notch) inside the
  biggest capelet island (body-set UV space,
  glTF v-up for Blender), for make_hood.py.
Rasters per triangle from work/uv_body.npz / uv_head.npz (dump_uv_sets.py). Grading, ramps and the gutter fill follow
in build_runtime.sh."""
import json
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
            img[ys[m].astype(int), xs[m].astype(int)] = min(int(g), 254)
        for p in (A, B, C, (A + B) / 2, (B + C) / 2, (C + A) / 2, (A + B + C) / 3):
            x, y = int(min(max(p[0], 0), n - 1)), int(min(max(p[1], 0), n - 1))
            img[y, x] = min(int(g), 254)
    return img


def rim(img):
    """Texels within 3 px of a triangle that the centre test missed take the nearest triangle's label."""
    dist, (iy, ix) = ndimage.distance_transform_edt(img == 255, return_indices=True)
    return np.where((img == 255) & (dist <= 3), img[iy, ix], img)


def quad(path, which, mode='RGB'):
    im = Image.open(path).convert(mode); w, h = im.size; s = w // 2
    box = (0, h - s, s, h) if which == 'body' else (w - s, h - s, w, h)
    return im.crop(box)


base4 = Image.open(f'{SRC}_base_color.png'); print('COMPOSE Meshy colour', base4.size)
ao2 = Image.open(OUT / 'archer_ao_2k.png').convert('L')
for which, pre in (('body', 'archer'), ('head', 'archer_head')):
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
    gar = rim(raster(npz, 'garment', N)); pie = rim(raster(npz, 'piece', N))
    np.save(ROOT / f'work/garment_{which}_1k.npy', gar)
    cls = np.full(gar.shape, 11, np.uint8)
    if which == 'body':
        zcm = rim(raster(npz, 'zcm', N)); armw = rim(raster(npz, 'armw', N))
        d = np.load(npz)
        bz = int(np.median(d['zcm'][d['piece'] == 13])) if (d['piece'] == 13).any() else 110
        isl = gar != 255
        capelet = (gar == 7)
        teal = (hue > 150) & (hue < 200) & (sat > 0.25)
        jerkin = (pie == 0) & (armw < 50) & ~((zcm >= bz - 4) & (zcm <= bz + 4)) & ~teal
        jerkin = ndimage.binary_opening(jerkin, iterations=1) & isl
        breeches = (pie == 2) & (mx < 0.32) & (zcm >= 38)
        breeches = ndimage.binary_closing(ndimage.binary_opening(breeches, iterations=1), iterations=2) & (pie == 2)
        regions = []
        for m_ in (capelet, jerkin, breeches):
            regions.append(ndimage.gaussian_filter(m_.astype(np.float32), 1.0) * isl)
        mask = np.stack(regions + [np.zeros((N, N), np.float32)], -1)
        Image.fromarray((np.clip(mask, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(OUT / 'archer_region_mask.png')
        tot = max(isl.sum(), 1)
        print('COMPOSED body: region shares of the islands capelet', round(float(capelet.sum() / tot), 3), 'jerkin',
              round(float(jerkin.sum() / tot), 3), 'breeches', round(float(breeches.sum() / tot), 3), '| belt z cm', bz)
        cls[(gar == 0)] = 1
        cls[capelet | jerkin | breeches] = 8
        cls[(pie == 7) | (pie == 8) | (gar == 6)] = 8                  # boots, strap
        cls[gar == 5] = 8                                              # quiver and arrows (wood, leather)
        cls[(gar == 4) & (sat < 0.25)] = 9                             # buckle
        # bowstring swatch: the palest low-saturation texel of the quiver group (arrow fletching), deep inside its island
        cand = (gar == 5) & (sat < 0.2) & (mx > 0.6)
        inner = ndimage.binary_erosion(gar == 5, iterations=2)
        cand &= inner
        if cand.any():
            ys, xs = np.where(cand); k = int(np.argmax(mx[ys, xs]))
            sy, sx = int(ys[k]), int(xs[k])
        else:
            ys, xs = np.where(inner); sy, sx = int(ys[0]), int(xs[0])
        (OUT / 'archer_swatches.json').write_text(json.dumps({'string_uv': [(sx + 0.5) / N, 1 - (sy + 0.5) / N],
                                                              'string_rgb': [int(255 * c) for c in rgb[sy, sx]]}, indent=1) + '\n')
        # hood swatch: biggest capelet island, largest inner rectangle (row-histogram method)
        lab, nl = ndimage.label(capelet)
        big = lab == (1 + int(np.argmax(ndimage.sum(capelet, lab, range(1, nl + 1)))))
        # only clean suede: the strap's painted shadow and the dags' dark notches stay out (their dark band tiled across
        # the cape as a zigzag)
        lum_ = rgb @ np.array([0.2126, 0.7152, 0.0722])
        clean = lum_ > 0.8 * float(np.median(lum_[big]))
        big = ndimage.binary_erosion(big & ndimage.binary_opening(clean, iterations=2), iterations=4)
        best, hist = (0, None), np.zeros(N, int)
        for y in range(N):
            hist = np.where(big[y], hist + 1, 0)
            stack = []
            for x in range(N + 1):
                h = hist[x] if x < N else 0
                start = x
                while stack and stack[-1][1] >= h:
                    s0, hh = stack.pop()
                    if hh * (x - s0) > best[0] and hh >= 24 and (x - s0) >= 24:
                        best = (hh * (x - s0), (s0, y - hh + 1, x, y + 1))
                    start = s0
                stack.append((start, h))
        x0, y0, x1, y1 = (int(v) for v in best[1])
        # glTF image rows run down; Blender UV v runs up
        rect = [x0 / N, 1 - y1 / N, x1 / N, 1 - y0 / N]
        (ROOT / 'work/hood_swatch.json').write_text(json.dumps({'rect': rect, 'texels': [x1 - x0, y1 - y0]}, indent=1) + '\n')
        print('COMPOSED swatches: string texel', (sx, sy), 'hood rectangle texels', (x1 - x0, y1 - y0))
    else:
        cls[gar == 0] = 1
        cls[gar == 1] = 2
        eyes = (pie == 11) | (pie == 12)
        cls[eyes] = 6
    cls[gar == 255] = 0
    Image.fromarray(cls, 'L').save(OUT / f'{pre}_material_classes.png')
# bow and arrow: flat normal, ORM (AO 1, roughness, metal 0)
for name, rgh in (('bow', 0.6), ('arrow', 0.5)):
    sb = Image.open(OUT / 'props' / f'{name}_basecolor.png'); w, h = sb.size
    Image.new('RGB', (w, h), (128, 128, 255)).save(OUT / f'archer_{name}_normal.png')
    Image.new('RGB', (w, h), (255, int(255 * rgh), 0)).save(OUT / f'archer_{name}_mr.png')
print('COMPOSED done')
