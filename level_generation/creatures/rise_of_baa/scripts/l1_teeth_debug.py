#!/usr/bin/env python3
"""Lane L1, 2026-12-11: where are the painted teeth of an Executioner head master against the part mask's teeth?
Prints the mask teeth (small id-3 pieces in rows 740-775) and the master's ivory pieces near them.
Usage: l1_teeth_debug.py <view> [master png]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).parent))
from l1_exec_parts_fix import R, horn_parts, master_class  # noqa: E402

v = sys.argv[1]
src = Path(sys.argv[2]) if len(sys.argv) > 2 else R / f"raw/round1/{v}.png"
m = np.asarray(Image.open(src).convert("RGBA"))
parts = np.load(R / f"input_renders/parts/{v}_parts.npy")
bh, horn3 = horn_parts(parts)
small3 = (parts == 3) & ~horn3
rows = np.zeros(parts.shape, bool)
rows[740:776] = True
lab3, _ = ndimage.label(small3)
teeth0 = np.isin(lab3, np.unique(lab3[small3 & rows]))
ys, xs = np.nonzero(teeth0)
print(f"mask teeth {teeth0.sum()} px, x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}, "
      f"centroid {ndimage.center_of_mass(teeth0)}")
mc = master_class(m)
near = ndimage.binary_dilation(teeth0, iterations=24) & ~ndimage.binary_dilation(bh, iterations=8)
ivory = (mc == 3) & near
print(f"ivory near the mask teeth: {ivory.sum()} px; on the mask teeth {(ivory & teeth0).sum()} px; "
      f"mask teeth not ivory {(teeth0 & ~(mc == 3)).sum()} px")
lab, n = ndimage.label(ivory)
for i in range(1, n + 1):
    yy, xx = np.nonzero(lab == i)
    if len(yy) >= 10:
        print(f"  ivory piece {i}: {len(yy)} px, x {xx.min()}-{xx.max()}, y {yy.min()}-{yy.max()}")
cls = mc[teeth0 & ~(mc == 3)]
print("classes on the unpainted mask teeth:", {int(k): int((cls == k).sum()) for k in np.unique(cls)})
