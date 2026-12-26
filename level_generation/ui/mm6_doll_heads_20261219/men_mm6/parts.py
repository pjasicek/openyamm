"""Hand and foot ellipses (padded pose-A frame) per man, from the MMerge layers' placement: the hand is the lowest 30 %
of each arm layer (rhd, lho), a foot the lowest 9 % of each leg of the body. Writes work/men_mm6/parts_rigid.json and
the check picture work/men_mm6/parts.png."""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, '.')
import poses  # noqa: E402

ROW = dict(a=38, b=40, c=42, h=44, d=46, e=47, f=48, g=49)
out, pics = {}, []
for m, row in ROW.items():
    W = f'work/men_mm6/male{m}'
    names, points = poses.assets(row), poses.geometry(row)
    box = json.load(open(f'{W}/poses/poses.json'))['A']
    def frame(x, y):
        return (x - box[0]) * 3 + 32, (y - box[1]) * 3 + 64
    parts = []
    for key in ('rhd', 'lho'):
        a = np.asarray(poses.layer(names, key, f'{W}/mmerge'))[..., 3] > 40
        ys, xs = np.nonzero(a)
        y0 = ys.max() - 0.34 * (ys.max() - ys.min())
        sel = ys >= y0
        cx = xs[sel].mean() + points[key][0] * 2; cy = ys[sel].mean() + points[key][1] * 2
        rx = (xs[sel].max() - xs[sel].min()) / 2 + 3; ry = (ys.max() - y0) / 2 + 3
        X, Y = frame(cx, cy); parts.append([round(X), round(Y), round(rx * 3 * 1.25), round(ry * 3 * 1.25)])
    a = np.asarray(poses.layer(names, 'bod', f'{W}/mmerge'))[..., 3] > 40
    ys, xs = np.nonzero(a)
    legs = a.copy(); legs[:int(ys.min() + 0.55 * (ys.max() - ys.min()))] = False
    cols = np.flatnonzero(legs.any(0)); mid = (cols.min() + cols.max()) / 2
    for side in (xs < mid, xs >= mid):
        leg = side & (ys > ys.min() + 0.55 * (ys.max() - ys.min()))
        sy, sx = ys[leg], xs[leg]
        sel = sy >= sy.max() - 0.075 * (ys.max() - ys.min())
        yy, xx = sy[sel], sx[sel]
        cx = xx.mean() + points['bod'][0] * 2; cy = yy.mean() + points['bod'][1] * 2
        rx = (xx.max() - xx.min()) / 2 + 3; ry = (yy.max() - yy.min()) / 2 + 3
        X, Y = frame(cx, cy); parts.append([round(X), round(Y), round(rx * 3 * 1.1), round(ry * 3 * 1.15)])
    out[m] = parts
    im = Image.open(f'{W}/poses/inP_A.png').convert('RGB'); d = ImageDraw.Draw(im)
    for x, y, rx, ry in parts + [json.load(open('work/men_mm6/face_rigid.json'))[m]]:
        d.ellipse((x - rx, y - ry, x + rx, y + ry), outline=(255, 0, 0), width=4)
    pics.append(im.resize((im.width // 3, im.height // 3)))
json.dump(out, open('work/men_mm6/parts_rigid.json', 'w'))
sheet = Image.new('RGB', (sum(p.width for p in pics), pics[0].height))
x = 0
for p in pics:
    sheet.paste(p, (x, 0)); x += p.width
sheet.save('work/men_mm6/parts.png')
print(out)
