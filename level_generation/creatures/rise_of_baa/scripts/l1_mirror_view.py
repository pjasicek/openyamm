#!/usr/bin/env python3
"""Lane L1, 2026-12-11: write the left-right mirror of a master (for a profile whose input render is the exact mirror
of the other profile's, so the pair agrees by construction).

    l1_mirror_view.py <src.png> <dst.png>
"""
import sys

import numpy as np
from PIL import Image

im = np.asarray(Image.open(sys.argv[1]).convert("RGBA"))
Image.fromarray(np.ascontiguousarray(im[:, ::-1])).save(sys.argv[2])
print(f"{sys.argv[2]}: mirror of {sys.argv[1]}")
