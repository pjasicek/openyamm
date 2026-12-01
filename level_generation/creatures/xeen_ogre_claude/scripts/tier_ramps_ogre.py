#!/usr/bin/env python3
"""Ogre skins: one shared body set + the head set, four regions (compose_ogre.py masks): R fur tunic, G skin, B claws
(nails and toe claws), A eye irises. The lips, eye whites and teeth keep their paint. Clouds of Xeen image 32 is the
Ogre: tan-brown skin, black-grey fur, yellow claws, grey-blue eyes (ogre_a = the paint itself, each region's ramp fitted
to it). Xeen draws every Clouds ogre tier with that one picture, so the others are design choices:
  ogre_a          Ogre (A, 11060)            native: the paint
  ogre_b          Ogre Brute (B, 11061)      ruddy chestnut skin, dark brown bear fur, horn-ivory claws, amber eyes
  ogre_c          Ogre Chief (C, 11062)      dark umber skin, silver-grey wolf fur, the yellow claws, yellow eyes
  ogre_chieftain  Ogre Chieftain (11063)     XD-27's boss: ochre-bronze skin, crimson-dyed fur, gold claws, red eyes
Each design region keeps the paint's shading: stop k = mid colour (linear) x (stop luminance / the region's mean shown
luminance) ^ contrast (the xeen_tiers_claude 'mid' rule). The head uses the body's ramps (merge_head_material.py needs
them equal); regions are fitted on the body set, the eyes (head set only) on the head set. Writes
textures/ogre_ramps.json."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import region_variants as RV

REGIONS = ('fur', 'skin', 'claw', 'eye')
DESIGN = {   # variant -> region -> (mid sRGB, contrast); None = the paint (native)
    'ogre_a': {},
    'ogre_b': {'skin': ((132, 64, 40), 1.05), 'fur': ((62, 42, 28), 1.0), 'claw': ((206, 190, 150), 0.9),
               'eye': ((196, 128, 36), 1.0)},
    'ogre_c': {'skin': ((92, 60, 40), 1.08), 'fur': ((150, 150, 148), 0.9), 'eye': ((214, 196, 52), 1.0)},
    'ogre_chieftain': {'skin': ((152, 100, 48), 1.05), 'fur': ((116, 22, 24), 1.0), 'claw': ((226, 172, 40), 1.0),
                       'eye': ((206, 36, 28), 1.0)},
}
SETS = {}
for which in ('', '_head'):
    b_ = RV.load_srgb(ROOT / f'textures/ogre{which}_basecolor_graded.png', 1024)
    m_ = np.asarray(Image.open(ROOT / f'textures/ogre{which}_region_mask.png').convert('RGBA'), np.float64) / 255
    SETS[which] = (b_, m_, RV.luminance(b_))
ramps = {v: [] for v in DESIGN}
rep = {}
for ri, rn in enumerate(REGIONS):
    base, mask, lum = SETS['_head' if rn == 'eye' else '']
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
mats = [{'base': 'Ogre_A', 'prefix': 'Ogre', 'mask': 'ogre_region_mask.png', 'ramps': ramps},
        {'base': 'OgreHead_A', 'prefix': 'OgreHead', 'mask': 'ogre_head_region_mask.png', 'ramps': ramps}]
json.dump({'variants': list(DESIGN), 'materials': mats,
           'fit_report': {'regions': rep, 'design_mid_srgb': {v: {r: m for r, (m, _) in d.items()} for v, d in DESIGN.items()}}},
          open(ROOT / 'textures/ogre_ramps.json', 'w'), indent=1)
print('RAMPS', json.dumps(rep))
