"""folds.py: the folds of the vest as ONE height field over its surface, so that normal and colour say the same -> work/vest_folds.npz (idx flat texel, n tangent normal xy, hollow 0..1, lit -1..1, back 0..1 share of the old wrinkles that stays).
Every fold is a line given as (degrees round the trunk, 0 = front, + = his left; height m): a soft valley with a ridge along one side, running out at the end, from shoulder, arm hole, belt and hem."""
import sys
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[2]; WD = P / 'work'; N = 2048; q = np.load(WD / 'frozen/geo_Body.npz'); R = raster.load('Body', N); own = R['face'] >= 0; m = own & (q['part'].astype(str)[R['face']] == 'Vest') & ~q['lin'][R['face']]; X = R['pos'][m].astype(float); Nn = R['nor'][m].astype(float)
zc = np.arange(.90, 1.50, .05); yc = np.array([np.median([X[np.abs(X[:, 2] - z) < .02][:, 1].min(), X[np.abs(X[:, 2] - z) < .02][:, 1].max()]) if (np.abs(X[:, 2] - z) < .02).sum() > 50 else np.nan for z in zc]); k = np.isfinite(yc); yc = np.interp(zc, zc[k], yc[k]); th = lambda p: np.degrees(np.arctan2(p[:, 0], -(p[:, 1] - np.interp(p[:, 2], zc, yc))))
RT = .165; flat = lambda a, z: np.c_[RT * np.cos(np.radians(a)), RT * np.sin(np.radians(a)), z]; T = cKDTree(flat(th(X), X[:, 2])); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); rng = np.random.default_rng(12)
# (points, depth mm, width mm at the start, at the end, side of the ridge)
LN = []
def fold(pts, a, w0, w1, side): LN.append((np.array(pts, float), a / 1e3, w0 / 1e3, w1 / 1e3, side))
for s, j in ((1, 0.), (-1, 1.)):
    fold([(s * 84, 1.262), (s * 70, 1.205 - .008 * j), (s * 50, 1.150)], 4.6, 6, 13, s); fold([(s * 90, 1.250), (s * 82, 1.180), (s * 66, 1.105 + .012 * j)], 5.2, 6, 14, s); fold([(s * 98, 1.250), (s * 104, 1.175), (s * 101, 1.095)], 4.4, 6, 13, -s); fold([(s * 107, 1.268), (s * 124, 1.205), (s * 137, 1.135)], 4.8, 7, 14, -s)      # out of the armpit
    fold([(s * 44, 1.405), (s * 50, 1.335), (s * 46 + 3 * j, 1.262)], 3.6, 7, 13, -s); fold([(s * 62, 1.392), (s * 63, 1.330), (s * 60, 1.285)], 3.0, 6, 11, s)      # down the chest from the shoulder
    fold([(s * 128, 1.395), (s * 143, 1.300), (s * 150, 1.205), (s * 148, 1.120)], 5.0, 8, 16, s); fold([(s * 146, 1.415), (s * 163, 1.310), (s * 170, 1.220)], 4.0, 8, 15, s)      # back, from the shoulder
fold([(-3, 1.132), (-27, 1.092), (-52, 1.030)], 3.6, 9, 13, 1); fold([(9, 1.112), (22, 1.060), (30, 1.010)], 2.8, 8, 12, 1)      # hang from the point of the neckline to the belt, not alike
for i, a in enumerate(np.arange(-172, 180, 23)):      # up from the belt, fan-like, long and short in turn
    if abs(a) < 12: continue
    a = a + rng.uniform(-6, 6); l = (.150, .085, .115)[i % 3] * rng.uniform(.9, 1.12); le = rng.uniform(-9, 9) - 5 * np.sign(a); fold([(a, .985), (a + le * .45, .985 + l * .5), (a + le, .985 + l)], (5.0, 3.8, 4.4)[i % 3], 6.5, 13, 1 if i % 2 else -1)
for i, a in enumerate(np.arange(-170, 180, 29)): a = a + rng.uniform(-7, 7); fold([(a, .982), (a + rng.uniform(-5, 5), .940), (a + rng.uniform(-9, 9), .900)], 4.0, 6, 12, 1 if i % 2 else -1)      # below the belt
LS = []
for p, a, w0, w1, side in LN:
    d = np.r_[0, np.cumsum(np.hypot(np.radians(np.diff(p[:, 0])) * RT, np.diff(p[:, 1])))]; t = np.linspace(0, d[-1], 90); g = np.c_[PchipInterpolator(d, p[:, 0])(t), PchipInterpolator(d, p[:, 1])(t)]; dist, i = T.query(flat(g[:, 0], g[:, 1])); ok = dist < .02
    if ok.sum() < 30: print('left out', p[0]); continue
    from scipy.ndimage import gaussian_filter1d as g1
    c = g1(X[i][ok], 3, axis=0, mode='nearest'); k = np.r_[True, np.linalg.norm(np.diff(c, axis=0), axis=1) > 1e-5]; c, n = c[k], Nn[i][ok][k]; tt = np.gradient(c, axis=0); tt /= np.linalg.norm(tt, axis=1)[:, None]; sd = np.cross(tt, n) * side; s = np.linspace(0, 1, len(c)); LS.append((c, sd, tt, s, a, w0, w1))
def height(x):
    h = np.zeros(len(x))
    for c, sd, tt, s, a, w0, w1 in LS:
        d, i = cKDTree(c).query(x, distance_upper_bound=.055); k = np.isfinite(d); i = i[k]; e = x[k] - c[i]; al = np.einsum('ij,ij->i', e, tt[i]); dl = np.einsum('ij,ij->i', e, sd[i]); si = np.clip(s[i] + al / max(np.linalg.norm(np.diff(c, axis=0), axis=1).sum(), 1e-3), -.3, 1.3); end = np.where((i == 0) | (i == len(c) - 1), np.abs(al), 0); w = w0 + (w1 - w0) * np.clip(si, 0, 1); A = a * ss(-.10, .16, si) * (1 - ss(.45, 1.12, si)) * np.exp(-(end / .012) ** 2) * np.exp(-(np.maximum(d[k] - np.abs(dl), 0) / .02) ** 2)
        h[k] += A * (-np.exp(-(dl / w) ** 2) + .62 * np.exp(-((dl - 1.75 * w) / (1.25 * w)) ** 2))
    return .0075 * np.tanh(h / .0075)      # where many meet they do not pile up
u = lambda a: a / np.maximum(np.linalg.norm(a, axis=1), 1e-12)[:, None]
TX, TY = u(R['dx'][m].astype(float)), u(-R['dy'][m].astype(float)); e = .0012; h = height(X); gx, gy = (height(X + e * TX) - height(X - e * TX)) / (2 * e), (height(X + e * TY) - height(X - e * TY)) / (2 * e)
up = np.array([0, 0, 1.]) - Nn[:, 2:3] * Nn; gu = (height(X + e * up) - height(X - e * up)) / (2 * e); a_ = np.abs(th(X)); print('folds', len(LS), 'of', len(LN), 'height mm', (np.percentile(h, [0, 5, 50, 95, 100]) * 1e3).round(1), 'slope p95', np.percentile(np.hypot(gx, gy), 95).round(2))
np.savez(WD / 'vest_folds.npz', idx=np.flatnonzero(m.ravel()), n=np.c_[-gx, -gy].astype('f4'), hollow=np.clip(-h / .0050, 0, 1).astype('f4'), ridge=np.clip(h / .0032, 0, 1).astype('f4'), lit=np.clip(-gu / .45, -1, 1).astype('f4'), back=ss(125, 150, a_).astype('f4'))
