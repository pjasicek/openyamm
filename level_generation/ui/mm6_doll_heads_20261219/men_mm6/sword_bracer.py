"""The bracer of a man's raised sword arm (rhu) takes the painting of his hanging left arm's bracer (lhu).

usage: python men_mm6/sword_bracer.py <lhu.png> <rhu.png> <out.png>
Qwen painted malee's ornate copper bracer almost plain in poses B and C, so it changed when he took up a weapon.
The lhu bracer lies upright (elbow end up), the rhu one flat (elbow end right): each column of the rhu bracer takes
one row of lhu, stretched between the two outlines. rhu keeps its alpha, its dark wrist edge, its elbow rim and the
hand; the colour eases in over the edges, and the underside keeps a shadow as rhu had it.
The boxes are malee's (x2 pixels of the layers).
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

ELBOW_ROW, WRIST_ROW = 12, 52  # lhu: first and last row of copper, inside the two rims
WRIST_X, ELBOW_X = 36, 76  # rhu: first and last column of copper at mid height


def span(alpha_line):
    inside = np.flatnonzero(alpha_line > 200)
    return inside[0], inside[-1]


def edges(alpha, lines):
    """First and last solid pixel of each line, smoothed: the stepped outline would show as streaks."""
    found = np.array([span(alpha[line]) for line in lines], float)
    return ndimage.gaussian_filter1d(found, 2, axis=0, mode='nearest')


def main():
    lhu, rhu = (np.asarray(Image.open(path).convert('RGBA')).astype(float) for path in sys.argv[1:3])
    out = rhu.copy()
    height = rhu.shape[0]
    paint = np.zeros((height, rhu.shape[1], 3))
    weight = np.zeros(rhu.shape[:2])
    columns = np.arange(WRIST_X, ELBOW_X + 1)
    rows = np.interp(columns, (WRIST_X, ELBOW_X), (WRIST_ROW, ELBOW_ROW))
    sides_lhu = edges(lhu[..., 3], rows.round().astype(int))
    sides_rhu = edges(rhu[..., 3].T, columns)
    for x, row, (left, right), (upper, lower) in zip(columns, rows, sides_lhu, sides_rhu):
        top, bottom = span(rhu[:, x, 3])
        y = np.arange(top, bottom + 1)
        across = np.clip((y - upper) / (lower - upper), 0, 1)
        source = left + 1.5 + across * (right - left - 3)
        for channel in range(3):
            paint[y, x, channel] = ndimage.map_coordinates(lhu[..., channel], [np.full(len(y), row), source], order=1)
        paint[y, x] *= (1 - 0.5 * np.clip((across - 0.45) / 0.55, 0, 1))[:, None]
        ends = np.clip(min(x - WRIST_X + 1, ELBOW_X - x + 1) / 3, 0, 1)
        sides = np.clip(np.minimum(y - top, bottom - y) / 2, 0, 1)
        weight[y, x] = ends * sides
    out[..., :3] = rhu[..., :3] * (1 - weight[..., None]) + paint * weight[..., None]
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').save(sys.argv[3])


if __name__ == '__main__':
    main()
