"""Panel round 1, points 2 and 8: the skirt of the stand. Its outline is the bitmap's (pulled in from hip to calf, the flare low and behind), and the cloth that this saves goes into deeper folds: the way round each row is as long as a
stride needs, so the mail opens its folds instead of stretching. Same columns, folds and UVs. Run after shape_panel1.py. Writes work/skirt_rest.npy (60 x 23 solver grid, rest pose) and the skirt's points, joints' places and lining
in work/rig.npz and work/frozen."""
import sys
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator as Pc, CubicSpline
from scipy.ndimage import gaussian_filter1d as gf
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import skel; from shape_panel1 import normals; PX = skel.PX
N, M, K = 60, 23, 10; A = P / 'work/accepted_panel1'; c = np.load(A / 'clips.npz'); g = dict(np.load(P / 'work/rig.npz', allow_pickle=True)); PN = [str(x) for x in g['parts']]; part = g['part']; V = g['v'].copy(); PEL = [str(x) for x in g['names']].index('B_Pelvis')
B = c['Standing|R'][0, PEL] @ g['R'][PEL].T; b = c['Standing|p'][0, PEL] - B @ g['pos'][PEL]; world = lambda x: x @ B.T + b; back = lambda x: (x - b) @ B
O = np.nonzero(part == PN.index('Skirt'))[0].reshape(N, K); G = V[O]; T0 = world(np.load(A / 'rig.npz')['v'][np.load(A / 'rig.npz')['part'] == [str(x) for x in np.load(A / 'rig.npz')['parts']].index('Skirt')].reshape(N, K, 3))[:, 0]          # belt row in the stand
# rows of the bitmap (from the crown): front edge, back edge (m270sa2, the shaft stands at -28.2), width (m270sa0), and the way round in metres
Y_ = np.array([(107, -11.6, 12.8, 39.5, .92), (117, -11.4, 11.4, 41, .97), (128, -13.3, 10.6, 42.5, 1.02), (139, -15.4, 10.5, 43.5, 1.07), (149.5, -17.4, 12.4, 44.5, 1.12), (160, -19.0, 18.4, 45.5, 1.22), (171, -20.2, 25.8, 46.5, 1.34), (182, -21.8, 33.6, 48.5, 1.49), (192, -24.6, 38.0, 52, 1.70)])          # the cloth settles 2 to 4 px deeper than drawn: the table allows for it
FOLD = [(-166, 17, 1.0), (-135, 14, .75), (-104, 18, .95), (-70, 15, .72), (-38, 16, .85), (-4, 16, .62), (33, 18, .85), (68, 14, .72), (101, 17, .92), (133, 15, .78), (163, 13, .95)]
th = np.linspace(0, 2 * np.pi, N, endpoint=False); s, co = np.sin(th), np.cos(th); q = sum(h ** .5 * np.exp(-(((np.degrees(th) - a + 180) % 360 - 180) / w * 1.55) ** 2) for a, w, h in FOLD); q = q - q.min(); up = np.maximum.reduce([np.roll(q, k) for k in range(-3, 4)]); q = np.clip(q / gf(up, 1.5, mode='wrap'), 0, 1) - 1          # 0 on the crest of a fold, -1 in the valley
def ring(fr, ba, wi, need, z):
    """outline of one row: half widths from the bitmap, folds inwards until the way round is long enough"""
    cy = (fr + ba) / 2 * PX; h = (ba - fr) / 2 * PX; a = wi / 2 * PX; r = (np.abs(s / a) ** 2.2 + np.abs(co / h) ** 2.2) ** (-1 / 2.2); lo, hi = 0., .075
    def at(d): R = r + d * q * (1 + .15 * np.sin(3 * th + 1)); return np.stack([R * s, cy - R * co, np.full(N, z)], -1)
    way = lambda X: np.linalg.norm(np.roll(X, -1, 0) - X, axis=1).sum()
    for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if way(at(m)) < need else (lo, m)
    return at(lo), lo
