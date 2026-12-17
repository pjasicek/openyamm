"""Full-resolution crop of base vs master with the base edge (red) and master edge (cyan) drawn on the master.
usage: r1_crop.py <tier_dir> <base_dir> <out.png> <x0> <y0> <x1> <y1> [views...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

tier, base, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
x0, y0, x1, y1 = [int(v) for v in sys.argv[4:8]]
views = sys.argv[8:] or ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]


def edge(mask):
    m = Image.fromarray((mask * 255).astype(np.uint8))
    return (np.array(m.filter(ImageFilter.MaxFilter(3))) > 0) & ~(np.array(m.filter(ImageFilter.MinFilter(3))) > 0)


def grey(im):
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return np.array(bg.convert("RGB"))


tiles = []
for v in views:
    m = Image.open(tier / v).convert("RGBA")
    b = Image.open(base / v).convert("RGBA")
    mk = np.array(m)[:, :, 3] > 127
    bk = np.array(b)[:, :, 3] > 127
    bo = grey(b)
    mo = grey(m)
    mo[edge(mk)] = [0, 255, 255]
    mo[edge(bk)] = [255, 0, 0]
    pair = np.concatenate([bo[y0:y1, x0:x1], mo[y0:y1, x0:x1]], axis=1)
    tiles.append(pair)
sheet = np.concatenate(tiles, axis=0) if len(tiles) < 3 else None
if sheet is None:
    # two columns of pairs
    rows = []
    for i in range(0, len(tiles), 2):
        row = tiles[i:i + 2]
        if len(row) == 1:
            row.append(np.full_like(row[0], 40))
        rows.append(np.concatenate(row, axis=1))
    sheet = np.concatenate(rows, axis=0)
Image.fromarray(sheet).save(out)
print(out, sheet.shape)
