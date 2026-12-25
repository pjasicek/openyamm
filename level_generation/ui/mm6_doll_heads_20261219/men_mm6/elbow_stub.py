"""Straight edges for the piece of elbow between the raised arm's bracer and the body (poses B and C).

usage: python men_mm6/elbow_stub.py <letter> <layer dir>
own_outline.json "elbow": "top" = single skin pixels standing above its top edge go (rhu and bod), "side" = single ones
reaching into the clothing take the clothing's colour (bod). Without the setting nothing changes. In place.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import poses  # noqa: E402

m, folder = sys.argv[1], sys.argv[2]
row = dict(a=38, b=40, c=42, h=44, d=46, e=47, f=48, g=49)[m]
todo = json.load(open('men_mm6/own_outline.json'))[m].get('elbow')
if not todo:
    sys.exit()
X0, X1, Y0, Y1 = 126, 146, 234, 272
names, points = poses.assets(row), poses.geometry(row)
layers = {k: np.asarray(poses.layer(names, k, folder).convert('RGBA')).copy() for k in ('bod', 'rhu')}
seen = Image.new('RGBA', (350, 756))
for k, layer in layers.items():
    seen.alpha_composite(poses.placed(Image.fromarray(layer), points[k], (350, 756)))
seen = np.asarray(seen)[Y0:Y1, X0:X1].astype(float)
r, g, b, alpha = (seen[..., k] for k in range(4))
skin = (alpha > 0) & (r > 1.25 * g) & (g > b) & (b > 0.55 * g) & (r > 40)
labels, n = ndimage.label(skin, np.ones((3, 3)))
skin = labels == 1 + np.argmax(ndimage.sum(skin, labels, range(1, n + 1)))
width = skin.sum(1)
full = np.median(width[width > 0])
top = np.flatnonzero(width > 0.7 * full)[0]
high = skin & (np.arange(len(skin))[:, None] < top)
high[:, :-1] &= ~((alpha > 0) & ~skin)[:, 1:]  # beside the clothing a pixel less would be a hole
high &= todo == 'top'


def put(key, y, x, value):
    """One canvas pixel of a layer."""
    y, x = y + Y0 - 2 * points[key][1], x + X0 - 2 * points[key][0]
    if 0 <= y < layers[key].shape[0] and 0 <= x < layers[key].shape[1]:
        layers[key][y, x] = value


for y, x in np.argwhere(high):
    put('bod', y, x, 0)
    put('rhu', y, x, 0)
moved = 0
if todo == 'side':
    ends = np.array([np.flatnonzero(line)[-1] if line.any() else -1 for line in skin])
    rows = np.flatnonzero(width > 0.5 * full)
    for y, limit in zip(rows, ndimage.median_filter(ends[rows], 9, mode='nearest')):
        for x in range(limit + 1, ends[y] + 1):
            put('bod', y, x, seen[y, min(ends[y] + 2, X1 - X0 - 1)].astype(np.uint8))
            moved += 1
for k, layer in layers.items():
    Image.fromarray(layer).save(f'{folder}/{names[k]}.png')
print('elbow piece: pixels above it removed', int(high.sum()), 'and in the clothing repainted', moved)
