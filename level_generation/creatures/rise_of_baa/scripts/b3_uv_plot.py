#!/usr/bin/env python3
"""Lane B3: draw a layout npz's UV triangles (filled, coloured per island) on a square to see wasted atlas space.
Usage: b3_uv_plot.py <layout npz> <out png> [size]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CREATURES / 'claude_shared'))
import texture_quality as TQ  # noqa: E402

lay_path, out = sys.argv[1:3]
size = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
lay = np.load(lay_path)
uv, xyz = lay['uv'], lay['xyz']
isl = TQ.islands(uv, xyz)
rng = np.random.default_rng(1)
cols = {int(i): tuple(int(c) for c in rng.integers(70, 255, 3)) for i in np.unique(isl)}
im = Image.new('RGB', (size, size), (20, 20, 20))
d = ImageDraw.Draw(im)
for t in range(len(uv)):
    pts = [(float(u) * size, (1.0 - float(v)) * size) for u, v in uv[t]]
    d.polygon(pts, fill=cols[int(isl[t])])
d.text((6, 6), f'{Path(lay_path).stem}: {len(cols)} islands', fill=(255, 255, 160))
im.save(out)
print('WROTE', out)
