"""L6 head route check: front and left plots of every colour LOD of a head-split GLB (primitive 0 blue, primitive 1
orange), top of the body only. Usage: plot_split_lods.py <family> <split glb> <out png> [ymin 1.2]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
family, src, out = sys.argv[1:4]
ymin = float(sys.argv[4]) if len(sys.argv) > 4 else 1.2
P = C / f'rob_{family}_claude'
sys.path.insert(0, str(P / 'scripts'))
from glb import Glb  # noqa: E402

mesh = json.loads((P / 'texpass.json').read_text())['layout_meshes'][0]
g = Glb(src)
doc = g.doc
mi = [i for i, m in enumerate(doc['meshes']) if m['name'] == mesh][0]
levels = [mi] + doc['meshes'][mi]['extras']['openyamm_lods']
SZ = 420
sheet = Image.new('RGB', (SZ * 2 * len(levels), SZ + 20), (40, 40, 40))
dr = ImageDraw.Draw(sheet)
for li, lm in enumerate(levels):
    polys = []
    for pi, pr in enumerate(doc['meshes'][lm]['primitives']):
        p = g.accessor(pr['attributes']['POSITION']).astype(float)
        f = g.accessor(pr['indices']).reshape(-1, 3)
        for t in f:
            q = p[t]
            if q[:, 1].mean() > ymin:
                polys.append((q, pi))
    allq = np.concatenate([q for q, _ in polys])
    lo, hi = allq.min(0), allq.max(0)
    span = float((hi - lo).max()) * 1.08
    mid = (lo + hi) / 2
    for k, (h, dep, hs, ds) in enumerate(((0, 2, 1, 1), (2, 0, -1, 1))):
        ox = (li * 2 + k) * SZ
        for q, pi in sorted(polys, key=lambda x: ds * x[0][:, dep].mean()):
            pts = [(ox + SZ / 2 + x / span * SZ, 20 + SZ / 2 - y / span * SZ)
                   for x, y in zip((q[:, h] - mid[h]) * hs, q[:, 1] - mid[1])]
            dr.polygon(pts, fill=(240, 150, 40) if pi == 1 else (60, 110, 200), outline=(0, 0, 0))
    dr.text((li * 2 * SZ + 6, 4), doc['meshes'][lm]['name'], fill=(255, 255, 255))
sheet.save(out)
print('WROTE', out)
