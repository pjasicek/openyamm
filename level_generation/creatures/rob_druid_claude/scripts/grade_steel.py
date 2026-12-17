"""Maestro's dark gunmetal (orchestrator, crusader grade round 1): the metal texels of the graded paint get a darker
plate value and a compressed engraving. Per metal texel: luminance L, plate = masked Gaussian low-pass of L (SIGMA px),
detail = L - plate. Out luminance = plate x K (K sets the metal median to TARGET, sRGB 0-255) + detail x C, C so the
engraving's p95 sits LINES (fraction) above the plate. Chroma kept (colour scaled by out/in luminance). Non-metal
texels unchanged; the metal weight is Meshy's metallic, smoothstepped 0.35-0.65.
Writes textures/rob_<t>_steel.png (eye_slit.py reads it when present) and prints the measured values.
Usage (project folder, after compose_tier.py): grade_steel.py <tier> [TARGET 42] [LINES 0.18] [SIGMA 10]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
T = sys.argv[1]
TARGET = float(sys.argv[2]) if len(sys.argv) > 2 else 42.0
LINES = float(sys.argv[3]) if len(sys.argv) > 3 else 0.18
SIGMA = float(sys.argv[4]) if len(sys.argv) > 4 else 10.0
tex = HERE / 'textures'
col = np.asarray(Image.open(tex / f'rob_{T}_raw_graded.png').convert('RGB'), np.float64)
metal = np.asarray(Image.open(tex / f'rob_{T}_metallic_2k.png').convert('L'), np.float64) / 255
if metal.shape != col.shape[:2]:
    metal = np.asarray(Image.fromarray((metal * 255).astype(np.uint8)).resize(col.shape[1::-1], Image.BILINEAR),
                       np.float64) / 255
w = np.clip((metal - 0.35) / 0.3, 0, 1)
w = w * w * (3 - 2 * w)
L = col @ np.array([0.2126, 0.7152, 0.0722])
m = (w > 0.5).astype(np.float64)
plate = ndimage.gaussian_filter(L * m, SIGMA) / np.maximum(ndimage.gaussian_filter(m, SIGMA), 1e-6)
plate = np.where(m > 0, plate, L)
detail = L - plate
sel = m > 0
K = TARGET / np.median(plate[sel])
pos = detail[sel][detail[sel] > 0]
C = LINES * TARGET / max(np.percentile(pos, 95), 1e-6)
C = min(C, 1.0)
out_l = np.clip(plate * K + detail * C, 0, 255)
scale = np.where(L > 1e-3, out_l / np.maximum(L, 1e-3), 0)
graded = np.clip(col * scale[..., None], 0, 255)
out = col * (1 - w[..., None]) + graded * w[..., None]
Image.fromarray((out + 0.5).astype(np.uint8)).save(tex / f'rob_{T}_steel.png')
newL = out @ np.array([0.2126, 0.7152, 0.0722])
print(f'STEEL {T}: metal texels {int(sel.sum())}, plate median {np.median(plate[sel]):.1f} -> {TARGET:.0f} (K {K:.2f}), '
      f'engraving p95 {np.percentile(pos, 95):.1f} -> x{C:.2f}; metal luminance p10/50/90 '
      f'{np.percentile(L[sel], [10, 50, 90]).round(1).tolist()} -> {np.percentile(newL[sel], [10, 50, 90]).round(1).tolist()}')
