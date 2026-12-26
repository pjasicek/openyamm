"""Rigid ellipses (padded pose-C frame) per man for fitting the pose B/C painting: face and feet as in pose A (the
frames' boxes differ by a few px), the raised forearm with its fist (rhu and rhb: with the fist alone rigid the
cuff's edge bent into an S where the bending began) and the left hand (lhd's lowest 34 %). Writes
work/men_mm6/parts_rigid_c.json: face, right forearm, left hand, 2 feet."""
import json
import sys

import numpy as np

sys.path.insert(0, '.')
import poses  # noqa: E402

ROW = dict(a=38, b=40, c=42, h=44, d=46, e=47, f=48, g=49)
FACE = json.load(open('work/men_mm6/face_rigid.json'))
PARTS = json.load(open('work/men_mm6/parts_rigid.json'))
out = {}
for m, row in ROW.items():
    W = f'work/men_mm6/male{m}'
    names, points = poses.assets(row), poses.geometry(row)
    boxes = json.load(open(f'{W}/poses/poses.json'))
    ax, ay = boxes['A'][0], boxes['A'][1]
    cx0, cy0 = boxes['C'][0], boxes['C'][1]
    dx, dy = (ax - cx0) * 3, (ay - cy0) * 3

    def frame(x, y):
        return (x - cx0) * 3 + 32, (y - cy0) * 3 + 64

    def pixels(key):
        a = np.asarray(poses.layer(names, key, f'{W}/mmerge'))[..., 3] > 40
        ys, xs = np.nonzero(a)
        return xs + points[key][0] * 2, ys + points[key][1] * 2

    ux, uy = pixels('rhu')
    bx, by = pixels('rhb')
    xs, ys = np.concatenate([ux, bx]), np.concatenate([uy, by])
    x0, y0 = frame((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2)
    rfist = [round(x0), round(y0), round((xs.max() - xs.min()) / 2 * 3 * 1.05),
             round((ys.max() - ys.min()) / 2 * 3 * 1.25)]
    lx, ly = pixels('lhd')
    sel = ly >= ly.max() - 0.34 * (ly.max() - ly.min())
    x0, y0 = frame(lx[sel].mean(), ly[sel].mean())
    lfist = [round(x0), round(y0), round(((lx[sel].max() - lx[sel].min()) / 2 + 3) * 3 * 1.25),
             round(((ly.max() - ly[sel].min()) / 2 + 3) * 3 * 1.25)]
    face = FACE[m]
    out[m] = [[face[0] + dx, face[1] + dy, face[2], face[3]], rfist, lfist] + \
        [[x + dx, y + dy, rx, ry] for x, y, rx, ry in PARTS[m][2:]]
json.dump(out, open('work/men_mm6/parts_rigid_c.json', 'w'))
print(out)
