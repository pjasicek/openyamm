"""Splits a long item's master (a haft or grip drawn upright) into a turned haft and flat heads, for build_kr_arms.py.

From lane T's master alpha, scaled to HEIGHT px: the haft axis is the column the most rows cover; each row's haft
radius is the opaque run through that column where the run is narrow (a haft row), interpolated across head rows
(blades, guards, the hook) where the run widens. The head mask is the master minus the haft (the whole run in haft
rows, the haft's inner 60 % in head rows, so blades sink into the haft), with specks under MIN_PIXELS dropped.
Writes work/procedural/masks/<icon>_head.png (alpha) and <icon>_haft.json (axis x, rows [y, radius], size).
Usage: python3 -I scripts/arm_masks.py <icon> [...]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
DESIGNS = json.loads((HERE / 'designs.json').read_text())
OUT = HERE / 'work' / 'procedural' / 'masks'
HEIGHT = 440
MIN_PIXELS = 40


def split(icon):
    image = Image.open(DESIGNS[icon]['painting']).convert('RGBA')
    image = image.crop(image.getbbox())
    scale = HEIGHT / image.height
    image = image.resize((max(8, round(image.width * scale)), HEIGHT), Image.LANCZOS)
    pad = 8
    alpha = np.zeros((HEIGHT + 2 * pad, image.width + 2 * pad), np.float32)
    alpha[pad:pad + HEIGHT, pad:pad + image.width] = np.asarray(image.getchannel('A'), np.float32) / 255.0
    solid = alpha > 0.5
    counts = solid.sum(axis=0)
    axis = int(np.argmax(counts))
    rows, widths = [], {}
    for y in range(solid.shape[0]):
        if not solid[y, axis]:
            continue
        left = axis
        while left > 0 and solid[y, left - 1]:
            left -= 1
        right = axis
        while right < solid.shape[1] - 1 and solid[y, right + 1]:
            right += 1
        widths[y] = (left, right)
    spans = np.array([r - l + 1 for l, r in widths.values()])
    narrow = np.percentile(spans, 35) * 1.6
    haft_rows = {y: (l, r) for y, (l, r) in widths.items() if r - l + 1 <= narrow}
    if DESIGNS[icon].get('haft_from'):
        # A curved blade over a grip (the petal, lane T's icon of 17:47): only rows below this fraction of the height
        # are turned; the blade above, however narrow, stays flat.
        limit = pad + DESIGNS[icon]['haft_from'] * HEIGHT
        widths = {y: lr for y, lr in widths.items() if y > limit}
        haft_rows = {y: lr for y, lr in haft_rows.items() if y > limit}
    if DESIGNS[icon].get('haft_region') == 'below_widest':
        # A dagger: only the grip below the guard (the widest row) is turned; the blade above stays flat.
        guard = max(widths, key=lambda y: widths[y][1] - widths[y][0])
        widths = {y: lr for y, lr in widths.items() if y > guard}
        haft_rows = {y: lr for y, lr in haft_rows.items() if y > guard}
    centre = np.median([(l + r) / 2 for l, r in haft_rows.values()])
    ys = sorted(widths)
    known_y = sorted(haft_rows)
    known_r = [(haft_rows[y][1] - haft_rows[y][0] + 1) / 2 for y in known_y]
    radius = {y: float(np.interp(y, known_y, known_r)) for y in ys}
    head = solid.copy()
    for y, (l, r) in widths.items():
        if y in haft_rows:
            head[y, l:r + 1] = False
        else:
            inner = radius[y] * 0.6
            head[y, int(round(centre - inner)):int(round(centre + inner)) + 1] = False
    labels, count = ndimage.label(head)
    sizes = ndimage.sum(head, labels, range(1, count + 1))
    for k, size in enumerate(sizes, start=1):
        if size < MIN_PIXELS:
            head[labels == k] = False
    soft = np.where(head, alpha, 0.0)
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray((soft * 255).astype(np.uint8), 'L').save(OUT / f'{icon}_head.png')
    # Sample the haft every 4 rows (plus its ends) for the lathe.
    sample = [ys[0]] + [y for y in ys[1:-1] if (y - ys[0]) % 4 == 0] + [ys[-1]]
    profile = {'axis': float(centre), 'size': [int(solid.shape[1]), int(solid.shape[0])],
               'rows': [[int(y), round(radius[y], 2)] for y in sample],
               'head_pixels': int(head.sum()), 'haft_rows': len(haft_rows)}
    (OUT / f'{icon}_haft.json').write_text(json.dumps(profile))
    print(f'MASK {icon}: axis {centre:.1f}, haft rows {len(haft_rows)} of {len(widths)}, head px {int(head.sum())}, '
          f'radius median {np.median(known_r):.1f}')


for name in sys.argv[1:]:
    split(name)
