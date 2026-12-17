"""T2R goatee split gate: does the chin cap show through or beside the goatee? Orthographic z-buffer renders of the
chin (LOD colour mesh, bind pose or a posed position array) from front, both three-quarters, both profiles, below and
above-front; counts the pixels where a cap face is the nearest surface (the goatee shown), and how far in front of the
surface behind it (goatee or head) it lies. Writes a sheet with those pixels in red.
Usage: t2r_chin_zbuf.py <glb> <meta npz> <level 0|1> <out png> [--px 700] [--pose posed.npy]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

glb, meta, level, out = sys.argv[1], np.load(sys.argv[2]), sys.argv[3], sys.argv[4]
PX = int(sys.argv[sys.argv.index('--px') + 1]) if '--px' in sys.argv else 700
g = Glb(glb)
doc = g.doc
names = [m['name'] for m in doc['meshes']]
mi = names.index('Body.002') if level == '0' else names.index('Body_LOD1')
pr = doc['meshes'][mi]['primitives'][0]
pos = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
if '--pose' in sys.argv:
    pos = np.load(sys.argv[sys.argv.index('--pose') + 1])
tri = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
G = meta[f'lod{level}_G']
cap0 = int(meta[f'lod{level}_cap_face_start'])
kind = np.zeros(len(tri), int)          # 0 head/other, 1 goatee, 2 cap
kind[G] = 1
kind[cap0:] = 2
capc = pos[tri[kind == 2]].reshape(-1, 3)
mid = np.array([float(v) for v in sys.argv[sys.argv.index('--center') + 1:sys.argv.index('--center') + 4]]) \
    if '--center' in sys.argv else capc.mean(0)
span = float(sys.argv[sys.argv.index('--span') + 1]) if '--span' in sys.argv else 0.16
cen = pos[tri].mean(1)
sel = np.nonzero(np.linalg.norm(cen - capc.mean(0), axis=1) < 0.16)[0]


def rot(yaw, pitch):
    a, b = np.radians(yaw), np.radians(pitch)
    Ry = np.array([[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(b), np.sin(b)], [0, -np.sin(b), np.cos(b)]])
    return Rx @ Ry


views = [('front', 0, 0), ('3/4 left', 40, 0), ('3/4 right', -40, 0), ('profile left', 90, 0),
         ('profile right', -90, 0), ('below', 0, 55), ('above front', 0, -30), ('below 3/4', 35, 40)]
total = 0
total_inner = 0
face_px = np.zeros(len(tri), int)
sheet = Image.new('RGB', (PX * 4, (PX + 20) * 2), (50, 50, 50))
dr = ImageDraw.Draw(sheet)
lines = []
for k, (name, yaw, pitch) in enumerate(views):
    R = rot(yaw, pitch)
    q = (pos - mid) @ R.T
    sx = (q[:, 0] / (2 * span) + 0.5) * PX
    sy = (0.5 - q[:, 1] / (2 * span)) * PX
    z = q[:, 2]
    depth = np.full((PX, PX), -np.inf)
    who = np.full((PX, PX), -1)
    second = np.full((PX, PX), -np.inf)
    fn = np.cross(q[tri[:, 1]] - q[tri[:, 0]], q[tri[:, 2]] - q[tri[:, 0]])
    for t in sel:
        if fn[t, 2] <= 0:
            continue
        a, b, c = tri[t]
        xs, ys = np.array([sx[a], sx[b], sx[c]]), np.array([sy[a], sy[b], sy[c]])
        x0, x1 = max(int(np.floor(xs.min())), 0), min(int(np.ceil(xs.max())), PX - 1)
        y0, y1 = max(int(np.floor(ys.min())), 0), min(int(np.ceil(ys.max())), PX - 1)
        if x1 < x0 or y1 < y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(den) < 1e-12:
            continue
        l0 = ((ys[1] - ys[2]) * (X - xs[2]) + (xs[2] - xs[1]) * (Y - ys[2])) / den
        l1 = ((ys[2] - ys[0]) * (X - xs[2]) + (xs[0] - xs[2]) * (Y - ys[2])) / den
        l2 = 1 - l0 - l1
        inside = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        zz = l0 * z[a] + l1 * z[b] + l2 * z[c]
        sub_d = depth[y0:y1 + 1, x0:x1 + 1]
        sub_w = who[y0:y1 + 1, x0:x1 + 1]
        sub_s = second[y0:y1 + 1, x0:x1 + 1]
        nearer = inside & (zz > sub_d)
        sub_s[nearer] = sub_d[nearer]
        further = inside & ~nearer & (zz > sub_s)
        sub_s[further] = zz[further]
        sub_d[nearer] = zz[nearer]
        sub_w[nearer] = t
    kinds = np.where(who >= 0, kind[np.maximum(who, 0)], -1)
    capvis = kinds == 2
    n = int(capvis.sum())
    total += n
    np.add.at(face_px, who[capvis], 1)
    from scipy.ndimage import binary_dilation
    edge = binary_dilation((kinds == 0) | (kinds == -1), iterations=2)
    inner = int((capvis & ~edge).sum())
    total_inner += inner
    lines.append(f"{name}: cap pixels visible {n} (within 2 px of the cut line: {n - inner}, inside the goatee outline: {inner})")
    img = np.zeros((PX, PX, 3), np.uint8)
    img[kinds == 0] = (110, 140, 190)
    img[kinds == 1] = (30, 30, 30)
    img[kinds == 2] = (240, 30, 30)
    img[kinds == -1] = (200, 200, 200)
    ox, oy = (k % 4) * PX, (k // 4) * (PX + 20)
    sheet.paste(Image.fromarray(img), (ox, oy + 20))
    dr.text((ox + 6, oy + 4), f'{name}: cap px {n}', fill=(255, 255, 255))
sheet.save(out)
print('\n'.join(lines))
print('TOTAL cap pixels visible with the goatee on:', total, 'of which inside the goatee outline (not the cut line hairline):', total_inner, '(', PX, 'px per', 2 * span, 'm )')
if '--faces' in sys.argv:
    nv0 = int(meta[f'lod{level}_rim_dup'][0]) if len(meta[f'lod{level}_rim_dup']) else len(pos)
    for t in np.argsort(-face_px)[:12]:
        if face_px[t] == 0:
            break
        c = pos[tri[t]]
        print(f'  cap face {t} px {face_px[t]} cut-line corners {int((tri[t] < nv0).sum())} '
              f'y {c[:, 1].min():.4f}-{c[:, 1].max():.4f} x {c[:, 0].mean():+.4f} z {c[:, 2].mean():.4f}')
