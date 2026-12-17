"""Orthographic point plots of the rider (no Blender) with a labelled grid in model units, optionally with joints and
bones drawn on top: the X-ray used to read seeds and to check joints.
Usage: python3 rider_plot.py <out prefix> [joints json] [--pieces 4,0] [--views front,right,top,back]
  front: looking along +Y (image x = -X... the rider's right on image left), right: from -X (image x = -Y, forward
  to the right), left: from +X, top: from +Z, back: from +Y. Writes <out prefix>_<view>.png."""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw

import rider_geom as G

args = [a for a in sys.argv[1:] if not a.startswith('--')]
opts = dict(a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--') and '=' in a)
out = args[0]
J = json.load(open(args[1])) if len(args) > 1 else None
D = G.load_dump()
co, piece, group = D['co'], D['piece'], D['group']
pieces = [int(x) for x in opts.get('pieces', '').split(',') if x]
sel = (group == 3) if not pieces else np.isin(piece, pieces) & (group == 3)
if opts.get('horn'):
    sel |= (group == 2) & (piece == 2)
P = co[sel]
pc = piece[sel]
VIEWS = {'front': (np.array([-1, 0, 0.0]), np.array([0, 0, 1.0])), 'back': (np.array([1, 0, 0.0]), np.array([0, 0, 1.0])),
         'right': (np.array([0, -1, 0.0]), np.array([0, 0, 1.0])), 'left': (np.array([0, 1, 0.0]), np.array([0, 0, 1.0])),
         'top': (np.array([-1, 0, 0.0]), np.array([0, -1, 0.0]))}
# image axes: (right, up) in world; 'front' looks at the rider's face (rider faces -Y), image right = rider's left?
# the rider's right is -X; seen from the front the rider's right is on the image LEFT, so image right = +X... keep it
# explicit: front image-right = +X (rider's left), right-side view image-right = -Y (forward).
VIEWS['front'] = (np.array([1, 0, 0.0]), np.array([0, 0, 1.0]))
VIEWS['back'] = (np.array([-1, 0, 0.0]), np.array([0, 0, 1.0]))
VIEWS['right'] = (np.array([0, -1, 0.0]), np.array([0, 0, 1.0]))
VIEWS['left'] = (np.array([0, 1, 0.0]), np.array([0, 0, 1.0]))
VIEWS['top'] = (np.array([1, 0, 0.0]), np.array([0, -1, 0.0]))
rng = np.random.default_rng(1)
pal = {k: tuple(int(x) for x in rng.integers(90, 255, 3)) for k in range(64)}
pal[4] = (110, 190, 120)
pal[0] = (200, 160, 100)
S = float(opts.get('scale', 300))   # pixels per model unit
for vname in opts.get('views', 'front,right,left,top,back').split(','):
    r, u = VIEWS[vname]
    depth = np.cross(r, u)
    x, y, z = P @ r, P @ u, P @ depth
    lo = np.array([x.min(), y.min()]) - 0.1
    hi = np.array([x.max(), y.max()]) + 0.1
    if J is not None:
        jp = np.array([v for v in J['joints'].values()])
        lo = np.minimum(lo, [(jp @ r).min() - 0.1, (jp @ u).min() - 0.1])
        hi = np.maximum(hi, [(jp @ r).max() + 0.1, (jp @ u).max() + 0.1])
    W_, H_ = int((hi[0] - lo[0]) * S), int((hi[1] - lo[1]) * S)
    im = Image.new('RGB', (W_, H_), (30, 30, 36))
    d = ImageDraw.Draw(im)
    tx = lambda a: (a[0] - lo[0]) * S  # noqa: E731
    ty = lambda a: H_ - (a[1] - lo[1]) * S  # noqa: E731
    # grid every 0.1, labels every 0.5
    for gx in np.arange(np.floor(lo[0] * 10) / 10, hi[0], 0.1):
        c = (90, 90, 60) if abs(gx * 2 - round(gx * 2)) < 1e-6 else (50, 50, 55)
        d.line([(tx((gx, 0)), 0), (tx((gx, 0)), H_)], fill=c)
        if abs(gx * 2 - round(gx * 2)) < 1e-6:
            d.text((tx((gx, 0)) + 2, 2), f'{gx:.1f}', fill=(230, 230, 120))
    for gy in np.arange(np.floor(lo[1] * 10) / 10, hi[1], 0.1):
        c = (90, 90, 60) if abs(gy * 2 - round(gy * 2)) < 1e-6 else (50, 50, 55)
        d.line([(0, ty((0, gy))), (W_, ty((0, gy)))], fill=c)
        if abs(gy * 2 - round(gy * 2)) < 1e-6:
            d.text((2, ty((0, gy)) + 2), f'{gy:.1f}', fill=(230, 230, 120))
    order = np.argsort(z)   # far first
    for k in order:
        X, Y = tx((x[k], 0)), ty((0, y[k]))
        sh = 0.55 + 0.45 * (z[k] - z.min()) / max(np.ptp(z), 1e-9)
        cc = tuple(int(v * sh) for v in pal[int(pc[k]) % 64])
        d.point((X, Y), fill=cc)
        d.point((X + 1, Y), fill=cc)
    if J is not None:
        jj = J['joints']
        for a, b in J.get('bones', []):
            if a in jj and b in jj:
                A, B = np.array(jj[a]), np.array(jj[b])
                d.line([(tx((A @ r, 0)), ty((0, A @ u))), (tx((B @ r, 0)), ty((0, B @ u)))], fill=(255, 80, 200), width=2)
        for name, v in jj.items():
            v = np.array(v)
            X, Y = tx((v @ r, 0)), ty((0, v @ u))
            d.ellipse([X - 4, Y - 4, X + 4, Y + 4], outline=(255, 255, 255), fill=(255, 60, 60))
            if opts.get('labels', '1') == '1':
                d.text((X + 5, Y - 5), name.replace('B_', ''), fill=(255, 255, 255))
        for name, v in J.get('alt', {}).items():
            v = np.array(v)
            X, Y = tx((v @ r, 0)), ty((0, v @ u))
            d.rectangle([X - 3, Y - 3, X + 3, Y + 3], outline=(80, 200, 255))
    im.save(f'{out}_{vname}.png')
    print('PLOT', f'{out}_{vname}.png', im.size, 'axes: right', r.tolist(), 'up', u.tolist())
