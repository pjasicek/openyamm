"""Draw each given GLB's LOD0 fluke plate in its own plane (a along the tail direction, b up; filled triangles), with
the pivot R (Tail_27), the floor (y = 0) and a 10 cm grid, side by side. Usage: fluke_plot.py <out png> <glb> [...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from fluke_frame import fluke_vertices, frame  # noqa: E402

S = 300   # px per m
A0, A1, B0, B1 = -0.9, 1.4, -0.3, 1.3
panels = []
for path in sys.argv[2:]:
    G = Glb(path)
    R, d, u, n, _ = frame(G)
    pi, v = fluke_vertices(G, 0)
    p = G.doc['meshes'][0]['primitives'][pi]
    P = G.accessor(p['attributes']['POSITION']).astype(float)
    T = G.accessor(p['indices']).reshape(-1, 3)
    vs = set(v.tolist())
    T = T[[t[0] in vs for t in T]]
    q = P - R
    a, b = q @ d, q @ u
    im = Image.new('RGB', (int((A1 - A0) * S), int((B1 - B0) * S)), (255, 255, 255))
    dr = ImageDraw.Draw(im)

    def px(x, y):
        return ((x - A0) * S, (B1 - y) * S)
    for g in np.arange(-0.9, 1.41, 0.1):
        dr.line([px(g, B0), px(g, B1)], fill=(225, 225, 225))
    for g in np.arange(-0.3, 1.31, 0.1):
        dr.line([px(A0, g), px(A1, g)], fill=(225, 225, 225))
    floor = -R[1]
    dr.line([px(A0, floor), px(A1, floor)], fill=(200, 0, 0), width=2)
    for t in T:
        dr.polygon([px(a[k], b[k]) for k in t], fill=(60, 110, 200))
    dr.ellipse([px(0, 0)[0] - 4, px(0, 0)[1] - 4, px(0, 0)[0] + 4, px(0, 0)[1] + 4], fill=(0, 0, 0))
    dr.text((5, 5), f'{Path(path).name}  (10 cm grid, red = floor, dot = Tail_27; body to the left)', fill=(0, 0, 0))
    panels.append(im)
out = Image.new('RGB', (panels[0].width, sum(p.height for p in panels)), (255, 255, 255))
y = 0
for p in panels:
    out.paste(p, (0, y))
    y += p.height
out.save(sys.argv[1])
print(sys.argv[1], out.size)
