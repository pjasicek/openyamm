#!/usr/bin/env python3
"""Lane L6: calm Meshy's cellular "crackle" on skin (dark cell lines read as cracked leather on faces and hands) in a
tier's graded colour, before l6_finalize.py. Skin texels: the colour's hue, saturation and value inside the given
ranges, on LOD0 triangles weighted mostly to the head or hand bones (or above a height). Inside that mask (feathered
3 px) the colour becomes blend x gaussian(sigma) + (1 - blend) x colour, so cell lines fade while form-scale shading
(brows, eye sockets, lips: larger than sigma) stays; eyes and teeth (bright, desaturated) are outside the hue range.
The graded image is kept as textures/rob_<t>_raw_graded_crackle.png (once) and overwritten.
Writes review/paint/<t>_skin_mask.png.
Usage: l6_skin_smooth.py <family> <tier> [--hue 0 40] [--sat 0.25 0.95] [--val 0.05 0.75] [--sigma 2.5] [--blend 0.8]
                         [--ymin 1.4] [--close 7]"""
import argparse
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

CREATURES = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
ap = argparse.ArgumentParser()
ap.add_argument('family')
ap.add_argument('tier')
ap.add_argument('--hue', nargs=2, type=float, default=[0, 40])
ap.add_argument('--sat', nargs=2, type=float, default=[0.25, 0.95])
ap.add_argument('--val', nargs=2, type=float, default=[0.05, 0.75])
ap.add_argument('--sigma', type=float, default=3.0)
ap.add_argument('--blend', type=float, default=0.85)
ap.add_argument('--ymin', type=float, default=1.4, help='head: triangle centre above this (bind pose, metres)')
ap.add_argument('--close', type=int, default=0, help='grey closing size in texels first (lifts thin dark lines)')
ap.add_argument('--speck', type=int, default=120, help='non-skin islands under this many texels become skin')
a = ap.parse_args()
HERE = CREATURES / f'rob_{a.family}_claude'
import os as _os, json as _json  # lane B2: layout, raster cache and AO from the texpass config
_CFG = _json.load(open(HERE / _os.environ.get('TEXPASS', 'texpass.json')))
LAYOUT = HERE / _CFG['layout']
RTAG = '_' + LAYOUT.stem
AO = HERE / _CFG.get('ao', 'textures/tp_ao_2k.png')
PFX = _CFG.get('paint_prefix', 'rob')
T = HERE / 'textures'
src = T / f'rob_{a.tier}_raw_graded.png'
keep = T / f'rob_{a.tier}_raw_graded_crackle.png'
if not keep.exists():
    shutil.copyfile(src, keep)
col = np.asarray(Image.open(keep).convert('RGB'), np.float32)
S = col.shape[0]
r = np.load(HERE / 'work' / f'raster{S}{RTAG}.npz')
tri_id = r['tri_id']
lay = np.load(LAYOUT)
d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
cen = lay['xyz'].mean(1)
area_ok = cen[:, 1] >= a.ymin
# hands: triangles whose corners are mostly weighted to a hand or finger bone (the dump's joint names)
if 'joint_names' in d.files and 'joints' in d.files:
    names = list(d['joint_names'])
    hand = np.array([('Hand' in n or 'Finger' in n) for n in names])
    jw = d['joints'][d['tri']]
    ww = d['weights'][d['tri']]
    hand_w = (hand[jw] * ww).sum(-1).mean(-1)
    area_ok |= hand_w > 0.5
# small separate pieces (eyeballs, teeth: under 300 triangles) are never skin
from scipy import sparse  # noqa: E402
from scipy.sparse.csgraph import connected_components  # noqa: E402
wt = d['weld'][d['tri']]
nw = int(d['weld'].max()) + 1
rr = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cc = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, plab = connected_components(sparse.coo_matrix((np.ones(len(rr)), (rr, cc)), shape=(nw, nw)), directed=False)
tpiece = plab[wt[:, 0]]
psize = np.bincount(tpiece)
area_ok &= psize[tpiece] >= 300
tri_ok = np.zeros(tri_id.shape, bool)
cov = tri_id >= 0
tri_ok[cov] = area_ok[tri_id[cov]]
hsv = np.asarray(Image.fromarray(col.astype(np.uint8)).convert('HSV'), np.float32)
H, Sa, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
skin = tri_ok & (H >= a.hue[0]) & (H <= a.hue[1]) & (Sa >= a.sat[0]) & (Sa <= a.sat[1]) & (V >= a.val[0]) \
    & (V <= a.val[1])
skin = ndimage.binary_opening(skin, iterations=1)
skin = ndimage.binary_closing(skin, iterations=2) & cov
# specks: small non-skin islands in the area (stray gold or white dots Meshy left on a face, under --speck texels,
# eyes are larger) become skin and take the nearest skin colour
spk, nspk = ndimage.label(tri_ok & ~skin & cov)
sizes = ndimage.sum(np.ones_like(spk), spk, index=np.arange(1, nspk + 1))
speck = np.isin(spk, 1 + np.nonzero(sizes < a.speck)[0]) if nspk else np.zeros_like(skin)
if speck.any():
    _, (iy, ix) = ndimage.distance_transform_edt(~skin, return_indices=True)
    col = np.where(speck[..., None], col[iy, ix], col)
    skin = skin | speck
w = np.clip(ndimage.gaussian_filter(skin.astype(np.float32), 1.0), 0, 1) * cov
src_col = col
if a.close:
    # thin dark lines (Meshy's painted cracks, narrower than the size) are lifted to their surroundings by a grey
    # closing per channel inside the skin; non-skin texels take the nearest skin colour first, so robe, eyes and
    # gutters never bleed into the skin
    _, (iy, ix) = ndimage.distance_transform_edt(~skin, return_indices=True)
    filled = col[iy, ix]
    closed = np.stack([ndimage.grey_closing(filled[..., k], size=(a.close, a.close)) for k in range(3)], -1)
    src_col = np.where(skin[..., None], closed, col)
# blur only within skin (normalised convolution), so robe colour does not bleed in
col = src_col
num = ndimage.gaussian_filter(col * skin[..., None], (a.sigma, a.sigma, 0))
den = ndimage.gaussian_filter(skin.astype(np.float32), a.sigma)[..., None]
blur = np.where(den > 1e-3, num / np.maximum(den, 1e-3), col)
orig = np.asarray(Image.open(keep).convert('RGB'), np.float32)
orig = np.where(speck[..., None], col, orig)
out = orig * (1 - a.blend * w[..., None]) + blur * (a.blend * w[..., None])
Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(src)
(HERE / 'review' / 'paint').mkdir(parents=True, exist_ok=True)
Image.fromarray((w * 255).astype(np.uint8)).resize((1024, 1024)).save(HERE / 'review' / 'paint' / f'{a.tier}_skin_mask.png')
print('SKIN', a.family, a.tier, 'specks', int(speck.sum()), 'texels', int(skin.sum()), f'{100 * skin.sum() / cov.sum():.1f} % of the atlas')
