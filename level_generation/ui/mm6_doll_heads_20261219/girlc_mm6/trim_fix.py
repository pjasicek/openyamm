"""Repaint the grey patches on the right edge of girlc's checkered tunic trim.

The generated trim is a gold/blue checker that turns into grey-olive blotches on its right edge between canvas rows
381 and 413 (pose A).  Each row gets a phase of the three-column checker; a pixel is repainted only where it is grey
or of the wrong colour for its cell, so the saturated pixels that already fit stay as they are.

Usage: trim_fix.py <bod in> <bod out>
"""

import sys

import numpy as np
from PIL import Image

BOD_X, BOD_Y = 120, 94  # canvas position of grlcbod

Y1, Y2 = (238, 188, 14), (212, 158, 8)
YD, YE = (190, 135, 8), (150, 100, 15)
B1, B2 = (8, 82, 208), (6, 64, 185)
BE = (22, 48, 110)
G = (200, 158, 36)

# canvas row -> {canvas x: colour}; P1 = blue, gold, blue across columns 212-213 / 214-215 / 216-217, P2 the reverse.
P1 = {214: Y1, 215: Y2, 216: B1, 217: B2}
P2 = {214: B1, 215: B2, 216: Y1, 217: Y2}


def plan():
    # Gold separator rows between the cells and a dark gold edge pixel on the right, as in the trim further up.
    rows = {y: {218: YE} for y in range(377, 381)}
    rows[380][216] = Y2
    rows[381] = {215: Y1, 216: Y2, 217: (60, 120, 200), 218: YE}
    phases = [(range(382, 385), P2), (385, G), (range(386, 390), P1), (390, G), (range(391, 395), P2), (395, G),
              (range(396, 399), P1), (399, G), (range(400, 403), P2), (403, G), (range(404, 407), P1), (407, G),
              (range(408, 412), P2)]
    for span, phase in phases:
        for y in (span if isinstance(span, range) else [span]):
            cells = dict(phase) if isinstance(phase, dict) else {x: phase for x in range(214, 218)}
            if y < 407:
                cells[218] = YE
            else:
                cells[218] = YD if phase is not G else G
                cells[219] = YE
            rows[y] = cells
    for y in (412, 413):
        rows[y] = {216: Y2, 217: B2, 218: YD}
    return rows


def kind(colour):
    r, g, b = (int(c) for c in colour)
    if r - b > 90 and r >= g:
        return "Y"
    if b - r > 80:
        return "B"
    return "-"


def target_kind(colour):
    return "Y" if colour[0] > colour[2] else "B"


def main():
    src, dst = sys.argv[1], sys.argv[2]
    image = np.array(Image.open(src).convert("RGBA"))
    changed = 0
    for cy, cells in plan().items():
        for cx, colour in cells.items():
            y, x = cy - BOD_Y, cx - BOD_X
            if image[y, x, 3] < 255:
                continue
            if kind(image[y, x, :3]) == target_kind(colour):
                continue
            image[y, x, :3] = colour
            changed += 1
    Image.fromarray(image).save(dst)
    print(f"repainted {changed} pixels")


if __name__ == "__main__":
    main()
