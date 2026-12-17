"""Two flat silhouettes of a sword prop GLB (from sword_ref.py) in its PCA frame, with a 1 cm grid labelled every 5 cm
along the axis from the socket origin, so handle, guard and pommel can be read. Args: <prop glb> <out png>"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from PIL import Image, ImageDraw
from glb_pose import Glb

g = Glb(sys.argv[1]); pr = g.json['meshes'][0]['primitives'][0]
P = g.accessor(pr['attributes']['POSITION']).astype(float); T = g.accessor(pr['indices']).astype(int).reshape(-1, 3)
c = P.mean(0); ax, b1, b2 = np.linalg.svd(P - c, full_matrices=False)[2]
if (P @ ax).max() + (P @ ax).min() < 0: ax = -ax
s = P @ ax; SC = 700  # px per m
lo, hi = s.min() - 0.03, s.max() + 0.03
H = int((hi - lo) * SC) + 40; Wd = 2 * 260
im = Image.new('RGB', (Wd, H), (20, 20, 24)); d = ImageDraw.Draw(im)
for k, b in enumerate((b1, b2)):
    u = P @ b; um = (u.max() + u.min()) / 2; x0 = 130 + k * 260
    for a in np.arange(np.ceil(lo * 100) / 100, hi, 0.01):
        y = 20 + (hi - a) * SC; five = abs(round(a * 100) % 5) < 1e-6
        d.line([(x0 - 120, y), (x0 + 120, y)], fill=(70, 70, 80) if five else (38, 38, 44))
        if five and k == 0: d.text((2, y - 6), f'{a:+.2f}', fill=(200, 200, 120))
    for tri in T:
        pts = [(x0 + (u[i] - um) * SC, 20 + (hi - s[i]) * SC) for i in tri]
        d.polygon(pts, fill=(170, 170, 185), outline=(90, 90, 110))
    y0 = 20 + hi * SC; d.line([(x0 - 120, y0), (x0 + 120, y0)], fill=(255, 60, 60), width=2)
im.save(sys.argv[2]); print('PLOT', sys.argv[2], im.size)
