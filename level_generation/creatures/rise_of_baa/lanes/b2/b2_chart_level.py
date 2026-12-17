#!/usr/bin/env python3
"""Lane L6: level Meshy's per-chart brightness steps on skin (a face shows dark wedges whose straight edges are UV
chart borders: Meshy blends its views differently per chart). One RGB gain per chart, solved so colours match across
every 3D edge between two charts, applied to that chart's skin texels only.
- Charts: LOD0 triangles joined across shared edges whose UVs match on both ends (layout work/uv_rob1.npz).
- Area: triangles above --ymin (head) or weighted > 0.5 to hand/finger bones; skin texels by hue/sat/val as
  l6_skin_smooth.py.
- Seam samples: for each 3D edge between two charts in the area, the colour a little inside each triangle at three
  points along the edge, from the image blurred within the skin (crackle is noise here). Log gains per chart and
  channel by least squares with a weak pull to 1 (and charts without seams keep 1). Gains are clamped to 0.6-1.6.
Reads and overwrites textures/rob_<t>_raw_graded.png (the input kept once as rob_<t>_raw_graded_prelevel.png);
writes review/paint/<t>_chart_level.json. Run after l6_compose.py and before l6_skin_smooth.py.
Usage: l6_chart_level.py <family> <tier> [--ymin 1.4] [--hue 0 40] [--sat 0.2 0.95] [--val 0.02 0.8]"""
import argparse
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage, sparse
from scipy.sparse.linalg import lsqr

CREATURES = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
ap = argparse.ArgumentParser()
ap.add_argument('family')
ap.add_argument('tier')
ap.add_argument('--ymin', type=float, default=1.4)
ap.add_argument('--hue', nargs=2, type=float, default=[0, 40])
ap.add_argument('--sat', nargs=2, type=float, default=[0.2, 0.95])
ap.add_argument('--val', nargs=2, type=float, default=[0.02, 0.8])
ap.add_argument('--reg', type=float, default=0.05)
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
keep = T / f'rob_{a.tier}_raw_graded_prelevel.png'
if not keep.exists():
    shutil.copyfile(src, keep)
col = np.asarray(Image.open(keep).convert('RGB'), np.float32)
S = col.shape[0]
tri_id = np.load(HERE / 'work' / f'raster{S}{RTAG}.npz')['tri_id']
lay = np.load(LAYOUT)
uv, xyz, ltri = lay['uv'], lay['xyz'], lay['tri']
d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
nt = len(ltri)
cen = xyz.mean(1)
area = cen[:, 1] >= a.ymin
names = list(d['joint_names'])
hand = np.array([('Hand' in n or 'Finger' in n) for n in names])
area |= (hand[d['joints'][d['tri']]] * d['weights'][d['tri']]).sum(-1).mean(-1) > 0.5

# charts: union triangles across 3D edges (position-welded) whose UVs agree at both ends
_, weld = np.unique(np.round(xyz.reshape(-1, 3), 5), axis=0, return_inverse=True)
weld = weld.reshape(nt, 3)
edges = {}
parent = np.arange(nt)


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


seam_edges = []
for t in range(nt):
    for k in range(3):
        a0, a1 = weld[t, k], weld[t, (k + 1) % 3]
        key = (min(a0, a1), max(a0, a1))
        uv0, uv1 = uv[t, k], uv[t, (k + 1) % 3]
        if a0 > a1:
            uv0, uv1 = uv1, uv0
        if key in edges:
            for (t2, u0, u1, k2) in edges[key]:
                if np.abs(u0 - uv0).max() < 1e-6 and np.abs(u1 - uv1).max() < 1e-6:
                    parent[find(t)] = find(t2)
                else:
                    seam_edges.append((t, k, t2, k2))
            edges[key].append((t, uv0, uv1, k))
        else:
            edges[key] = [(t, uv0, uv1, k)]
