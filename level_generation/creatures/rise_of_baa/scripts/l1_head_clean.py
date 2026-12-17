#!/usr/bin/env python3
"""Lane L1: the head-set alpha clean (as the Archpriest's head/clean/): alpha below 8 -> 0 with the RGB zeroed, written
to <head dir>/clean/<view>; the selected Codex returns stay untouched.

    l1_head_clean.py <head dir> [<head dir> ...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

for d in map(Path, sys.argv[1:]):
    (d / "clean").mkdir(exist_ok=True)
    for v in ["01_front", "02_back", "03_left", "04_right"]:
        im = np.asarray(Image.open(d / f"{v}.png").convert("RGBA")).copy()
        low = im[:, :, 3] < 8
        im[low] = 0
        Image.fromarray(im).save(d / "clean" / f"{v}.png")
        aura = int(((im[:, :, 3] > 0) & (im[:, :, 3] < 16)).sum())
        print(f"{d.name}/clean/{v}.png: cleared {int(low.sum())} px, aura left {aura}")
