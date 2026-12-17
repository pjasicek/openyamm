#!/usr/bin/env python3
"""Lane L1, 2026-12-11: the L2 part briefs' gate for V masters on the devil: the outline at the HANDS, FEET and HEAD
within a few pixels of the devil master. Per view and band (fractions of the base silhouette's height), the
left-most and right-most alpha x and the band's lowest row, master minus base, in px.

    l1_landmarks.py <base dir> <master dir> [views...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

BANDS = {"head": (0.10, 0.17), "hands": (0.50, 0.59), "feet": (0.94, 1.0)}
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]


def alpha(p):
    return np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 127


base, mast = Path(sys.argv[1]), Path(sys.argv[2])
for v in sys.argv[3:] or VIEWS:
    a, b = alpha(base / v), alpha(mast / v)
    rows = np.where(a.any(1))[0]
    y0, y1 = rows[0], rows[-1]
    h = y1 - y0
    out = [v[:-4]]
    for name, (f0, f1) in BANDS.items():
        r0, r1 = int(y0 + f0 * h), int(y0 + f1 * h) + 1
        ca, cb = np.where(a[r0:r1].any(0))[0], np.where(b[r0:r1].any(0))[0]
        if len(ca) == 0 or len(cb) == 0:
            out.append(f"{name} n/a")
            continue
        out.append(f"{name} L{cb[0] - ca[0]:+d} R{cb[-1] - ca[-1]:+d}")
    mb = np.where(b.any(1))[0]
    out.append(f"sole {mb[-1] - y1:+d}")
    print("  ".join(out))
