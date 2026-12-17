#!/usr/bin/env python3
"""UV-coded debug textures for finding where a viewer artefact sits in the body atlas: hue bands across u (mode u) or
v (mode v), 12 bands, with a thin dark line at each band edge; the region mask black so the ramps keep the colours.
Usage: debug_uv.py <built glb> <out glb> <u|v>"""
import colorsys
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

N = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n')
PUT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/polish_soldier/scripts/polish_glb_images.py')
src, out, mode = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
S, B = 1024, 12
t = (np.arange(S) + 0.5) / S
band = np.minimum((t * B).astype(int), B - 1)
pal = np.array([colorsys.hsv_to_rgb(k / B, 1, 1) for k in range(B)])
row = pal[band]
edge = (np.abs(t * B - np.round(t * B)) < 0.04)[:, None]
row = np.where(edge, 0.05, row)
img = np.broadcast_to(row[None], (S, S, 3)) if mode == 'u' else np.broadcast_to(row[:, None], (S, S, 3))
work = N / 'work'
pc = work / f'debug_uv_{mode}.png'
Image.fromarray((img * 255).astype(np.uint8)).save(pc)
black = work / 'debug_black_mask.png'
Image.new('RGBA', (S, S), (0, 0, 0, 0)).save(black)
subprocess.run([sys.executable, str(PUT), 'put', str(src), str(out), f'imp_basecolor={pc}', f'imp_region_mask={black}'],
               check=True)
print('DEBUG', out, mode)
