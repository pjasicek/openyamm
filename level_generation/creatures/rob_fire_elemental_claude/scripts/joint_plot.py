"""X-ray of the fitted joints over the mesh (front and side orthographic point plots; hands enlarged).
Usage: joint_plot.py <npz> <rig_joints.json> <out png>"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw

d = np.load(sys.argv[1]); J = json.load(open(sys.argv[2]))['joints']
co = d['co']; W = d['W']; names = list(d['names'])


def panel(ax_h, ax_v, sel, ctr, size, px=600, colour_by=None):
    im = Image.new('RGB', (px, px), (30, 30, 34)); dr = ImageDraw.Draw(im)
    f = px / size
    P = lambda p: ((p[ax_h] - ctr[0]) * f + px / 2, px / 2 - (p[ax_v] - ctr[1]) * f)
    pts = co[sel]
    cols = None
    if colour_by is not None:
        rng = np.random.default_rng(3); pal = rng.integers(60, 255, (len(names), 3))
        cols = pal[np.argmax(W[sel], 1)]
    for i, p in enumerate(pts):
        x, y = P(p); c = tuple(int(v) for v in cols[i]) if cols is not None else (120, 120, 120)
        dr.rectangle((x - 1, y - 1, x + 1, y + 1), fill=c)
    for n, p in J.items():
        x, y = P(p)
        dr.ellipse((x - 3, y - 3, x + 3, y + 3), outline=(255, 40, 40))
    return im


H = co[:, 2].max() - co[:, 2].min(); mid = (co[:, 2].max() + co[:, 2].min()) / 2
imgs = [panel(0, 2, np.ones(len(co), bool), (0, mid), H * 1.05, colour_by=True),
        panel(1, 2, np.ones(len(co), bool), (0, mid), H * 1.05, colour_by=True)]
for side in ('Left', 'Right'):
    w = np.array(J[side + 'Hand'])
    sel = np.linalg.norm(co - w, axis=1) < 0.1
    cc = co[sel].mean(0)
    imgs.append(panel(0, 2, sel, (cc[0], cc[2]), 0.12, colour_by=True))
sheet = Image.new('RGB', (600 * len(imgs), 600))
for k, im in enumerate(imgs):
    sheet.paste(im, (600 * k, 0))
sheet.save(sys.argv[3])
print('saved', sys.argv[3])
