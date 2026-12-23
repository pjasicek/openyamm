"""Fills the dent in girlb's neck under the hair on the left: the outline ran inwards and jumped out to the
shoulder. The dark crease between neck and shoulder is smoothed too.

usage: python girlb/neck.py <body.png> <out.png>     # once, on the body of commit f2bf066b6d
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

LINE = {97: 53.6, 100: 53.9, 103: 53.6, 105: 52.8, 108: 50.4, 111: 47.0, 114: 42.0}  # row: left edge
MIDDLE = 76.0  # the neck right of this column stays



def smooth(picture):
    """The skin around the crease blurred, without the strap, the hair and the backdrop."""
    colours = picture[..., :3]
    red, green, blue = np.moveaxis(colours, 2, 0)
    skin = ((picture[..., 3] > 200) & (red > 120) & (blue > 0.42 * red) & (green > 0.5 * red)).astype(float)
    weight = np.maximum(ndimage.gaussian_filter(skin, (3.5, 3.5)), 1e-3)
    soft = np.dstack([ndimage.gaussian_filter(colours[..., c] * skin, (3.5, 3.5)) / weight for c in range(3)])
    rows, columns = np.mgrid[:picture.shape[0], :picture.shape[1]]
    share = np.clip((1 - np.hypot((columns - 54) / 13, (rows - 110) / 13)) * 2.2, 0, 0.8) * skin
    return colours + (soft - colours) * share[..., None]


def main():
    body = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(float)
    soft = body.copy()
    soft[..., :3] *= body[..., 3:] / 255
    out = soft.copy()
    for row in range(min(LINE), max(LINE) + 1):
        alpha = body[row, :, 3]
        first = int(np.argmax(alpha > 128))
        edge = first - (alpha[first] - 128) / max(alpha[first] - alpha[first - 1], 1)  # where alpha crosses half
        goal = np.interp(row, list(LINE), list(LINE.values()))
        if goal >= edge:
            continue
        columns = np.arange(body.shape[1], dtype=float)
        inside = (columns - goal) / (MIDDLE - goal)
        source = np.where(columns < MIDDLE, edge + inside * (MIDDLE - edge), columns)
        source = np.where(columns < goal, columns + edge - goal, source)
        for channel in range(4):
            out[row, :, channel] = ndimage.map_coordinates(soft[row, :, channel], [source], order=1, mode='nearest')
    out[..., :3] = np.where(out[..., 3:] > 0, out[..., :3] * 255 / np.maximum(out[..., 3:], 1), 0)
    out[..., :3] = smooth(out)
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').save(sys.argv[2])


if __name__ == '__main__':
    main()
