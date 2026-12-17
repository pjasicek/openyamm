"""Fixes v2: plane sections of the raw wolf body (fit space before the head ICP) drawn as 2-D line plots: kept faces
black, the faces clean_wr.py deleted red, faces on a boundary edge orange. Shows how the barding flaps lie over the
body. Writes review/fixes_v2/diag/section_<name>.png. Usage: python3 fixes_v2_sections.py"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fixes_v2_geo as G  # noqa: E402

N = HERE.parent
D = N / 'work' / 'diag_v2'
OUTD = N / 'review' / 'fixes_v2' / 'diag'
FS = np.load(D / 'fitstages.npz')
M = FS['M']
keep = np.load(D / 'keep.npz')
DF = np.load(D / 'deleted_faces.npz')
P = keep['co'] @ M[:3, :3].T + M[:3, 3]
pk = G.polys(keep['loop_verts'], keep['loop_tot'])
gk = np.array([keep['group'][p[0]] for p in pk])
T, own = G.tris_of(pk, gk == 0)
dele = np.zeros(len(pk), bool)
dele[DF['keep_face']] = True
cnt, _ = G.edge_use(pk, gk == 0)
rimf = np.array([any(cnt[(min(int(a), int(b)), max(int(a), int(b)))] == 1 for a, b in zip(p, np.roll(p, -1)))
                 if g == 0 else False for p, g in zip(pk, gk)])


def section(name, origin, normal, u, v, box):
    n = np.asarray(normal, float)
    s = (P - origin) @ n
    sv = s[T]
    cross = (sv.min(1) < 0) & (sv.max(1) > 0)
    S = 900
    im = Image.new('RGB', (S, S), (235, 235, 235))
    dr = ImageDraw.Draw(im)
    (u0, u1), (v0, v1) = box
    sc = S / max(u1 - u0, v1 - v0)

    def px(q):
        return ((q @ u - u0) * sc, S - (q @ v - v0) * sc)

    for ti in np.nonzero(cross)[0]:
        tri, st = T[ti], sv[ti]
        pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (st[a] < 0) != (st[b] < 0):
                t = st[a] / (st[a] - st[b])
                pts.append(P[tri[a]] + (P[tri[b]] - P[tri[a]]) * t)
        if len(pts) == 2:
            f = own[ti]
            col = (220, 30, 30) if dele[f] else ((255, 140, 0) if rimf[f] else (20, 20, 20))
            dr.line([px(pts[0]), px(pts[1])], fill=col, width=3 if dele[f] else 2)
    # 5 cm scale bar
    dr.line([(20, S - 20), (20 + 0.05 * sc, S - 20)], fill=(0, 0, 255), width=4)
    dr.text((20, S - 40), f'{name}  5 cm', fill=(0, 0, 255))
    im.save(OUTD / f'section_{name}.png')


ex, ey, ez = np.eye(3)
# transverse sections (looking from the front, x right, z up) and sagittal sections (y right = back, z up)
for y in (-1.15, -1.0, -0.9, -0.8, -0.6, -0.45):
    section(f'y{y:+.2f}', np.array([0, y, 0]), ey, -ex, ez, ((-0.75, 0.75), (0.9, 2.4)))
for x in (0.0, 0.15, 0.3, -0.15, -0.3):
    section(f'x{x:+.2f}', np.array([x, 0, 0]), ex, ey, ez, ((-1.7, -0.1), (0.9, 2.5)))
print('SECTIONS', OUTD)
