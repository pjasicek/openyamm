#!/usr/bin/env python3
"""Flat views of exported parts alone (front +Z toward the camera at yaw 0): part_views.py <out.png> <part>..."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import preview
P = Path(__file__).resolve().parents[1]
out, parts = sys.argv[1], sys.argv[2:]
rows = []
for p in parts:
    tris = preview.attachment_tris(str(P / 'export' / f'{p}.glb'), np.eye(4))
    row = [preview.draw([np.zeros((0, 3, 3)), tris], yaw, size=260, label=f'{p} yaw {yaw}') for yaw in (0, 90, 180, 270)]
    # axes hint: draw +X arrow label
    rows.append(row)
w, h = rows[0][0].size
sheet = Image.new('RGB', (w * 4, h * len(rows)))
for r, row in enumerate(rows):
    for c, t in enumerate(row):
        sheet.paste(t, (c * w, r * h))
sheet.save(out)
