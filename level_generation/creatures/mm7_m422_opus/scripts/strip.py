"""Film strips of the game mesh: strip.py <clip> <out.png> [frames=0,4,8|n=12] [views=front,left] [at=0,0,1.0] [size=2.5] [res=360] [follow=B_L_Hand] [skip=Cape,CapeIn] + ...
No Blender. follow: the camera keeps that joint in the middle."""
import sys; import numpy as np; import fast; from pose import Fig, P
from PIL import Image, ImageDraw
V = {'front': (0, 4), 'back': (180, 4), 'left': (90, 4), 'right': (-90, 4), 'tq': (35, 8), 'tqr': (-35, 8), 'btq': (145, 8), 'btqr': (-145, 8), 'top': (0, 55), 'low': (-25, -20)}; J = [[]]; G = Fig()
for x in sys.argv[1:]: J.append([]) if x == '+' else J[-1].append(x)
for a in J:
    k = dict(x.split('=', 1) for x in a[2:]); n = G.n(a[0]); fr = [int(x) for x in k['frames'].split(',')] if 'frames' in k else np.linspace(0, n - 1, int(k.get('n', 12))).round().astype(int).tolist(); fr = [min(f, n - 1) for f in fr]; res = int(k.get('res', 360)); size = float(k.get('size', 2.6)); rows = []
    for v in k.get('views', 'front,left').split(','):
        az, el = V[v] if v in V else [float(x) for x in v.split('/')]; r = []
        for f in fr:
            X, F, C, Q = G.at(a[0], f); at = G.joint(a[0], k['follow'])[f] if 'follow' in k else [float(x) for x in k.get('at', '0,0,1.05').split(',')]
            if 'skip' in k: m = ~np.isin([q.split('.')[0] for q in Q], k['skip'].split(',')); F, C = F[m], C[m]
            fl = np.array([[-9, -9, 0], [9, -9, 0], [9, 9, 0], [-9, 9, 0]]) * [.13, .13, 1]; im = fast.draw(np.vstack([X, fl]), np.vstack([F, np.array([[0, 1, 2], [0, 2, 3]]) + len(X)]), np.vstack([C, [[.16, .15, .14]] * 2]), az, el, at, size, res); r.append(im)
        rows.append(r)
    fast.save(rows, a[1]); im = Image.open(a[1]); d = ImageDraw.Draw(im); [d.text((i * res + 5, 4), f'{a[0]} f{f} {f / 30:.2f}s', fill=(255, 255, 255)) for i, f in enumerate(fr)]; im.save(a[1])
