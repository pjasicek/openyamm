#!/usr/bin/env python3
"""Give the x2 7load1 page back the loading-bar slot its native page has.

The accepted x2 restoration of 7load1.pcx (hud_inventory/spill_acceptance_20260927) painted the slot out, so the
engine's bar floated over the river. MM7's other four x2 pages keep the native slot at (168, 455)-(472, 474) in 640 x
480 units, which is where LoadingOverlayScreen draws loadprog. This copies 7load2's x2 frame and well onto 7load1 with
a four-pixel feather outside the frame; every other pixel of 7load1 stays as accepted.

    python3 -B level_generation/ui/mm6_loading_20261218/fix_7load1_bar.py
writes out/7load1.png; install it as assets_dev/engine/icons_x2/7load1.png.
"""

import hashlib
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
ACCEPTED = os.path.join(ROOT, 'level_generation/ui/hud_inventory/spill_acceptance_20260927/accepted/engine/icons_x2')
SHA = {'7load1.png': 'f84618b6c9e93983', '7load2.png': '98aec601ce0d496a'}

# The frame's outer edge in the x2 pages (x0, y0, x1, y1), exclusive end, and the feather outside it.
FRAME = (335, 908, 946, 949)
FEATHER = 4


def load(name):
    path = os.path.join(ACCEPTED, name)
    digest = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    assert digest.startswith(SHA[name]), f'{name}: unexpected input {digest}'
    return np.asarray(Image.open(path).convert('RGB')).astype(np.float32)


def main():
    page = load('7load1.png')
    donor = load('7load2.png')
    height, width, _ = page.shape
    ys, xs = np.mgrid[0:height, 0:width]
    x0, y0, x1, y1 = FRAME
    outside = np.maximum.reduce([x0 - xs, xs - (x1 - 1), y0 - ys, ys - (y1 - 1), np.zeros_like(xs)])
    weight = np.clip(1.0 - outside / float(FEATHER + 1), 0.0, 1.0)[..., None]
    result = page * (1.0 - weight) + donor * weight
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    out = os.path.join(HERE, 'out', '7load1.png')
    Image.fromarray(np.clip(result + 0.5, 0, 255).astype(np.uint8)).save(out)
    changed = np.abs(result - page).sum(2) > 0.5
    rows, cols = np.nonzero(changed)
    print(out, 'changed box', cols.min(), rows.min(), cols.max(), rows.max())


if __name__ == '__main__':
    main()
