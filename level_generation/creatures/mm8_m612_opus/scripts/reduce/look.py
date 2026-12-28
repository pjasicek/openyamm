"""look.py <out.png> <px> <glb-less npz ...>: quick clay picture of the shapes (no Blender): LOD0 and each npz (shape.py) side by side, front faces only as the game draws them, front / side / back / three-quarter, posed. LOOK="Clip:frame ..." """
import os, sys; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; out, px, *fs = sys.argv[1:]; px = int(px); sys.argv[1:] = ['1']; sys.path.insert(0, str(H)); import shape as S
from PIL import Image
L0 = dict(v=S.V, f=S.FC, w=S.W, lab=S.FN); M = [L0] + [dict(np.load(f)) for f in fs]; ang = [float(a) for a in os.environ.get('ANG', '0,90,180,330').split(',')]; ps = os.environ.get('LOOK', 'Standing:15 Attack:23 Death:18').split(); z0, z1 = [float(x) for x in os.environ.get('Z', '-.05,1.9').split(',')]; COL = {'Rim': (.78, .6, .25), 'Bone': (.85, .8, .68), 'Skull': (.85, .8, .68), 'Jaw': (.85, .8, .68), 'Teeth': (1, 1, .95), 'Breeches': (.45, .45, .75), 'Lining': (.2, .18, .2), 'Sinew': (.6, .25, .2)}
def draw(m, x, a):
    s = px / (z1 - z0); c, n = np.cos(np.radians(a)), np.sin(np.radians(a)); q = np.c_[x[:, 0] * c + x[:, 1] * n, -x[:, 0] * n + x[:, 1] * c, x[:, 2]]; W = int(px * .8); mid = q[:, 0].min() / 2 + q[:, 0].max() / 2; X = np.c_[(q[:, 0] - mid) * s + W / 2, (z1 - q[:, 2]) * s]; im = np.full((px, W, 3), .55); zb = np.full((px, W), 1e9); t = q[m['f']]; nn = S.unit_(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))
    for i in np.flatnonzero(nn[:, 1] < 0):
        p = X[m['f'][i]]; lo = np.maximum(np.floor(p.min(0)).astype(int), 0); hi = np.minimum(np.ceil(p.max(0)).astype(int) + 1, [W, px])
        if (hi <= lo).any(): continue
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(d) < 1e-9: continue
        u = ((gx - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (gy - p[0, 1])) / d; v = ((p[1, 0] - p[0, 0]) * (gy - p[0, 1]) - (gx - p[0, 0]) * (p[1, 1] - p[0, 1])) / d; k = (u >= 0) & (v >= 0) & (u + v <= 1)
        if not k.any(): continue
        y = t[i, 0, 1] * (1 - u - v) + t[i, 1, 1] * u + t[i, 2, 1] * v; r, cc = gy[k].astype(int), gx[k].astype(int); y = y[k]; b = y < zb[r, cc]; r, cc = r[b], cc[b]; zb[r, cc] = y[b]; col = np.array(next((w for n_, w in COL.items() if str(m['lab'][i]).startswith(n_)), (.62, .62, .66))); im[r, cc] = col * (.35 + .65 * max(0, nn[i] @ np.array([-.4, -.75, .5]))) * (.45 if 'twin' in m and m['twin'][i] else 1)
    return im
COL = {"Skin": (.62, .62, .66), "": (.85, .8, .62)}; rows = []
for q in ps:
    c, f = q.split(':'); A = [S.posed(m['v'], m['w'], [(c, int(f), 0, 0)])[0] for m in M]; rows.append(np.concatenate([draw(m, x, a) for a in ang for m, x in zip(M, A)], 1))
Image.fromarray((np.clip(np.concatenate(rows, 0), 0, 1) * 255).astype('u1')).save(out)