D = np.zeros((N, K, 3)); D[:, 0] = T0; dep = []
for j, (y, fr, ba, wi, need) in enumerate(Y_, 1): D[:, j], d = ring(fr, ba, wi, need, (199 - y) * PX); dep.append(round(d * 1000))
D[:, K - 1, 2] += .006 * np.clip(-co, 0, 1) + .004 * np.sin(3 * th + 1) + .006 * np.clip(co, 0, 1)
for i in range(1, K): D[:, i, 2] += (T0[:, 2] - T0[:, 2].mean()) * (1 - i / K) ** 1.5          # the belt is not level
t = np.linspace(0, 1, K); fine = CubicSpline(t, D, axis=1)(np.linspace(0, 1, M)); L0 = np.linalg.norm(np.diff(G, axis=1), axis=2); L1 = np.linalg.norm(np.diff(D, axis=1), axis=2); arc = lambda X: np.linalg.norm(np.roll(X, -1, 0) - X, axis=2).sum(0).round(2)
print('fold depth mm', dep, '\nway round', arc(D), 'was at rest', arc(G), '\nrow length against before', (L1.mean(0) / L0.mean(0)).round(2), 'least', (L1 / L0).min(0).round(2), 'most', (L1 / L0).max(0).round(2)); np.save(P / 'work/skirt_rest.npy', back(fine))
def ins(X, IN):          # place under the mail: inwards, never through a valley
    ctr = X.mean(0) * [1, 1, 0]; w = (X - ctr) * [1, 1, 0]; l = np.linalg.norm(w, axis=1); m = np.min([np.roll(l, k) for k in (-1, 0, 1)], 0); return X + w * ((np.minimum(l - IN, m - .004) - l) / l)[:, None]
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
un = lambda v: v / np.linalg.norm(v)
def put(rest):
    """the solver's cloth (60 x 23, rest pose) becomes the game mesh: points, lining, hem strip, places of the skirt joints; writes the files"""
    np.save(P / 'work/skirt_rest.npy', rest); S = CubicSpline(np.linspace(0, 1, M), rest, axis=1)(t); V[O] = S
    LI = np.nonzero(part == PN.index('SkirtIn'))[0].reshape(30, 4); ED = np.nonzero(part == PN.index('SkirtEdge'))[0].reshape(N, 2); R3 = [4, 7, 9]
    for k, r in enumerate(R3): V[LI[:, k + 1]] = ins(S[:, r], .010)[::2]
    V[LI[:, 0]] = V[LI[:, 1]].mean(0) + (V[LI[:, 1]] - V[LI[:, 1]].mean(0)) * [.05, .05, 0]; h = V[LI[:, 3]]; V[ED[:, 0]] = S[:, 9]; V[ED[::2, 1]] = h; V[ED[1::2, 1]] = (h + np.roll(h, -1, 0)) / 2
    NM = [str(x) for x in g['names']]; RT = g['rt']; COLS = g['cols'];
    for a in range(12):
        pt = np.array([[np.interp(u, t, S[(COLS[a] + np.arange(-2, 3)) % N].mean(0)[:, i]) for i in range(3)] for u in [*RT, 1.]])
        for i in range(4): j = NM.index(f'Skirt{a}_{i}'); g['pos'][j] = pt[i]; g['R'][j] = limb(pt[i + 1] - pt[i], np.cross(un((pt[i] - S.mean((0, 1))) * [1, 1, 0]), [0, 0, 1.]))
    g['v'] = V; F = g['f']
    for f in ('work/rig.npz', 'work/frozen/rig.npz', 'work/frozen/geo_Head.npz', 'work/frozen/geo_Body.npz'):
        z = dict(np.load(P / f, allow_pickle=True)); z['v'] = V
        if 'n' in z: normals(z, V, F, part, PN, [n for n in ('Skirt', 'SkirtIn', 'SkirtEdge') if (z['part'] == PN.index(n)).any()])
        else: z.update(pos=g['pos'], R=g['R'])
        x = P / (f + '.new.npz'); np.savez_compressed(x, **z); x.replace(P / f)
if __name__ == '__main__':
    rest = back(fine); put(rest); import mailskirt as MS
    for k in range(3):          # hung over his legs in the stand, held by its own stiffness; that is its shape from then on
        MS.REST = rest.reshape(-1, 3); R, p = c['Standing|R'][:1], c['Standing|p'][:1]; X = MS.carried(R, p, MS.REST)[0]; n = 60; E = MS.run(np.repeat(MS.toprow(R, p), n, 0), np.repeat(MS.colliders(R, p), n, 0), X, goal=np.repeat(X[None], n, 0), hold=MS.PAR['hold'])[-1]; print('hung', k, 'moved mm most', round(np.linalg.norm(E - X, axis=1).max() * 1000), 'mean', round(np.linalg.norm(E - X, axis=1).mean() * 1000, 1)); rest = back(E.reshape(N, M, 3))
    w0 = arc(CubicSpline(np.linspace(0, 1, M), rest, axis=1)(t)); r_ = lambda k: np.roll(rest, k, 0); top = rest[:, :1].copy()
    rest = (10 * rest + 4 * (r_(1) + r_(-1)) - r_(2) - r_(-2)) / 16; rest[:, :1] = top; print('way round before the filter', w0)          # hung cloth had buckled from column to column (23 mm at the hem): that wave goes, the real folds (5 to 6 columns) keep 94 %
    X = world(rest); y_ = 199 - X[..., 2] / PX; k = np.interp(y_, [96, 103, 109, 115, 125, 136, 143, 148, 156, 166, 178, 190, 200], [1, .97, .925, .93, .95, .945, .92, .925, .97, 1.0, 1.03, 1.05, 1.05]); fr = X[..., 1].min(0); a0 = arc(CubicSpline(np.linspace(0, 1, M), rest, axis=1)(t)); X[:, 1:, 1] = (fr + (X[..., 1] - fr) * k)[:, 1:]; rest = back(X)          # panel round 2, point 8: the depth of knee and thigh from the back edge, none from the front; a little more trail low down
    put(rest); print('way round before the depth', a0); print('way round', arc(CubicSpline(np.linspace(0, 1, M), rest, axis=1)(t)))
