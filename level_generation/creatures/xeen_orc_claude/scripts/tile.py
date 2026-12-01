#!/usr/bin/env python3
"""Tile the PNGs listed in each <prefix>_tiles.txt into <out>.png (N columns), then delete the tiles.
Args: <out> <cols> [prefix ...] (default prefix = out)"""
import sys, os
from PIL import Image
out, cols = sys.argv[1], int(sys.argv[2]); pres = sys.argv[3:] or [out]
fs = []
for pre in pres:
    fs += [l for l in open(pre + '_tiles.txt').read().split('\n') if l]
ims = [Image.open(f) for f in fs]; w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (w * cols, h * rows), (200, 200, 200))
for i, im in enumerate(ims):
    S.paste(im, ((i % cols) * w, (i // cols) * h))
S.save(out + '.png')
for f in fs:
    os.remove(f)
for pre in pres:
    os.remove(pre + '_tiles.txt')
print(out + '.png', S.size)
