"""Per family and tier: head texels with skin hue and saturation but value over 0.95 (left out of the seam shift by
l6_headlib.skin_mask), as a share of the shifted skin, and the seam shift that was applied. Reads the review heads.
Usage: bright_skin_count.py"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import l6_headlib as HL  # noqa: E402

C = Path(__file__).resolve().parents[2]
for f, tiers in (('servant', 'a'), ('devotee', 'a'), ('prophet', 'a'), ('recruit', 'abc'), ('crossbowman', 'abc')):
    H = HL.Head(f)
    for t in tiers:
        T = C / f'rob_{f}_claude' / 'textures'
        img = np.asarray(Image.open(T / f'review_head_{t}_raw_graded.png').convert('RGB'))
        tri_id, _ = H.raster(img.shape[0])
        cov = tri_id >= 0
        h, s, v = HL.hsv(img)
        hs = (h >= HL.SKIN_HUE[0]) & (h <= HL.SKIN_HUE[1]) & (s >= HL.SKIN_SAT[0]) & (s <= HL.SKIN_SAT[1]) & cov
        inside = hs & (v >= HL.SKIN_VAL[0]) & (v <= HL.SKIN_VAL[1])
        bright = hs & (v > HL.SKIN_VAL[1])
        rep = json.load(open(T / f'review_head_{t}_compose.json'))['seam']
        print(f, t, 'shift', rep.get('lab_shift', rep.get('gain')), 'skin', int(inside.sum()), 'bright', int(bright.sum()),
              f'{100 * bright.sum() / max(inside.sum(), 1):.1f} %')
