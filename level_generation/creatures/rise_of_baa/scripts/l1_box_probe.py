"""Print alpha and colour statistics of a box in several RGBA images.

Usage: l1_box_probe.py x0 y0 x1 y1 image...
For each image: opaque fraction, mean RGB of opaque pixels, and the count of
light grey pixels (all channels 150-230, spread under 20) that are opaque.
"""
import sys

import numpy as np
from PIL import Image


def main():
    x0, y0, x1, y1 = (int(v) for v in sys.argv[1:5])
    for path in sys.argv[5:]:
        im = np.asarray(Image.open(path).convert("RGBA")).astype(np.int32)
        box = im[y0:y1, x0:x1]
        alpha = box[..., 3]
        opaque = alpha > 200
        rgb = box[..., :3]
        lo = rgb.min(axis=2)
        hi = rgb.max(axis=2)
        light = opaque & (lo >= 150) & (hi <= 235) & (hi - lo < 20)
        mean = rgb[opaque].mean(axis=0) if opaque.any() else np.zeros(3)
        print(f"{path}: opaque {opaque.mean():.3f} semi {((alpha > 0) & (alpha <= 200)).sum()} "
              f"mean {np.round(mean, 1).tolist()} light-grey opaque px {int(light.sum())}")


if __name__ == "__main__":
    main()
