"""T2R face graft: pixel difference between two folders of head renders (same names): changed pixels (any RGBA
channel off by more than 8) and the largest channel difference per image.
Usage: face_render_diff.py <dir a> <dir b>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

a, b = Path(sys.argv[1]), Path(sys.argv[2])
for p in sorted(a.glob('*.png')):
    x = np.asarray(Image.open(p), np.int16)
    y = np.asarray(Image.open(b / p.name), np.int16)
    d = np.abs(x - y).max(-1)
    print(f'{p.name}: changed pixels {int((d > 8).sum())}, max difference {int(d.max())}')
