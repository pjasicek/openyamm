"""Per-row extreme x of the opaque mask, master vs base. Usage: r3_profile.py <master> <base> <y0> <y1> <step> <side l|r>"""
import sys

import numpy as np
from PIL import Image

master, base, y0, y1, step, side = sys.argv[1:7]
m = np.array(Image.open(master).convert('RGBA'))[:, :, 3] > 127
b = np.array(Image.open(base).convert('RGBA'))[:, :, 3] > 127
for y in range(int(y0), int(y1), int(step)):
    def ext(mask):
        xs = np.nonzero(mask[y])[0]
        if len(xs) == 0:
            return None
        return int(xs.max()) if side == 'r' else int(xs.min())
    em, eb = ext(m), ext(b)
    d = None if em is None or eb is None else em - eb
    print(y, 'master', em, 'base', eb, 'diff', d)
