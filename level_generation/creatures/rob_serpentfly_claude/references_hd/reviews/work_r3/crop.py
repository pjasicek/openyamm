"""Reviewer 3: crop a region of a master and its base over grey, scaled up, plus alpha."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

master, base, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
box = tuple(int(v) for v in sys.argv[4].split(','))
scale = int(sys.argv[5]) if len(sys.argv) > 5 else 3
tiles = []
for p in (base, master):
    im = Image.open(p).convert('RGBA').crop(box)
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    tiles.append(bg.convert('RGB'))
a = np.asarray(Image.open(master).convert('RGBA').crop(box))[:, :, 3]
tiles.append(Image.fromarray(a).convert('RGB'))
w, h = tiles[0].size
sheet = Image.new('RGB', (w * 3, h), (0, 0, 0))
for i, t in enumerate(tiles):
    sheet.paste(t, (i * w, 0))
sheet = sheet.resize((w * 3 * scale, h * scale), Image.NEAREST)
sheet.save(out)
print(Image.open(master).info)
