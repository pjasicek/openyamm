"""Paint, step 3: merge.py [Head] [Body] -> repaint/paint_<set>.npz: col (2048), best. Every part belongs to one paint set; the skin of trunk, arms and thighs is brought to the face's tone; texels no picture saw take the nearest seen colour of the same part
in space with that part's grain."""
import os, sys
from pathlib import Path
import raster
from sets import *
from scipy import ndimage
from scipy.spatial import cKDTree
from PIL import Image
O = Path(os.environ.get('M222_PAINT', OUT / 'repaint')); N = 2048; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); SKIN = ('belly', 'arm_L', 'arm_R', 'thigh')
def seen(which):
    R = raster.load(which); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4')
    for s, d in SETS.items():
        if d['which'] == which: q = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(q['idx'], (N, N)); col[r, c] = q['C']; best[r, c] = q['best']
    return R, col, best
def run(which):
    R, col, best = seen(which); own = R['face'] >= 0
    if which == 'Body':
        H, hc, hb = seen('Head'); m = (H['part'] == NAMES.index('head')) & (hb > .5) & (H['pos'][..., 2] < 1.45); ref = np.median(hc[m], 0) if m.sum() > 200 else None
        for n in SKIN:
            m = (R['part'] == NAMES.index(n)); k = m & (best > .5)
            if ref is not None and k.sum() > 200: gain = np.clip(ref / np.median(col[k], 0), .75, 1.33); col[m] *= gain.astype('f4'); print('tone', n, gain.round(3).tolist())
    r_ = ndimage.gaussian_filter(np.random.default_rng(1).normal(size=(64, 64, 64)), .7, mode='wrap'); r_ /= r_.std()
    for i, n in enumerate(NAMES):
        m = own & (R['part'] == i); ok = m & (best > .30); bad = m & ~ok
        if not m.any(): continue
        if ok.sum() < 200: print('NO SOURCE', n, int(m.sum())); col[m] = .06 if n == 'under' else .4; continue
        if bad.any():
            st = max(1, int(ok.sum() // 300000)); X, C0, N0 = R['pos'][ok][::st], col[ok][::st], R['nor'][ok][::st]; d, j = cKDTree(X).query(R['pos'][bad], k=24, workers=6); q = 1 / (d + .003) ** 2 * (1e-3 + np.clip((N0[j] * R['nor'][bad][:, None]).sum(-1), 0, 1)); c1 = (C0[j] * q[..., None]).sum(1) / q.sum(1)[:, None]; far = ss(.03, .12, d[:, 0])[:, None]; c1 = c1 * (1 - far) + np.median(C0, 0) * far
            sd = np.std(C0 @ L) / max(np.mean(C0 @ L), .01); c1 *= (1 + .35 * min(sd, .3) * ndimage.map_coordinates(r_, (R['pos'][bad] / .0016).T % 64, order=1, mode='grid-wrap'))[:, None]; t = ss(.10, .30, best[bad])[:, None]; col[bad] = c1 * (1 - t) + col[bad] * t
        print(f'{n:9s} texels {int(m.sum()):7d} filled {bad.sum() / m.sum():.3f} colour {(np.median(col[m], 0) * 255).round().astype(int).tolist()}')
    np.savez(O / f'paint_{which}.npz', col=col, best=best); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
if __name__ == '__main__': [run(w) for w in sys.argv[1:] or ('Head', 'Body')]
