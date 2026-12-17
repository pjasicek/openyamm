#!/usr/bin/env python3
"""D-10 check (lane L8): share of the front silhouette that the tier regions cover, from a preview_tiers.py --mask
image drawn with one skin and only the front view (row 2 is the mask view; region colours are saturated, unmasked
texels keep the dull base colour).

    front_coverage.py <model.glb> <skin> <work.png>"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

XT = Path(__file__).resolve().parents[2] / 'xeen_tiers_claude/preview_tiers.py'
glb, skin, work = sys.argv[1:4]
subprocess.run([sys.executable, str(XT), glb, work, skin, '--mask', '--views', 'front', '--size', '500'], check=True,
               stdout=subprocess.DEVNULL)
im = np.asarray(Image.open(work).convert('RGB')).astype(int)
half = im[im.shape[0] // 2 + 20:]                       # the mask row
bg = half[5, -5]
fig = np.abs(half - bg).max(-1) > 6
mx, mn = half.max(-1), half.min(-1)
masked = fig & (mx > 150) & ((mx - mn) > 0.6 * mx)
print(f'{Path(glb).name} {skin}: regions cover {masked.sum() / max(fig.sum(), 1) * 100:.0f} % of the front silhouette')
