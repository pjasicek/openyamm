#!/usr/bin/env python3
"""The ogre option (MODEL_REMAKE_PLAN N5, for the user to decide; nothing is bound): this body in an ogre skin, as a
preview only. Xeen's Ogre (Clouds image 32) is brown-skinned and bald with a black fur vest; this body has a bare
torso, so the skin preview recolours what exists: skin a dark tan-brown, the trousers near-black, beard black, bands
dark iron. Same 'mid' rule as tier_ramps_giant.py. Writes work/tier_ogre_Giant_A.png and work/tier_ogre_GiantHead_A.png."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'claude_shared'))
import region_variants as RV
OGRE = {'cloth': ((44, 42, 40), 1.2), 'skin': ((132, 84, 52), 1.05), 'hair': ((30, 28, 26), 1.0), 'band': ((70, 66, 62), 1.1)}
cfg = json.load(open(ROOT / 'textures/giant_ramps.json'))
W = RV.LUMA
lin = RV.srgb_to_linear
srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)
base_b = RV.load_srgb(ROOT / 'textures/giant_basecolor_graded.png', 1024)
mask_b = np.asarray(Image.open(ROOT / 'textures/giant_region_mask.png').convert('RGBA'), np.float64) / 255
ramps = []
for ri, rn in enumerate(('cloth', 'skin', 'hair', 'band')):
    ra = cfg['materials'][0]['ramps']['giant_b'][ri]
    lum_stops = np.array(ra['colors']) @ W
    core = mask_b[..., ri] >= 0.9; lum = RV.luminance(base_b)[core]
    t = np.clip((lum - ra['range'][0]) / (ra['range'][1] - ra['range'][0]), 0, 1)
    i0 = np.minimum((t * 15).astype(int), 14); f = t * 15 - i0
    shown = lum_stops[i0] * (1 - f) + lum_stops[i0 + 1] * f; mean = float(shown.mean())
    mid, k = OGRE[rn]; ml = lin(np.array(mid) / 255.0)
    ratio = np.maximum(lum_stops / mean, 1e-4) ** k; sr = (np.maximum(shown / mean, 1e-4) ** k).mean()
    ramps.append({'range': ra['range'], 'colors': np.clip(ml[None, :] * (ratio / sr)[:, None], 0, 1)})
for mname, tex, mask in (('Giant_A', 'giant_basecolor_graded.png', 'giant_region_mask.png'),
                         ('GiantHead_A', 'giant_head_basecolor_graded.png', 'giant_head_region_mask.png')):
    base = lin(np.asarray(Image.open(ROOT / 'textures' / tex).convert('RGB'), np.float64) / 255)
    m = np.asarray(Image.open(ROOT / 'textures' / mask).convert('RGBA'), np.float64) / 255
    lum = base @ W; out = base.copy()
    for c, reg in enumerate(ramps):
        lo, hi = reg['range']; col = reg['colors']
        x = np.clip((lum - lo) / (hi - lo), 0, 1) * 15; i = np.minimum(x.astype(int), 14); f = (x - i)[..., None]
        out = out * (1 - m[..., c:c + 1]) + (col[i] * (1 - f) + col[i + 1] * f) * m[..., c:c + 1]
    Image.fromarray((np.clip(srgb(out), 0, 1) * 255 + 0.5).astype(np.uint8)).save(ROOT / 'work' / f'tier_ogre_{mname}.png')
    print('OGRE', mname)
