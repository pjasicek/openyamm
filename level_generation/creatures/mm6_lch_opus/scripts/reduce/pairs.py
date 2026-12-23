#!/usr/bin/env python3
"""pairs.py <out.png> <old tag> <new tag> <shot,shot,...> [crop x0,y0,x1,y1] [columns] : pictures of bench.py --close side by side, old left, new right, unscaled; prints the difference per pair."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
B = Path(__file__).resolve().parents[2] / 'work/reduce/bench'; out, a, b, shots = sys.argv[1:5]; box = tuple(int(x) for x in sys.argv[5].split(',')) if len(sys.argv) > 5 else (300, 0, 1300, 900); cols = int(sys.argv[6]) if len(sys.argv) > 6 else 2; C = []
for s in shots.split(','):
    x, y = (Image.open(B / t / f'c_{s}.png').convert('RGB').crop(box) for t in (a, b)); d = np.abs(np.asarray(x).astype(int) - np.asarray(y)).mean(2); I = Image.new('RGB', (x.width * 2 + 4, x.height + 16)); I.paste(x, (0, 16)); I.paste(y, (x.width + 4, 16)); ImageDraw.Draw(I).text((3, 2), f'{s}: old | new', fill=(255, 255, 255)); C.append(I); print(f'{s:12s} mean {d.mean():.2f}  pixels over 30: {100 * (d > 30).mean():.2f} %')
R = [C[i:i + cols] for i in range(0, len(C), cols)]; W = Image.new('RGB', (max(sum(c.width + 8 for c in r) for r in R), sum(max(c.height for c in r) for r in R))); y = 0
for r in R:
    x = 0
    for c in r: W.paste(c, (x, y)); x += c.width + 8
    y += max(c.height for c in r)
W.save(out); print(out, W.size)
