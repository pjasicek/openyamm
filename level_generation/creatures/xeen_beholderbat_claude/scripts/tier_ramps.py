#!/usr/bin/env python3
"""Tier ramps of the Beholder Bat (CLAUDE_CREATURE_TEXTURES.md): one shared graded paint and four regions
(R red flesh: cap, shoulder curls, wing bones, lids, the membrane's red edge; G membrane; B sclera without the veins;
A iris). One skin today, xbb_a = Night Bat C (Beholder Bat), Darkside picture 18. The paint was designed from the
sprite's palette, so xbb_a's ramps reproduce the paint (base -> base fit); a later tier (another colouring of the
Night Bat family) only needs new ramps here. The native region colours of 018.mon 0-7 are printed beside the
painted ones as a check (sprites carry baked shading: their means sit darker than an evenly lit albedo).
Writes textures/beholderbat_ramps.json (region_variants.py format) with the fit report."""
import colorsys, json, sys, glob
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import region_variants as RV

base = RV.load_srgb(ROOT / 'textures/beholderbat_basecolor_graded.png', 1024)
mask = np.asarray(Image.open(ROOT / 'textures/beholderbat_region_mask.png').convert('RGBA'), np.float64) / 255
names = ['flesh', 'membrane', 'sclera', 'iris']
ramps, report = [], {}
for i, n in enumerate(names):
    r, rep = RV.fit_ramps(base, {'xbb_a': base}, mask[..., i])
    ramps.append(r['xbb_a']); report[n] = rep
    core = mask[..., i] >= 0.9
    report[n]['painted_mean_srgb8'] = (base[core].mean(0) * 255).round(1).tolist()
# native region colours (018.mon frames, hue classes)
px = []
for f in sorted(glob.glob(str(ROOT / 'native/d18_mon_*.png'))):
    a = np.asarray(Image.open(f).convert('RGBA'), np.float64) / 255
    px.append(a[a[..., 3] > 0][:, :3])
px = np.concatenate(px)
hsv = np.array([colorsys.rgb_to_hsv(*c) for c in px]); h, s, v = hsv[:, 0] * 360, hsv[:, 1], hsv[:, 2]
classes = {'sclera': (h > 40) & (h < 70) & (s > 0.5), 'iris': (h > 195) & (h < 245) & (s > 0.4),
           'flesh': ((h < 15) | (h > 345)) & (s > 0.5) & (v > 0.25), 'membrane': v < 0.16}
for n, m in classes.items():
    report[n]['native_mean_srgb8'] = (px[m].mean(0) * 255).round(1).tolist()
    report[n]['native_p90_srgb8'] = (np.percentile(px[m], 90, axis=0) * 255).round(1).tolist()
json.dump({'variants': ['xbb_a'],
           'materials': [{'base': 'Beholderbat_A', 'prefix': 'Beholderbat', 'mask': 'beholderbat_region_mask.png',
                          'ramps': {'xbb_a': ramps}}],
           'report': report}, open(ROOT / 'textures/beholderbat_ramps.json', 'w'), indent=1)
print('RAMPS', json.dumps(report))
