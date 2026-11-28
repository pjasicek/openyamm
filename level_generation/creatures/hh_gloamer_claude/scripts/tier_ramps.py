#!/usr/bin/env python3
"""Tier ramps of the Gloamers (CLAUDE_CREATURE_TEXTURES.md). One shared graded paint, three regions: R hide (the
tar-black skin), G throat-sac membrane, B pores (bone, teeth, claws and the mouth are in no region and keep the paint
in every tier; the pores' tier glow is the emission factor, scripts/build_runtime.sh). The tiers keep the old
project's accepted cue (A and B warmer hide, C a darker cold hide, pore strength rising) in the tar look:
  gloamer_a  (Gloamer): warm brown-black tar, dim sickly green pores
  gloamer_b  (Tar Gloamer): oily black with a bronze cast, yellow-green pores
  gloamer_c  (Gloamer Brood-Host): cold slate-black, bright lime pores, a deep red sac
Writes textures/gloamer_ramps.json (materials GloamerSkin and GloamerPores share the mask), region_variants.py
format, with the fit report."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import region_variants as RV

base = RV.load_srgb(ROOT / 'textures/gloamer_basecolor_graded.png', 1024)
mask = Image.open(ROOT / 'textures/gloamer_region_mask.png')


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
    'hide':  {'gloamer_a': (22, 0.65, 0.80), 'gloamer_b': (40, 0.45, 0.55), 'gloamer_c': (225, 0.22, 0.45)},
    'sac':   {'gloamer_a': (None, 1.0, 0.85), 'gloamer_b': (350, 1.1, 0.78), 'gloamer_c': (2, 1.25, 0.72)},
    'pores': {'gloamer_a': (95, 0.85, 0.85), 'gloamer_b': (72, 0.95, 1.0), 'gloamer_c': (80, 1.0, 1.1)},
}
variants = ['gloamer_a', 'gloamer_b', 'gloamer_c']
ramps = {v: [] for v in variants}; report = {}
for channel, region in zip('RGB', DESIGN):
    weight = np.asarray(mask.getchannel(channel), np.float64) / 255.0
    tiers = {v: hsv_recolour(base, *DESIGN[region][v]) for v in variants}
    r, rep = RV.fit_ramps(base, tiers, weight)
    for v in variants:
        ramps[v].append(r[v])
    report[region] = rep
mats = [{'base': base_name, 'prefix': prefix, 'mask': 'gloamer_region_mask.png', 'ramps': ramps}
        for base_name, prefix in (('GloamerSkin_A', 'GloamerSkin'), ('GloamerPores_A', 'GloamerPores'))]
out = {'variants': variants, 'materials': mats, 'regions': ['R hide', 'G sac', 'B pores'],
       'design': {reg: {v: [x if x is not None else 'kept' for x in DESIGN[reg][v]] for v in variants} for reg in DESIGN},
       'fit_report': report}
json.dump(out, open(ROOT / 'textures/gloamer_ramps.json', 'w'), indent=1)
print('RAMPS', json.dumps(report)[:600])
