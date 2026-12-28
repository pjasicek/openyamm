"""views.py [set ...]: the dense forms, one view of one part per picture, for the painter -> work/tex/views/<set>_<view>.png (1254 square, slate ground, soft light, one flat colour per material), depth beside it."""
from tx import *
from PIL import Image
from scipy.ndimage import gaussian_filter as G, map_coordinates
def zoom(a, q, order=1): n = a.shape[0] * q; c = (np.arange(n) / q).clip(0, a.shape[0] - 1); y, x = np.meshgrid(c, c, indexing='ij'); return map_coordinates(a, [y, x], order=1)
FLAT = dict(Skin=(118, 132, 74), Eye=(205, 200, 180), Lock=(150, 150, 152), Root=(135, 135, 132), Ring=(150, 118, 70), Doublet=(150, 66, 58), Skirt=(150, 66, 58), Hem=(205, 198, 182), Fleece=(205, 198, 182), Hose=(112, 120, 142), Boot=(104, 76, 48), Sole=(58, 44, 34), Belt=(128, 98, 44), Buckle=(196, 150, 84), Cuff=(98, 66, 42), Stud=(200, 192, 176), Haft=(150, 108, 62), Blade=(120, 118, 114), Iron=(74, 72, 72)); BG = np.array([70, 84, 112]) / 255.
def picture(name, view, w=S * 2):
    v = View(name, view); dep, it, tg, n = v.render(w); h = it >= 0; z = np.where(h, dep, 0.); H = h.astype('f4'); oc = np.ones((w, w)); px = v.size / w
    for r, k in ((.004, .30), (.012, .30), (.035, .28)):
        q = max(1, int(r / px / 6)); zz, H2 = z[::q, ::q], H[::q, ::q]; g = r / px / q; m = G(zz * H2, g) / np.maximum(G(H2, g), 1e-3); o = 1 - k * np.clip((m - zz) / (r * .55), 0, 1); oc *= zoom(o, q, order=1)[:w, :w] if q > 1 else o
    back = n[..., 2] < 0; n = np.where(back[..., None], n * [1, 1, -1], n); L = un(np.array([-.45, .62, .75])); s = .40 + .62 * np.clip(n @ L, 0, 1) + .16 * np.clip(n @ un(np.array([.8, .1, .5])), 0, 1) + .08 * n[..., 1]; c = np.zeros((w, w, 3))
    for t in np.unique(tg[h]): c[tg == t] = np.array(FLAT[t.rstrip('LR') if t[:-1] in ('Fleece', 'Boot', 'Sole', 'Cuff', 'Stud') else t]) / 255.
    im = np.where(h[..., None], (c ** 2.2 * (s * oc)[..., None]).clip(0, 1) ** (1 / 2.2), BG); im = im.reshape(S, 2, S, 2, 3).mean((1, 3)); Image.fromarray((im * 255).round().astype('u1')).save(O / f'{name}_{view}.png'); np.savez_compressed(O / f'{name}_{view}.npz', dep=np.where(h, dep, -9)[::2, ::2].astype('f4'), it=it[::2, ::2].astype('i1')); return v.size
if __name__ == '__main__':
    for n in (sys.argv[1:] or SETS):
        for vw in SETS[n]['views']: s = picture(n, vw)
        print(n, len(SETS[n]['views']), 'pictures', round(S / s), 'px per metre', flush=True)
    ims = [(n, vw) for n in SETS for vw in SETS[n]['views'] if (O / f'{n}_{vw}.png').exists()]; c = 8; sh = Image.new('RGB', (c * 300, (len(ims) + c - 1) // c * 300))
    for i, (n, vw) in enumerate(ims): sh.paste(Image.open(O / f'{n}_{vw}.png').resize((300, 300)), (i % c * 300, i // c * 300))
    sh.save(P / 'work/tmp/views.png'); print('all', len(ims))
