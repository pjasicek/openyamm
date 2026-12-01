#!/usr/bin/env python3
"""Skin ramps of the Hell Hornet model (CLAUDE_CREATURE_TEXTURES.md): one shared graded paint, four regions:
R chitin (head, thorax, abdomen, antennae), G wings, B compound eyes, A legs and claws. The red proboscis keeps its
paint in every tier.
  hornet_a  Hell Hornet   Darkside image 20: teal chitin (sprite median 28,68,76; at about 1.35x: 36,94,104, a little
                          less cyan than Meshy's 10,100,104), black legs (sprite 12,12,12; 32,32,34 so the bulbous
                          segments still read), the paint's yellow-green wings and gold eyes (they match the sprite)
  hornet_b  Hornet Swarm  invented (no Xeen image): amber-bronze chitin, olive-yellow wings, red eyes, dark brown legs
  hornet_c  Hornet Queen  invented: royal violet chitin, deep emerald wings, crimson eyes, black-violet legs (and
                          scaled up in the binding)
Modes per region: ('mid', sRGB, contrast) sets the region's average shown colour and keeps each texel's luminance
ratio to the region mean; ('hsv', hue or None, sat x, value x) keeps the texel's value. Then the shader's ramp is fitted
(region_variants.fit_ramps). Writes textures/hornet_ramps.json with the fit report."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import region_variants as RV

base = RV.load_srgb(ROOT / 'textures/hornet_basecolor_graded.png', 1024)
mask = Image.open(ROOT / 'textures/hornet_region_mask.png')

LW = np.array([0.2126, 0.7152, 0.0722])


def lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def enc(c):
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)


def mid_recolour(rgb, weight, colour, contrast=1.0):
    lum = lin(rgb) @ LW
    core = weight >= 0.9
    mean = float(lum[core].mean())
    ratio = np.clip(lum / max(mean, 1e-4), 0, 8) ** contrast
    target = lin(np.array(colour, np.float64) / 255.0)
    return np.clip(enc(target[None, None, :] * ratio[..., None]), 0, 1)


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


DESIGN = {
    'chitin': {'hornet_a': ('mid', (36, 94, 104), 1.0), 'hornet_b': ('mid', (124, 78, 26), 1.05),
               'hornet_c': ('mid', (82, 40, 124), 1.1)},
    'wings': {'hornet_a': ('hsv', None, 1.0, 1.0), 'hornet_b': ('mid', (168, 160, 36), 1.0),
              'hornet_c': ('mid', (28, 140, 72), 1.05)},
    'eyes': {'hornet_a': ('hsv', None, 1.0, 1.0), 'hornet_b': ('mid', (176, 40, 18), 1.0),
             'hornet_c': ('mid', (196, 22, 44), 1.0)},
    'legs': {'hornet_a': ('mid', (32, 32, 34), 1.0), 'hornet_b': ('mid', (44, 30, 20), 1.0),
             'hornet_c': ('mid', (36, 24, 44), 1.0)},
}
variants = ['hornet_a', 'hornet_b', 'hornet_c']
ramps = {v: [] for v in variants}; report = {}
for channel, region in zip('RGBA', DESIGN):
    weight = np.asarray(mask.getchannel(channel), np.float64) / 255.0
    tiers = {}
    for v in variants:
        spec = DESIGN[region][v]
        tiers[v] = mid_recolour(base, weight, spec[1], spec[2]) if spec[0] == 'mid' else hsv_recolour(base, *spec[1:])
    r, rep = RV.fit_ramps(base, tiers, weight)
    for v in variants:
        ramps[v].append(r[v])
    report[region] = rep
out = {'variants': variants,
       'materials': [{'base': 'Hornet_A', 'prefix': 'Hornet', 'mask': 'hornet_region_mask.png', 'ramps': ramps}],
       'regions': ['R chitin', 'G wings', 'B eyes', 'A legs'],
       'design': {reg: {v: [x if x is not None else 'kept' for x in d] for v, d in t.items()}
                  for reg, t in DESIGN.items()},
       'fit_report': report}
json.dump(out, open(ROOT / 'textures/hornet_ramps.json', 'w'), indent=1)
print('RAMPS', json.dumps(report))
