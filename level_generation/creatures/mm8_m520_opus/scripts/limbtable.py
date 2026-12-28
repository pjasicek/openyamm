"""limb thickness against the raw sprite: Standing frame 0 rendered at the sprite's height, runs of the silhouette compared row by row. limbtable.py -> work/film/limbs.png and a table"""
from PIL import Image
import rt, sys
from geo import *
r = rt.Rig('work/rig.npz'); d = np.load(P / 'work/clips_body.npz'); X = r.skin(d['Standing|R'][:1], d['Standing|p'][:1])[0]; f = r.g['f']; f = f[r.g['parts'][r.g['part'][f[:, 0]]] != 'Boulder']; H = X[:, 2].max() - X[:, 2].min(); RAW = P / 'review/lead_native/raw'; N = 800; rows = []
def runs(m): e = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])); return [(a, b - a) for a, b in zip(e[::2], e[1::2]) if b - a > 3]
def sil(k):
    im = Image.open(next(RAW.glob(f'm520sa{k}_a.png'))); a = np.asarray(im.convert('RGBA')).astype(int); bg = a[0, 0]; m = (np.abs(a - bg).sum(-1) > 0) & (a[..., 3] > 0); ys = np.flatnonzero(m.any(1)); xs = np.flatnonzero(m.any(0)); m = m[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]; return np.asarray(Image.fromarray(m).resize((round(m.shape[1] * N / m.shape[0]), N), 0)), m.shape
for k, az, nm in ((0, 0, 'front'), (1, -45, 'quarter'), (2, -90, 'side'), (3, -135, 'back quarter'), (4, 180, 'back')):
    S, sh = sil(k); im = view(X, f, np.ones((len(X), 3)), az, 0, (0, X[:, 1].mean(), X[:, 2].min() + H / 2), H * 1.4, round(N * 1.4)); c0 = im[0, 0]; m = np.abs(im - c0).sum(-1) > .02; ys = np.flatnonzero(m.any(1)); xs = np.flatnonzero(m.any(0)); m = m[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]; m = np.asarray(Image.fromarray(m).resize((round(m.shape[1] * N / m.shape[0]), N), 0)); print('==', nm, 'raw', sh, 'width sprite / ours in % of the height', round(S.shape[1] / 8, 1), round(m.shape[1] / 8, 1))
    for z in (4, 10, 16, 20, 25, 30, 35, 40, 44, 48, 52, 55, 58, 62, 66, 70, 74, 78, 82, 86, 90, 95, 99):
        a, b = runs(S[z * 8]), runs(m[z * 8]); print(f'{z:3d}%', 'sprite', [round(w / 8, 1) for _, w in a], '| ours', [round(w / 8, 1) for _, w in b])
    w = max(S.shape[1], m.shape[1]) + 20; o = np.zeros((N, w, 3)); q = (w - S.shape[1]) // 2; o[:, q:q + S.shape[1], 0] = S; q = (w - m.shape[1]) // 2; o[:, q:q + m.shape[1], 1] = m; o[..., 2] = o[..., 1] * .7; rows.append(o)
Image.fromarray((np.concatenate(rows, 1) * 230).astype('u1')).save(P / 'work/film/limbs.png')
