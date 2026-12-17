#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (Executioner head masters): does the paint's horn sit on the render's horn?

Horn = the ivory part (l1_exec_head_warp.horn_mask) in both the master and its input render. Prints horn IoU, and px
of master horn outside the render's horn and of render horn not painted as horn; writes an image: grey = both horn,
blue = master horn only, red = render horn only, over a dim copy of the master.

    l1_part_overlap.py <master.png> <render.png> <out.png>
"""
import sys

import numpy as np
from PIL import Image

from l1_exec_head_warp import horn_mask

m = np.asarray(Image.open(sys.argv[1]).convert("RGBA"))
b = np.asarray(Image.open(sys.argv[2]).convert("RGBA"))
hm, hb = horn_mask(m), horn_mask(b)
iou = (hm & hb).sum() / max((hm | hb).sum(), 1)
print(f"{sys.argv[1].split('/')[-1]}: horn IoU {iou:.3f}; master horn only {int((hm & ~hb).sum())} px, "
      f"render horn only {int((hb & ~hm).sum())} px")
out = (m[..., :3].astype(np.float32) * 0.35 + 60).astype(np.uint8)
out[m[..., 3] < 128] = (255, 255, 255)
out[hm & hb] = (160, 160, 160)
out[hm & ~hb] = (40, 60, 255)
out[hb & ~hm] = (255, 40, 40)
Image.fromarray(out).save(sys.argv[3])
print(sys.argv[3])
