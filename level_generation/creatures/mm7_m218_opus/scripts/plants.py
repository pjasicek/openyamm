"""The painted vines as plants: stems along the accepted lines (vines.py, review 2: course and width right, bars break up into leaves) with pointed leaves from the painted sheet references_repaint/leaves.png, laid on the skin in space,
so no view seam and no UV seam cuts them. plants.py place -> work/plants.npz (stems as dense lines, leaves with foot, direction, size); layer(set) -> colour and cover per texel; plants.py -> review picture of the places only."""
import sys
from shapes import *
from vines import unit
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
rng = np.random.default_rng(218)
# stems in the direction they grow: torso (height, angle; 0 front, 90 his left, 180 back), limbs (share of the bone, angle; 90 outer side), last value half width in mm. "every": distance of the leaves in mm, "size": their length in mm
T = lambda q, **k: ('torso', '', q, k); Li = lambda b, q, s='LR', **k: [(b, x, q, k) for x in s]
STEMS = [T([(.985, -52, 4.2), (1.005, -46, 4.2), (1.045, -30, 4.2), (1.095, -8, 4), (1.165, 7, 3.8), (1.24, 2, 3.6), (1.31, 6, 3.4), (1.365, 1, 3.), (1.415, 8, 2.2)], every=44, size=(56, 78)),
         T([(1.085, -12, 3.2), (1.068, 16, 3.2), (1.082, 42, 3), (1.125, 64, 2.6), (1.20, 80, 1.8)], every=34, size=(44, 66)), T([(1.02, -42, 3.2), (1.045, -66, 3.2), (1.075, -88, 3), (1.13, -100, 2.4), (1.18, -104, 1.6)], every=30, size=(46, 70)),
         T([(1.225, 3, 3), (1.262, -20, 2.8), (1.292, -40, 2.4), (1.31, -56, 1.6)], every=40, size=(48, 62)), T([(1.285, 5, 3), (1.325, 26, 2.8), (1.338, 46, 2.4), (1.372, 60, 1.6)], every=40, size=(48, 66)), T([(1.19, 6, 2.6), (1.222, 28, 2.4), (1.226, 50, 2), (1.25, 66, 1.4)], every=36, size=(40, 54)),
         T([(1.01, 208, 4), (1.065, 208, 4), (1.10, 188, 4), (1.16, 166, 3.8), (1.24, 158, 3.6), (1.33, 160, 3.2), (1.405, 170, 2.2)], every=40, size=(56, 82)), T([(1.145, 170, 3), (1.140, 142, 2.6), (1.165, 116, 1.8)], every=32, size=(44, 60)), T([(1.115, -178, 3), (1.165, -154, 2.8), (1.21, -132, 1.8)], every=32, size=(44, 64)),
         *Li('fore', [(.46, 66, 3), (.25, 84, 3), (.02, 80, 3)], every=40, size=(36, 48)), *Li('upper', [(.98, 82, 3), (.70, 66, 3), (.42, 90, 2.8), (.12, 118, 1.6)], every=42, size=(44, 62)), *Li('upper', [(.72, 66, 2.6), (.46, 46, 2.4), (.16, 38, 1.4)], every=40, size=(42, 60)),
         *Li('thigh', [(.03, 66, 1.0), (.10, 63, 3.0), (.24, 58, 3.8), (.42, 41, 3.8), (.70, 48, 3.6), (1.0, 60, 3.4)], every=58, size=(58, 86)), *Li('thigh', [(.14, 121, .9), (.22, 125, 2.8), (.36, 130, 3.4), (.62, 117, 3.), (.95, 98, 1.8)], every=54, size=(54, 78)), *Li('shin', [(-.02, 58, 3.4), (.10, 42, 3.4), (.28, 48, 3.2), (.46, 32, 2.6), (.66, 18, 1.6)], every=48, size=(48, 70)), *Li('shin', [(.09, 48, 3.0), (.11, 92, 3.0), (.17, 140, 2.8), (.26, 185, 2.4), (.33, 222, 1.5)], every=42, size=(42, 62))]
