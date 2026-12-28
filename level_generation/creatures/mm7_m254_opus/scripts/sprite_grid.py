"""Enlarges the raw stand bitmaps with a grid in percent of the body height (0 = sole line, 100 = crown rim) -> work/tmp/grid_*.png, and prints the outline runs per row."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]
for k in sys.argv[1:] or ['0', '2', '4']:
    a = np.array(Image.open(P / f'review/lead_native/raw/m254sa{k}_a.png').convert('RGBA')); m = a[..., 3] > 0
    ys, xs = np.nonzero(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; H = y1 - y0
    S = 8; c = Image.fromarray(a[y0:y1, x0:x1]).resize(((x1 - x0) * S, H * S), 0); bg = Image.new('RGB', (c.width + 60, c.height + 20), (60, 60, 60)); bg.paste(c, (50, 10), c); d = ImageDraw.Draw(bg)
    for p in range(0, 101, 5): y = 10 + (100 - p) / 100 * H * S; d.line((44, y, bg.width, y), fill=(255, 60, 60) if p % 10 == 0 else (90, 90, 160)); d.text((4, y - 6), str(p), fill=(255, 255, 255))
    for x in range(0, x1 - x0, 10): d.line((50 + x * S, 0, 50 + x * S, 8), fill=(255, 255, 0)); d.text((50 + x * S, 0), str(x), fill=(255, 255, 0))
    bg.save(P / f'work/tmp/grid_{k}.png'); print(k, 'px', H, x1 - x0, bg.size)
    for y in range(y0, y1, 4):
        r = m[y]; e = np.flatnonzero(np.diff(np.r_[0, r.astype(int), 0])).reshape(-1, 2); print(k, round(100 * (y1 - y - .5) / H, 1), [(int(s - x0), int(t - x0)) for s, t in e])
