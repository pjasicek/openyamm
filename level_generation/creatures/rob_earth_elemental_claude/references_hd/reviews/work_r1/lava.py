"""Fraction of opaque pixels that read as glowing lava (warm, bright). Usage: lava.py <img>"""
import sys
import numpy as np
from PIL import Image

im = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).astype(float)
r, g, b, a = im[..., 0], im[..., 1], im[..., 2], im[..., 3]
op = a > 200
lava = op & (r > 170) & (r > b + 80)
print(sys.argv[1].split("/")[-2:], "lava fraction", round(lava.sum() / op.sum(), 3))
