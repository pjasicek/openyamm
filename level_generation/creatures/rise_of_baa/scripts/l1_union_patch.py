#!/usr/bin/env python3
"""Lane L1, 2026-12-11: inside a polygon, fill the view's transparent pixels from an older version of the view (e.g.
the plume edge a composite polygon cut straight), then drop opaque specks under 200 px anywhere. The view is kept as
raw/pre_union/<view> on the first run, and re-runs start from it.

    l1_union_patch.py <view.png> <older.png> "x,y;x,y;..."
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

v, old, poly = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
keep = v.parent / "raw/pre_union" / v.name
keep.parent.mkdir(parents=True, exist_ok=True)
if not keep.exists():
    shutil.copy2(v, keep)
cur = np.asarray(Image.open(keep).convert("RGBA")).copy()
src = np.asarray(Image.open(old).convert("RGBA"))
pm = Image.new("L", (cur.shape[1], cur.shape[0]), 0)
ImageDraw.Draw(pm).polygon([tuple(int(t) for t in p.split(",")) for p in poly.split(";")], fill=255)
inside = np.asarray(pm) > 0
take = inside & (src[..., 3] > cur[..., 3])
cur[take] = src[take]
lab, n = ndimage.label(cur[..., 3] > 0)
sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
small = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s < 200])
cur[small] = 0
Image.fromarray(cur).save(v)
print(f"{v.name}: {int(take.sum())} px from the older view, {int(small.sum())} px of specks dropped")
