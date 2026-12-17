"""Head-fix lane: frame the prepared master views for a Meshy request like the crossbowman's head requests (the object
filling a square canvas: tight square around the alpha's bounding box, 2 % margin, centred), RGB 0 where alpha < 16.
Usage: hf_frame.py <in dir> <out dir> [views 01_front,02_back,03_left,04_right]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
views = (sys.argv[3] if len(sys.argv) > 3 else '01_front,02_back,03_left,04_right').split(',')
dst.mkdir(parents=True, exist_ok=True)
for v in views:
    im = np.asarray(Image.open(src / f'{v}.png').convert('RGBA'))
    ys, xs = np.nonzero(im[..., 3] >= 16)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    side = int(max(x1 - x0, y1 - y0) * 1.04)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    canvas = np.zeros((side, side, 4), np.uint8)
    ox, oy = side // 2 - cx, side // 2 - cy
    canvas[y0 + oy:y1 + oy, x0 + ox:x1 + ox] = im[y0:y1, x0:x1]
    canvas[canvas[..., 3] < 16] = 0
    out = Image.fromarray(canvas, 'RGBA')
    if side < 1024:
        out = out.resize((1024, 1024), Image.LANCZOS)
        a = np.asarray(out).copy()
        a[a[..., 3] < 16] = 0
        out = Image.fromarray(a, 'RGBA')
    out.save(dst / f'{v}.png')
    print(v, 'box', (int(x0), int(y0), int(x1), int(y1)), 'side', side, '->', out.size)
