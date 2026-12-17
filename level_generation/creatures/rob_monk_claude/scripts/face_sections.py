"""T2R face graft: plane sections of the monk's head pieces in the bind pose (x = const side sections, y = const
horizontal sections), hood magenta / plate blue / cowl green / robe orange / grafted face red.
Usage: face_sections.py <out png> [glb with the graft: its Monk LOD0 triangles past the base's are the face]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
d = np.load(HERE / 'work' / 'face_base_lod0.npz', allow_pickle=True)
tri, pos = d['tri'], d['pos']
tl = np.load(HERE / 'work' / 'face_piece_labels.npy')
sets = {'robe': (pos, tri[tl == 1], (230, 140, 40)), 'cowl': (pos, tri[tl == 5], (40, 180, 80)),
        'hood': (pos, tri[tl == 7], (220, 60, 200)), 'plate': (pos, tri[tl == 8], (60, 140, 240))}
if len(sys.argv) > 2 and sys.argv[2].endswith('.npz'):
    f = np.load(sys.argv[2])
    sets['face'] = (f['V'], f['T'], (240, 40, 40))
elif len(sys.argv) > 2:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from glb import Glb
    g = Glb(sys.argv[2])
    pr = g.doc['meshes'][0]['primitives'][0]
    P2 = g.accessor(pr['attributes']['POSITION']).astype(float)
    T2 = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    sets['face'] = (P2, T2[len(tri):], (240, 40, 40))


def section(P, T, axis, value):
    s = P[T][:, :, axis] - value
    segs = []
    for k in np.nonzero((s.min(1) < 0) & (s.max(1) > 0))[0]:
        pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (s[k, a] > 0) != (s[k, b] > 0):
                t = s[k, a] / (s[k, a] - s[k, b])
                pts.append(P[T[k, a]] + t * (P[T[k, b]] - P[T[k, a]]))
        if len(pts) == 2:
            segs.append(pts)
    return np.array(segs).reshape(-1, 2, 3)


W = 420
PX = 1000   # pixels per metre


def panel(img, ox, oy, title, hx, vy, ctr, segs_or_pts):
    dr = ImageDraw.Draw(img)
    dr.rectangle([ox, oy, ox + W - 1, oy + W - 1], outline=(90, 90, 90))
    dr.text((ox + 6, oy + 4), title, fill=(255, 255, 255))
    for g in np.arange(-0.3, 0.31, 0.05):
        for a, val in ((0, ctr[0] + g), (1, ctr[1] + g)):
            pass

    def to(p):
        return (ox + W / 2 + (p[hx] - ctr[0]) * PX, oy + W / 2 - (p[vy] - ctr[1]) * PX)
    # 5 cm grid
    for k in range(-4, 5):
        gx = ox + W / 2 + k * 0.05 * PX
        gy = oy + W / 2 + k * 0.05 * PX
        dr.line([gx, oy, gx, oy + W], fill=(55, 55, 55))
        dr.line([ox, gy, ox + W, gy], fill=(55, 55, 55))
    for kind, data, col in segs_or_pts:
        if kind == 'seg':
            for s in data:
                dr.line([to(s[0]), to(s[1])], fill=col, width=2)
        else:
            for p in data:
                x, y = to(p)
                dr.point((x, y), fill=col)


xs = [-0.04, 0.0, 0.03]
ys = [1.42, 1.46, 1.50, 1.54, 1.58, 1.62]
img = Image.new('RGB', (W * 6, W * 2), (25, 25, 28))
for i, x in enumerate(xs):
    data = [('seg', section(P, T, 0, x), c) for P, T, c in sets.values()]
    panel(img, i * W, 0, f'side x={x}: z right = front, y up; grid 5 cm', 2, 1, (0.05, 1.50), data)
for name_i, (hx, label) in enumerate(((0, 'front x/y'), (2, 'side z/y'))):
    data = [('pt', P[np.unique(T)], c) for k, (P, T, c) in sets.items() if k != 'robe']
    panel(img, (3 + name_i) * W, 0, f'{label} vertices', hx, 1, (0.0 if hx == 0 else 0.05, 1.50), data)
for i, y in enumerate(ys):
    data = [('seg', section(P, T, 1, y), c) for P, T, c in sets.values()]
    panel(img, i * W, W, f'y={y}: x right, z up = front', 0, 2, (0.0, 0.05), data)
img.save(sys.argv[1])
print('wrote', sys.argv[1])
