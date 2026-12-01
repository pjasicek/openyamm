#!/usr/bin/env python3
"""Jester skins: one shared body set + the head set (compose_jester.py regions R check, G skin, B boots, A small parts),
the juggling balls are swatches of the body set in region A.
  xjst_a  Mad Fool (Madmen B), opaque, native (Clouds image 10): R/G/B ramps fitted to the paint itself; only three
          ramps, so the bells, eyes, teeth, lips and the balls (A) keep their paint.
  xjst_p  Polter-Fool (Spirits A), the spectral tier: every region pale blue-white (the suit's diamonds stay as light
          and dark ice blue), drawn blended (build_runtime.sh: alphaMode BLEND, base alpha ALPHA_P on the Jester_P and
          JesterHead_P materials); the balls pale as well.
Design stops keep the paint's shading: stop k = mid colour (linear) x (A's stop luminance / the region's mean shown
luminance) ^ contrast, clipped (the ninja's and xeen_tiers_claude 'mid' rule).
Writes textures/jester_ramps.json."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import region_variants as RV

# in-game review 1 (XD-21): at contrast 1.0 the dark diamonds stayed dark and hid the see-through; flattened
P_BODY = [((200, 216, 238), 0.45), ((178, 196, 226), 0.6), ((160, 178, 212), 0.6), ((222, 232, 248), 0.6)]


def design(base, weight, ra, mid, k):
    lum_stops = np.array(ra['colors']) @ RV.LUMA
    core = weight >= 0.9
    lum = RV.luminance(base)
    t = np.clip((lum[core] - ra['range'][0]) / max(ra['range'][1] - ra['range'][0], 1e-6), 0, 1)
    i0 = np.minimum((t * 15).astype(int), 14); f = t * 15 - i0
    shown = lum_stops[i0] * (1 - f) + lum_stops[i0 + 1] * f
    mean = float(shown.mean())
    ml = RV.srgb_to_linear(np.array(mid) / 255.0)
    ratio = np.maximum(lum_stops / mean, 1e-4) ** k
    shown_ratio = (np.maximum(shown / mean, 1e-4) ** k).mean()
    cols = np.clip(ml[None, :] * (ratio / shown_ratio)[:, None], 0, 1)
    return {'range': ra['range'], 'colors': np.round(cols, 6).tolist()}, int(core.sum()), round(mean, 4)


def fit_set(bases, masks, nfit, pdesign):
    base = np.concatenate(bases, 1)
    a, p, rep = [], [], {}
    for ch in range(len(pdesign)):
        weight = np.concatenate([m[..., ch] for m in masks], 1)
        if weight.max() < 0.5:
            raise SystemExit(f'region {ch} is empty')
        ra_, fit = RV.fit_ramps(base, {'a': base}, weight)
        ra = ra_['a']
        if ch < nfit:
            a.append(ra)
        rp, core, mean = design(base, weight, ra, *pdesign[ch])
        p.append(rp)
        rep['RGBA'[ch]] = {'tier_a_fit': fit['a'], 'core_texels': core, 'mean_shown_luminance': mean}
    return {'xjst_a': a, 'xjst_p': p}, rep


T = ROOT / 'textures'
pairs = [('jester_basecolor_graded.png', 'jester_region_mask.png'), ('jester_head_basecolor_graded.png', 'jester_head_region_mask.png')]
bases = [RV.load_srgb(T / b, 1024) for b, _ in pairs]
masks = [np.asarray(Image.open(T / m).convert('RGBA')) / 255.0 for _, m in pairs]
body_ramps, rep_body = fit_set(bases, masks, 3, P_BODY)
mats = [{'base': 'Jester_A', 'prefix': 'Jester', 'mask': 'jester_region_mask.png', 'ramps': body_ramps},
        {'base': 'JesterHead_A', 'prefix': 'JesterHead', 'mask': 'jester_head_region_mask.png', 'ramps': body_ramps}]
json.dump({'variants': ['xjst_a', 'xjst_p'], 'materials': mats, 'fit_report': {'body_head': rep_body},
           'design_mid_srgb': {'xjst_p': [list(x[0]) for x in P_BODY]}},
          open(T / 'jester_ramps.json', 'w'), indent=1)
print('RAMPS', json.dumps(rep_body))
