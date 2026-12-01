#!/usr/bin/env python3
"""Bake each skin's region ramps into the base colour with the engine rule (textures/demonhead_ramps.json; per region
t = linear luminance over the region's range, colour = mix(colour, ramp(t), mask channel)) -> work/tier_<skin>.png,
for textured renders (render_textured.py) before an export exists."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
W = np.array([0.2126, 0.7152, 0.0722], np.float32)
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)


def ramp(colors, t):
    c = np.array(colors, np.float32); x = np.clip(t, 0, 1) * (len(c) - 1)
    i = np.minimum(x.astype(int), len(c) - 2); f = (x - i)[..., None]
    return c[i] * (1 - f) + c[i + 1] * f


R = json.load(open(ROOT / 'textures/demonhead_ramps.json')); entry = R['materials'][0]
image = Image.open(ROOT / 'textures/demonhead_basecolor_graded.png').convert('RGB')
base = lin(np.asarray(image, np.float32) / 255)
mask = np.stack([np.asarray(ch.resize(image.size, Image.BILINEAR), np.float32) / 255
                 for ch in Image.open(ROOT / 'textures' / entry['mask']).convert('RGBA').split()], -1)
lum = base @ W
for v in R['variants']:
    out = base.copy()
    for c, reg in enumerate(entry['ramps'][v]):
        lo, hi = reg['range']
        out = out * (1 - mask[..., c:c + 1]) + ramp(reg['colors'], (lum - lo) / (hi - lo)) * mask[..., c:c + 1]
    Image.fromarray((np.clip(srgb(out), 0, 1) * 255 + 0.5).astype(np.uint8)).save(ROOT / 'work' / f'tier_{v}.png')
    print('TIER', v)