chart = np.array([find(t) for t in range(nt)])
_, chart = np.unique(chart, return_inverse=True)
nc = chart.max() + 1

# skin texels and a skin-only blur for sampling
cov = tri_id >= 0
tri_ok = np.zeros(tri_id.shape, bool)
tri_ok[cov] = area[tri_id[cov]]
hsv = np.asarray(Image.fromarray(col.astype(np.uint8)).convert('HSV'), np.float32)
H, Sa, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
skin = tri_ok & (H >= a.hue[0]) & (H <= a.hue[1]) & (Sa >= a.sat[0]) & (Sa <= a.sat[1]) & (V >= a.val[0]) \
    & (V <= a.val[1])
num = ndimage.gaussian_filter(col * skin[..., None], (3, 3, 0))
den = ndimage.gaussian_filter(skin.astype(np.float32), 3)[..., None]
blur = np.where(den > 0.05, num / np.maximum(den, 1e-3), np.nan)


def sample(t, k, s):
    """Blurred skin colour inside triangle t near point s (0-1) along its edge k."""
    p = uv[t, k] * (1 - s) + uv[t, (k + 1) % 3] * s
    p = p + 0.2 * (uv[t].mean(0) - p)
    x, y = int(np.clip(p[0] * S, 0, S - 1)), int(np.clip(p[1] * S, 0, S - 1))
    if tri_id[y, x] != t or not skin[y, x]:
        return None
    return blur[y, x]


rows, cols_, vals, rhs = [], [], [], []
r = 0
pairs = 0
for (t, k, t2, k2) in seam_edges:
    if not (area[t] and area[t2]) or chart[t] == chart[t2]:
        continue
    # the shared edge runs k -> k+1 on t and in some direction on t2: match by welded vertex
    a0 = weld[t, k]
    same = weld[t2, k2] == a0
    for s in (0.25, 0.5, 0.75):
        c1 = sample(t, k, s)
        c2 = sample(t2, k2, s if same else 1 - s)
        if c1 is None or c2 is None or np.isnan(c1).any() or np.isnan(c2).any():
            continue
        diff = np.log(np.maximum(c2, 1.0)) - np.log(np.maximum(c1, 1.0))
        # g[chart t] - g[chart t2] = log c2 - log c1, per channel (three unknown blocks)
        for ch in range(3):
            rows += [r, r]
            cols_ += [chart[t] * 3 + ch, chart[t2] * 3 + ch]
            vals += [1.0, -1.0]
            rhs.append(diff[ch])
            r += 1
        pairs += 1
for j in range(nc * 3):
    rows.append(r)
    cols_.append(j)
    vals.append(a.reg)
    rhs.append(0.0)
    r += 1
A = sparse.csr_matrix((vals, (rows, cols_)), shape=(r, nc * 3))
g = lsqr(A, np.array(rhs), atol=1e-8, btol=1e-8)[0].reshape(nc, 3)
gain = np.clip(np.exp(g), 0.6, 1.6)
# apply per texel: the texel's chart gain, on skin texels (feathered 1 px)
w = np.clip(ndimage.gaussian_filter(skin.astype(np.float32), 0.7), 0, 1) * skin
tex_gain = np.ones(col.shape, np.float32)
tex_gain[cov] = gain[chart[tri_id[cov]]]
out = col * (1 + (tex_gain - 1) * w[..., None])
Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(src)
used = np.unique(chart[area])
lum = gain[used].mean(1)
report = {'tier': a.tier, 'charts_in_area': int(len(used)), 'seam_samples': pairs,
          'gain_lum_p5_p50_p95': [round(float(np.percentile(lum, q)), 3) for q in (5, 50, 95)],
          'skin_texels': int(skin.sum())}
(HERE / 'review' / 'paint').mkdir(parents=True, exist_ok=True)
(HERE / 'review' / 'paint' / f'{a.tier}_chart_level.json').write_text(json.dumps(report, indent=1))
print('LEVEL', a.family, json.dumps(report))
