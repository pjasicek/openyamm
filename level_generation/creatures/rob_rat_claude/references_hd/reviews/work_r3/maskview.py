"""Reviewer 3: master over grey beside the same master with the conform Codex-repaint mask tinted magenta."""
import sys

import numpy as np
from PIL import Image

master, mask, out = sys.argv[1], sys.argv[2], sys.argv[3]
box = tuple(int(v) for v in sys.argv[4].split(','))
im = Image.open(master).convert('RGBA')
bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
bg.alpha_composite(im)
plain = np.asarray(bg.convert('RGB')).copy()
m = np.asarray(Image.open(mask).convert('L')) > 0
tint = plain.copy()
tint[m] = (0.4 * tint[m] + 0.6 * np.array([255, 0, 255])).astype(np.uint8)
a = Image.fromarray(plain).crop(box)
b = Image.fromarray(tint).crop(box)
sheet = Image.new('RGB', (a.width * 2, a.height))
sheet.paste(a, (0, 0))
sheet.paste(b, (a.width, 0))
sheet.save(out)
