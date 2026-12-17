#!/usr/bin/env python3
"""Lane B3: a picture of where a layout's fragment triangles (UV islands under 8 triangles) sit: four orthographic
projections of the layout's triangles, painter-sorted, fragments red, the rest grey shaded by facing (PIL only).
Usage: b3_fragment_plot.py <family> <layout npz> <out png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CREATURES / 'claude_shared'))
import texture_quality as TQ  # noqa: E402

fam, lay_path, out = sys.argv[1:4]
lay = np.load(lay_path)
uv, xyz = lay['uv'], lay['xyz']
isl = TQ.islands(uv, xyz)
_, inv, cnt = np.unique(isl, return_inverse=True, return_counts=True)
frag = cnt[inv.ravel()] < 8
n = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15)
# (title, horizontal axis, sign, vertical axis, depth axis, sign towards the camera)
views = [('side +x', 2, -1, 1, 0, 1), ('side -x', 2, 1, 1, 0, -1), ('front +z', 0, 1, 1, 2, 1), ('top +y', 0, 1, 2, 1, 1)]
cell = 520
sheet = Image.new('RGB', (cell * 4, cell + 30), (32, 32, 32))
d = ImageDraw.Draw(sheet)
d.text((6, 6), f'{fam} {Path(lay_path).stem}: fragments (UV islands < 8 tris) red, {int(frag.sum())} of {len(frag)} '
       f'tris', fill=(255, 255, 160))
for k, (title, hu, hs, vu, dep, ds) in enumerate(views):
    p = np.stack([hs * xyz[:, :, hu], -xyz[:, :, vu]], 2)
    lo, hi = p.reshape(-1, 2).min(0), p.reshape(-1, 2).max(0)
    s = (cell - 40) / max(hi - lo)
    q = (p - lo) * s + 20
    order = np.argsort(ds * xyz[:, :, dep].mean(1))
    for t in order:
        f = max(0.0, ds * n[t, dep])
        g = int(60 + 170 * f)
        col = (min(255, 120 + g), 30, 25) if frag[t] else (g, g, g)
        d.polygon([(float(x) + k * cell, float(y) + 30) for x, y in q[t]], fill=col)
    d.text((k * cell + 8, 34), title, fill=(200, 220, 255))
Path(out).parent.mkdir(parents=True, exist_ok=True)
sheet.save(out)
print('WROTE', out)
