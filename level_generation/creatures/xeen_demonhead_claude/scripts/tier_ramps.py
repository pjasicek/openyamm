#!/usr/bin/env python3
"""Tier ramps of the Demon head (CLAUDE_CREATURE_TEXTURES.md): one shared graded paint, four regions (R skin: face
shell, ridges, crest, nubs, tendrils; G horns; B teeth; A cheek spikes), two skins from the two native sprites:
  xdh_demon  Demon A, Clouds of Xeen image 64 (064.mon 0-7): black skin with red veins, dark grey horns, yellow teeth
             and yellow side claws (the spikes take the claws' yellow)
  xdh_devil  Demon B, Clouds of Xeen image 70 (070.mon 0-7): black face with red veins, brown horns, tan fangs, red
             cheek spikes
Method for horns, teeth and spikes (the Electrapede's, xeen_electrapede_claude/scripts/tier_ramps.py; skin: see
skin_target below): per region the COLOUR comes from that
tier's native pixels of the region (band-averaged chroma by luminance percentile, 15th-95th), each texel keeps its
own luminance, scaled so the region's mean is the native mean x GAIN (sprites carry baked shading); then the shader's
ramp is fitted (region_variants.fit_ramps). Native pixel classes (frame-relative x, y in 0..1, mm4.pal):
  X64: horns  saturation < 0.25, y < 0.4, x < 0.27 or > 0.73;  skin  grey (s < 0.25) or red (h < 15 or > 345, s > 0.5)
       outside the horns;  teeth and claws  yellow (h 40-70, s > 0.4)
  X70: horns  brown (h 15-40, s > 0.25), y < 0.4;  teeth  brown, y > 0.55, x 0.35-0.65;  spikes  red, x < 0.3 or > 0.7;
       skin  grey, dark (v < 0.2) or red, x 0.28-0.72, y > 0.3
Writes textures/demonhead_ramps.json (region_variants.py format) with the fit report."""
import colorsys, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import region_variants as RV

base = RV.load_srgb(ROOT / 'textures/demonhead_basecolor_graded.png', 1024)
mask = Image.open(ROOT / 'textures/demonhead_region_mask.png')


def native(img):
    px, pos = [], []
    for i in range(8):
        a = np.asarray(Image.open(ROOT / 'native' / f'x{img}_mon_{i:04d}.png').convert('RGBA')).astype(np.float64)
        h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; m = a[..., 3] > 0
        px.append(a[m][:, :3] / 255); pos.append(np.stack([xx[m] / w, yy[m] / h], -1))
    px = np.concatenate(px); pos = np.concatenate(pos)
    hsv = np.array([colorsys.rgb_to_hsv(*c) for c in px])
    return px, pos[:, 0], pos[:, 1], hsv[:, 0] * 360, hsv[:, 1], hsv[:, 2]


def classes_x64():
    px, X, Y, H, S, V = native('64')
    red = ((H < 15) | (H > 345)) & (S > 0.5)
    horns = (S < 0.25) & (Y < 0.4) & ((X < 0.27) | (X > 0.73))
    yellow = (H > 40) & (H < 70) & (S > 0.4)
    return px, {'skin': ((S < 0.25) | red) & ~horns, 'horns': horns, 'teeth': yellow, 'spikes': yellow}


def classes_x70():
    px, X, Y, H, S, V = native('70')
    red = ((H < 15) | (H > 345)) & (S > 0.5)
    brown = (H > 15) & (H < 40) & (S > 0.25)
    teeth = brown & (Y > 0.55) & (X > 0.35) & (X < 0.65)
    return px, {'skin': ((S < 0.25) | (V < 0.2) | red) & (X > 0.28) & (X < 0.72) & (Y > 0.3) & ~teeth,
                'horns': brown & (Y < 0.4), 'teeth': teeth, 'spikes': red & ((X < 0.3) | (X > 0.7))}


GAIN = {'horns': 1.35, 'teeth': 1.3, 'spikes': 1.3}
GAIN_TIER = {('xdh_devil', 'teeth'): 2.4, ('xdh_demon', 'spikes'): 1.0}
# Skin: both sprites draw a black face with thin red veins, and the Meshy paint (from masters made from X70) already is
# that; the percentile mapping put the sprites' red share (25-40 % of the skin pixels, crest and spike roots included)
# on most of the skin. So the skin keeps the paint: the Devil exactly, the Demon (X64, black) with every texel but the strongly
# red veins pulled to neutral grey and the whole region at 0.6 in linear light (0.8 read maroon in the bestiary).
def skin_target(variant):
    if variant == 'xdh_devil':
        return base, dict(method='paint kept (identity)')
    lin = RV.srgb_to_linear(base)
    l = lin @ RV.LUMA
    red = np.clip((lin[..., 0] - lin[..., 1:].max(-1)) / np.maximum(lin[..., 0], 1e-4), 0, 1)
    keep = np.clip((red - 0.6) / 0.25, 0, 1)[..., None]            # only the strongly red vein texels keep colour
    grey = np.repeat(l[..., None], 3, -1)
    out = (lin * keep + grey * (1 - keep)) * 0.6
    enc = np.where(out <= 0.0031308, out * 12.92, 1.055 * np.clip(out, 0, None) ** (1 / 2.4) - 0.055)
    return enc, dict(method='paint, non-vein texels neutral, x0.6 linear; veins kept')


