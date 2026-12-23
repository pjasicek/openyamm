"""Gold ribs of the collar as clean strips from the neck ring to the edge: collar_ribs.py -> work/Head_band.png (255 = gold) and work/Head_zone.npz (row = 0 at the ring .. 1 at the
edge on the collar's outer side, -1 elsewhere). Replaces headband.py: the baked ribs ended ragged before the ring (native: they run up to it) and had steps at the back."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.signal import find_peaks
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; R = raster.load('Head', 2048); names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; z = np.load(P / 'work/collar.npz'); G, Nn = z['rows'], z['n']; M, A = G.shape[:2]
old = P / 'work/Head_band_bake.png'
if not old.exists(): (P / 'work/Head_band.png').rename(old)
b = np.asarray(Image.open(old).convert('L')) > 128; c = R['part'] == names.index('Collar'); X, n = R['pos'][c], R['nor'][c]; d, i = cKDTree(G.reshape(-1, 3)).query(X, workers=6); m, a = i // A, i % A; s = np.sign(np.median((n * Nn.reshape(-1, 3)[i]).sum(1)[b[c]])); out = (n * Nn.reshape(-1, 3)[i]).sum(1) * s > .15
print('grid distance', np.percentile(d, [50, 99]).round(4), 'outer side', out.mean().round(2)); mid = out & (m > M * .55) & (m < M * .9)
h = np.bincount(a[mid & b[c]], minlength=A) / np.maximum(np.bincount(a[mid], minlength=A), 1); h3 = np.r_[h, h, h]; h3 = np.convolve(h3, np.ones(3) / 3, 'same'); pk = [p - A for p in find_peaks(h3, height=.3, distance=6)[0] if A <= p < 2 * A]; print('ribs', len(pk), 'spacing', np.diff(pk).tolist())
gold = np.full(len(X), -9.); T_ = np.roll(G, -1, 1) - np.roll(G, 1, 1); T_ /= np.linalg.norm(T_, axis=2, keepdims=True)
for k in pk:                                                # across the rib only: the game mesh lies up to 15 mm off the detailed collar near the neck
    u = np.flatnonzero(np.minimum((a - k) % A, (k - a) % A) < 6); e_ = ((X[u] - G[m[u], k]) * T_[m[u], k]).sum(1); gold[u] = np.maximum(gold[u], np.interp(m[u], [0, M - 1], [.0029, .0046]) - np.abs(e_))
# in the map: the middle of each strip row by row, then straight on to the neck hole; one smooth line, exact width
N = 2048; px = np.median(np.linalg.norm(R['dx'][c], axis=1)); rc, cc = np.nonzero(c); uv_ = np.c_[cc, rc].astype(float); ro = m / (M - 1); hole = np.array([np.mean(uv_[out & (ro < .12)], 0)]).ravel(); inner = uv_[out & (ro < .06)]; cen = (inner.min(0) + inner.max(0)) / 2; band = np.zeros((N, N), 'f4'); own = np.zeros((N, N), bool); own[c] = out; lab, _ = ndimage.label(own); own = lab == np.bincount(lab[own]).argmax(); main = own[rc, cc]; gy, gx = np.nonzero(own); Q = np.c_[gx, gy].astype(float); best = np.full(len(Q), -9.); rib = np.full(len(X), -1); near = np.full(len(X), 99.)
for k in pk:
    u = np.minimum((a - k) % A, (k - a) % A); w = u < 6; e_ = np.full(len(X), 9.); f = np.flatnonzero(w); e_[f] = np.abs(((X[f] - G[m[f], k]) * T_[m[f], k]).sum(1)); pts = []
    for lo in np.linspace(.42, .96, 8): g_ = main & w & (e_ < .003) & (ro >= lo) & (ro < lo + .07); pts += [np.median(uv_[g_], 0)] if g_.sum() > 5 else []
    if len(pts) < 4: print('short rib', k, len(pts)); continue
    pts = np.array(pts); s_ = np.linspace(0, 1, len(pts)); pts = np.stack([np.polyval(np.polyfit(s_, pts[:, j], 2), s_) for j in (0, 1)], 1); d0 = pts[0] - pts[1]; d0 /= np.linalg.norm(d0); d1 = cen - pts[0]; d1 /= np.linalg.norm(d1); dd = d0 + d1; dd /= np.linalg.norm(dd); end = pts[-1] + (pts[-1] - pts[-2]) * 3; pl = np.r_[[pts[0] + dd * 200], pts, [end]]; seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pl, axis=0), axis=1))]; tt = np.arange(0, seg[-1], .5); qq = np.stack([np.interp(tt, seg, pl[:, j]) for j in (0, 1)], 1); D, j = cKDTree(qq).query(Q, workers=6); best = np.maximum(best, np.interp(tt[j], [0, 200, seg[-1] - 40], [.0027, .0034, .0046]) / px - D)
band[gy, gx] = np.clip(best + .5, 0, 1); row = np.full((2048, 2048), -1, 'f4'); row[c] = np.where(out, m / (M - 1), -1); Image.fromarray((band * 255 + .5).astype('u1')).save(P / 'work/Head_band.png')
e = [float(np.percentile(row[c][out & b[c] & (np.abs(a - k) < 3)], 2)) for k in pk if (out & b[c] & (np.abs(a - k) < 3)).any()]; print('old ribs start at row', np.round([min(e), np.median(e), max(e)], 2), 'gold share', (band[c] > .5).mean().round(3)); np.savez(P / 'work/Head_zone.npz', row=row)
