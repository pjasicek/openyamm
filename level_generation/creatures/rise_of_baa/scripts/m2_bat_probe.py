#!/usr/bin/env python3
"""Lane M2: mean colours of the bat masters' membranes and body (membrane = blue in the base master), per view,
and the mean of Maestro's light and dark membrane pixels (from his standing_views sheet).

    m2_bat_probe.py <masters dir> <base dir> <maestro standing_views.png>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

m, b, n = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
for v in ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]:
    a = np.asarray(Image.open(m / v).convert("RGBA")).astype(np.float32)
    bb = np.asarray(Image.open(b / v).convert("RGBA")).astype(np.float32)
    al = a[..., 3] >= 128
    mem = al & (bb[..., 2] > bb[..., 0] + 25) & (bb[..., 2] > bb[..., 1] + 5)
    body = al & ~mem
    print(f"{v}: membrane {int(mem.sum())} px mean {a[mem][:, :3].mean(0).round(1)}; "
          f"body {int(body.sum())} px mean {a[body][:, :3].mean(0).round(1)}")
s = np.asarray(Image.open(n).convert("RGBA")).astype(np.float32)
al = s[..., 3] >= 128
lum = s[..., :3].mean(-1)
for name, sel in [("light", al & (lum > 90)), ("dark", al & (lum <= 90) & (lum > 15))]:
    print(f"maestro {name}: {int(sel.sum())} px mean {s[sel][:, :3].mean(0).round(1)}")
