"""Sign of the normal maps, measured on known bumps (brass studs): in the image the upper half of a bump must have more green than the lower half, the right half more red than the left (glTF and fs_model.sc). Also the sign of the
relief that compose.py adds, on a drawn hill."""
from base import *
from PIL import Image
from scipy import ndimage
Image.MAX_IMAGE_PIXELS = None; MATS = json.loads((WD / 'mats.json').read_text()); lab = load()['part'].astype(str)
for src in ('Gear_normal.png', 'maps/m440_gear_normal.png'):
    if not (WD / src).exists(): continue
    n = np.asarray(Image.open(WD / src).convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; R = raster('Gear'); part = np.where(R['face'] >= 0, lab[np.maximum(R['face'], 0)], ''); g = []
    k = (np.load(WD / 'Gear_mat.npz')['mat'] == MATS.index('Brass')) & np.isin(part, ['Vest', 'Crest', 'Helmet', 'Greave.L', 'Greave.R', 'Cuff.L', 'Cuff.R']); L_, c = ndimage.label(k)
    for i, s in enumerate(ndimage.find_objects(L_)):
        q = L_[s] == i + 1; h, w = q.shape
        if q.sum() < 60: continue
        y, x = np.nonzero(q); m = n[s]; up = y < y.mean(); le = x < x.mean(); g.append((m[y[up], x[up], 1].mean() - m[y[~up], x[~up], 1].mean(), m[y[~le], x[~le], 0].mean() - m[y[le], x[le], 0].mean()))
    g = np.array(g); print(src, 'bumps', len(g), 'green up minus down: median %.3f, right sign in %.0f %%' % (np.median(g[:, 0]), 100 * (g[:, 0] > 0).mean()), '| red right minus left: median %.3f, right sign in %.0f %%' % (np.median(g[:, 1]), 100 * (g[:, 1] > 0).mean()))
y, x = np.mgrid[-32:32, -32:32]; h = np.exp(-(x ** 2 + y ** 2) / 200.); r = np.stack([-ndimage.sobel(h, 1), ndimage.sobel(h, 0)], -1); print('relief of compose.py on a hill: green in the upper half', 'positive (right)' if r[20, 32, 1] > 0 else 'NEGATIVE (wrong)', ', red in the right half', 'positive (right)' if r[32, 44, 0] > 0 else 'NEGATIVE (wrong)')
