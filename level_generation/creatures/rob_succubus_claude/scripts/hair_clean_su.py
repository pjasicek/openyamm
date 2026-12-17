#!/usr/bin/env python3
"""White lines out of the Succubus's black hair (v2 shots: a pale lace-like net on the hair over her left ear and nape,
where the side masters' horns and the collar's lace lie over the hair). On the hair part's texels (UVMap, the witch's
mesh: rob_witch_claude/work/head_tris.npz has every triangle with its body UVs), a texel lighter than BRIGHT x the
hair's median luminance and above FLOOR (0-255) and less saturated than SAT takes the colour of the nearest (3D) hair
texel that is not. Run after compose_su.py --stage final and before gutter_fill.py; writes textures/su_basecolor.png
in place (the graded raw stays in su_raw_graded.png, so compose_su.py --stage final restores it).
Args: none"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
D = np.load(HERE.parent / 'rob_witch_claude' / 'work' / 'head_tris.npz')
P, BU, PT = D['p'], D['bu'], D['part']
HAIR, BRIGHT, FLOOR, SAT = 2, 2.6, 95, 0.35
# v3 head renders: a darker grey lattice still showed on the scalp and the back of the head (above the jaw, z > ZTOP,
# Blender metres): there the lines are caught from BRIGHT2 x the median and FLOOR2 up; the long hair below keeps its
# natural light strands
ZTOP, BRIGHT2, FLOOR2 = 1.60, 1.8, 38
path = HERE / 'textures' / 'su_basecolor.png'
img = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
S = img.shape[0]
sel = np.nonzero(PT == HAIR)[0]
ys, xs, pos = [], [], []
q = np.stack([BU[sel][..., 0], 1 - BU[sel][..., 1]], -1) * S
for k in range(len(sel)):
    a, b, c = q[k]; T = P[sel[k]]
    x0, y0 = np.maximum(np.floor(q[k].min(0)).astype(int), 0)
    x1, y1 = np.minimum(np.ceil(q[k].max(0)).astype(int), S - 1)
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(den) < 1e-12: continue
    l0 = ((b[1] - c[1]) * (gx - c[0]) + (c[0] - b[0]) * (gy - c[1])) / den
    l1 = ((c[1] - a[1]) * (gx - c[0]) + (a[0] - c[0]) * (gy - c[1])) / den
    l2 = 1 - l0 - l1; m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
    ys.append(gy[m].astype(int)); xs.append(gx[m].astype(int))
    pos.append(l0[m, None] * T[0] + l1[m, None] * T[1] + l2[m, None] * T[2])
ys, xs, pos = np.concatenate(ys), np.concatenate(xs), np.concatenate(pos)
key = ys * S + xs; _, u = np.unique(key, return_index=True); ys, xs, pos = ys[u], xs[u], pos[u]
col = img[ys, xs]; lum = col.mean(1)
mx, mn = col.max(1), col.min(1); sat = (mx - mn) / np.maximum(mx, 1)
med = np.median(lum)
bad = ((lum > max(BRIGHT * med, FLOOR)) | ((pos[:, 2] > ZTOP) & (lum > max(BRIGHT2 * med, FLOOR2)))) & (sat < SAT)
# grow by a texel in image space so the lines' soft edges go too
mask = np.zeros((S, S), bool); mask[ys[bad], xs[bad]] = True
mask = ndimage.binary_dilation(mask, iterations=1)
lim = np.where(pos[:, 2] > ZTOP, 1.4, 1.6) * med
bad = mask[ys, xs] & (lum > lim)
good = ~bad & (lum < lim)
_, nn = cKDTree(pos[good]).query(pos[bad])
out = img.copy(); out[ys[bad], xs[bad]] = col[good][nn]
Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(path)
print('HAIRCLEAN hair texels', len(col), 'median luminance', round(float(med), 1), 'repainted', int(bad.sum()))
