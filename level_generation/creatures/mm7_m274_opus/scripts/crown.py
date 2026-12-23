"""Paint, step 3b: the crown of the hair, which no straight view sees well: the strands painted above the forehead run on over the top to the back. After merge.py; keeps the merged paint as col0."""
import sys; from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import numpy as np, raster; from PIL import Image; from scipy import ndimage
f = P / 'work/repaint/paint_Head.npz'; q = dict(np.load(f)); col = q.setdefault('col0', q['col'].copy()).copy(); R = raster.load('Head', 2048); N = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; hair = R['part'] == N.index('Hair'); X, n = R['pos'], R['nor']; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
S = 1254; a = np.asarray(Image.open(P / 'work/repaint/al_face_front.png').convert('RGB'), 'f4') / 255; flat = np.stack([ndimage.gaussian_filter(a[..., c], 30) for c in range(3)], -1)
w = hair * ss(.30, .72, n[..., 2] + .10 * np.sin(X[..., 0] * 260)) * ss(.085, .015, X[..., 1] + .012 * np.sin(X[..., 0] * 310)); m = w > 0; x, y = X[m][:, 0], X[m][:, 1]; hw = np.interp(y, [-.14, -.11, -.08, -.05, -.02, .01, .04, .07, .10], [.058, .069, .083, .087, .090, .087, .070, .045, .030])
xs = np.clip(x / hw, -1, 1) * .056 + .0015 * np.sin(y * 55 + 9 * x / hw); zs = 1.800 + .022 * np.abs(((y + .14) / .13) % 2 - 1); co = [(.5 - (zs - 1.695) / .34) * S, (.5 + xs / .34) * S]; smp = lambda I: np.stack([ndimage.map_coordinates(I[..., c], co, order=1, mode='nearest') for c in range(3)], -1)
# w goes by the direction of the surface, never by chart, with ragged ends like strands
good = hair & (q['best'] > .6) & (n[..., 2] > .1); tone = np.median(q['col0'][good], 0); s = np.clip(smp(a) / np.maximum(smp(flat), .05), .45, 1.7) * tone; k = w[m][:, None]; col[m] = np.clip(col[m] * (1 - k) + s * k, 0, 1); q['col'] = col.astype(q['col0'].dtype); np.savez(f, **q); print('crown texels', int(m.sum()), 'tone', tone.round(3))
