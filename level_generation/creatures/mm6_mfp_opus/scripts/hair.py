"""Step 1f: black hair drawn back from a middle parting, behind the ears, into one long braid of bound bubbles. The cap is a map of radii round the head's centre: skull + thickness, so detail and game mesh share it.
Writes work/hair.npz."""
from base import *
from scipy.ndimage import gaussian_filter1d
S = json.loads((P / 'scripts/face.json').read_text()); K_ = S['k']; TIP = float(json.loads((P / 'work/face_tip.json').read_text())); CZ = lambda py: S['z0'] - (np.asarray(py, float) - 556) * K_
HAIR, GOLD = (.055, .05, .055), (.80, .66, .30); HC = np.array([0, TIP + .096, CZ(400)]); TW = 2 * PI
_H = Mesh.load(P / 'work/head.npz').p['Skin']; HV, HF = _H[0], tri(np.asarray(_H[1])); HT = Tree(HV, HF)
def dirs(a, e): a, e = np.broadcast_arrays(np.asarray(a, float), np.asarray(e, float)); return np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1)
def angles(p): d = np.asarray(p, float) - HC; return np.arctan2(d[..., 0], -d[..., 1]), np.arctan2(d[..., 2], np.hypot(d[..., 0], d[..., 1])), np.linalg.norm(d, axis=-1)
_a, _e = np.linspace(0, TW, 361)[:-1], np.radians(np.linspace(-62, 90, 153))
def _skull():
    """radius of the head without the ears"""
    A, E = np.meshgrid(_a, _e, indexing='ij'); d = dirs(A, E).reshape(-1, 3); t = HT.ray(np.broadcast_to(HC, d.shape), d, .3)[0].reshape(A.shape); ad = np.degrees(np.abs(wrap_(A))); z = HC[2] + t * np.sin(E); ear = (ad > 86) & (ad < 132) & (z < CZ(398)) & (z > CZ(620)); r = np.where(ear | ~np.isfinite(t), np.nan, t)
    for j in range(r.shape[1]): k = np.isfinite(r[:, j]); r[:, j] = np.interp(np.arange(360), np.flatnonzero(k), r[k, j], period=360) if k.any() else .1
    return gaussian_filter(r, (1.5, 1.5), mode=('wrap', 'nearest'))
RS = _skull(); _look = lambda M, a, e: map_coordinates(np.pad(M, ((0, 1), (0, 0)), mode='wrap'), [(np.asarray(a) % TW) / TW * 360, np.clip((np.degrees(e) + 62), 0, 152)], order=1)
LINE = np.array([(0, 204), (18, 209), (33, 224), (45, 246), (56, 276), (66, 316), (75, 360), (83, 396), (90, 413), (95, 415), (100, 409), (106, 402), (114, 402), (120, 414), (126, 448), (132, 498), (139, 558), (147, 618), (156, 664), (167, 698), (180, 712)], float)      # one clean curve: oval over the brow, round at the temple, over the upper edge of the ear, down behind it
def _line():
    """the hairline as elevation over angle, and every map point's distance to it in metres (positive in the hair)"""
    a = np.radians(np.linspace(0, 180, 241)); from scipy.interpolate import PchipInterpolator; z = CZ(PchipInterpolator(np.radians(LINE[:, 0]), LINE[:, 1])(a)); eg = np.radians(np.linspace(80, -56, 700)); zz = HC[2] + _look(RS, np.repeat(a[:, None], 700, 1), np.repeat(eg[None], len(a), 0)) * np.sin(eg); i = (zz <= z[:, None]).argmax(1); e = gaussian_filter1d(eg[i], 2, mode='nearest')
    p = HC + dirs(a, e) * _look(RS, a, e)[:, None]; p = np.vstack([p, p[1:-1][::-1] * [-1, 1, 1]]); A, E = np.meshgrid(_a, _e, indexing='ij'); q = HC + dirs(A, E) * RS[..., None]; d = cKDTree(spline(np.vstack([p, p[:1]]), 1500)).query(q)[0]; el = np.interp(np.abs(wrap_(A)), a, e); return np.where(E > el, d, -d), a, e
LD, LA, LE = _line(); ldist = lambda a, e: _look(LD, a, e)
Q0 = np.array([PI, math.radians(-26)]); _q = dirs(*Q0); _u = un(np.cross(_q, [0, 0, 1.])); _v = np.cross(_u, _q)
def flow(a, e): d = dirs(a, e); return np.arctan2(d @ _u, d @ _v), np.arccos(np.clip(d @ _q, -1, 1))      # strand (angle round the gathering point), way to it
_rng = np.random.RandomState(5); _N = [gaussian_filter1d(_rng.randn(720 * 2), s_, mode='wrap') for s_ in (9, 3.2, 1.3)]; _N = [n / n.std() for n in _N]
def strands(a, e):
    f, w = flow(a, e); x = (f / TW * 1440) % 1440; g = lambda n, s_: np.interp((x + s_ * w * 20) % 1440, np.arange(1441), np.r_[n, n[:1]]); return (.55 * g(_N[0], .6) + .38 * g(_N[1], -.4) + .22 * g(_N[2], .2)) * ss(.10, .5, w)
