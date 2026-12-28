"""Pictures of a clip without Blender: strip(R, root, frames, out, views=[(az, el)], cols) from the rig in part colours; the camera stands still."""
from rt import *
import rast
from PIL import Image, ImageDraw
def cells(r, R, root, fr, az=0, el=0, at=(0, 0, .85), size=2.1, res=360, wh=.8, floor=True, label=None, persp=0, sel=None):
    p = r.fk(R, root); X = r.skin(R[fr], p[fr]); col = np.array(r.g['col'])[r.part[r.F[:, 0]]]; o = []
    for k, x in zip(fr, X):
        F, V, C = r.F, x, col
        if floor: g = 1.3; V = np.vstack([x, [[-g, -g, 0], [g, -g, 0], [g, g, 0], [-g, g, 0]]]); n = len(x); F = np.vstack([F, [[n, n + 1, n + 2], [n, n + 2, n + 3]]]); C = np.vstack([col, [[.30, .29, .28]] * 2])
        im = rast.view(V, F, C, az, el, at, size, res, wh=wh, ss=2, persp=persp); im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')); ImageDraw.Draw(im).text((4, 3), f'{label or ""}{k}', fill=(255, 255, 0)); o.append(np.asarray(im) / 255.)
    return o
def strip(r, R, root, fr, out, views=((0, 0),), cols=8, **k):
    c = []
    for az, el in views:
        q = cells(r, R, root, list(fr), az, el, **k); q += [np.zeros_like(q[0])] * (-len(q) % cols); c += q
    rast.sheet(c, cols, out)