RINGS = [('thigh', .36, 8.5, 'dark')]
# single leaves: place, turn against "up the body / towards the root of the limb" in degrees (to his left positive on the trunk, outward on limbs), length mm, kind
LEAVES = [('torso', '', 1.352, 7, 24, 88, 'broad'), ('torso', '', 1.348, 1, -30, 84, 'broad'), ('torso', '', 1.40, 11, 12, 70, 'slim'), ('torso', '', 1.088, 40, 62, 84, 'broad'), ('torso', '', 1.076, 34, 118, 74, 'yellow'), ('torso', '', 1.285, -24, -64, 84, 'broad'), ('torso', '', 1.322, 20, 66, 88, 'broad'), ('torso', '', 1.052, -62, -50, 82, 'broad'), ('torso', '', 1.235, 74, 12, 52, 'red'),
          ('torso', '', 1.312, -170, 78, 96, 'yellow'), ('torso', '', 1.395, 175, -52, 44, 'slimyellow'), ('torso', '', 1.355, 161, -14, 92, 'broad'), ('torso', '', 1.352, 163, 30, 78, 'broad'), ('torso', '', 1.18, 163, -48, 76, 'broad'), ('torso', '', 1.24, -146, 30, 50, 'red'),
          ('thigh', 'R', .43, 40, -24, 96, 'broad'), ('thigh', 'L', .36, 48, 30, 92, 'broad'), ('thigh', 'R', .80, 30, 118, 56, 'yellow'), ('thigh', 'L', .62, 34, -70, 58, 'yellow'), ('shin', 'R', .17, 28, 150, 66, 'yellow'), ('shin', 'L', .22, 46, 160, 74, 'broad'), ('thigh', 'L', .47, -4, 20, 34, 'red'), ('shin', 'R', .40, 6, 170, 32, 'red'), ('upper', 'R', .74, 60, 60, 46, 'slimyellow'), ('fore', 'L', .12, 60, 40, 40, 'slimyellow')]
CELL = dict(slim=(0, 1, 2, 6), broad=(3, 4), red=(5,), yellow=(7,), slimyellow=(8,))
class Body_:
    def __init__(s): s.K = K = Skin(); J = lambda n: np.asarray(K.J[n][0] if np.ndim(K.J[n]) > 1 else K.J[n]); s.J = J; s.N = normals(K.V, K.F1); s.t = cKDTree(K.V); s.far = {}
    def seat(s, b, side):
        K, J, x = s.K, s.J, 1 if side == 'L' else -1
        if b == 'torso': return None
        if (b, side) not in s.far:
            A, E = {'upper': ('upperarm01.', 'lowerarm01.'), 'fore': ('lowerarm01.', 'wrist.'), 'thigh': ('upperleg01.', 'lowerleg01.'), 'shin': ('lowerleg01.', 'foot.')}[b]; A, E = J(A + side), J(E + side); arm = b in ('upper', 'fore'); f = K.f[(K.arm[K.f] > .5).all(1) & (K.V[K.f][:, :, 0] * x > 0).all(1)] if arm else K.f[((K.V[K.f][:, :, 0] * x > -.01).all(1)) & (K.V[K.f][:, :, 2] < .97).all(1) & (K.arm[K.f] < .1).all(1)]
            ax = unit(E - A); fr = unit(np.array([0, -1., 0]) - ax * -ax[1]); si = np.cross(fr, ax); si = si * np.sign(si @ ([x, 0, 1.] if arm else [x, 0, 0])); s.far[b, side] = A, E, ax, fr, si, f
        return s.far[b, side]
    def points(s, b, side, h, a):
        """heights or shares and angles -> points on the skin, their normals, the direction to the root of the limb (up the trunk)"""
        h, a = np.atleast_1d(np.asarray(h, float)), np.radians(np.atleast_1d(np.asarray(a, float))); q = s.seat(b, side)
        if q is None: O = np.stack([0 * a, np.interp(h, [1., 1.3, 1.42], [.0, .02, .0]), h], -1); D = np.stack([np.sin(a), -np.cos(a), 0 * a], -1); f = s.K.torso; up = np.tile([0, 0, 1.], (len(h), 1))
        else: A, E, ax, fr, si, f = q; O = A + (E - A) * h[:, None]; D = np.cos(a)[:, None] * fr + np.sin(a)[:, None] * si; up = np.tile(-ax, (len(h), 1))
        d = s.K.cast(O, D, f); g = np.isfinite(d); X = O[g] + D[g] * d[g][:, None]; n = s.N[s.t.query(X)[1]]; return X, n, up[g], g
