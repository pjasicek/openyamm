"""Cross-sections of a components npz (glTF frame, y up): plot the triangle/plane intersection segments of the given
components at several heights into one PNG. Args: <npz> <out png> <comp list, comma> <y list, comma>"""
import sys
import numpy as np
from PIL import Image, ImageDraw
D = np.load(sys.argv[1]); co = D['co']; tri = D['tri']; comp = D['comp']
comps = [int(c) for c in sys.argv[3].split(',')]; ys = [float(y) for y in sys.argv[4].split(',')]
S = 400; out = Image.new('RGB', (S * len(ys), S + 20), (30, 30, 30)); d = ImageDraw.Draw(out)
cols = [(255, 255, 255), (255, 120, 120), (120, 255, 120), (120, 160, 255), (255, 255, 120), (255, 120, 255)]
for k, y in enumerate(ys):
    d.text((k * S + 5, S + 4), f'y={y}', fill=(255, 255, 255))
    for ci, c in enumerate(comps):
        t = tri[comp[tri[:, 0]] == c]; P = co[t]
        s = P[:, :, 1] - y
        for i in range(len(t)):
            pts = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                if s[i, a] * s[i, b] < 0:
                    u = s[i, a] / (s[i, a] - s[i, b]); pts.append(P[i, a] + u * (P[i, b] - P[i, a]))
            if len(pts) == 2:
                (x0, _, z0), (x1, _, z1) = pts
                f = lambda x, z: (k * S + S / 2 + x * S / 0.5, S / 2 - (z + 0.18) * S / 0.5)
                d.line([f(x0, z0), f(x1, z1)], fill=cols[ci % len(cols)])
out.save(sys.argv[2])
