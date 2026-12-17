#!/usr/bin/env python3
"""Hood lining (coordinator 2026-12-11: B's hood lining painted pale grey inside the face opening; the masters show
it in deep shadow, head/tier_b/01_front.png interior ~ (23-36, 18-31, 16-29)). The head mesh has no separate lining
faces to pick by normal, so the lining is taken as a band: hood texels (head region mask R "cloth", not the black face
mask: luminance < 40) whose bind-pose 3D point lies within BAND of the face opening (texels of the face, hair and black
mask: region mask R unset, or luminance < 40). Those texels are scaled in linear RGB so their median becomes the target
(the master's interior hue at sRGB luminance LUM, as dark as tier A's lining paint, 47), feathered 2 px.
Writes work/lining_<t>.png (paint | band overlay) for review.
Findings 2026-12-11: the head primitive is the face, the black mask and the hood's INSIDE (no hood back: no face of it
looks backward), so with band 1.0 every hood texel of the head set (not the black mask) is lining. The hood's outside
and its rim are in the body set (component 0 of Thief #0: cloak and hood); there the lining is the hood triangles
(three corners dominated by Head/Neck joints) whose vertex normal faces the hood's vertical axis (n . radial < -0.3),
graded the same way in textures/rob_<t>_raw_graded.png (body layout raster work/raster2048.npz).
Usage (project folder): hood_lining.py <tier> [band metres 0.03] [luminance 46]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
T = HERE / 'textures'
t = sys.argv[1]
BAND = float(sys.argv[2]) if len(sys.argv) > 2 else 0.03
LUM = float(sys.argv[3]) if len(sys.argv) > 3 else 46.0
MASTER_INTERIOR = np.array([30.0, 25.0, 23.0]) / 255      # head/tier_b/01_front.png, both sides inside the opening

d = np.load(HERE / 'work' / 'head_before.npz')
P, tri = d['pos'].astype(float), d['tri']
r = np.load(HERE / 'work' / 'head1_raster1024.npz')
tid, bary = r['tri_id'], r['bary']
cov = tid >= 0
X = np.zeros(tid.shape + (3,))
X[cov] = (P[tri[tid[cov]]] * bary[cov][..., None]).sum(1)


def lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def Y(c):
    return float(srgb(c) @ np.array([0.2126, 0.7152, 0.0722]) * 255)


p = T / f'rob_head_{t}_raw_graded.png'
col = np.asarray(Image.open(p).convert('RGB'), np.float64) / 255
lum = col @ np.array([0.2126, 0.7152, 0.0722]) * 255
cloth = np.asarray(Image.open(T / f'rob_head_{t}_region_mask.png').convert('RGBA').resize(tid.shape[::-1]))[..., 0] > 127
anchor = cov & (~cloth | (lum < 40))
band = cov & cloth & (lum >= 40)
dist, _ = cKDTree(X[anchor]).query(X[band])
sel = np.zeros(tid.shape, bool)
sel[band] = dist < BAND
target = lin(MASTER_INTERIOR)
lo, hi = 0.0, 8.0
for _ in range(50):
    k = (lo + hi) / 2
    lo, hi = (k, hi) if Y(target * k) < LUM else (lo, k)
target = target * (lo + hi) / 2
L = lin(col)
before = np.median(col[sel], 0)
gain = target / np.maximum(np.median(L[sel], 0), 1e-4)
new = srgb(L * gain)
w = np.where(sel, 1.0, np.where(ndimage.binary_dilation(sel, iterations=2) & cov,
                                ndimage.gaussian_filter(sel.astype(np.float64), 1.0), 0.0))
out = col * (1 - w[..., None]) + new * w[..., None]
dbg = (col * 255).astype(np.uint8).copy()
dbg[sel] = (dbg[sel] * 0.4 + np.array([255, 0, 0]) * 0.6).astype(np.uint8)
Image.fromarray(np.concatenate([(out * 255).round().astype(np.uint8), dbg], 1)).save(HERE / 'work' / f'lining_{t}.png')
Image.fromarray(np.clip(out * 255, 0, 255).round().astype(np.uint8)).save(p)
# the body set's hood inside (component 0: cloak and hood)
bd = np.load(HERE / 'work' / 'lod0_before.npz')
BP, BN, btri = bd['pos'].astype(float), bd['nrm'].astype(float), bd['tri']
bjn = bd['joint_names']
bdom = bjn[bd['joints'][np.arange(len(BP)), np.argmax(bd['weights'], 1)]]
hood_t = np.array([('Head' in str(n)) or ('Neck' in str(n)) for n in bdom])[btri].all(1)
hc = np.median(BP[np.array(['Head' in str(n) for n in bdom])], 0)
fc = BP[btri].mean(1)
vn = BN[btri].mean(1)
vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
rad = fc - hc
rad[:, 1] = 0
rad /= np.maximum(np.linalg.norm(rad, axis=1, keepdims=True), 1e-9)
inside_t = hood_t & ((vn * rad).sum(1) < -0.3)
btid = np.load(HERE / 'work' / 'raster2048.npz')['tri_id']
bcov = btid >= 0
bsel = np.zeros(btid.shape, bool)
bsel[bcov] = inside_t[btid[bcov]]
bp = T / f'rob_{t}_raw_graded.png'
bcol = np.asarray(Image.open(bp).convert('RGB'), np.float64) / 255
bsel &= (bcol @ np.array([0.2126, 0.7152, 0.0722]) * 255) >= 40
bbefore = np.median(bcol[bsel], 0)
bgain = target / np.maximum(np.median(lin(bcol[bsel]), 0), 1e-4)
bw = np.where(bsel, 1.0, np.where(ndimage.binary_dilation(bsel, iterations=2) & bcov,
                                  ndimage.gaussian_filter(bsel.astype(np.float64), 1.0), 0.0))
bout = bcol * (1 - bw[..., None]) + srgb(lin(bcol) * bgain) * bw[..., None]
Image.fromarray(np.clip(bout * 255, 0, 255).round().astype(np.uint8)).save(bp)
print(f'{t}: body hood inside: {int(inside_t.sum())} triangles, {int(bsel.sum())} texels, median sRGB '
      f'{np.round(bbefore * 255).astype(int).tolist()} -> {np.round(np.median(bout[bsel], 0) * 255).astype(int).tolist()}')
print(f'{t}: band {BAND} m, lining texels {int(sel.sum())} ({100 * sel.sum() / cloth[cov].sum():.1f} % of the hood), '
      f'median sRGB {np.round(before * 255).astype(int).tolist()} -> {np.round(np.median(out[sel], 0) * 255).astype(int).tolist()}')
