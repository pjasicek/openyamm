#!/usr/bin/env python3
"""Head skin value to the body's (2026-12-11): the Meshy head paints from L1's head masters render about twice as
bright as the tier's graded body (review/shots/<t>_head_front.png, green skin luminance, linear: A head 0.171 vs legs
0.085 and arm 0.108; B 0.092 vs 0.032 and 0.041; C's cyan head 0.345 vs legs 0.391), so the head read as a pale mask
and the figure's value against Maestro fell (A 0.94 -> 0.85, B 0.92 -> 0.82). Maestro's heads carry the body's tone.
rob.json head_value_gain scales the head's skin texels in linear RGB (hue kept), aiming the head at about 1.2 x the
legs (it faces the light); mouth, tongue and teeth are left as painted. Rewrites textures/rob_head_<t>_raw_graded.png:
run after compose_head.py, before build_candidate.sh (the region masks are rebuilt from the result there).
Usage (project folder): head_value.py a b c"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
T = HERE / 'textures'
CFG = json.load(open(HERE / 'rob.json'))
SKIN = {'a': [(58, 118, 0.3)], 'b': [(58, 118, 0.3)], 'c': [(175, 215, 0.3), (35, 70, 0.6), (245, 320, 0.35)]}


def hsv_select(img, ranges):
    h = np.asarray(img.convert('HSV'), np.float64)
    H, S = h[..., 0] * 360 / 255, h[..., 1] / 255
    sel = np.zeros(H.shape, bool)
    for lo, hi, smin in ranges:
        sel |= (H >= lo) & (H <= hi) & (S >= smin)
    return sel


cov = np.load(HERE / 'work' / 'head_keep_raster1024.npz')['tri_id'] >= 0
for t in sys.argv[1:] or ['a', 'b', 'c']:
    gain = float(CFG.get('head_value_gain', {}).get(t, 1.0))
    if gain == 1.0:
        print(t, 'head value gain 1.0: unchanged')
        continue
    hp = T / f'rob_head_{t}_raw_graded.png'
    img = Image.open(hp).convert('RGB')
    lin = (np.asarray(img, np.float64) / 255) ** 2.2
    w = ndimage.gaussian_filter((hsv_select(img, SKIN[t]) & cov).astype(np.float64), 1.5)[..., None]
    out = lin * (1 - w + w * gain)
    Image.fromarray((np.clip(out, 0, 1) ** (1 / 2.2) * 255).round().astype(np.uint8)).save(hp)
    print(t, f'head skin x {gain} (linear), skin weight share {float(w[cov].mean()):.3f}')
