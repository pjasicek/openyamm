#!/usr/bin/env python3
"""Zero the RGB of fully transparent pixels in master PNGs (gate step, lane L1).

Image-generation returns keep colour under alpha 0 (a hidden glow or backdrop). Projection and Meshy can pick that
colour up at the silhouette, so every selected master gets RGB 0 wherever alpha is 0. Visible pixels are unchanged.

    zero_clear_rgb.py <png>... [--check]

--check only reports. Writes through a temp file + rename (assets may share inodes).
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pngs", nargs="+")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    for path in args.pngs:
        im = Image.open(path)
        if im.mode != "RGBA":
            print(f"{path}: mode {im.mode}, not RGBA; skipped")
            continue
        a = np.array(im)
        clear = a[..., 3] == 0
        dirty = clear & (a[..., :3].max(axis=2) > 0)
        print(f"{path}: clear {clear.mean():.3f}, clear pixels with RGB {int(dirty.sum())}")
        if args.check or not dirty.any():
            continue
        a[clear, :3] = 0
        tmp = path + ".tmp.png"
        Image.fromarray(a, "RGBA").save(tmp)
        os.replace(tmp, path)
        print(f"   zeroed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
