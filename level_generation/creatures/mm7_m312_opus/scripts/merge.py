"""Paint, step 3: merge.py <Head|Body> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, best, grp material number) and .png. Texels no view sees take the nearest seen colour of
their own material with that material's grain. Materials come from the number bake (stripes, cords, eyelets, lacing), so their borders are as sharp as the sculpture's."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; names = [str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]; R = raster.load(which, N); part, pos, nor = R['part'], R['pos'], R['nor']; own = part >= 0; base = np.array([n.split('.')[0] for n in names]); fam = np.where(own, base[part], ''); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4'); W = ndimage.gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
MATS = ['', 'Skin', 'Hand', 'Eyes', 'Mouth', 'Hair', 'Bun', 'Ringlets', 'Pearls', 'Gold', 'Dress', 'DressIn', 'Stripe', 'Linen', 'LinenIn', 'Sleeve', 'Cuff', 'Frill', 'Lace', 'LaceB', 'Eyelets', 'Scissors', 'Shoe', 'Leg']
def materials():
    TO = dict(Bodice='Dress', Gusset='Dress', Skirt='Dress', Apron='Linen', Band='Linen', Pocket='Linen', Bow='Linen'); g = fam.copy()
    for a, b in TO.items(): g[fam == a] = b
    rad = pos * [1, 1, 0]; rad[..., 1] += .03; rad /= np.maximum(np.linalg.norm(rad, axis=2, keepdims=True), 1e-6); inn = (nor * rad).sum(2) < -.15; g[(fam == 'Skirt') & inn & (pos[..., 2] < .86)] = 'DressIn'; g[(fam == 'Apron') & inn] = 'LinenIn'
    IDS = json.loads((P / 'work/ids.json').read_text()); i = np.asarray(Image.open(P / f'work/{which}_id.png').convert('L').resize((N, N), Image.NEAREST)).astype(int); k = np.round(i / 4).astype(int) - 1; k = np.where((k >= 0) & (k < len(IDS)) & (np.abs(i - (k + 1) * 4) < 1), k, 0); idn = np.array([x.split('.')[0] for x in IDS])[k]
    g[(fam == 'Sleeve') & np.isin(idn, ('Stripes', 'Cords'))] = 'Stripe'; g[(fam == 'Bodice') & (idn == 'Lace')] = 'LaceB'; g[(fam == 'Bodice') & (idn == 'Eyelets')] = 'Eyelets'; return g
grp = materials()
def put(s, w=None):
    f = O / f'proj_{s}.npz'
    if not f.exists(): print('MISSING', s); return
    z = np.load(f); r, c = np.unravel_index(z['idx'], (N, N)); k = np.ones(len(r)) if w is None else w(pos[r, c], fam[r, c]); a = z['best'] * k; b = best[r, c]; t = (a / np.maximum(a + b, 1e-6))[:, None]; col[r, c] = col[r, c] * (1 - t) + z['C'] * t; best[r, c] = np.maximum(a, b)
[put(s) for s in (('face', 'curls') if which == 'Head' else ('dress', 'apron', 'sleevel', 'sleever', 'handl', 'handr', 'shoes', 'shears'))]
if which == 'Head':                                          # the brows from the front picture alone: the side pictures draw them higher, and the blend showed two
    im = np.asarray(Image.open(O / 'al_face_front.png').convert('RGB'), 'f4') / 255; V_ = json.loads((O / 'views_face.json').read_text()); (cx, _, cz), size = V_['centre'], V_['size']; x, zz = np.abs(pos[..., 0]), pos[..., 2]; t = ss(.010, .016, x) * ss(.101, .092, x) * ss(1.512, 1.519, zz) * ss(1.566, 1.558, zz) * (nor[..., 1] < -.2) * (grp == 'Skin') * own; m = t > 0; f = np.stack([ndimage.map_coordinates(im[..., c], [(.5 - (pos[m][:, 2] - cz) / size) * 1254 - .5, (.5 + (pos[m][:, 0] - cx) / size) * 1254 - .5], order=1) for c in range(3)], -1); col[m] = col[m] * (1 - t[m])[:, None] + f * t[m][:, None]; best[m] = np.maximum(best[m], .5 * t[m]); print('brow region', int(m.sum()))
LIKE = dict(DressIn=('Dress', .42), LinenIn=('Linen', .55), Leg=('Linen', .85), Lace=('LaceB', 1.), Mouth=('Skin', .12))
if which == 'Body':                                          # a hard border between stripe and linen: half a texel of the other colour goes
    for a in ('Stripe', 'Sleeve', 'LaceB', 'Eyelets', 'Dress'):
        m = grp == a; e = m & ~ndimage.binary_erosion(m, iterations=2) & ndimage.binary_dilation(own & ~m & (fam == np.where(m, fam, fam)), iterations=2) & np.isin(fam, ('Sleeve', 'Bodice')); best[e & (a != 'Dress')] = np.minimum(best[e & (a != 'Dress')], .1) if a != 'Eyelets' else best[e]
rep = []
for n in np.unique(grp[own]):
    m = own & (grp == n); seen = m & (best > .35); src, k = (seen, 1.) if n not in LIKE else (own & (grp == LIKE[n][0]) & (best > .5), LIKE[n][1]); bad = m if n in LIKE else m & ~seen
    if src.sum() < 50: print('NO SOURCE', n, m.sum()); continue
    if bad.any():
        P0, C0 = pos[src][::4], col[src][::4]
        if n in LIKE: C1 = np.tile(np.median(C0, 0) * k, (bad.sum(), 1))
        else: d, i = cKDTree(P0).query(pos[bad], k=min(32, len(P0)), workers=6); q = 1 / (d + .006) ** 2; C1 = (C0[i] * q[..., None]).sum(1) / q.sum(1)[:, None]
        lum = col @ L; mean = W(lum * src, 7) / np.maximum(W(src.astype('f4'), 7), 1e-3); g = np.where(src & (W(src.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan)      # grain: a clean patch of the same cloth, mirrored to tile
        if np.isfinite(g).sum() > 5000:                                       # the calmest full window: no stitching, flower, ear or lock in it, else the pattern repeats
            H = 40; ok = np.isfinite(g); u = lambda q: ndimage.uniform_filter(q.astype('f8'), 2 * H); dens = u(ok); q = np.where(ok, g - 1, 0); rough = u(q ** 4) / np.maximum(dens, .01); hue = col[..., 2] / np.maximum(col.sum(2), .03); hv = u(np.where(ok, hue ** 2, 0)) / np.maximum(dens, .01) - (u(np.where(ok, hue, 0)) / np.maximum(dens, .01)) ** 2; score = np.where(dens > min(.98, dens.max() - 1e-6), rough / np.median(rough[dens > .5]) + np.maximum(hv, 0) / max(np.median(hv[dens > .5]), 1e-9), 1e9); y, x = np.unravel_index(np.argmin(score), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .75, 1.3)[:, None]
        t = np.zeros(bad.sum()) if n in LIKE else ss(.12, .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f'{n:9s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {np.median(col[m], 0).round(3)}')
if which == 'Head':                                          # the eyeballs: the painted iris, continued under the lids, on a clean white; the lids' own paint never lands on them
    im = np.asarray(Image.open(O / 'al_face_front.png').convert('RGB'), 'f4') / 255; V_ = json.loads((O / 'views_face.json').read_text()); (cx, _, cz), size = V_['centre'], V_['size']; mm = size / 1254; r = .00915; smp = lambda x, z: np.stack([ndimage.map_coordinates(im[..., c], [(.5 - (z - cz) / size) * 1254 - .5, (.5 + (x - cx) / size) * 1254 - .5], order=1) for c in range(3)], -1)
    for px, py in ((515., 445.), (741.9, 445.6)):
        ex, ez = cx + (px - 627) * mm, cz - (py - 627) * mm; m = own & (grp == 'Eyes') & (np.sign(pos[..., 0]) == np.sign(ex)); x, z = pos[m][:, 0] - ex, pos[m][:, 2] - ez; rho = np.hypot(x, z); z1 = np.clip(z, -.72 * r, .42 * r); x1 = np.where(x < 0, -1, 1) * np.sqrt(np.maximum(rho ** 2 - z1 ** 2, 0)); front = nor[m][:, 1] < 0; iris = smp(ex + x1, ez + z1)
        white = np.array([.86, .80, .755]) * (1 - .16 * ss(.009, .020, np.abs(x)))[:, None]; white[:, 1:] *= (1 - .10 * ss(.013, .021, np.abs(x)))[:, None]; white *= (1 + .012 * np.sin(x * 9e3) * np.sin(z * 7e3))[:, None]; t = (ss(1.03 * r, .95 * r, rho) if False else 1 - ss(.95 * r, 1.05 * r, rho)) * front; col[m] = iris * t[:, None] + white * (1 - t)[:, None]; best[m] = 1; print('eye', round(ex, 4), round(ez, 4), 'iris texels', int((t > .5).sum()))
i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); col = col[tuple(i)]; lum = col @ L; h = (lum / np.maximum(W(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, best=best, grp=np.vectorize({m: k for k, m in enumerate(MATS)}.get)(grp).astype('u1')); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
