#!/usr/bin/env python3
"""Outlaw step 4 masters (2026-12-11): one tier's no-cloak masters (references_hd/nocloak_<tier>/, L1, conformed to
references_hd/nocloak_base/) into requests/masters_<tier>_nocloak/, and requests/retexture_body_<tier>_nocloak.json on
the no-cape upload (texturing/uv_rob1_body_nocloak_upload.glb, scripts/nocloak_upload.py; meshy-7, original UV, PBR,
4k; front, left, back, right as the earlier body jobs).
- alpha < 16 -> 0 with the RGB zeroed (the lane's haze rule);
- the dagger sheath (reviewers of nocloak_a: in 00, 01 and 03 the painted sheath runs about 30 px past the mesh
  sheath's tip and up to 20 px wider, onto the vest): the mesh sheath (LOD0 body component 491 of the cut base,
  196 triangles, y 1.006-1.161 m) is rasterised with each view's fitted camera (work/nocloak/cameras.json, the
  cameras of nocloak_base). Sheath-coloured paint (brown leather or brass) below the belt (world y < 1.09 m), outside
  the mesh sheath (2 px margin), within 45 px of it and connected to the sheath paint on it, not on an arm or hand,
  is the overhang. The overhang (grown 2 px, and with the darker texels (value < 0.2: outline, cast shadow) within
  6 px of it) is filled from the surrounding vest paint (a
  membrane fill: each texel the mean of its fill and vest neighbours; the sheath's own pixels are not used), so the
  silhouette stays equal to the base's and Meshy sees vest there. Not made transparent: the overhang lies inside the
  figure, and a hole there would show Meshy the background inside the body.
Writes a check sheet work/nocloak/sheath_trim_<tier>.png.
Usage (project folder): prep_nocloak_masters.py <tier> [view ...]   (views to trim; default 00 01 03; "none": no trim.
B's sheath paint already ends at the mesh sheath (01: 8 px), and in 03 its brown pouch would read as overhang)"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts'))
from glb import Glb  # noqa: E402
from cloak_cut import _components  # noqa: E402
import nocloak_cam as NC  # noqa: E402

TIER = sys.argv[1]
TRIM = sys.argv[2:] or ['00', '01', '03']
VIEWS = ('00_three_quarter', '01_front', '02_back', '03_left', '04_right')
SRC = HERE / 'references_hd' / f'nocloak_{TIER}'
OUT = HERE / 'requests' / f'masters_{TIER}_nocloak'
UPLOAD = 'texturing/uv_rob1_body_nocloak_upload.glb'
BELT_Y = 1.09
ARM_KEYS = ('UpperArm', 'Forearm', 'Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
os.makedirs(OUT, exist_ok=True)

g = Glb(str(HERE / 'work' / 'nocloak' / 'base_nocloak.glb'))
doc = g.doc
pr = doc['meshes'][0]['primitives'][0]
P = g.accessor(pr['attributes']['POSITION']).astype(float)
T = g.accessor(pr['indices']).reshape(-1, 3)
J = g.accessor(pr['attributes']['JOINTS_0'])
W = g.accessor(pr['attributes']['WEIGHTS_0']).astype(float)
names = [n.get('name') for n in doc['nodes']]
jn = [names[j] for j in doc['skins'][0]['joints']]
dom = np.array([jn[j] for j in J[np.arange(len(J)), np.argmax(W, 1)]])
lab = _components(P, T)
# the sheath: the piece whose bind-pose box is the sheath's (x 0.05-0.15, y 1.0-1.17, in front of the hips)
cand = []
for c in np.unique(lab[np.unique(T)]):
    v = np.flatnonzero(lab == c)
    lo, hi = P[v].min(0), P[v].max(0)
    if 0.98 < lo[1] < 1.03 and 1.14 < hi[1] < 1.18 and lo[0] > 0.0 and (hi - lo)[1] > 0.12:
        cand.append((c, len(v)))
assert len(cand) == 1, cand
sheath_v = lab == cand[0][0]
sheath_t = sheath_v[T].all(1)
arm_t = np.array([any(k in d for k in ARM_KEYS) for d in dom])[T].any(1)
print('sheath component', cand[0][0], 'triangles', int(sheath_t.sum()))
cams = json.load(open(HERE / 'work' / 'nocloak' / 'cameras.json'))['views']


def hsv(rgb):
    return np.asarray(Image.fromarray(rgb).convert('HSV'), np.float64) / 255


def membrane(img, fill, fixed):
    """Fill `fill` pixels from neighbours in `fill` or `fixed` only (Jacobi iterations, in a window round them)."""
    if not fill.any():
        return img
    ys, xs = np.nonzero(fill)
    y0, y1, x0, x1 = max(ys.min() - 8, 0), ys.max() + 9, max(xs.min() - 8, 0), xs.max() + 9
    out = img.copy()
    out[y0:y1, x0:x1] = _membrane(img[y0:y1, x0:x1], fill[y0:y1, x0:x1], fixed[y0:y1, x0:x1])
    return out


def _membrane(img, fill, fixed):
    out = img.astype(np.float64).copy()
    out[fill] = 0
    src = fill | fixed
    k = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], np.float64)
    out[fill] = np.array([np.mean(img[fixed & ndimage.binary_dilation(fill, iterations=3)], 0)])
    for _ in range(600):
        num = np.stack([ndimage.convolve(out[..., c] * src, k, mode='constant') for c in range(3)], -1)
        den = ndimage.convolve(src.astype(np.float64), k, mode='constant')[..., None]
        new = num / np.maximum(den, 1e-6)
        out[fill] = new[fill]
    return np.clip(out.round(), 0, 255).astype(np.uint8)


rows = []
for view in VIEWS:
    im = np.array(Image.open(SRC / f'{view}.png').convert('RGBA'))
    zero = im[..., 3] < 16
    im[zero] = 0
    msg = f'{view}: transparent px zeroed {int(zero.sum())}'
    if view[:2] in TRIM:
        cam = cams[view]
        S = NC.raster_cam(P[T[sheath_t]], cam)
        A = NC.raster_cam(P[T[arm_t]], cam)
        _, by = NC.project(np.array([[0.1, BELT_Y, 0.0]]), cam['phi'], np.array(cam['centre']), cam['pixel_m'],
                           cam.get('elevation', 0))
        h = hsv(im[..., :3])
        hue, sat, val = h[..., 0] * 360, h[..., 1], h[..., 2]
        brown = (hue >= 5) & (hue <= 45) & (sat > 0.25) & (val > 0.06) & (val < 0.75)
        brass = (hue >= 25) & (hue <= 60) & (sat > 0.3) & (val > 0.35)
        paint = (brown | brass) & (im[..., 3] >= 128)
        near = ndimage.binary_dilation(S, iterations=45)
        out_s = ~ndimage.binary_dilation(S, iterations=2)
        yy = np.arange(im.shape[0])[:, None] >= by[0]
        lab2, _ = ndimage.label(paint & near & ~A)
        keep_ids = np.unique(lab2[S & (lab2 > 0)])
        over = np.isin(lab2, keep_ids) & (lab2 > 0) & out_s & yy & ~A
        over = ndimage.binary_opening(over, iterations=1)
        # with it the sheath's dark outline and cast shadow next to it (value < 0.2 within 6 px)
        zone = ndimage.binary_dilation(over, iterations=6) & yy
        fill = (ndimage.binary_dilation(over, iterations=2) | (zone & (paint | (val < 0.2)))) & \
            ~ndimage.binary_dilation(S, iterations=1) & ~A & (im[..., 3] >= 128)
        vest = (im[..., 3] >= 128) & ~fill & ~ndimage.binary_dilation(S, iterations=1) & ~A
        before = im.copy()
        im[..., :3] = membrane(im[..., :3], fill, vest)
        msg += f'; sheath overhang {int(over.sum())} px, filled {int(fill.sum())} px (below row {by[0]:.0f})'
        ys, xs = np.nonzero(ndimage.binary_dilation(S, iterations=50))
        box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        mark = before[..., :3].copy()
        mark[fill] = (mark[fill] * 0.4 + np.array([0, 90, 255]) * 0.6).astype(np.uint8)
        edge = S & ~ndimage.binary_erosion(S)
        mark[edge] = (255, 255, 0)
        tiles = [Image.fromarray(x).crop(box) for x in (before[..., :3], mark, im[..., :3])]
        rows.append(tiles)
    Image.fromarray(im).save(OUT / f'{view}.png')
    print(msg)
if rows:
    w, h = max(t.width for r in rows for t in r), max(t.height for r in rows for t in r)
    sheet = Image.new('RGB', (3 * w * 2, len(rows) * h * 2), (128, 128, 128))
    for i, r in enumerate(rows):
        for j, t in enumerate(r):
            sheet.paste(t.resize((t.width * 2, t.height * 2), Image.NEAREST), (j * w * 2, i * h * 2))
    sheet.save(HERE / 'work' / 'nocloak' / f'sheath_trim_{TIER}.png')
req = {
    'model_url': f'@file:{UPLOAD}',
    'multiview_image_urls': [f'@file:requests/masters_{TIER}_nocloak/{n}.png'
                             for n in ('01_front', '03_left', '02_back', '04_right')],
    'ai_model': 'meshy-7',
    'enable_original_uv': True,
    'enable_pbr': True,
    'texture_resolution': '4k',
    'target_formats': ['glb'],
}
with open(HERE / 'requests' / f'retexture_body_{TIER}_nocloak.json', 'w') as f:
    json.dump(req, f, indent=1)
print('WROTE', HERE / 'requests' / f'retexture_body_{TIER}_nocloak.json')
