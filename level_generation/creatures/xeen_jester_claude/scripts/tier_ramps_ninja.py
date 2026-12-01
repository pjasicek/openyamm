#!/usr/bin/env python3
"""Ninja skins: one shared body set + the head set, two regions on both (compose_ninja.py): R the blue cloth (hood,
mask, jacket, trousers, strap), G the black cloth (under-shirt, sash, flap, wraps, tabi, gloves, hood crown). Skin,
eyes, stars and scabbard keep their paint in every tier.
Region B (polish pass): the split-toe boots, near-black in B/C/M, dark umber in D, the paint's black in A.
Clouds image 24 draws every ninja in one palette (royal blue suit, black under-layers), so only A is native:
  xnin_a  Ninja (A)            native: both ramps fitted to the paint itself
  xnin_b  Shadow Ninja (B)     charcoal suit with a violet-slate cast, near-black under-layers (as the old xmnk_a)
  xnin_c  Ninja Master (C)     black suit, blood-red under-layers (sash, flap, wraps, gloves, hood crown), near-black
                               boots (polish pass 2026-12-01: red boots read as bare red feet)
  xnin_d  Clan Survivor (D)    Shinobu's people: faded moss-green suit, dark umber under-layers (friendly; D-25)
  xnin_m  Clan Master (boss)   crimson suit, black under-layers, darker folds (contrast 1.4)
The design tiers keep the paint's shading: stop k = mid colour (linear) x (A's stop luminance / the region's mean
shown luminance) ^ contrast, clipped (the xeen_tiers_claude 'mid' rule, as tier_ramps_sorc.py).
Writes textures/ninja_ramps.json (body and head materials, the same ramps)."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import region_variants as RV

DESIGN = {   # tier: (R suit mid sRGB, contrast), (G under-layer mid sRGB, contrast), (B boots mid sRGB, contrast)
    'xnin_b': (((74, 70, 86), 1.0), ((26, 25, 30), 1.0), ((24, 23, 28), 1.0)),
    'xnin_c': (((30, 28, 32), 1.0), ((150, 18, 20), 1.1), ((22, 20, 24), 1.0)),
    'xnin_d': (((78, 104, 62), 1.0), ((52, 40, 28), 1.0), ((40, 31, 22), 1.0)),
    'xnin_m': (((142, 16, 22), 1.4), ((22, 20, 22), 1.0), ((20, 18, 20), 1.0)),
}
pairs = [('ninja_basecolor_graded.png', 'ninja_region_mask.png'), ('ninja_head_basecolor_graded.png', 'ninja_head_region_mask.png')]
bases = [RV.load_srgb(ROOT / 'textures' / b, 1024) for b, _ in pairs]
masks = [np.asarray(Image.open(ROOT / 'textures' / m)) / 255.0 for _, m in pairs]
base = np.concatenate(bases, 1)
ramps = {v: [] for v in ['xnin_a', *DESIGN]}
rep = {}
for ch in (0, 1, 2):
    weight = np.concatenate([m[..., ch] for m in masks], 1)
    ra_, fit = RV.fit_ramps(base, {'a': base}, weight)
    ra = ra_['a']; ramps['xnin_a'].append(ra)
    lum_stops = np.array(ra['colors']) @ RV.LUMA
    core = weight >= 0.9
    lum = RV.luminance(base)
    t = np.clip((lum[core] - ra['range'][0]) / max(ra['range'][1] - ra['range'][0], 1e-6), 0, 1)
    i0 = np.minimum((t * 15).astype(int), 14); f = t * 15 - i0
    shown = lum_stops[i0] * (1 - f) + lum_stops[i0 + 1] * f
    mean = float(shown.mean())
    for v, spec in DESIGN.items():
        mid, k = spec[ch]
        ml = RV.srgb_to_linear(np.array(mid) / 255.0)
        ratio = np.maximum(lum_stops / mean, 1e-4) ** k
        shown_ratio = (np.maximum(shown / mean, 1e-4) ** k).mean()
        cols = np.clip(ml[None, :] * (ratio / shown_ratio)[:, None], 0, 1)
        ramps[v].append({'range': ra['range'], 'colors': np.round(cols, 6).tolist()})
    rep['RGB'[ch]] = {'tier_a_fit': fit['a'], 'core_texels': int(core.sum()), 'mean_shown_luminance': round(mean, 4)}
mats = [{'base': 'Ninja_A', 'prefix': 'Ninja', 'mask': 'ninja_region_mask.png', 'ramps': ramps},
        {'base': 'NinjaHead_A', 'prefix': 'NinjaHead', 'mask': 'ninja_head_region_mask.png', 'ramps': ramps}]
json.dump({'variants': list(ramps), 'materials': mats, 'fit_report': rep,
           'design_mid_srgb': {v: [list(x[0]) for x in s] for v, s in DESIGN.items()}},
          open(ROOT / 'textures/ninja_ramps.json', 'w'), indent=1)
print('RAMPS', json.dumps(rep))
