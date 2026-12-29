"""usage: python parting.py <before> <after> <out.png>: the parting of two masters, large and in the game's frame."""
import sys

import numpy as np
from PIL import Image

import portrait_frames as frames

before, after, out = sys.argv[1:]
sheet = Image.new('RGB', (2130, 900), (52, 48, 44))
for i, path in enumerate((before, after)):
    picture = Image.open(path).convert('RGB')
    sheet.paste(picture.crop((275, 35, 435, 215)).resize((800, 900), Image.BICUBIC), (i * 806, 0))
    small = Image.fromarray(np.asarray(frames.lay(picture, np.array([1, 1, 0, 0]))).astype(np.uint8), 'RGBA')
    small = small.resize((330, 442), Image.LANCZOS)
    sheet.paste(small, (1700, i * 450), small)
sheet.save(out)
