"""Region mask and ramps of one rob_* tier, built from that tier's NEW graded paint (never the base's mask),
CLAUDE_CREATURE_TEXTURES.md. Each tier has its own paint (outfits differ in pattern), so each tier has its own mask;
the ramps reproduce the paint (identity fits, for later recolours) except where the paint drifted from the tier's
masters, where the region's colours are matched to the masters by luminance quantile (the masters are evenly lit,
true-alpha Codex views of the same outfit).

Regions per tier come from tier_regions.json: {"<tier>": [{"name", "y": [lo, hi] (bind-pose metres, optional),
"hue": [[lo, hi], ...] degrees (optional), "sat": [lo, hi], "val": [lo, hi], "target": "identity" | "masters",
"master_rows": [lo, hi] (fraction of the master canvas height, for "masters"), "master_hue": [[lo, hi]], "master_sat":
[lo, hi], "master_val": [lo, hi] (optional), "absx": [lo, hi] (|x| bind-pose metres), "metal": [lo, hi] (Meshy's metallic, rob_<t>_metallic_2k.png), "islands": {"y_min", "median_val": [lo, hi]} (whole
detached mesh pieces added to the colour selection, island_texels)}]}. Texel selection uses the graded colour's HSV and the texel's bind-pose position (layout raster).

Usage (project folder): python3 scripts/tier_regions.py <tier>
Writes textures/rob_<t>_region_mask.png (RGBA, rob.json region_mask size), textures/rob_<t>_ramps.json (region ramps + fit report),
textures/rob_<t>_preview.png (the shader's result, for review renders)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared'))
import region_variants as RV  # noqa: E402
sys.path.insert(0, str(HERE / 'scripts'))
import texlib  # noqa: E402

tier = sys.argv[1]
spec = json.load(open(HERE / 'scripts' / 'tier_regions.json'))[tier]
T = HERE / 'textures'
S = 2048
# audit F5 (2026-12-12): a texture edit (rob_<t>_fixed.png, e.g. fix_nose.py) is what the final maps carry, so the
# mask and ramps are built from it too
col = RV.load_srgb(T / (f'rob_{tier}_fixed.png' if (T / f'rob_{tier}_fixed.png').exists() else f'rob_{tier}_raw_graded.png'))
r = np.load(HERE / 'work' / f'raster{S}.npz')
tri_id, bary = r['tri_id'], r['bary']
cov = tri_id >= 0
CFG = json.load(open(HERE / 'rob.json'))
layout = np.load(HERE / CFG['layout'])
pos = np.zeros((S, S, 3))
pos[cov] = (layout['xyz'][tri_id[cov]] * bary[cov][:, :, None]).sum(1)
hsv = np.asarray(Image.fromarray((col * 255).round().astype(np.uint8)).convert('HSV'), np.float64)
H, Sa, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255


def hue_in(h, ranges):
    out = np.zeros(h.shape, bool)
    for lo, hi in ranges:
        out |= (h >= lo) & (h <= hi)
    return out


MET = None
if (T / f'rob_{tier}_metallic_2k.png').exists():
    MET = np.asarray(Image.open(T / f'rob_{tier}_metallic_2k.png').convert('L'), np.float64) / 255


def island_texels(rule):
    """Whole detached mesh pieces (texlib.detached_islands). Audit F5 (2026-12-12): tier C's hair crest cards carry
    Meshy's brown skin paint in places, so the colour rule missed them; the hair cards are separate pieces of the base
    mesh, so they are selected whole (their chart borders, no per-texel colour cut)."""
    d = np.load(HERE / 'work' / 'lod0_before.npz')
    return texlib.detached_islands(d['tri'], d['weld'], layout['xyz'], tri_id, V, rule)


def select(reg):
    sel = cov.copy()
    if 'y' in reg:
        sel &= (pos[..., 1] >= reg['y'][0]) & (pos[..., 1] <= reg['y'][1])
    if 'absx' in reg:
        sel &= (np.abs(pos[..., 0]) >= reg['absx'][0]) & (np.abs(pos[..., 0]) <= reg['absx'][1])
    if 'metal' in reg:
        sel &= (MET >= reg['metal'][0]) & (MET <= reg['metal'][1])
    if 'hue' in reg:
        sel &= hue_in(H, reg['hue'])
    if 'sat' in reg:
        sel &= (Sa >= reg['sat'][0]) & (Sa <= reg['sat'][1])
    if 'val' in reg:
        sel &= (V >= reg['val'][0]) & (V <= reg['val'][1])
    sel = ndimage.binary_opening(sel, iterations=1)
    sel = ndimage.binary_closing(sel, iterations=2) & cov
    if 'islands' in reg:
        sel |= island_texels(reg['islands'])
    return sel


def master_pixels(reg):
    out = []
    for view in ('01_front', '02_back', '03_left', '04_right'):
        m = np.asarray(Image.open(HERE / 'requests' / f'masters_{tier}' / f'{view}.png').convert('RGBA'), np.float64)
        h = m.shape[0]
        rows = slice(int(reg['master_rows'][0] * h), int(reg['master_rows'][1] * h))
        px = m[rows][m[rows][..., 3] > 250][:, :3] / 255
        mh = np.asarray(Image.fromarray((px[None] * 255).round().astype(np.uint8)).convert('HSV'), np.float64)[0]
        ok = hue_in(mh[:, 0] * 360 / 255, reg['master_hue']) & (mh[:, 1] / 255 >= reg['master_sat'][0]) \
            & (mh[:, 1] / 255 <= reg['master_sat'][1])
        if 'master_val' in reg:
            ok &= (mh[:, 2] / 255 >= reg['master_val'][0]) & (mh[:, 2] / 255 <= reg['master_val'][1])
        out.append(px[ok])
    return np.concatenate(out)


weights, ramps, report = [], [], []
taken = np.zeros((S, S), bool)
lum = RV.luminance(col)
for reg in spec:
    sel = select(reg) & ~taken
    taken |= sel
    w = ndimage.gaussian_filter(sel.astype(np.float64), 0.7) * cov
    w[sel] = 1.0
    target = col.copy()
    if reg['target'] == 'masters':
        mp = master_pixels(reg)
        mlum = RV.luminance(mp)
        order = np.argsort(mlum)
        mp_sorted = mp[order]
        core = sel
        q = np.argsort(np.argsort(lum[core])) / max(core.sum() - 1, 1)
        idx = np.clip((q * (len(mp_sorted) - 1)).round().astype(int), 0, len(mp_sorted) - 1)
        # smooth the master's colour along the luminance order (palette-like stops, no pixel noise)
        k = max(len(mp_sorted) // 64, 1)
        smooth = ndimage.uniform_filter1d(RV.srgb_to_linear(mp_sorted), k, axis=0)
        lin = smooth[idx]
        target_lin = RV.srgb_to_linear(target)
        target_lin[core] = lin
        target = np.where(target_lin <= 0.0031308, target_lin * 12.92, 1.055 * np.clip(target_lin, 0, None) ** (1 / 2.4) - 0.055)
        extra = {'master_pixels': int(len(mp)), 'master_mean_srgb': (mp.mean(0) * 255).round(1).tolist()}
    else:
        extra = {}
    fitted, err = RV.fit_ramps(col, {tier: target}, w)
    ramps.append(fitted[tier])
    weights.append(w)
    report.append({'name': reg['name'], 'target': reg['target'], 'texels': int(sel.sum()),
                   'share_of_atlas_pct': round(100 * sel.sum() / cov.sum(), 2), 'fit': err, **extra})
    print(reg['name'], report[-1])

RV.write_mask(weights, T / f'rob_{tier}_region_mask.png', CFG['map_sizes']['region_mask'])
json.dump({'tier': tier, 'ramps': ramps, 'report': report}, open(T / f'rob_{tier}_ramps.json', 'w'), indent=1)

# preview: the shader's mix at 2K
lin = RV.srgb_to_linear(col)
out = lin.copy()
for w, ramp in zip(weights, ramps):
    lo, hi = ramp['range']
    t = np.clip((lum - lo) / (hi - lo), 0, 1)
    i0, f = RV._hat_weights(t)
    stops = np.asarray(ramp['colors'])
    rc = stops[i0] * (1 - f[..., None]) + stops[i0 + 1] * f[..., None]
    out = out * (1 - w[..., None]) + rc * w[..., None]
srgb = np.where(out <= 0.0031308, out * 12.92, 1.055 * np.clip(out, 0, None) ** (1 / 2.4) - 0.055)
Image.fromarray(np.clip(srgb * 255 + 0.5, 0, 255).astype(np.uint8)).save(T / f'rob_{tier}_preview.png')
print('WROTE', T / f'rob_{tier}_region_mask.png', T / f'rob_{tier}_ramps.json')
