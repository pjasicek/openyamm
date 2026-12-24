"""belly_paint.py: the newly painted belly (work/belly/paint/proj_plate.npz, by project.py) brought to the tone of the first paint round it -> work/belly/paint.npz: col, h, w (1 on the belly, 0 outside, soft between). compose.py lays it in."""
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; B = P / 'work/belly'; N = 2048; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); G = nd.gaussian_filter
R = raster.load('Body', N); z = np.load(P / 'work/repaint/paint_Body.npz'); mn = [str(x) for x in np.load(P / 'work/Body_mat.npz')['names']]; parts = [str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]; cu = (R['part'] == parts.index('Cuirass')) & ~z['lin']; X = R['pos']; x, y, zz = np.abs(X[..., 0]), X[..., 1], X[..., 2]
# where: from the waist roll to the crease under the chest (which rises towards the flank), front and flanks up to the line of the arm hole
top = 1.2385 + .016 * ss(.070, .110, x); th = np.degrees(np.arctan2(x, -(y + .037))); w = cu * (1 - ss(top - .003, top + .004, zz)) * (1 - ss(64, 104, th))      # round the flank a wide change-over, 64 to 104 degrees from the front
p = np.load(B / 'paint/proj_plate.npz'); r, c = np.unravel_index(p['idx'], (N, N)); C = np.zeros((N, N, 3), 'f4'); b = np.zeros((N, N), 'f4'); C[r, c] = p['C']; b[r, c] = p['best']; old = z['col']; seen = b > .35
ring = cu & seen & (w < .02) & (y < -.03) & (zz > 1.05) & (zz < 1.36); g = np.median(old[ring], 0) / np.maximum(np.median(C[ring], 0), .02); print('tone', g.round(3), 'ring texels', int(ring.sum())); C *= np.clip(g, .7, 1.4)
# low tones of the two paints meet on the flank: the new one takes the old one's there
def low(c, k, sig=.022):
    st = 3; Q = X[k][::st]; t = cKDTree(Q); v = (c[k] @ L)[::st]; d, i = t.query(X[cu & (w > 0)][::1], k=1); lo = Q.min(0); hh = .004; I = tuple(((Q - lo) / hh).astype(int).T); sh = tuple(np.max(I, 1) + 1); bl = lambda q: G(np.bincount(np.ravel_multi_index(I, sh), q, minlength=int(np.prod(sh))).reshape(sh), sig / hh); f = bl(v) / np.maximum(bl(np.ones(len(v))), 1e-6); u = ((X[cu & (w > 0)] - lo) / hh - .5).T; return nd.map_coordinates(f, u, order=1, mode='nearest')
k_ = cu & (w > 0); ra = np.clip(low(old, cu & seen) / np.maximum(low(C, cu & seen), .02), .6, 1.7); C[k_] *= (1 + (ra - 1) * ss(62, 90, th[k_]))[:, None]
bad = (w > 0) & ~seen; print('belly texels', int((w > 0).sum()), 'not seen well', int(bad.sum()))
if bad.any(): s = (w > 0) & seen; d, i = cKDTree(X[s]).query(X[bad], k=12); C[bad] = C[s][i].mean(1)
own = cu & (w > 0); i = nd.distance_transform_edt(~own, return_distances=False, return_indices=True); C = C[tuple(i)]; lum = C @ L; h = (lum / np.maximum(G(lum, 5), .03) - 1).clip(-.4, .4)
np.savez_compressed(B / 'paint.npz', col=C.astype('f4'), h=h.astype('f4'), w=w.astype('f4')); print('BELLY PAINT written')
