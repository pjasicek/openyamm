#!/usr/bin/env python3
"""Head region mask and ramps per tier on the Outlaw's per-tier head paints (head layout work/uv_head1.npz,
2026-12-11; the base head set had no mask). One region R "cloth": the hood and the face mask, every texel of the
graded paint that is not skin (skin: hue 5-45 deg, saturation 0.18-0.75, value 0.30-1, the eyes' whites and dark
pupils left with it by a 3 px closing); identity ramps (CLAUDE_CREATURE_TEXTURES.md: one shared paint per tier with
recolourable cloth). Skin, eyes and lips stay unmasked and keep the paint.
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
import region_variants as RV  # noqa: E402

T = HERE / 'textures'
S = 1024
cov = np.load(HERE / 'work' / 'head1_raster1024.npz')['tri_id'] >= 0
for tier in sys.argv[1:]:
    col = RV.load_srgb(T / f'rob_head_{tier}_raw_graded.png')
    hsv = np.asarray(Image.fromarray((col * 255).round().astype(np.uint8)).convert('HSV'), np.float64) / 255
    hue = hsv[..., 0] * 360
    skin = (hue >= 5) & (hue <= 45) & (hsv[..., 1] >= 0.18) & (hsv[..., 1] <= 0.75) & (hsv[..., 2] >= 0.30)
    skin = ndimage.binary_closing(skin, iterations=3) & cov
    skin = ndimage.binary_opening(skin, iterations=1)
    sel = cov & ~skin
    w = ndimage.gaussian_filter(sel.astype(np.float64), 0.7) * cov
    w[sel] = 1.0
    fitted, err = RV.fit_ramps(col, {tier: col}, w)
    RV.write_mask([w], T / f'rob_head_{tier}_region_mask.png', S)
    rep = {'name': 'cloth', 'target': 'identity', 'texels': int(sel.sum()),
           'share_pct': round(100 * sel.sum() / cov.sum(), 2), 'skin_share_pct': round(100 * skin.sum() / cov.sum(), 2),
           'fit': err}
    json.dump({'tier': tier, 'ramps': [fitted[tier]], 'report': [rep]}, open(T / f'rob_head_{tier}_ramps.json', 'w'),
              indent=1)
    lin = RV.srgb_to_linear(col)
    lum = RV.luminance(col)
    lo, hi = fitted[tier]['range']
    i0, f = RV._hat_weights(np.clip((lum - lo) / (hi - lo), 0, 1))
    stops = np.asarray(fitted[tier]['colors'])
    out = lin * (1 - w[..., None]) + (stops[i0] * (1 - f[..., None]) + stops[i0 + 1] * f[..., None]) * w[..., None]
    srgb = np.where(out <= 0.0031308, out * 12.92, 1.055 * np.clip(out, 0, None) ** (1 / 2.4) - 0.055)
    Image.fromarray(np.clip(srgb * 255 + 0.5, 0, 255).astype(np.uint8)).save(T / f'rob_head_{tier}_preview.png')
    print(tier, json.dumps(rep))