EARH, EARE = .0060, 7.                                         # the hair passes over the upper edge of the ear: lift, elevation
def _thick(d, f, w, a): return -.0012 + .0078 * (1 - np.exp(-np.maximum(d, 0) / .011)) + .0030 * ss(.02, .07, d) + np.minimum(d, 0) * .5 + .012 * np.exp(-(w / .30) ** 2) + .003 * np.exp(-((np.abs(wrap_(a)) - 1.9) / .5) ** 2) * ss(0, .02, d)
def _round():
    """what the outline of the hair lacks to a round one: crown and gathering point"""
    A, E = np.meshgrid(_a, _e, indexing='ij'); w = flow(A, E)[1]; B = RS + _thick(LD, 0, w, A); Q = np.pad(np.pad(B, ((60, 60), (0, 0)), mode='wrap'), ((0, 0), (60, 60)), mode='reflect'); top = B.shape[1] - 1; half = np.roll(B, 180, 0)[:, ::-1]; Q[60:-60, 60 + top:60 + top + 61] = half[:, :61]; G = gaussian_filter(Q, (5, 8))[60:-60, 60:-60]
    return gaussian_filter(np.maximum(G - B, .0045 - _thick(LD, 0, w, A)) * ss(.012, .035, LD), (2, 2), mode=('wrap', 'nearest'))
RD = _round()
def cap(a, e, fine=1.):
    """surface of the hair"""
    a, e = np.broadcast_arrays(np.asarray(a, float), np.asarray(e, float)); d = ldist(a, e); f, w = flow(a, e); t = _thick(d, f, w, a) + _look(RD, a, e)
    x = np.abs(np.sin(a)) * np.cos(e) * .09; fr = ss(-.02, .10, np.cos(a) * np.cos(e) + .35); t = t - .0030 * np.exp(-(x / .0028) ** 2) * fr * ss(0, .008, d) + .0014 * np.exp(-((x - .010) / .007) ** 2) * fr * ss(0, .01, d); t = t + EARH * np.exp(-((np.degrees(np.abs(wrap_(a))) - 112) / 13) ** 2 - ((np.degrees(e) - EARE) / 12) ** 2) * ss(-.004, .004, d); t = t + strands(a, e) * .00105 * fine * ss(.001, .008, d); return HC + dirs(a, e) * (_look(RS, a, e) + t)[..., None]
# braid: middle line and rings, heights after the bitmaps
RINGZ = np.array([1.394, 1.359, 1.295, 1.232, 1.169, 1.106, 1.047, .995, .944]); BEND = .869
_BC = np.array([(1.415, .022), (1.394, .031), (1.359, .049), (1.33, .064), (1.295, .079), (1.24, .090), (1.16, .096), (1.05, .097), (.95, .098), (.869, .097)])
def mid(z): from scipy.interpolate import PchipInterpolator; f = PchipInterpolator(_BC[::-1, 0], _BC[::-1, 1]); z = np.asarray(z, float); return np.stack([0 * z, f(z), z], -1)
def brad(z):
    """radius of the braid"""
    z = np.asarray(z, float); r = np.full(z.shape, .0145); rz = np.r_[1.425, RINGZ]; big = [.017, .0195, .0235, .0250, .0250, .0245, .0240, .0230, .0220]
    for i in range(len(rz) - 1): t = (rz[i] - z) / (rz[i] - rz[i + 1]); k = (t > 0) & (t <= 1); r = np.where(k, .0135 + (big[i] - .0135) * np.sin(PI * np.clip(t, 0, 1)) ** .62, r)
    t = (RINGZ[-1] - z) / (RINGZ[-1] - BEND); k = t > 0; return np.where(k, np.where(t < .25, .0135 + .0055 * np.sin(PI / 2 * np.clip(t / .25, 0, 1)) ** .7, .0190 * np.clip((1 - t) / .75, 0, 1) ** .85), r)
def braid(z, a, fine=1., grow=0.):
    z, a = np.broadcast_arrays(np.asarray(z, float), np.asarray(a, float)); c = mid(z); t = un(mid(z - .002) - mid(z + .002)); n = un(np.stack([0 * z, -t[..., 2], t[..., 1]], -1)); n = n * np.sign(n[..., 1:2] + 1e-9); b = np.cross(t, n); g = .0006 * fine * (np.sin(a * 17 + 3 * np.sin(z * 90)) + .7 * np.sin(a * 29 + 5 * np.sin(z * 70) + 1)) * np.clip((brad(z) - .0125) / .008, 0, 1); r = brad(z) + g + grow; return c + r[..., None] * (np.cos(a)[..., None] * n + np.sin(a)[..., None] * b)
def ring(i, S_=32, w=.0042, h=.0026):
    z0 = RINGZ[i]; a = np.linspace(0, TW, S_, endpoint=False); rows = [braid(np.full(S_, z0 + dz), a, 0, g) for dz, g in ((w, -.002), (w, h * .6), (w * .5, h), (-w * .5, h), (-w, h * .6), (-w, -.002))]; return rows
if __name__ == '__main__':
    m = Mesh(); a = np.radians(np.arange(0, 360, .75)); lo = np.interp(np.abs(wrap_(a)), LA, LE); t = np.linspace(0, 1, 220) ** 1.1; E = lo[:, None] - .03 + (PI / 2 - .004 - lo[:, None] + .03) * t[None]; v, f = grid(cap(a[:, None], E).transpose(1, 0, 2), cap1=True); m.add('Hair', v, outward(v, f), HAIR); z = np.linspace(1.420, BEND + .0004, 700); a = np.linspace(0, TW, 96, endpoint=False); v, f = grid(braid(z[:, None], a[None]), cap0=True, cap1=True); m.add('Braid', v, outward(v, f), HAIR); V, F, o = [], [], 0
    for i in range(len(RINGZ)): v, f = grid(np.array(ring(i))); f = outward(v, f); V.append(v); F += [[x + o for x in q] for q in f]; o += len(v)
    m.add('BraidRings', np.vstack(V), F, GOLD); m.save(P / 'work/hair.npz'); print({k: len(q[1]) for k, q in m.p.items()})