def place():
    B = Body_(); ST, LF, seen = [], [], {}; sm = lambda X: np.stack([ndimage.gaussian_filter1d(X[:, i], 2.5, mode='nearest') for i in range(3)], -1)
    def leaf(X, n, d, L, kind, w=1.): d = unit(d - n * (d @ n)); LF.append(np.r_[X, n, d, L / 1000, rng.choice(CELL[kind]), w, rng.uniform(-.9, .9), rng.uniform(.88, 1.10)])
    for i, (b, side, q, k) in enumerate(STEMS):
        q = np.array(q, float); u = np.r_[0, np.cumsum(np.maximum(np.hypot(np.diff(q[:, 0]) * (1 if b == 'torso' else .35), np.radians(np.diff(q[:, 1])) * .1), 1e-4))]; m = np.linspace(0, u[-1], int(u[-1] / .003) + 8); wob = lambda: ndimage.gaussian_filter1d(rng.normal(size=len(m)), 7) * 9; c = PchipInterpolator(u, q)(m); w1 = wob() * (.0012 if b == 'torso' else .003); w2 = wob() * 1.1; c[:, 0] += w1; c[:, 1] += w2; mt = np.array([1., np.radians(.1)]) if b == 'torso' else np.array([.40, np.radians(.055)]); old = seen.setdefault((b, side), [])
        if old and q[0, 2] > 1.5: a_ = np.vstack(old); e_ = (a_ - c[0, :2]) * mt; e_[:, 1] = ((a_[:, 1] - c[0, 1] + 180) % 360 - 180) * mt[1]; j_ = np.argmin((e_ ** 2).sum(1)); far_ = np.linalg.norm(e_[j_]); print('branch', i, b, side, 'starts', round(far_ * 1000, 1), 'mm from its stem'); c[:, :2] += (e_[j_] / mt) * ((far_ < .045) * np.clip(1 - m / .05, 0, 1) ** 1.5)[:, None]      # a branch starts on its stem
        old.append(c[:, :2].copy()); X, n, up, g = B.points(b, side, c[:, 0], c[:, 1]); X = sm(X); r = 1.15 * c[g, 2] / 1000; fine = lambda A: np.stack([np.interp(np.linspace(0, len(A) - 1, 7 * len(A)), np.arange(len(A)), a) for a in np.c_[A].T], -1); ST.append(np.c_[fine(X), fine(r[:, None]), np.full(7 * len(X), i), np.zeros(7 * len(X))]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; at = k['every'] / 2000 * rng.uniform(.6, 1.1); side_ = 1
        while at < s[-1] - .012: j = np.searchsorted(s, at); t = unit(X[min(j + 3, len(X) - 1)] - X[max(j - 3, 0)]); a = np.radians(rng.uniform(34, 56)) * side_; L = 1.22 * rng.uniform(*k['size']) * (1 - .25 * at / s[-1]); leaf(X[j], n[j], np.cos(a) * t + np.sin(a) * np.cross(n[j], t), L, 'broad' if rng.random() < .35 else 'slim'); side_ = -side_; at += 1.12 * k['every'] / 1000 * rng.uniform(.75, 1.25)
        t = unit(X[-1] - X[-5]); leaf(X[-1] - t * .004, n[-1], t, k['size'][0] * .95, 'slim')                              # the tip
    for b, h, r, kind in RINGS:
        for side in 'LR': a = np.arange(0, 360.3, .3); X, n, up, g = B.points(b, side, h + .012 * np.sin(np.radians(a * 2 + (40 if side == 'L' else 160))), a); ST.append(np.c_[X, r / 1000 * (1 + .12 * np.sin(np.radians(a[g] * 5))), np.full(len(X), 100), np.full(len(X), kind == 'dark')])
    for b, side, h, a, turn, L, kind in LEAVES:
        X, n, up, g = B.points(b, side, h, a)
        if not len(X): print('no place for', b, side, h, a); continue
        x = -1 if side == 'R' else 1; t = np.radians(turn) * x; u = unit(up[0] - n[0] * (up[0] @ n[0])); leaf(X[0], n[0], np.cos(t) * u + np.sin(t) * np.cross(u, n[0]) * -1, L, kind, 1.05)
    np.savez(P / 'work/plants.npz', stems=np.vstack(ST), leaves=np.array(LF)); print('PLANTS', len(ST), 'stems', len(LF), 'leaves')
def sheet():
    """the nine leaves: colour (grown past the outline) and cover, 3 columns 3 rows, foot below"""
    a = np.asarray(Image.open(P / 'references_repaint/leaves.png').convert('RGB'), 'f4') / 255; h = a.shape[0] // 3; o = []
    for i in range(9):
        r, c = divmod(i, 3); q = a[r * h:(r + 1) * h, c * h:(c + 1) * h]; off = (1 - q.min(2)); m = off > .16; l, _ = ndimage.label(m); k = 1 + np.argmax(ndimage.sum(m, l, range(1, l.max() + 1))); m = ndimage.binary_fill_holes(l == k); y, x = np.nonzero(m); q, m = q[y.min():y.max() + 1, x.min():x.max() + 1], m[y.min():y.max() + 1, x.min():x.max() + 1]; e = ndimage.binary_erosion(m, iterations=3); j = ndimage.distance_transform_edt(~e, return_distances=False, return_indices=True); q = q[tuple(j)]
        z = 230 / m.shape[0]; f = lambda t: ndimage.zoom(ndimage.gaussian_filter(t, .35 / z), z, order=1); C = np.stack([f(np.pad(q[..., k], 6, mode='edge')) for k in range(3)], -1); A = f(np.pad(m.astype('f4'), 6)); low = np.nonzero(m[-6:].any(0))[0].mean() * z + 6 * z; o.append((C, A, low / 1))
    return o
def layer(R, pad=2):
    """R: raster dict (pos, nor, face) -> colour (N,N,3), cover (N,N), dark band cover"""
    d = np.load(P / 'work/plants.npz'); m = R['face'] >= 0; X, n = R['pos'][m].astype(float), R['nor'][m]; t = cKDTree(X); C, A, D = np.zeros((len(X), 3)), np.zeros(len(X)), np.zeros(len(X)); S = d['stems']; px = .85e-3; h = np.random.default_rng(5).normal(size=4096)
    for i, kind in {(a, b) for a, b in S[:, 4:6].tolist()}:
        q = S[(S[:, 4] == i) & (S[:, 5] == kind)]; e, j = cKDTree(q[:, :3]).query(X, distance_upper_bound=.014); k = np.flatnonzero(np.isfinite(e)); r = q[j[k], 3]; x = e[k] / r; a = np.clip((r - e[k]) / px + .5, 0, 1); g = ndimage.gaussian_filter1d(h, 40)[j[k] % 4096]
        if kind: D[k] = np.maximum(D[k], a); continue
        c = np.array([.215, .50, .150]) * (1 - .52 * ss(.35, 1.0, x))[:, None] + np.array([.24, .26, .10]) * (np.exp(-(x / .30) ** 2) * .8)[:, None]; c = c * (1 + .6 * g)[:, None]; up = a > 0; C[k[up]] = c[up]; A[k] = np.maximum(A[k], a)
    L = sheet()
    for q in d['leaves']:
        b, no, di, le, c, w, bend, tone = q[:3], q[3:6], q[6:9], q[9], int(q[10]), q[11], q[12], q[13]; col, al, foot = L[c]; H, W_ = al.shape; k = np.array(t.query_ball_point(b, le * 1.25), int)
        if not len(k): continue
        z = X[k] - b; near = (n[k] @ no) > -.1; k, z = k[near], z[near]; l = np.linalg.norm(z, axis=1); si = np.cross(no, di); u, v = z @ di, z @ si; f = l / np.maximum(np.hypot(u, v), 1e-9); f = np.minimum(f, 1.6); u, v = u * f / le, v * f / le; v = v - bend * .16 * np.clip(u, 0, 1) ** 2; y = (H - 1) - u * H; x = foot + v * H * (1 / w) * (1 if tone > 1 else -1)
        a = ndimage.map_coordinates(al, [y, x], order=1, mode='constant'); a = ss(.25, .75, a); g = a > 0; cc = np.stack([ndimage.map_coordinates(col[..., j], [y[g], x[g]], order=1, mode='nearest') for j in range(3)], -1) * tone; kk, a = k[g], a[g][:, None]; C[kk] = C[kk] * (1 - a) + cc * a; A[kk] = np.maximum(A[kk], a[:, 0])
    o = np.zeros((*m.shape, 3), 'f4'); al = np.zeros(m.shape, 'f4'); dk = np.zeros(m.shape, 'f4'); o[m] = C; al[m] = A; dk[m] = D; return o, al, dk
if __name__ == '__main__': place()
