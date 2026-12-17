"""Head region mask and ramps per tier on the per-tier head paints (head layout work/uv_head1.npz, 2026-12-11),
replacing head_regions.py (which put ramps on the base head paint while no head masters existed).
- Regions R helmet, G coif: the gated head mask of the base-paint pass (textures/rob_head_final_region_mask.png, old
  head UVs) carried texel by texel to the new layout through the same triangles (old UV = barycentric mix of the
  triangle's old corner UVs); skin, eyes and the face opening stay unmasked and keep the paint.
- Ramps: per tier and region, the paint's luminance order matched to the tier's own head masters
  (requests/head_masters_<t>, rows HELM_ROWS / COIF_ROWS of the 1254 canvas, low-saturation pixels only).
Usage (project folder): python3 scripts/head_tier_regions.py <tier> [<tier> ...]
Writes textures/rob_head_<t>_region_mask.png, rob_head_<t>_ramps.json, rob_head_<t>_preview.png."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import region_variants as RV  # noqa: E402
import texlib  # noqa: E402

HELM_ROWS, COIF_ROWS = (0.13, 0.46), (0.52, 0.86)   # dome + brim, coif below the eyes (head masters, grid_a.png)
MASTER_SAT = 0.30
T = HERE / 'textures'
S = 1024
r = np.load(HERE / 'work' / 'head1_raster1024.npz')
tri_id, bary = r['tri_id'], r['bary']
cov = tri_id >= 0
before = np.load(HERE / 'work' / 'head_before.npz')
old_uv = before['uv'][before['tri']]                     # (T, 3, 2) the base head UVs, same triangle order
layout = np.load(HERE / 'work' / 'uv_head1.npz')
assert (layout['tri'] == before['tri']).all()
uv = (old_uv[tri_id[cov]] * bary[cov][:, :, None]).sum(1)
old_mask = np.asarray(Image.open(T / 'rob_head_final_region_mask.png').convert('RGBA'), np.float64) / 255
carried = np.zeros((S, S, 4))
carried[cov] = texlib.bilinear(old_mask, uv)
helm_w, coif_w = carried[..., 0], carried[..., 1]
# the base mask's brass-rivet rule also caught the eye highlights (red dots on the eyes, review/head/diag_mask.png):
# helmet weight stays only on triangles that are mostly helmet
nt = int(tri_id.max()) + 1
tri_mean = np.bincount(tri_id[cov], weights=helm_w[cov], minlength=nt) / np.maximum(np.bincount(tri_id[cov], minlength=nt), 1)
dropped = cov & (helm_w > 0.5) & (tri_mean[np.maximum(tri_id, 0)] < 0.5)
helm_w = np.where(cov & (tri_mean[np.maximum(tri_id, 0)] >= 0.5), helm_w, 0.0)
print('helmet texels dropped on mostly non-helmet triangles', int(dropped.sum()))


def master_pixels(tier, rows):
    out = []
    for view in ('01_front', '02_back', '03_left', '04_right'):
        m = np.asarray(Image.open(HERE / 'requests' / f'head_masters_{tier}' / f'{view}.png').convert('RGBA'), np.float64)
        h = m.shape[0]
        band = m[int(rows[0] * h):int(rows[1] * h)]
        px = band[band[..., 3] > 250][:, :3] / 255
        mh = np.asarray(Image.fromarray((px[None] * 255).round().astype(np.uint8)).convert('HSV'), np.float64)[0]
        out.append(px[mh[:, 1] / 255 <= MASTER_SAT])
    return np.concatenate(out)


def encode(v):
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * np.clip(v, 0, None) ** (1 / 2.4) - 0.055)


for t in sys.argv[1:]:
    col = RV.load_srgb(T / f'rob_head_{t}_raw_graded.png')
    lum = RV.luminance(col)
    # helmet texels painted as skin (the base's rivet rule left helmet weight on the forehead and round the eyes; the
    # ramp turned them into grey-blue dots, review/shots/a_head_front.png): no helmet weight there
    hsv = np.asarray(Image.open(T / f'rob_head_{t}_raw_graded.png').convert('HSV'), np.float64) / 255
    skin = (hsv[..., 0] * 360 < 40) & (hsv[..., 1] > 0.28) & (hsv[..., 2] > 0.25)
    skin = ndimage.binary_dilation(skin, iterations=1)
    helm_t = np.where(skin, 0.0, helm_w)
    print(t, 'helmet texels on skin paint dropped', int((cov & skin & (helm_w > 0.5)).sum()))
    weights, ramps, report = [], [], []
    for name, w, rows in (('helmet', helm_t, HELM_ROWS), ('coif', coif_w, COIF_ROWS)):
        sel = cov & (w > 0.5)
        if name == 'coif':        # fit on the visible sheet only (the decal's texels; the culled outer sheet is Meshy's)
            sel &= np.load(HERE / 'work' / f'head_decal_{t}.npz')['alpha'] > 0.5
        weights.append(np.where(cov, w, 0.0))
        q = np.argsort(np.argsort(lum[sel])) / max(sel.sum() - 1, 1)
        mp = master_pixels(t, rows)
        mp = mp[np.argsort(RV.luminance(mp))]
        smooth = ndimage.uniform_filter1d(RV.srgb_to_linear(mp), max(len(mp) // 64, 1), axis=0)
        lin = RV.srgb_to_linear(col)
        lin[sel] = smooth[np.clip((q * (len(mp) - 1)).round().astype(int), 0, len(mp) - 1)]
        fitted, err = RV.fit_ramps(col, {t: encode(lin)}, weights[-1])
        ramps.append(fitted[t])
        report.append({'region': name, 'texels': int(sel.sum()), 'master_rows': list(rows), 'master_pixels': int(len(mp)),
                       'master_mean_srgb': (mp.mean(0) * 255).round(1).tolist(),
                       'paint_mean_srgb': (col[sel].mean(0) * 255).round(1).tolist(), 'fit': err[t]})
        print(t, name, report[-1])
    RV.write_mask(weights, T / f'rob_head_{t}_region_mask.png', S)
    json.dump({'ramps': ramps, 'report': report}, open(T / f'rob_head_{t}_ramps.json', 'w'), indent=1)
    out = RV.srgb_to_linear(col)
    for w, ramp in zip(weights, ramps):
        lo, hi = ramp['range']
        i0, f = RV._hat_weights(np.clip((lum - lo) / (hi - lo), 0, 1))
        stops = np.asarray(ramp['colors'])
        out = out * (1 - w[..., None]) + (stops[i0] * (1 - f[..., None]) + stops[i0 + 1] * f[..., None]) * w[..., None]
    Image.fromarray(np.clip(encode(out) * 255 + 0.5, 0, 255).astype(np.uint8)).save(T / f'rob_head_{t}_preview.png')
    print('WROTE', T / f'rob_head_{t}_region_mask.png', T / f'rob_head_{t}_ramps.json')
