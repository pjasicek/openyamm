"""outline.py <set>: painted views against their renders: overlap of the two outlines and the best shift in pixels (light check, a second or two)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]
def mask(f): a = np.asarray(Image.open(f).convert('RGB').resize((1254, 1254)), float); b = np.median(np.r_[a[0], a[-1], a[:, 0], a[:, -1]], 0); r = a / a.sum(2, keepdims=True).clip(1); q = b / b.sum(); return (np.abs(r - q).max(2) > .07) | (np.abs(a.sum(2) - b.sum()) > 110)
for s in sys.argv[1:]:
    for v in ('front', 'left', 'back', 'right'):
        A, B = mask(P / f'work/repaint/{s}_{v}.png'), mask(P / f'references_repaint/{s}_{v}.png'); best = max(((A[12:-12, 12:-12] & np.roll(B, (y, x), (0, 1))[12:-12, 12:-12]).sum() / (A[12:-12, 12:-12] | np.roll(B, (y, x), (0, 1))[12:-12, 12:-12]).sum(), y, x) for y in range(-10, 11, 2) for x in range(-10, 11, 2)); print(s, v, 'IoU', round((A & B).sum() / (A | B).sum(), 3), 'best', round(best[0], 3), 'at', best[1:])
