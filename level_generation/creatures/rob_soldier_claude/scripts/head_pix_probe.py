"""Debug: one rendered pixel of head_projection's front render: surface point, normal and per-view terms.
Usage: head_pix_probe.py <masters dir> <col> <row> (in the 520 px render)"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import head_projection as HP  # noqa: E402

D, cx, cy = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
pos, tri, nrm = HP.head()
ms = HP.masters(D, pos, tri, HP.FACE)
size = 520
d, r = HP.direction(0, HP.FACE)
h, y = pos @ r, pos[:, 1]
s = size * 0.9 / max(y.max() - y.min(), h.max() - h.min())
px = size / 2 + s * (h - (h.min() + h.max()) / 2)
py = size / 2 - s * (y - (y.min() + y.max()) / 2)
tri_id, bary, _ = HP.raster(px, py, pos @ d, tri, size, size)
t = tri_id[cy, cx]
P = (pos[tri[t]] * bary[cy, cx][:, None]).sum(0)
N = (nrm[tri[t]] * bary[cy, cx][:, None]).sum(0)
print('tri', t, 'P', P.round(4), 'N', (N / np.linalg.norm(N)).round(2))
for name, m in ms.items():
    mx, my = m.pixel(P[None])
    xi, yi = int(mx[0]), int(my[0])
    print(name, 'pixel', xi, yi, 'N.d %.2f' % (N @ m.d), 'P.d %.4f zbuf %.4f' % (P @ m.d, m.zbuf[yi, xi]),
          'alpha %.2f' % m.alpha[yi, xi], 'zbuf tri', m.tri_id[yi, xi])
