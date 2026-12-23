"""Paint, step 3: merge.py <Head|Body> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, motif 0..1, band 0..1) and .png. Texels no view sees take the nearest seen colour of
their own material with that material's grain; borders are cut exactly at the band's edge with a stitched line; moons and stars are exact shapes in the cape's own unfolded cloth."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; base = np.array([n.split('.')[0] for n in names]); fam = np.where(own, base[part], ''); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4')
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def put(s, w=None):
    z = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(z['idx'], (N, N)); k = np.ones(len(r)) if w is None else w(pos[r, c], fam[r, c]); a = z['best'] * k; b = best[r, c]; t = (a / np.maximum(a + b, 1e-6))[:, None]; col[r, c] = col[r, c] * (1 - t) + z['C'] * t; best[r, c] = np.maximum(a, b)
band = np.zeros((N, N), 'f4'); motif = np.zeros((N, N), 'f4'); stitch = np.zeros((N, N), 'f4')
if which == 'Body':
    [put(s) for s in ('robe', 'cape', 'gold', 'handl', 'handr')]; b = np.load(P / 'work/Body_bd.npz'); sd = b['sd'].reshape(N, 2, N, 2).mean((1, 3)); al = b['along'][::2, ::2]; cloth = np.isin(fam, ('Top', 'Skirt', 'Inner', 'Cape', 'CapeIn')); px = np.linalg.norm(R['dx'], axis=2); band = np.clip(sd / np.maximum(px, 1e-5) + .5, 0, 1) * cloth
    a_ = np.isfinite(sd) & cloth & (np.abs(sd) < .0035); best[a_] = 0
else: put('face', lambda p, f: np.where(f == 'Beard', ss(1.50, 1.58, p[:, 2]), 1.)); put('beard', lambda p, f: np.where(f == 'Beard', 1 - ss(1.52, 1.60, p[:, 2]), 1.))
grp = np.where(band > .5, 'band', fam); LIKE = dict(SleeveIn=('Skirt', .42), SkirtIn=('Skirt', .36), InnerBack=('Inner', .8), Leg=('Inner', .8), Shoe_sole=('Shoe', .5))
wide = lambda a, s: ndimage.gaussian_filter(a, s)
for n in np.unique(grp[own]):
    m = own & (grp == n); seen = m & (best > .35); src, k = (seen, 1.) if n not in LIKE else (own & (grp == LIKE[n][0]) & (best > .5), LIKE[n][1])
    if n == 'Skin': seen = src = seen & ~((pos[..., 2] < 1.60) & (np.abs(pos[..., 1] + .055) < .04) & False)
    bad = m if n in LIKE else m & ~seen
    if src.sum() < 50: print('NO SOURCE', n, m.sum()); continue
    if bad.any():
        P0, C0 = pos[src][::4], col[src][::4]
        if n in LIKE: C1 = np.tile(np.median(C0, 0) * k, (bad.sum(), 1))
        else: d, i = cKDTree(P0).query(pos[bad], k=32, workers=6); q = 1 / (d + .006) ** 2; C1 = (C0[i] * q[..., None]).sum(1) / q.sum(1)[:, None]
        lum = col @ L; ok = src; mean = wide(lum * ok, 7) / np.maximum(wide(ok.astype('f4'), 7), 1e-3); g = np.where(ok & (wide(ok.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan); r, c = np.nonzero(np.isfinite(g))      # grain: a clean patch of the same cloth, mirrored to tile
        if len(r) > 5000:
            H = 48; dens = ndimage.uniform_filter(np.isfinite(g).astype('f4'), 2 * H); y, x = np.unravel_index(np.argmax(dens), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .7, 1.35)[:, None]
        t = np.zeros(bad.sum()) if n in LIKE else ss(.12, .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f'{n:11s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {np.median(col[m], 0).round(3)}')
if which == 'Body':
    line = np.exp(-(sd / .0011) ** 2) * cloth; sew = np.exp(-((sd - .0036) / .0009) ** 2) * cloth * (np.sin(al * 2 * np.pi / .0085) > -.3); col *= (1 - .62 * line - .45 * sew)[..., None]; stitch = line + .6 * sew      # dark seam at the edge, a row of stitches inside it
    M = [('star', .02, 1.29, .165, 8), ('moon', -.10, 1.075, .235, 20), ('star', .165, 1.015, .18, -6), ('moon', .105, .69, .235, 8), ('star', -.145, .72, .18, 4), ('star', .30, .67, .18, 18), ('moon', .30, .33, .235, -4), ('star', .125, .34, .19, 6), ('star', -.20, .30, .20, 0), ('moon', -.33, .83, .20, 12), ('moon', -.37, .50, .22, 0), ('star', -.46, .27, .18, 12), ('star', .24, 1.24, .14, -14), ('moon', .47, .42, .20, 10), ('star', -.25, 1.22, .14, 6)]
    k = (fam == 'Cape'); rr, cc = np.nonzero(k); X = pos[k]; done = []
    for kind, x, z, size, rot in M:
        i = np.argmin((X[:, 0] - x) ** 2 + (X[:, 2] - z) ** 2 - .02 * X[:, 1]); r0, c0 = rr[i], cc[i]; J = np.c_[R['dx'][r0, c0], R['dy'][r0, c0]]; G = np.linalg.pinv(J); down = G @ np.array([0, 0, -1.]); down /= np.linalg.norm(down); m2 = (np.linalg.norm(J[:, 0]) + np.linalg.norm(J[:, 1])) / 2; right = np.array([-down[1], down[0]])
        if any(np.hypot(r0 - a, c0 - b) * m2 < (size + s_) * .52 for a, b, s_ in done): print('motif left out, too near', kind, x, z); continue
        done.append((r0, c0, size)); w = int(size / m2 * .75); a, b = np.mgrid[max(r0 - w, 0):min(r0 + w, N), max(c0 - w, 0):min(c0 + w, N)]; D = np.stack([b - c0, a - r0], -1) * m2; t = np.radians(rot); u, v = D @ right, D @ down; u, v = u * np.cos(t) - v * np.sin(t), u * np.sin(t) + v * np.cos(t); rad = size / 2
        if kind == 'moon': f = np.minimum(rad - np.hypot(u, v), np.hypot(u - .42 * rad, v + .18 * rad) - .80 * rad)
        else:
            an = np.arctan2(u, -v); q = np.pi / 5; an = np.abs((an + q) % (2 * q) - q); rr_ = np.hypot(u, v); p = np.stack([rr_ * np.cos(an), rr_ * np.sin(an)], -1); A, B = np.array([rad, 0]), .42 * rad * np.array([np.cos(q), np.sin(q)]); e = B - A; f = -((p - A) @ np.array([-e[1], e[0]])) / np.hypot(*e); f = f if f[len(f) // 2, f.shape[1] // 2] > 0 else -f
        s = slice(a[0, 0], a[-1, 0] + 1), slice(b[0, 0], b[0, -1] + 1); motif[s] = np.maximum(motif[s], np.clip(f / m2 + .5, 0, 1))
    motif *= k * (1 - band); print('motifs', len(done), 'share of the cape', round(float(motif[k].mean()), 3)); col *= (1 - .60 * motif)[..., None]
i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); col = col[tuple(i)]; lum = col @ L; h = (lum / np.maximum(ndimage.gaussian_filter(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, band=band, motif=motif, stitch=stitch, best=best); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
