"""Head as shaded wireframe, orthographic, fast (no Blender): wire.py <rig_split.npz> <out.png> [az=0] [box=x0,x1,z0,z1] [num=1: numbers of the hem corners] [paint=<basecolor.png>]"""
import sys, numpy as np
from PIL import Image, ImageDraw
a = sys.argv[1:]; opt = dict(x.split('=', 1) for x in a[2:]); g = np.load(a[0]); v, f, fam = g['v'], g['f'], g['fam'].astype(str); az = np.radians(float(opt.get('az', 0))); x0, x1, z0, z1 = map(float, opt.get('box', '-.16,.16,1.44,1.76').split(',')); S = 1300 / (x1 - x0); H = int((z1 - z0) * S)
C0 = np.array([0, -.03, 0]); rt = np.array([np.cos(az), np.sin(az), 0]); dr = np.array([np.sin(az), -np.cos(az), 0]); q = np.stack([(v - C0) @ rt, v[:, 2], (v - C0) @ dr], -1); q[:, 0] = (q[:, 0] - x0) * S; q[:, 1] = (z1 - q[:, 1]) * S
COL = dict(Hair=(205, 85, 45), Face=(225, 185, 155), Eye=(250, 250, 250), Choker=(60, 80, 190)); im = Image.new('RGB', (1300, H), (150, 155, 165)); d = ImageDraw.Draw(im); k = np.nonzero(np.isin(fam, list(COL) + ['Skin', 'Shaft', 'Nock', 'Vane', 'Quiver']))[0]; t = v[f[k]]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; L = .6 * dr + .5 * np.array([0, 0, 1]) - .4 * rt; L /= np.linalg.norm(L)
for j in np.argsort(q[f[k]][..., 2].mean(1)):
    if n[j] @ dr <= 0: continue
    i = k[j]; s = .45 + .55 * max(0, n[j] @ L); c = COL.get(fam[i], (170, 150, 120)); d.polygon([tuple(p[:2]) for p in q[f[i]]], fill=tuple(int(x * s) for x in c), outline=(40, 20, 15) if fam[i] == 'Hair' else tuple(int(x * s * .85) for x in c))
if opt.get('num'):
    h = np.nonzero(fam == 'Hair')[0]; w = np.unique(v.round(5), axis=0, return_inverse=True)[1].ravel(); P = np.zeros((w.max() + 1, 3)); P[w] = v; Q = np.zeros((w.max() + 1, 3)); Q[w] = q; ed = {}; t = v[f[h]]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; fr = n @ dr > .03
    for j, i in enumerate(h):
        for x in range(3): ed.setdefault(tuple(sorted((w[f[i][x]], w[f[i][(x + 1) % 3]]))), []).append(j)
    hem = {i for e, y in ed.items() if len(y) == 2 and fr[y[0]] != fr[y[1]] for i in e if P[i][1] < -.10 and P[i][2] < 1.67}
    for i in hem: d.text(Q[i][:2], str(i), fill=(0, 0, 160)); print(i, P[i].round(4))
im.save(a[1]); print('WIRE', a[1])
