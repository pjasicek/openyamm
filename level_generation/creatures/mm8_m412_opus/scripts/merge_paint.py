"""Second paint, step 3: the projected views merged per texel; what no view sees gets its part's near colour with the same weave. -> work/repaint/paint_body.npz (col, h = fine relief)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; rb = np.load(P / 'work/raster_Body.npz'); part = rb['part']; col = np.zeros((N, N, 3), 'f4'); done = np.zeros((N, N), bool); see = np.zeros((N, N), 'f4')
fam = lambda n: n.split('.')[0].split('_')[0]
FAM = np.array([fam(n) for n in names]); fn = np.where(part >= 0, FAM[part], '')
# clean weave tiles (view, centre x, centre y, half size in picture pixels): only their fine grain is used
TILE = dict(Shirt=('cloth_front', 520, 250, 60), Collar=('cloth_front', 520, 250, 60), Cuff=('cloth_front', 520, 250, 60), Trousers=('cloth_back', 545, 620, 60), Boot=('cloth_left', 700, 910, 36), Sash=('sash_front', 860, 960, 60), Knot=('sash_front', 860, 960, 60), Tail=('sash_front', 860, 960, 60), Belt=('sash_back', 500, 180, 34), Hand=('hand_right', 540, 560, 120), Hook=('cloth_left', 700, 910, 30))
def tile(n):
    v, x, y, r = TILE.get(n, TILE['Boot']); a = np.asarray(Image.open(O / f'al_{v}.png'), 'f4')[y - r:y + r, x - r:x + r] / 255 @ L; a = a / np.maximum(ndimage.gaussian_filter(a, 9, mode='reflect'), .02); a = np.r_[a, a[::-1]]; return np.c_[a, a[:, ::-1]]
for s in ('cloth', 'sash', 'hand'):
    z = np.load(O / f'proj_{s}.npz'); own, C, W, X = z['own'], z['C'], z['W'], z['X']; f = fn[own]; r, c = np.nonzero(own); best = W.max(1); w = W ** 5; out = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-9)[:, None]
    for n in np.unique(f):
        if not n: continue
        m = f == n; lm = out @ L; cuffs = np.array([x.endswith('_cuff') for x in names])[part[own]]; hole = m & cuffs & (lm < .5 * np.median(lm[m])) if n == 'Boot' else m & False; ok = m & (best > .35) & ~hole; bad = m & ~ok
        if not ok.any(): print('unseen', n); continue
        lum = out[ok] @ L; med = np.median(out[ok], 0); keep = np.abs(out[ok] - med).max(1) < .3; src = np.nonzero(ok)[0][keep][::3]
        # views differ a little in brightness: bring each to the part's common tone (broad tone only)
        if bad.any():
            d, i = cKDTree(X[src]).query(X[bad], k=24); q = 1 / (d + .004) ** 2; base = (out[src][i] * q[..., None]).sum(1) / q.sum(1)[:, None]; T = tile(n); g = T[r[bad] % T.shape[0], c[bad] % T.shape[1]]; fill = base * np.clip(g, .6, 1.4)[:, None]; t = np.clip((best[bad] - .15) / .2, 0, 1); t = (t * t * (3 - 2 * t) * ~hole[bad])[:, None]; out[bad] = fill * (1 - t) + out[bad] * t
        print(f'{s:6s}{n:9s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {med.round(3)}')
    col[own] = out; done |= own; see[own] = best
i = ndimage.distance_transform_edt(~done, return_distances=False, return_indices=True); col = col[tuple(i)]; lum = col @ L; h = lum / np.maximum(ndimage.gaussian_filter(lum, 5), .03) - 1; np.savez(O / 'paint_body.npz', col=col, h=h.clip(-.4, .4), see=see); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / 'paint_body.png')