def target_for(nat, region, weight, variant):
    nlin = RV.srgb_to_linear(nat); nl = nlin @ RV.LUMA
    order = np.argsort(nl); nlin, nl = nlin[order], nl[order]
    chroma = nlin / np.maximum(nl, 1e-4)[:, None]
    lum = RV.luminance(base)
    sel = weight > 0.05
    q = np.zeros_like(lum)
    vals = lum[sel]; ranks = np.argsort(np.argsort(vals))
    q[sel] = ranks / max(1, len(vals) - 1)
    qq = np.clip(q, 0.15, 0.95)
    nq = np.linspace(0, 1, len(nl))
    grid = np.linspace(0.15, 0.95, 33)
    table = np.array([chroma[(nq >= g - 0.1) & (nq <= g + 0.1)].mean(0) for g in grid])
    c = np.stack([np.interp(qq, grid, table[:, k]) for k in range(3)], -1)
    k = GAIN_TIER.get((variant, region), GAIN[region]) * nl.mean() / max(vals.mean(), 1e-4)
    out_lin = np.clip(c * (lum * k)[..., None], 0, 1)
    enc = np.where(out_lin <= 0.0031308, out_lin * 12.92, 1.055 * out_lin ** (1 / 2.4) - 0.055)
    return np.where(sel[..., None], enc, base), dict(native_px=int(len(nat)), gain=round(float(k), 3),
                                                   native_median_srgb=(np.median(nat, 0) * 255).round().tolist())


variants = ['xdh_demon', 'xdh_devil']
sources = {'xdh_demon': classes_x64(), 'xdh_devil': classes_x70()}
ramps = {v: [] for v in variants}; report = {}; nat_info = {}
for channel, region in zip('RGBA', ('skin', 'horns', 'teeth', 'spikes')):
    weight = np.asarray(mask.getchannel(channel), np.float64) / 255.0
    targets = {}
    for v in variants:
        px, cls = sources[v]
        if region == 'skin':
            targets[v], nat_info[f'{v}:{region}'] = skin_target(v)
        else:
            targets[v], nat_info[f'{v}:{region}'] = target_for(px[cls[region]], region, weight, v)
    r, rep = RV.fit_ramps(base, targets, weight)
    for v in variants:
        ramps[v].append(r[v])
    report[region] = rep
# The Demon's skin ramp is designed, not fitted: a luminance ramp cannot tell the black skin from the red veins (a red
# vein has the luminance of a dark grey), so the least-squares fit averaged them into maroon (seen in the bestiary).
# Lower range: neutral black-grey at 0.55 of the paint's luminance; from t 0.35 to 0.75 it blends into the Devil's
# (the paint's own) red at 0.85, so only the veins and the lit ridges stay red.
skin_dev = np.array(ramps['xdh_devil'][0]['colors']); lo, hi = ramps['xdh_devil'][0]['range']
t = np.linspace(0, 1, 16)
neutral = np.repeat(((lo + t * (hi - lo)) * 0.55)[:, None], 3, 1)
w = np.clip((t - 0.35) / 0.4, 0, 1); w = (w * w * (3 - 2 * w))[:, None]
ramps['xdh_demon'][0] = {'range': [lo, hi], 'colors': np.round(neutral * (1 - w) + skin_dev * 0.85 * w, 5).tolist()}
report['skin']['xdh_demon'] = 'designed (see tier_ramps.py)'
out = {'variants': variants,
       'materials': [{'base': 'Demonhead_A', 'prefix': 'Demonhead', 'mask': 'demonhead_region_mask.png',
                      'ramps': ramps}],
       'regions': ['R skin (face shell, ridges, crest, cheek nubs, tendrils)', 'G horns', 'B teeth', 'A cheek spikes'],
       'native': nat_info, 'fit_report': report}
json.dump(out, open(ROOT / 'textures/demonhead_ramps.json', 'w'), indent=1)
print('RAMPS', json.dumps(report))
print('NATIVE', json.dumps(nat_info))
