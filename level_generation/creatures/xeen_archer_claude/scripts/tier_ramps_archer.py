#!/usr/bin/env python3
"""Evil Archer skins: one shared body set (+ the head set, no region), three regions (compose_archer.py):
R capelet, G jerkin, B breeches. Skin, boots, belt, strap, quiver, bracers and the teal hem keep their paint.
  xarch_a  Evil Archer (Clouds image 43, native): every region the ramp fitted to the paint itself (tan suede capelet,
           mottled brown leather jerkin, black breeches), region_variants.fit_ramps, the accepted look
  xarch_b  Evil Ranger (Clouds image 35, native colours): purple capelet (and hood) #6c18a8, teal jerkin #2c6d78,
           magenta breeches #902090 (about 1.3x the sprite's mean colours, which carry baked shading)
  xarch_c  Elite Ranger (design, "darker than B"): near-black violet capelet and hood #2a1a36, charcoal jerkin #2b2f33,
           black breeches #141218
B and C keep the paint's shading: stop k = mid colour (linear) x (A's stop luminance / the region's mean shown
luminance) ^ contrast, clipped (the xeen_tiers_claude 'mid' rule). Writes textures/archer_ramps.json."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import region_variants as RV

REGIONS = ('capelet', 'jerkin', 'breeches')
DESIGN = {'xarch_b': [((108, 24, 168), 1.0), ((44, 109, 120), 1.0), ((144, 32, 144), 1.0)],
          'xarch_c': [((42, 26, 54), 1.0), ((43, 47, 51), 1.0), ((20, 18, 24), 0.8)]}
base = RV.load_srgb(ROOT / 'textures/archer_basecolor_graded.png', 1024)
mask = np.asarray(Image.open(ROOT / 'textures/archer_region_mask.png').convert('RGBA'), np.float64) / 255
lum = RV.luminance(base)
ramps = {'xarch_a': []}
for v in DESIGN:
    ramps[v] = []
rep = {'regions': {}}
for ri, rname in enumerate(REGIONS):
    weight = mask[..., ri]
    fit, frep = RV.fit_ramps(base, {'xarch_a': base}, weight)
    ra = fit['xarch_a']; ramps['xarch_a'].append(ra)
    lum_stops = np.array(ra['colors']) @ RV.LUMA
    core = weight >= 0.9
    t = np.clip((lum[core] - ra['range'][0]) / max(ra['range'][1] - ra['range'][0], 1e-6), 0, 1)
    i0 = np.minimum((t * 15).astype(int), 14); f = t * 15 - i0
    shown = lum_stops[i0] * (1 - f) + lum_stops[i0 + 1] * f
    mean = float(shown.mean())
    for v, specs in DESIGN.items():
        mid, k = specs[ri]
        ml = RV.srgb_to_linear(np.array(mid) / 255.0)
        ratio = np.maximum(lum_stops / mean, 1e-4) ** k
        shown_ratio = (np.maximum(shown / mean, 1e-4) ** k).mean()
        cols = np.clip(ml[None, :] * (ratio / shown_ratio)[:, None], 0, 1)
        ramps[v].append({'range': ra['range'], 'colors': np.round(cols, 6).tolist()})
    rep['regions'][rname] = {'tier_a_fit': frep['xarch_a'], 'core_texels_1k': int(core.sum()), 'mean_shown_luminance': round(mean, 4)}
rep['design_mid_srgb'] = {v: [m for m, _ in s] for v, s in DESIGN.items()}
# the long cape (tiers B/C only) carries its own tiled crop of the capelet's paint: same ramps, its mask all capelet
json.dump({'variants': list(ramps), 'materials': [{'base': 'Archer_A', 'prefix': 'Archer', 'mask': 'archer_region_mask.png',
           'ramps': ramps}, {'base': 'Cape_A', 'prefix': 'Cape', 'mask': 'cape_region_mask.png', 'ramps': ramps}],
           'fit_report': rep}, open(ROOT / 'textures/archer_ramps.json', 'w'), indent=1)
print('RAMPS', json.dumps(rep)[:900])
