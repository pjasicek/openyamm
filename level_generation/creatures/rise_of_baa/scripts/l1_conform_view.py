#!/usr/bin/env python3
"""Lane L1: look sheet of conformed views: per view the pre-conform master with dropped pixels tinted red and added
pixels blue (and the V part mask green), then the conformed master, over grey.

    l1_conform_view.py <out.png> <height> <masters dir> <view> [<masters dir> <view> ...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def over_grey(a: np.ndarray) -> Image.Image:
    rgb = a[..., :3].astype(np.float32)
    al = a[..., 3:4].astype(np.float32) / 255
    return Image.fromarray((rgb * al + 150 * (1 - al)).astype(np.uint8))


out, h = Path(sys.argv[1]), int(sys.argv[2])
pairs = list(zip(sys.argv[3::2], sys.argv[4::2]))
tiles = []
for d, v in pairs:
    d = Path(d)
    pre = np.array(Image.open(d / "raw/preconform" / v).convert("RGBA"))
    post = np.array(Image.open(d / v).convert("RGBA"))
    m, b = pre[..., 3] >= 128, post[..., 3] >= 128
    vis = np.array(over_grey(pre)).astype(np.float32)
    vis[m & ~b] = vis[m & ~b] * 0.3 + np.array([255, 0, 0]) * 0.7
    vis[b & ~m] = np.array([40, 80, 255])
    pm = d / "raw" / f"conform_part_mask_{v}"
    if pm.exists():
        part = np.array(Image.open(pm)) > 0
        vis[part & b] = vis[part & b] * 0.4 + np.array([0, 255, 0]) * 0.6
    for im in (Image.fromarray(vis.astype(np.uint8)), over_grey(post)):
        im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
        ImageDraw.Draw(im).text((4, 4), f"{d.parts[-3]}/{d.parts[-1]} {v}", fill=(255, 255, 255))
        tiles.append(im)
sheet = Image.new("RGB", (sum(t.width for t in tiles), h), (90, 90, 90))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width
sheet.save(out)
print(out, sheet.size)
