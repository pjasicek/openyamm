"""yoke_width.py <glb>: width of vest and wool together (outer edge of the armhole fleece left to right) and of the whole figure per height, native 0 and 180 against the model, per cent of the height, from pictures of 1000 px."""
from ren import *
import colorsys, ren
ren.BG = np.zeros(3)
fig = Fig(sys.argv[1], club=False); X, N = fig.pose(fig.at('Standing', 0)); lo, hi = X[:, 1].min(), X[:, 1].max(); H = 1000
ids = np.array([dict(edge=1, vest=1, beard=4, lock=4).get(t, 2 if 'armhole' in t else 3 if 'sleeve' in t or 'yoke' in t else 5) for t in fig.parts]); u = np.eye(3)
def part(az):
    r = []
    for sel in range(3): col = np.stack([(ids == k + 3 * sel) * 1. for k in range(3)], 1); r.append(np.asarray(shot(X, N * 0 + [0, 1, 0], fig.F, col + 1e-6, cam(az, 0, (0, (lo + hi) / 2, 0), hi - lo), (900, H), ss=1), float))
    return r
for i, az in ((0, 0), (4, 180)):
    im = np.array(Image.open(P.parent / f'mm7_m302/native/m302sa{i}.png').convert('RGBA')); bg = (im == im[0, 0]).all(-1); on = ~bg & (im[..., 3] > 0); y, x = np.where(on); im = im[y.min():y.max() + 1, x.min():x.max() + 1]; on = on[y.min():y.max() + 1, x.min():x.max() + 1]; h = len(im); hsv = np.array([[colorsys.rgb_to_hsv(*(p[:3] / 255.)) for p in r] for r in im]); green = on & (hsv[..., 0] > .22) & (hsv[..., 0] < .56) & (hsv[..., 1] > .35)
    r = part(az); m_on = sum(q.sum(-1) for q in r) ; g_ = r[1][..., 0]; tor = (r[0][..., 1] + r[0][..., 2] + r[1][..., 1]); 
    print('view', i, ' height: native torso without sleeves / whole | model')
    for pc_ in (80, 79, 78, 77, 76, 75, 74, 72, 70, 68, 66, 64, 62, 60, 58, 56, 54):
        yy = int(round((1 - pc_ / 100) * h - .5)); o = np.flatnonzero(on[yy]); g = np.flatnonzero(green[yy]); 
        run = np.flatnonzero(on[yy] & ~green[yy]); c = np.flatnonzero(on[yy]); mid = {0: 48, 4: 45}[i]
        a = mid; b = mid
        while a > 0 and on[yy, a - 1] and not green[yy, a - 1]: a -= 1
        while b < on.shape[1] - 1 and on[yy, b + 1] and not green[yy, b + 1]: b += 1
        Y_ = int(round((1 - pc_ / 100) * H)); t = np.flatnonzero(tor[Y_] > 90); w_ = np.flatnonzero(m_on[Y_] > 60); 
        print(f'  {pc_}  {(b - a + 1) / h * 100:5.1f} [{a / h * 100:.1f} {b / h * 100:.1f}]  / {(o.max() - o.min() + 1) / h * 100:5.1f}  |  {np.ptp(t) / 10 if len(t) else 0:5.1f} / {np.ptp(w_) / 10:5.1f}')
    for n, q in (('sleeve', 3), ('armhole', 2), ('edge/vest', 1)): print('  model top of', n, round((X[ids == q][:, 1].max() - lo) / (hi - lo) * 100, 1), 'half width at', round(abs(X[ids == q][:, 0]).max() / (hi - lo) * 100, 1))
