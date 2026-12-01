#!/usr/bin/env python3
"""Giant skins: one shared body set + the head set, four regions (compose_giant.py masks): R trousers, G skin, B hair
(beard, eyebrows, ear tufts), A arm bands. The hand wraps, rope belt, eyes, teeth and nails keep their paint.
Darkside image 22 is the wild Giant: orange skin, black hair, magenta trousers, grey iron bands (giant_b = the paint
itself, each region's ramp fitted to it). The others are design choices (Xeen has one sprite for the family):
  giant_b  Giant (wild, B)               native: the paint
  giant_c  Elder Giant (wild, C)         older and darker: burnt-sienna skin, iron-grey hair, deep plum trousers,
                                         dark rusty bands
  giant_e  the People's Giant (E)        friendly ally: the native orange skin and black hair, forest-green trousers,
                                         bright bronze bands
  giant_f  the People's Elder Giant (F)  older and darker like C, but silver-white hair, teal trousers, gold bands
Each design region keeps the paint's shading: stop k = mid colour (linear) x (stop luminance / the region's mean shown
luminance) ^ contrast (the xeen_tiers_claude 'mid' rule). The head uses the body's ramps (merge_head_material.py needs
them equal); regions are fitted on the body set. Writes textures/giant_ramps.json."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import region_variants as RV

REGIONS = ('cloth', 'skin', 'hair', 'band')
DESIGN = {   # variant -> region -> (mid sRGB, contrast); None = the paint (native)
    'giant_b': {},
    'giant_c': {'skin': ((150, 72, 34), 1.05), 'hair': ((128, 126, 124), 1.0), 'cloth': ((84, 28, 74), 1.1),
                'band': ((88, 66, 52), 1.1)},
    'giant_e': {'cloth': ((46, 104, 40), 1.0), 'band': ((176, 128, 58), 1.0)},
    'giant_f': {'skin': ((150, 72, 34), 1.05), 'hair': ((206, 206, 210), 0.8), 'cloth': ((28, 104, 108), 1.0),
                'band': ((206, 162, 64), 1.0)},
}
base = RV.load_srgb(ROOT / 'textures/giant_basecolor_graded.png', 1024)
mask = np.asarray(Image.open(ROOT / 'textures/giant_region_mask.png').convert('RGBA'), np.float64) / 255
lum = RV.luminance(base)
ramps = {v: [] for v in DESIGN}
rep = {}
for ri, rn in enumerate(REGIONS):
    weight = mask[..., ri]
    fit, frep = RV.fit_ramps(base, {'native': base}, weight)
    ra = fit['native']
    lin = np.array(ra['colors']); lum_stops = lin @ RV.LUMA
    core = weight >= 0.9
    t = np.clip((lum[core] - ra['range'][0]) / (ra['range'][1] - ra['range'][0]), 0, 1)
    i0 = np.minimum((t * 15).astype(int), 14); f = t * 15 - i0
    shown = lum_stops[i0] * (1 - f) + lum_stops[i0 + 1] * f
    mean = float(shown.mean())
    rep[rn] = {'native_fit': frep['native'], 'core_texels_1k': int(core.sum()), 'mean_shown_luminance': round(mean, 4)}
    for v, d in DESIGN.items():
        if rn not in d:
            ramps[v].append(ra); continue
        mid, k = d[rn]
        ml = RV.srgb_to_linear(np.array(mid) / 255.0)
        ratio = np.maximum(lum_stops / mean, 1e-4) ** k
        shown_ratio = (np.maximum(shown / mean, 1e-4) ** k).mean()
        cols = np.clip(ml[None, :] * (ratio / shown_ratio)[:, None], 0, 1)
        ramps[v].append({'range': ra['range'], 'colors': np.round(cols, 6).tolist()})
mats = [{'base': 'Giant_A', 'prefix': 'Giant', 'mask': 'giant_region_mask.png', 'ramps': ramps},
        {'base': 'GiantHead_A', 'prefix': 'GiantHead', 'mask': 'giant_head_region_mask.png', 'ramps': ramps}]
json.dump({'variants': list(DESIGN), 'materials': mats,
           'fit_report': {'regions': rep, 'design_mid_srgb': {v: {r: m for r, (m, _) in d.items()} for v, d in DESIGN.items()}}},
          open(ROOT / 'textures/giant_ramps.json', 'w'), indent=1)
print('RAMPS', json.dumps(rep))
