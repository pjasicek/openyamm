#!/usr/bin/env python3
"""Connected components of a source part, colour-coded (main grey), four yaws: comp_views.py <part> <out.png>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import preview
from reduce import load_source
import groups as G
part, out = sys.argv[1], sys.argv[2]
V, F, *_ = load_source(part)
flab, sizes = G.components(V, F)
order = np.argsort(-sizes)
groups = [V[F[flab == order[0]]]] + [V[F[flab == c]] for c in order[1:]]
tiles = [preview.draw(groups, yaw, size=360, label=f'{part} yaw {yaw}') for yaw in (0, 90, 180, 270)]
sheet = Image.new('RGB', (360 * 4, tiles[0].size[1] + 20), (20, 20, 20))
for i, t in enumerate(tiles):
    sheet.paste(t, (i * 360, 0))
ImageDraw.Draw(sheet).text((4, tiles[0].size[1] + 4), 'sizes: ' + ' '.join(str(sizes[c]) for c in order), fill=(220, 220, 220))
sheet.save(out)
