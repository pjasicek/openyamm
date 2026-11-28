#!/usr/bin/env python3
"""Tier ramps of the acid crawlers (CLAUDE_CREATURE_TEXTURES.md; palette H-3 + Creepmire acid). One shared graded
paint, four regions: R chitin plates, G flesh, B bone (legs, rings, claws, mandibles), A acid (side sacs, mouth,
throat; its tier glow is also the emission factor, scripts/build_runtime.sh). B's egg pods keep the paint. The tiers
keep the old project's cue (A neutral, B rust-brown, C violet-black, the acid brightening):
  crawler_a  Acid Crawler: purple-black chitin, maroon flesh, ivory bone, green acid
  crawler_b  Bile Crawler: umber-bronze chitin, burnt red flesh, yellowed bone, yellow-green bile
  crawler_c  Corroder: indigo-black chitin, crimson flesh, grey-violet bone, bright lime acid
Writes textures/crawler_ramps.json (materials Crawler and the attachments' Crawler_Att share the mask scheme),
region_variants.py format, with the fit report."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import region_variants as RV

base = RV.load_srgb(ROOT / 'textures/crawler_basecolor_graded.png', 1024)
mask = Image.open(ROOT / 'textures/crawler_region_mask.png')


def hsv_recolour(rgb, hue_deg=None, sat_k=1.0, val_k=1.0):
    rgb = np.clip(rgb, 0, 1)
    mx = rgb.max(-1); mn = rgb.min(-1); c = mx - mn
    s = np.clip(np.where(mx > 1e-6, c / np.maximum(mx, 1e-6), 0) * sat_k, 0, 1)
    v = np.clip(mx * val_k, 0, 1)
    if hue_deg is None:
        h = np.zeros_like(mx)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        m = c > 1e-6
        hr = m & (mx == r); hg = m & (mx == g) & ~hr; hb = m & ~hr & ~hg
        h[hr] = ((g - b)[hr] / c[hr]) % 6; h[hg] = (b - r)[hg] / c[hg] + 2; h[hb] = (r - g)[hb] / c[hb] + 4
    else:
        h = np.full_like(mx, (hue_deg / 60.0) % 6)
    i = np.floor(h).astype(int) % 6; f = h - np.floor(h)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    out = np.zeros_like(rgb)
    for k, (a, b2, c2) in enumerate(((v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q))):
        sel = i == k
        out[sel] = np.stack([a[sel], b2[sel], c2[sel]], -1)
    return out


DESIGN = {   # region -> variant -> (hue or None = kept, saturation x, value x)
    'chitin': {'crawler_a': (288, 0.55, 0.60), 'crawler_b': (28, 0.60, 0.62), 'crawler_c': (255, 0.55, 0.42)},
    'flesh':  {'crawler_a': (None, 1.0, 0.85), 'crawler_b': (12, 1.10, 0.95), 'crawler_c': (352, 1.2, 0.90)},
    'bone':   {'crawler_a': (None, 1.0, 0.95), 'crawler_b': (38, 1.30, 0.85), 'crawler_c': (275, 0.25, 0.70)},
    'acid':   {'crawler_a': (None, 1.0, 1.0), 'crawler_b': (62, 1.10, 1.05), 'crawler_c': (88, 1.15, 1.15)},
}
variants = ['crawler_a', 'crawler_b', 'crawler_c']
ramps = {v: [] for v in variants}; report = {}
for channel, region in zip('RGBA', DESIGN):
    weight = np.asarray(mask.getchannel(channel), np.float64) / 255.0
    tiers = {v: hsv_recolour(base, *DESIGN[region][v]) for v in variants}
    r, rep = RV.fit_ramps(base, tiers, weight)
    for v in variants:
        ramps[v].append(r[v])
    report[region] = rep
mats = [{'base': 'Crawler_A', 'prefix': 'Crawler', 'mask': 'crawler_region_mask.png', 'ramps': ramps}]
out = {'variants': variants, 'materials': mats, 'regions': ['R chitin', 'G flesh', 'B bone', 'A acid'],
       'design': {reg: {v: [x if x is not None else 'kept' for x in DESIGN[reg][v]] for v in variants} for reg in DESIGN},
       'fit_report': report}
json.dump(out, open(ROOT / 'textures/crawler_ramps.json', 'w'), indent=1)
print('RAMPS', json.dumps(report)[:600])
