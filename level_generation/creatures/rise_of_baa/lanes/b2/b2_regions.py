"""Lane L6 (R families after the soldier pilot): region mask and ramps of one tier from that tier's NEW graded paint
(never the base's mask), CLAUDE_CREATURE_TEXTURES.md; rob_soldier_claude/scripts/tier_regions.py made per family.
Ramps reproduce the paint (identity) except where the paint drifted from the tier's masters ("masters": the region's
colours matched to the masters by luminance quantile). Colour-only skins on one paint (Devotee/Worshippers) take
their own ramps on this mask in l6_add_tiers.py.

Regions per tier: the project's scripts/tier_regions.json {"<tier>": [{"name", "y": [lo, hi] (bind-pose metres),
"hue": [[lo, hi], ...] degrees, "sat": [lo, hi], "val": [lo, hi], "target": "identity" | "masters",
"master_rows": [lo, hi], "master_hue": [[lo, hi]], "master_sat": [lo, hi], "master_value": sRGB scale}]}.

Usage: l6_regions.py <family> <tier>
Writes the project's textures/rob_<t>_region_mask.png (1024 RGBA), rob_<t>_ramps.json, rob_<t>_preview.png."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

CREATURES = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
family, tier = sys.argv[1:3]
HERE = CREATURES / f'rob_{family}_claude'
import os as _os, json as _json  # lane B2: layout, raster cache and AO from the texpass config
_CFG = _json.load(open(HERE / _os.environ.get('TEXPASS', 'texpass.json')))
LAYOUT = HERE / _CFG['layout']
RTAG = '_' + LAYOUT.stem
AO = HERE / _CFG.get('ao', 'textures/tp_ao_2k.png')
PFX = _CFG.get('paint_prefix', 'rob')
sys.path.insert(0, str(CREATURES / 'claude_shared'))
import region_variants as RV  # noqa: E402

spec = json.load(open(HERE / 'scripts' / 'tier_regions.json'))[tier]
T = HERE / 'textures'
S = 2048
col = RV.load_srgb(T / f'rob_{tier}_raw_graded.png')
r = np.load(HERE / 'work' / f'raster{S}{RTAG}.npz')
tri_id, bary = r['tri_id'], r['bary']
cov = tri_id >= 0
layout = np.load(LAYOUT)
pos = np.zeros((S, S, 3))
pos[cov] = (layout['xyz'][tri_id[cov]] * bary[cov][:, :, None]).sum(1)
hsv = np.asarray(Image.fromarray((col * 255).round().astype(np.uint8)).convert('HSV'), np.float64)
H, Sa, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255


def hue_in(h, ranges):
    out = np.zeros(h.shape, bool)
    for lo, hi in ranges:
        out |= (h >= lo) & (h <= hi)
    return out


def select(reg):
    sel = cov.copy()
    if 'y' in reg:
        sel &= (pos[..., 1] >= reg['y'][0]) & (pos[..., 1] <= reg['y'][1])
    if 'hue' in reg:
        sel &= hue_in(H, reg['hue'])
    if 'sat' in reg:
        sel &= (Sa >= reg['sat'][0]) & (Sa <= reg['sat'][1])
    if 'val' in reg:
        sel &= (V >= reg['val'][0]) & (V <= reg['val'][1])
    if 'exclude_bones' in reg:
        # texels of triangles weighted mostly (> 0.5) to bones whose names contain any listed substring (skin of the
        # arms and hands that a hue/saturation range would otherwise catch)
        dump = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
        bsel = np.array([any(s.lower() in n.lower() for s in reg['exclude_bones']) for n in dump['joint_names']])
        w = np.zeros(len(dump['pos']))
        for k in range(dump['joints'].shape[1]):
            w += dump['weights'][:, k] * bsel[dump['joints'][:, k]]
        drop = w[dump['tri']].mean(1) > 0.5
        sel &= ~(cov & drop[np.maximum(tri_id, 0)])
    sel = ndimage.binary_opening(sel, iterations=1)
    sel = ndimage.binary_closing(sel, iterations=2) & cov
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
        # optional "master_value": an sRGB scale on the master colours (Maestro's frames are darker than the HD
        # masters: value vs Maestro, l6_value.py)
        lin = smooth[idx] * reg.get('master_value', 1.0) ** 2.2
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

# the weights exist on centre-covered texels only (0 outside): a 2K -> 1K box average and the gutter fill then kept
# ~0.3-0.5 weights on chart-border texels, so bilinear lookups at every chart edge mixed unramped paint into the
# region's colour (the devotee's dark hairline cracks along face and hand charts, audit F5 2026-12-12). Pad each
# weight from the nearest covered texel before the downsample.
_, (pad_y, pad_x) = ndimage.distance_transform_edt(~cov, return_indices=True)
RV.write_mask([w[pad_y, pad_x] for w in weights], T / f'rob_{tier}_region_mask.png', 1024)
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
