"""Median colour of the purple pixels and of the grey pixels in a box.

Usage: l1_colour_probe.py x0 y0 x1 y1 image...
purple: opaque, r - g > 30 and b - g > 30. grey: opaque, max - min channel < 25 and luminance 15-200.
"""
import colorsys
import sys

import numpy as np
from PIL import Image


def report(name, pixels):
    if len(pixels) == 0:
        return f"{name} none"
    med = np.median(pixels, axis=0)
    h, s, v = colorsys.rgb_to_hsv(*(med / 255.0))
    return f"{name} n={len(pixels)} median {np.round(med).astype(int).tolist()} hue {h * 360:.0f} sat {s:.2f} val {v:.2f}"


def main():
    x0, y0, x1, y1 = (int(v) for v in sys.argv[1:5])
    for path in sys.argv[5:]:
        im = np.asarray(Image.open(path).convert("RGBA")).astype(np.int32)[y0:y1, x0:x1]
        opaque = im[..., 3] > 200
        r, g, b = im[..., 0], im[..., 1], im[..., 2]
        purple = opaque & (r - g > 30) & (b - g > 30)
        spread = im[..., :3].max(axis=2) - im[..., :3].min(axis=2)
        lum = im[..., :3].mean(axis=2)
        grey = opaque & (spread < 25) & (lum > 15) & (lum < 200)
        print(path.split("/")[-2] + "/" + path.split("/")[-1] + ": "
              + report("purple", im[..., :3][purple]) + "; " + report("grey", im[..., :3][grey]))


if __name__ == "__main__":
    main()
