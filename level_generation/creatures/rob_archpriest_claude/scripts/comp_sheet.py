"""Component sheet with index labels. Args: <npz co,tri,comp (y up)> <out png> [--only i,j,..] [--yaws ..] [--size N] [--crop cx,cy,span]"""
import sys, argparse
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from raster import render, fit_frame, view_matrix
ap = argparse.ArgumentParser(); ap.add_argument('npz'); ap.add_argument('out')
ap.add_argument('--only', default=''); ap.add_argument('--yaws', default='180,0,270'); ap.add_argument('--size', type=int, default=900)
ap.add_argument('--crop', default=''); ap.add_argument('--maxlabel', type=int, default=80)
a = ap.parse_args()
D = np.load(a.npz); co, tri, comp = D['co'], D['tri'], D['comp']
fl = comp[tri[:, 0]]
if a.only:
    keep = np.isin(fl, [int(x) for x in a.only.split(',')]); tri = tri[keep]; fl = fl[keep]
S = a.size; ims = []
for y in [float(v) for v in a.yaws.split(',')]:
    fr = tuple(float(v) for v in a.crop.split(',')) if a.crop else fit_frame([co[np.unique(tri)]], y)
    im = render(co, tri, fl + 1, y, S, 0, fr); d = ImageDraw.Draw(im)
    V = co @ view_matrix(y).T
    for k in np.unique(fl)[:a.maxlabel]:
        q = V[np.unique(tri[fl == k])].mean(0)
        x = (q[0] - fr[0]) / fr[2] * S + S / 2; yy = S / 2 - (q[1] - fr[1]) / fr[2] * S
        d.text((x, yy), str(k), fill=(255, 255, 255))
    ims.append(im)
W = Image.new('RGB', (S * len(ims), S)); [W.paste(im, (i * S, 0)) for i, im in enumerate(ims)]; W.save(a.out)
