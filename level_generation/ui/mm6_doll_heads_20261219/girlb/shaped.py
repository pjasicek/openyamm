"""girlb's frames 14 (attentive) and 21 (bites her lip), shaped from the master painting: Qwen did too little or
overdid it.

usage: python girlb/shaped.py <master painting> <paintings dir>     # writes q14.png and q21.png
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROWS, COLUMNS = np.mgrid[:948, :708].astype(float)
EYES = ((426, 231), (422, 447))
LIPS = 657, 346  # where the lips meet


def bump(row, column, high, wide):
    return np.exp(-((ROWS - row) / high) ** 2 / 2 - ((COLUMNS - column) / wide) ** 2 / 2)


def moved(picture, down, right=0.0):
    """Every pixel is taken from (row + down, column + right) of the picture."""
    return np.dstack([ndimage.map_coordinates(picture[..., c], [ROWS + down, COLUMNS + right], order=1, mode='nearest')
                      for c in range(3)])


def attentive(master):
    down = np.zeros(ROWS.shape)
    for row, column in EYES:
        down += 10 * bump(row - 56, column, 26, 70)  # the eyebrow goes up
        down -= 0.08 * (ROWS - row) * bump(row, column, 17, 44)  # the eye opens a little
    return moved(master, down)


def bites(master):
    """The lower lip drawn in, the mouth a narrow line. Painted teeth looked silly (the user)."""
    row, column = LIPS
    below, above = np.maximum(ROWS - row, 0), np.maximum(row - ROWS, 0)
    near = np.exp(-(np.abs(COLUMNS - column) / 100) ** 4)
    lower = 20 * (1 - np.exp(-below / 9)) * np.exp(-(np.maximum(below - 14, 0) / 42) ** 2)
    upper = 9 * (1 - np.exp(-above / 9)) * np.exp(-(np.maximum(above - 18, 0) / 22) ** 2)
    corners = 9 * (bump(row, column - 86, 16, 22) + bump(row, column + 86, 16, 22))  # a little up
    return moved(master, (lower - upper) * near + corners, -0.05 * (COLUMNS - column) * bump(row, column, 24, 70))


def main():
    master, folder = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float), Path(sys.argv[2])
    for i, shape in ((14, attentive), (21, bites)):
        Image.fromarray(shape(master).clip(0, 255).astype(np.uint8)).save(folder / f'q{i}.png')


if __name__ == '__main__':
    main()
