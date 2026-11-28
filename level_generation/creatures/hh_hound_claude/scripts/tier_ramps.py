#!/usr/bin/env python3
"""Tier ramps of the hell hounds (CLAUDE_CREATURE_TEXTURES.md; palette H-3). One shared graded paint, two regions:
R chitin plates, G flesh (bone, teeth, claws, horns, ember cracks, eyes and mouth in no region: they keep the paint
in every tier; the ember's tier colour is the emission factor, scripts/build_runtime.sh). The tiers differ in the
chitin and flesh ramps only, keeping the old project's accepted cue (A neutral, B yellow-brown, C red) inside the
hellworld palette:
  hound_a     Ash Hound: purple-black chitin, maroon flesh (the masters' look, chitin a little darker)
  hound_b     Hellhound: umber-bronze chitin (brimstone), burnt orange-red flesh
  hound_c     Hellmaw: blood-crimson black chitin, scarlet flesh
  ashjaw      Ashjaw (boss, Marked): ash-grey chitin, charcoal-maroon flesh
  cerberus    Cerberus: violet-black chitin, deep crimson flesh
  three_jaws  Three-Jaws (boss): black chitin, bright blood-red flesh
Writes textures/hound_ramps.json (hound_a/b/c, ashjaw; material HoundHide_A) and textures/cerberus_ramps.json
(cerberus, three_jaws; material CerbHide_A), region_variants.py format, with the fit report."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import region_variants as RV

base = RV.load_srgb(ROOT / 'textures/hound_basecolor_graded.png', 1024)
mask = Image.open(ROOT / 'textures/hound_region_mask.png')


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
    'chitin': {'hound_a': (None, 1.0, 0.80), 'hound_b': (28, 0.75, 0.85), 'hound_c': (345, 0.95, 0.80),
               'ashjaw': (300, 0.12, 1.05), 'cerberus': (272, 0.85, 0.62), 'three_jaws': (285, 0.45, 0.45)},
    'flesh':  {'hound_a': (None, 1.0, 0.92), 'hound_b': (12, 1.10, 1.02), 'hound_c': (0, 1.20, 1.08),
               'ashjaw': (350, 0.55, 0.62), 'cerberus': (352, 1.05, 0.85), 'three_jaws': (356, 1.25, 1.12)},
}
SETS = {'hound': (['hound_a', 'hound_b', 'hound_c', 'ashjaw'], 'HoundHide_A', 'HoundHide'),
        'cerberus': (['cerberus', 'three_jaws'], 'CerbHide_A', 'CerbHide')}
for name, (variants, mat, prefix) in SETS.items():
    ramps = {v: [] for v in variants}; report = {}
    for channel, region in zip('RG', DESIGN):
        weight = np.asarray(mask.getchannel(channel), np.float64) / 255.0
        tiers = {v: hsv_recolour(base, *DESIGN[region][v]) for v in variants}
        r, rep = RV.fit_ramps(base, tiers, weight)
        for v in variants:
            ramps[v].append(r[v])
        report[region] = rep
    out = {'variants': variants,
           'materials': [{'base': mat, 'prefix': prefix, 'mask': 'hound_region_mask.png', 'ramps': ramps}],
           'regions': ['R chitin plates', 'G flesh'],
           'design': {reg: {v: [x if x is not None else 'kept' for x in DESIGN[reg][v]] for v in variants}
                      for reg in DESIGN},
           'fit_report': report}
    json.dump(out, open(ROOT / f'textures/{name}_ramps.json', 'w'), indent=1)
    print('RAMPS', name, json.dumps(report)[:600])
