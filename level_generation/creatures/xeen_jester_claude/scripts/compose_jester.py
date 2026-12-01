#!/usr/bin/env python3
"""Jester texture sets from meshy/retexture_v1 (ONE 4K paint on the uv_jester.py layout: body square in the lower-left
2048 quadrant, head square in the lower-right one), the ninja's route (compose_ninja.py). Each quadrant is cut out and
downsampled ONCE (Lanczos) to its 1K set: colour, normal, ORM (R baked AO from textures/jester_ao_2k.png's matching
half, G roughness clamped 0.45-0.95, B 0) for the body (jester_*) and the head (jester_head_*).
Region masks (body and head; merge_head_material.py merges both, and the head's ramps equal the body's):
- R = the diamond check (suit and cap): unsaturated texels (saturation < 0.22) of the skin shell, not the boots;
- G = bare skin (face, neck opening, hands): brown hue 5-48 deg, saturation > 0.22, not the lips, boots or bells;
- B = the boots (texels of triangles centred below BOOT_Z with saturation >= 0.15), body only;
- A = the small parts the opaque tier keeps as painted but the spectral tier recolours: bells and clappers (pieces
  1-6), eyes, teeth and tongue (7-11) and the red lips (hue < 14 or > 330 deg, saturation > 0.35, head set).
Each region is closed by 2 texels and feathered 0.8 texel, in priority order R, B, A, G, so no texel keeps a
native-coloured outline. The body set also gets the juggling balls' three colour swatches in free texels
(region A). Grading, ramps and the gutter fill follow in build_runtime.sh."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'meshy/retexture_v1/texture_urls_0'
OUT = ROOT / 'textures'; OUT.mkdir(exist_ok=True)
Image.MAX_IMAGE_PIXELS = None
BOOT_Z = 24            # cm: the boots' rolled cuffs end about 20 cm up
SW = 14                # texels: a juggling ball's swatch in the body set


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


def grown(img, n=3):
    dist, (iy, ix) = ndimage.distance_transform_edt(img == 255, return_indices=True)
    return np.where((img == 255) & (dist <= n), img[iy, ix], img)


def quad(path, which, mode='RGB'):
    im = Image.open(path).convert(mode); w, h = im.size; s = w // 2
    box = (0, h - s, s, h) if which == 'body' else (w - s, h - s, w, h)
    return im.crop(box)


base4 = Image.open(f'{SRC}_base_color.png'); print('COMPOSE Meshy colour', base4.size)
ao2 = Image.open(OUT / 'jester_ao_2k.png').convert('L')
for which, pre in (('body', 'jester'), ('head', 'jester_head')):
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
    pie = grown(raster(ROOT / f'work/uv_{which}.npz', 'piece', 1024))
    np.save(ROOT / f'work/piece_{which}_1k.npy', pie)
    isl = pie != 255
    zcm = grown(raster(ROOT / f'work/uv_{which}.npz', 'zcm', 1024))
    small = isl & (pie >= 1) & (pie <= 11)
    lips = (which == 'head') & isl & (pie == 0) & ((hue < 14) | (hue > 330)) & (sat > 0.35) & (mx > 0.25)
    boots = isl & (pie == 0) & (zcm <= BOOT_Z) & (sat >= 0.15)
    check = isl & (pie == 0) & (sat < 0.22) & ~boots
    skin = isl & (pie == 0) & (hue > 5) & (hue < 48) & (sat > 0.22) & ~boots & ~lips
    misc = small | lips
    close = lambda m: ndimage.binary_closing(m, iterations=2) & isl
    check = close(check) & ~small; boots = close(boots) & ~check & ~small
    misc = close(misc) & ~check & ~boots
    skin = close(skin) & ~check & ~boots & ~misc
    rest = isl & ~(check | boots | misc | skin)
    wr = ndimage.gaussian_filter(check.astype(np.float32), 0.8)
    wb = ndimage.gaussian_filter(boots.astype(np.float32), 0.8) * (1 - wr)
    wa = ndimage.gaussian_filter(misc.astype(np.float32), 0.8) * (1 - wr) * (1 - wb)
    wg = ndimage.gaussian_filter((skin | rest).astype(np.float32), 0.8) * (1 - wr) * (1 - wb) * (1 - wa)
    if which == 'body':
        # the juggling balls' swatches: three SW x SW texel squares in free texels (at least SW / 2 + 4 texels from any
        # island), painted with the ball colours (lighter centre); region A only (the opaque tier keeps them, the
        # spectral tier makes them pale); flat normal, rough 0.35; work/ball_swatches.json for export_runtime.py
        # and work/uv_body_balls.npz (the body triangles + two per swatch) so gutter_fill.py keeps them
        free = ndimage.distance_transform_edt(~isl)
        yy_, xx_ = np.mgrid[0:1024, 0:1024]
        free = np.minimum(free, np.minimum(np.minimum(yy_, 1023 - yy_), np.minimum(xx_, 1023 - xx_)) - 2)   # off the edges
        cols = [(196, 28, 24), (40, 150, 46), (34, 64, 196)]
        sw, tris = [], []
        img = np.asarray(Image.open(OUT / f'{pre}_basecolor.png').convert('RGB')).copy()
        nrm = np.asarray(Image.open(OUT / f'{pre}_normal_1k.png').convert('RGB')).copy()
        ormi = np.asarray(Image.open(OUT / f'{pre}_mr_1k.png').convert('RGB')).copy()
        for c in cols:
            y, x = np.unravel_index(np.argmax(free), free.shape)
            if free[y, x] < SW / 2 + 4:
                raise SystemExit('no free texels for a ball swatch')
            x0, y0 = int(x - SW // 2), int(y - SW // 2)
            yy, xx = np.mgrid[0:SW, 0:SW]; r = np.hypot(xx - SW / 2 + 0.5, yy - SW / 2 + 0.5) / (SW / 2)
            shade = np.clip(1.15 - 0.45 * r, 0.6, 1.15)[..., None]
            img[y0:y0 + SW, x0:x0 + SW] = np.clip(np.array(c)[None, None, :] * shade, 0, 255).astype(np.uint8)
            nrm[y0:y0 + SW, x0:x0 + SW] = (128, 128, 255); ormi[y0:y0 + SW, x0:x0 + SW] = (255, 89, 0)
            box = np.zeros_like(isl); box[y0:y0 + SW, x0:x0 + SW] = True
            wr[box] = 0; wg[box] = 0; wb[box] = 0; wa[box] = 1
            free[max(0, y0 - SW):y0 + 2 * SW, max(0, x0 - SW):x0 + 2 * SW] = 0
            u0, v0, s_ = (x0 + 1) / 1024, (y0 + 1) / 1024, (SW - 2) / 1024
            sw.append([u0, v0, s_])
            q = np.array([[u0, v0], [u0 + s_, v0], [u0 + s_, v0 + s_], [u0, v0 + s_]])
            tris += [q[[0, 1, 2]], q[[0, 2, 3]]]
        Image.fromarray(img).save(OUT / f'{pre}_basecolor.png')
        Image.fromarray(nrm).save(OUT / f'{pre}_normal_1k.png'); Image.fromarray(ormi).save(OUT / f'{pre}_mr_1k.png')
        import json
        json.dump(sw, open(ROOT / 'work/ball_swatches.json', 'w'))
        d = dict(np.load(ROOT / 'work/uv_body.npz'))
        d['uv'] = np.concatenate([d['uv'], np.array(tris)])
        for k in ('garment', 'piece', 'zcm'):
            d[k] = np.concatenate([d[k], np.full(len(tris), 0 if k != 'piece' else 12)])
        np.savez(ROOT / 'work/uv_body_balls.npz', **d)
        print('SWATCHES', sw)
    ch = [Image.fromarray((np.clip(w, 0, 1) * 255 + 0.5).astype(np.uint8), 'L') for w in (wr, wg, wb, wa)]
    Image.merge('RGBA', ch).save(OUT / f'{pre}_region_mask.png')
    tot = max(isl.sum(), 1)
    print('COMPOSED', which, {k: round(float(v.sum() / tot), 3) for k, v in
                              (('check', check), ('skin', skin), ('boots', boots), ('misc', misc), ('unclassed->skin', rest))})
