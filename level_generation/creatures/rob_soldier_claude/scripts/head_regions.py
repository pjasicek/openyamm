"""Head set of rob_soldier: the base's 1K head paint and layout kept (no head masters exist for the Baa tiers; the
paint is the gated mm6_gua head), with a NEW region mask from that paint and per-tier ramps matched to each tier's
body masters by luminance quantile:
  R helmet  = metal class (base material classes 9) outside the hood, plus the brass rivets above the eyes,
  G coif    = the base mask's hood channel (the mail hood round the face and neck; see below).
Skin, eyes and the face opening keep the paint. Targets per tier come from the tier's master views (rows of the
canvas: helmet HELM_ROWS, hood HOOD_ROWS; low-saturation pixels only, so skin is left out).

Usage (project folder): python3 scripts/head_regions.py <tier> [<tier> ...]
Writes textures/rob_head_region_mask.png and textures/rob_head_ramps.json (all tiers given), and
textures/rob_head_<t>_preview.png."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared'))
import region_variants as RV  # noqa: E402

RIM = 1.725
HELM_ROWS, HOOD_ROWS = (0.024, 0.095), (0.100, 0.175)   # defaults; tier_regions.json head_<t> overrides
HEAD_SPEC = {k[5:]: v for k, v in json.load(open(HERE / 'scripts' / 'tier_regions.json')).items() if k.startswith('head_')}
MASTER_SAT = 0.30
tiers = sys.argv[1:]
T = HERE / 'textures'
col = RV.load_srgb(HERE / 'base' / 'textures' / 'gua_head_basecolor.png')
cls = np.asarray(Image.open(HERE / 'base' / 'textures' / 'gua_head_material_classes.png'))
r = np.load(HERE / 'work' / 'head_raster1024.npz')
tri_id, bary = r['tri_id'], r['bary']
cov = tri_id >= 0
y = np.zeros(cov.shape)
y[cov] = (r['xyz'][tri_id[cov]][:, :, 1] * bary[cov]).sum(1)
metal = cov & (cls == 9)
# The paint is the base's own, so its coif split is the base mask's coif channel (B: the mail hood, garment part 16 of
# the rebuild's compose_gua.py), which follows the hood's geometry; a height cut put the nasal bar and the lower rim
# in the hood. The brass rivets above the eyes are skin class in the base classes: bright brass texels near the rim
# join the helmet.
old_mask = np.asarray(Image.open(HERE / 'base' / 'textures' / 'gua_head_region_mask.png').convert('RGBA'))
coif = cov & (old_mask[..., 2] > 127)
hsv = np.asarray(Image.open(HERE / 'base' / 'textures' / 'gua_head_basecolor.png').convert('HSV'), np.float64)
brass = cov & (hsv[..., 0] * 360 / 255 >= 30) & (hsv[..., 0] * 360 / 255 <= 55) & (hsv[..., 1] > 0.45 * 255) \
    & (hsv[..., 2] > 0.5 * 255) & (y > 1.69)
regions = [('helmet', ((metal & ~coif) | brass), 'helmet_rows', HELM_ROWS), ('coif', coif & ~brass, 'coif_rows', HOOD_ROWS)]
lum = RV.luminance(col)


def master_pixels(tier, rows):
    out = []
    for view in ('01_front', '02_back', '03_left', '04_right'):
        m = np.asarray(Image.open(HERE / 'requests' / f'masters_{tier}' / f'{view}.png').convert('RGBA'), np.float64)
        h = m.shape[0]
        band = m[int(rows[0] * h):int(rows[1] * h)]
        px = band[band[..., 3] > 250][:, :3] / 255
        mh = np.asarray(Image.fromarray((px[None] * 255).round().astype(np.uint8)).convert('HSV'), np.float64)[0]
        out.append(px[mh[:, 1] / 255 <= MASTER_SAT])
    return np.concatenate(out)


def encode(v):
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * np.clip(v, 0, None) ** (1 / 2.4) - 0.055)


weights, ramps, report = [], {t: [] for t in tiers}, {t: [] for t in tiers}
for name, sel, rows_key, rows_default in regions:
    sel = ndimage.binary_opening(sel, iterations=1)
    w = ndimage.gaussian_filter(sel.astype(np.float64), 0.7) * cov
    w[sel] = 1.0
    weights.append(w)
    targets = {}
    q = np.argsort(np.argsort(lum[sel])) / max(sel.sum() - 1, 1)
    for t in tiers:
        rows = HEAD_SPEC.get(t, {}).get(rows_key, rows_default)
        mp = master_pixels(t, rows)
        mp = mp[np.argsort(RV.luminance(mp))]
        smooth = ndimage.uniform_filter1d(RV.srgb_to_linear(mp), max(len(mp) // 64, 1), axis=0)
        lin = RV.srgb_to_linear(col)
        lin[sel] = smooth[np.clip((q * (len(mp) - 1)).round().astype(int), 0, len(mp) - 1)]
        targets[t] = encode(lin)
        report[t].append({'region': name, 'master_rows': list(rows), 'texels': int(sel.sum()), 'master_pixels': int(len(mp)),
                          'master_mean_srgb': (mp.mean(0) * 255).round(1).tolist()})
    fitted, err = RV.fit_ramps(col, targets, w)
    for t in tiers:
        ramps[t].append(fitted[t])
        report[t][-1]['fit'] = err[t]
    print(name, {t: report[t][-1] for t in tiers})

RV.write_mask(weights, T / 'rob_head_region_mask.png', 1024)
json.dump({'rim_y': RIM, 'ramps': ramps, 'report': report}, open(T / 'rob_head_ramps.json', 'w'), indent=1)
lin0 = RV.srgb_to_linear(col)
for t in tiers:
    out = lin0.copy()
    for w, ramp in zip(weights, ramps[t]):
        lo, hi = ramp['range']
        i0, f = RV._hat_weights(np.clip((lum - lo) / (hi - lo), 0, 1))
        stops = np.asarray(ramp['colors'])
        out = out * (1 - w[..., None]) + (stops[i0] * (1 - f[..., None]) + stops[i0 + 1] * f[..., None]) * w[..., None]
    Image.fromarray(np.clip(encode(out) * 255 + 0.5, 0, 255).astype(np.uint8)).save(T / f'rob_head_{t}_preview.png')
print('WROTE', T / 'rob_head_region_mask.png', T / 'rob_head_ramps.json')
