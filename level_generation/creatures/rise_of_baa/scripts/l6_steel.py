#!/usr/bin/env python3
"""Lane L6: darken Meshy's near-white raw metal toward Maestro's value (coordinator, 2026-12-11; method of
rob_crusader_claude/scripts/grade_steel.py). Per metal texel of the tier's graded colour: luminance L, plate = masked
Gaussian low-pass of L (sigma 10 px), detail = L - plate; out = plate x K + detail x C with K putting the metal plate
median at --target (sRGB 0-255) and C keeping the engraving's p95 at --lines of the target above the plate. Chroma
kept. Metal weight: Meshy's metallic map (meshy/retexture_body_<t>_v1/, our layout; the compose sets metal 0),
smoothstepped 0.35-0.65. Non-metal texels are scaled by --body (default 1).
Reads and overwrites textures/rob_<t>_raw_graded.png (the input kept once as rob_<t>_raw_graded_presteel.png).
Run after l6_eyes.py, before l6_build.sh.
Usage: l6_steel.py <family> <tier> [--target 110] [--lines 0.18] [--sigma 10] [--body 1.0]"""
import argparse
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

CREATURES = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument('family')
ap.add_argument('tier')
ap.add_argument('--target', type=float, default=110.0)
ap.add_argument('--lines', type=float, default=0.18)
ap.add_argument('--sigma', type=float, default=10.0)
ap.add_argument('--body', type=float, default=1.0, help='sRGB scale on the non-metal texels (cloth, skin, leather)')
a = ap.parse_args()
T = CREATURES / f'rob_{a.family}_claude' / 'textures'
src = T / f'rob_{a.tier}_raw_graded.png'
keep = T / f'rob_{a.tier}_raw_graded_presteel.png'
if not keep.exists():
    shutil.copyfile(src, keep)
col = np.asarray(Image.open(keep).convert('RGB'), np.float64)
mr = Image.open(T.parent / 'meshy' / f'retexture_body_{a.tier}_v1' / 'texture_urls_0_metallic.png').convert('L')
metal = np.asarray(mr.resize(col.shape[1::-1], Image.BILINEAR), np.float64) / 255
w = np.clip((metal - 0.35) / 0.3, 0, 1)
w = w * w * (3 - 2 * w)
L = col @ np.array([0.2126, 0.7152, 0.0722])
m = (w > 0.5).astype(np.float64)
sel = m > 0
if not sel.any():
    Image.fromarray(np.clip(col * a.body + 0.5, 0, 255).astype(np.uint8)).save(src)
    print('STEEL', a.family, a.tier, 'no metal texels; body x', a.body)
    raise SystemExit
plate = ndimage.gaussian_filter(L * m, a.sigma) / np.maximum(ndimage.gaussian_filter(m, a.sigma), 1e-6)
plate = np.where(sel, plate, L)
detail = L - plate
K = a.target / np.median(plate[sel])
pos = detail[sel][detail[sel] > 0]
C = min(a.lines * a.target / max(np.percentile(pos, 95), 1e-6), 1.0)
out_l = np.clip(plate * K + detail * C, 0, 255)
scale = np.where(L > 1e-3, out_l / np.maximum(L, 1e-3), 0)
graded = np.clip(col * scale[..., None], 0, 255)
out = col * a.body * (1 - w[..., None]) + graded * w[..., None]
Image.fromarray((out + 0.5).astype(np.uint8)).save(src)
newL = out @ np.array([0.2126, 0.7152, 0.0722])
print(f'STEEL {a.family} {a.tier}: body x{a.body}; metal texels {int(sel.sum())} ({100 * sel.mean():.1f} %), plate median '
      f'{np.median(plate[sel]):.1f} -> {a.target:.0f} (K {K:.2f}), engraving x{C:.2f}; metal luminance p10/50/90 '
      f'{np.percentile(L[sel], [10, 50, 90]).round(1).tolist()} -> {np.percentile(newL[sel], [10, 50, 90]).round(1).tolist()}')
