"""dagger_paint.py: the dagger's maps work/maps/m410_dagger_{basecolor,normal,orm}.png, made from its AO bake and noise in space (no picture model: nothing to project, no seams). Blade upright along z here, teeth on +x."""
import sys; from pathlib import Path; import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad
N, S = 2048, 512; G = ndimage.gaussian_filter; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); (P / 'work/maps').mkdir(exist_ok=True)
def vol(p, sc, seed): r = np.random.default_rng(seed).normal(size=(64, 64, 64)); r = G(r, 1, mode='wrap'); r /= r.std() * 2; return ndimage.map_coordinates(r, (p * np.array(sc)).T % 64, order=1, mode='grid-wrap')
def marks(p):
    """grinding marks along the blade, a few across, each side its own; drawn at .25 mm"""
    r = np.random.default_rng(31); h = .00025; H, W = int(.40 / h), int(.040 / h); o = np.zeros((2, H, W), 'f4')
    for s in range(2):
        for n, len_, slope, amp in ((1500, (.010, .06), .02, .16), (150, (.003, .010), .7, .20)):
            y, x, l, k, a = r.uniform(0, .4, n), r.uniform(0, .04, n), r.uniform(*len_, n), r.normal(0, slope, n), r.choice([-1, 1], n) * r.uniform(.4, 1, n) * amp
            for i in range(n): t = np.arange(0, l[i], h * .7); yy, xx = ((y[i] + t) / h).astype(int), ((x[i] + k[i] * t) / h).astype(int); m = (yy < H) & (xx >= 0) & (xx < W - 1); o[s, yy[m], xx[m]] = a[i]; o[s, yy[m], xx[m] + 1] = a[i]
    return o[(p[:, 1] > 0).astype(int), np.clip(p[:, 2] / h, 0, H - 1).astype(int), np.clip((p[:, 0] + .02) / h, 0, W - 1).astype(int)]
R = raster.load('Dagger', N); own = R['face'] >= 0; q = np.load(P / 'work/frozen/geo_Dagger.npz'); fm = q['mat'][np.maximum(R['face'], 0)]; ao = np.asarray(Image.open(P / 'work/Dagger_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; X = R['pos'].astype(float); col = np.zeros((N, N, 3), 'f4'); orm = np.zeros((N, N, 3), 'f4'); hgt = np.zeros((N, N), 'f4')
for n in ('steel', 'iron', 'grip'):
    m = own & (fm == n); p = X[m]; z = p[:, 2]; h = np.zeros(len(p))
    if n == 'steel':                                       # bright ground steel: back and teeth filed lighter, a darker hollow along the middle, darker at the guard
        lo = np.interp(z, [.062, .104, .335, .38], [-.0118, -.0114, -.0066, 0]); hi = np.interp(z, [.062, .104, .297, .335, .38], [.0140, .0106, .0084, .0095, 0]); u = (p[:, 0] - lo) / np.maximum(hi - lo, 1e-4); base = np.array([.71, .735, .77]); k = 1 + .06 * vol(p, (120, 90, 12), 1) + marks(p); hol = (1 - ss(.13, .17, np.abs(u - .46))) * (1 - ss(.27, .29, z)); k *= (1 + .22 * ss(.84, .92, u) + .14 * ss(.12, .04, u)) * (1 - .40 * hol) * (1 - .30 * ss(.092, .070, z)); h = -hol * .5 + .10 * marks(p); o = (.85, .26)
    elif n == 'iron': base = np.array([.37, .38, .41]); k = 1 + .22 * vol(p, (150, 150, 150), 4) + .18 * vol(p, (500, 500, 500), 5) - .28 * ss(.45, .9, vol(p, (330, 330, 330), 16)); h = .25 * vol(p, (500, 500, 500), 5); o = (.6, .42)
    else: base = np.array([.34, .185, .115]); a = np.arctan2(p[:, 1], p[:, 0]); w = np.abs(np.sin((z * 2 * np.pi / .0085 + a) * .5)); k = (.48 + .66 * w ** .6) * (1 + .22 * vol(p, (420, 420, 420), 6)); h = w ** .6; o = (.12, .74)
    k = np.clip(k, .3, 1.7); col[m] = base * k[:, None] * (1 - .5 * (1 - ao[m]))[:, None]; orm[m] = np.c_[np.full(len(p), o[0]), np.clip(o[1] - .12 * (k - 1), .12, 1), np.zeros(len(p))]; hgt[m] = h
i = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); hgt = G(hgt[i], 1.2); nb = np.stack([-ndimage.sobel(hgt, 1) / 8 * 3.2, ndimage.sobel(hgt, 0) / 8 * 3.2, np.ones((N, N))], -1); nb /= np.linalg.norm(nb, axis=2, keepdims=True); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
for a, f, z_ in ((col, 'basecolor', 512), (nb * .5 + .5, 'normal', 512), (orm, 'orm', 256)): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX)) for c in range(3)], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); Image.fromarray(im).resize((z_, z_), Image.LANCZOS).save(P / f'work/maps/m410_dagger_{f}.png')
print('dagger', {n: (np.median(col[own & (fm == n)], 0) * 255).round().tolist() for n in ('steel', 'iron', 'grip')})
