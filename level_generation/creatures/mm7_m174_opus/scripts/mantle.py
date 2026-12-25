"""Step 1b: the mantle, two separate half shells (sprite sa0, sa2, sa4). One surface function for both meshes: half(cols, rows) gives a grid (rows from the collar to the hem, columns from the
front edge round the shoulder to the back edge). The hem is long in front, cut high over the arm, longest behind; flutes run down and fan out and end in scallops. Pure numpy; writes
work/mantle.npz: the game grid (outer, lining, rim) and the detailed grid with the wavy ridges. Run with claude_shared/gltf_venv."""
import sys; from pathlib import Path
import numpy as np; import fast
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d
P = Path(__file__).resolve().parents[1]; B = np.load(P / 'work/body_pic.npz'); BV, BF = B['Body|v'].astype(float), B['Body|f']
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# his left half: share of the way round, neck line (x, y, z), hem (x, y, z), how far the profile swings outwards before it falls. Two broad round lobes, front and back, highest over the forearm
K = [(0.00, (.070, -.108, 1.426), (.074, -.186, 1.075), .34),
     (0.08, (.072, -.086, 1.462), (.110, -.196, .990), .46),
     (0.18, (.081, -.056, 1.491), (.182, -.188, .950), .62),
     (0.29, (.092, -.024, 1.509), (.256, -.158, .958), .72),
     (0.38, (.099,  .004, 1.513), (.306, -.106, 1.005), .74),
     (0.45, (.103,  .020, 1.512), (.330, -.056, 1.070), .74),
     (0.52, (.105,  .038, 1.509), (.338,  .000, 1.105), .74),
     (0.59, (.104,  .053, 1.505), (.326,  .062, 1.050), .74),
     (0.67, (.099,  .065, 1.499), (.288,  .116, .945), .74),
     (0.75, (.091,  .075, 1.490), (.232,  .158, .872), .70),
     (0.84, (.073,  .083, 1.476), (.160,  .184, .868), .62),
     (0.92, (.053,  .087, 1.462), (.086,  .190, .895), .52),
     (1.00, (.034,  .088, 1.442), (.018,  .176, .985), .38)]
kf = np.array([k[0] for k in K]); NL = CubicSpline(kf, [k[1] for k in K]); HM = PchipInterpolator(kf, [k[2] for k in K]); SW = PchipInterpolator(kf, [k[3] for k in K]); NF = 11      # flutes per half
_u = np.linspace(0, 1, 801); _h = HM(_u); _l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_h, axis=0) * [1, 1, .30], axis=1))]; _l = .85 * _l / _l[-1] + .15 * _u      # the flutes share out the hem's length, so none is squeezed
def fl(u):
    u = np.interp(u, _u, _l); return NF * (u + .012 * np.sin(2 * np.pi * u * 2 + .7) + .010 * np.sin(2 * np.pi * u * 3 + 2.1))      # uneven flutes
rng = np.random.default_rng(5); AM = rng.uniform(.72, 1.25, NF + 2)
def flute(u, s):
    k = fl(u); a = np.interp(k, np.arange(NF + 2), AM); return np.cos(2 * np.pi * k) * a * (.0098 * (.25 + .75 * ss(0, .07, u) * ss(1, .93, u)) * (1 - .55 * np.exp(-((u - .52) / .085) ** 2)) * (1 - .50 * np.exp(-((u - .78) / .10) ** 2)) * ss(.20, 1.0, s) ** 1.1 + .0010 * ss(.1, .4, s))
def base(u, s):
    """Smooth shell: a Hermite curve from the neck line outwards over the shoulder, then plumb to the hem."""
    N, H = NL(u), HM(u); out = H - N; out[..., 2] = 0; L = np.linalg.norm(H - N, axis=-1, keepdims=True); d = out / np.maximum(np.linalg.norm(out, axis=-1, keepdims=True), 1e-6); w = SW(u)[..., None]; T0 = (d * (1.0 + 1.3 * w) + np.array([0, 0, -1.]) * (1.15 - w)) * L; T1 = (d * -.40 + np.array([0, 0, -1.])) * L * 1.15; s = s[..., None]
    return (2 * s ** 3 - 3 * s ** 2 + 1) * N + (s ** 3 - 2 * s ** 2 + s) * T0 + (3 * s ** 2 - 2 * s ** 3) * H + (s ** 3 - s ** 2) * T1
def nrm(G):
    a = np.gradient(G, axis=1); b = np.gradient(G, axis=0); m = np.cross(a, b); m /= np.linalg.norm(m, axis=2)[..., None] + 1e-12; c = np.array([.16, 0, 1.25]); return m * np.sign(((G - c) * m).sum(2).mean())
F_N = np.cross(BV[BF[:, 1]] - BV[BF[:, 0]], BV[BF[:, 2]] - BV[BF[:, 0]]); F_N /= np.linalg.norm(F_N, axis=1)[:, None] + 1e-12
def off_body(G, gap):
    """Pushes the shell outwards where it comes nearer than `gap` to the body or the arm."""
    q = G.reshape(-1, 3); d, h = fast.nearest(q, BV, BF, .12); need = np.where(h >= 0, np.maximum(gap.reshape(-1) - d, 0), 0); return (q + F_N[np.maximum(h, 0)] * need[:, None]).reshape(G.shape)
NU, NS = 121, 61; Ub, Sb = np.meshgrid(np.linspace(0, 1, NU), np.linspace(0, 1, NS)); G0 = base(Ub, Sb); G00 = G0.copy()
for _ in range(14):                                        # over neck, shoulder and arm, smooth again after every push; the neck line and the hem stay
    G1 = off_body(G0, np.broadcast_to(.012 + .008 * ss(.05, .3, Sb), Sb.shape)); w = (ss(0, .10, Sb) * ss(1.0, .85, Sb))[..., None]; G2 = G1.copy()
    for ax in (0, 1): G2 = gaussian_filter1d(G2, 2.2, axis=ax, mode='nearest')
    G0 = G1 * (1 - w) + G2 * w; D0 = G0 - G00; h_ = ss(.80, 1.0, Sb)[..., None]; G0 = G00 + D0 * (1 - h_) + gaussian_filter1d(D0, 5., axis=1, mode='nearest') * h_      # along the hem only the push is smoothed, not the hem's own line
from scipy.interpolate import RegularGridInterpolator
_c = np.linspace(0, 1, NU); _a = ss(.14, .02, _c)[None] * ss(.0, .14, Sb[:, :1]); _b = ss(.86, .98, _c)[None] * ss(.0, .14, Sb[:, :1])      # both front and back edges hang plumb: no bow outwards
for _w, _i in ((_a, 0), (_b, -1)): _t = NL(_c[_i])[0] + (HM(_c[_i])[0] - NL(_c[_i])[0]) * Sb[:, :1] - G0[:, _i:_i + 1 or None, 0]; print('edge moved mm', (_t[::10, 0] * 1000).round()); G0[..., 0] += _w * _t
RG = RegularGridInterpolator((np.linspace(0, 1, NS), np.linspace(0, 1, NU)), G0, method='cubic')
def wave(u, s):
    """Which wavy line a point lies on: whole numbers on the raised gold, halves in the orange grooves. The lines run from the shoulder outwards to the hem and fan out (sprite sa0 to sa4); matcol.py paints by the same numbers."""
    return _l_of(u) * 36 + (.62 * np.sin(2 * np.pi * (s * 4.1 + .45 * np.sin(5 * u + .6))) + .13 * np.sin(2 * np.pi * (s * 7.3 + 1.7 * u))) * ss(.06, .28, s)
_l_of = lambda u: np.interp(u, _u, .5 * _l + .5 * _u)
def surface(u, s, fine=0.0):
    """Points and normals of his left half at u x s (arrays of the same shape), with flutes; fine: height of the wavy ridges (detailed mesh)."""
    at = lambda a, b: RG(np.stack([np.clip(a, 0, 1), np.clip(b, 0, 1)], -1)); G = at(s, u); m = np.cross(at(s, u + .035) - at(s, u - .035), at(s + .05, u) - at(s - .05, u)); m /= np.linalg.norm(m, axis=-1)[..., None] + 1e-12; m = m * np.sign(((G - np.array([.16, 0, 1.25])) * m).sum(-1).mean()); f = flute(u, s); sc = np.cos(2 * np.pi * fl(u)); G = G + m * f[..., None]; G[..., 2] -= (.011 * sc * ss(.88, 1.0, s) * (.55 + .3 * np.sin(5 * u + 1)))      # crests end lower: scallops
    if fine:
        c = .5 + .5 * np.cos(2 * np.pi * wave(u, s)); G = G + m * (fine * (1.6 * c ** .55 - .8) * ss(.0, .06, s))[..., None]      # round ridges, narrow grooves
    return G
COLS = None
def columns():
    """Game mesh: crest and trough, three columns per flute."""
    uu = np.linspace(0, 1, 4001); k = fl(uu); t = np.unique(np.r_[k[0], [i + x for i in range(int(np.ceil(k[0])), int(k[-1]) + 1) for x in (.0, .34, .66) if k[0] + .12 < i + x < k[-1] - .12], k[-1]]); return np.interp(t, k, uu)
ROWS = np.array([0, .10, .20, .31, .43, .55, .67, .79, .90, 1.0])
def lining(G, t=.0045, turn=.0025):
    """Inner sheet from the hem back to the collar: the outer points moved inwards."""
    m = nrm(G); return G - m * t
if __name__ == '__main__':
    out = {}; u = columns(); U, S_ = np.meshgrid(u, ROWS); G = surface(U, S_); R, C = G.shape[:2]; I = lining(G); UF, SF = np.meshgrid(np.linspace(0, 1, 1081), np.linspace(0, 1, 361)); H = surface(UF, SF, .0019)
    def sheet(R, C, o=0): r, c = np.meshgrid(np.arange(R - 1), np.arange(C - 1), indexing='ij'); a = (r * C + c).ravel() + o; return np.r_[np.c_[a, a + C, a + C + 1], np.c_[a, a + C + 1, a + 1]]
    f = sheet(R, C); q = G.reshape(-1, 3); t = q[f[0]]; f = f if np.cross(t[1] - t[0], t[2] - t[0]) @ nrm(G)[0, 0] > 0 else f[:, ::-1]
    n = R * C; per = np.r_[np.arange(C) + (R - 1) * C, (np.arange(R - 2, -1, -1)) * C + C - 1]; left = np.arange(R) * C      # rim: front edge, hem, back edge
    ring = np.r_[left, (R - 1) * C + np.arange(1, C), np.arange(R - 2, -1, -1) * C + C - 1]; a, b = ring[:-1], ring[1:]; rim = np.r_[np.c_[a, a + n, b + n], np.c_[a, b + n, b]]; e = np.vstack([q, I.reshape(-1, 3)])
    # the rim looks away from the sheet's middle
    k = len(ring) // 2; t = e[rim[k]]; mid = q.reshape(R, C, 3)[R - 3, C // 2]; rim = rim if np.cross(t[1] - t[0], t[2] - t[0]) @ (t.mean(0) - mid) > 0 else rim[:, ::-1]
    fh = sheet(361, 1081); th = H.reshape(-1, 3)[fh[0]]; fh = fh if np.cross(th[1] - th[0], th[2] - th[0]) @ nrm(H)[0, 0] > 0 else fh[:, ::-1]
    for s, k in (('.L', 1), ('.R', -1)):
        m = np.array([k, 1, 1.]); fc = lambda x: x if k > 0 else x[:, ::-1]
        out |= {f'Mantle{s}|v': e * m, f'Mantle{s}|f': fc(np.r_[f, f[:, ::-1] + n, rim]), f'Mantle{s}|m': np.r_[np.repeat('mantle', len(f)), np.repeat('lining', len(f)), np.repeat('mantle', len(rim))], f'Mantle{s}|c': np.r_[np.tile([.86, .56, .12], (len(f), 1)), np.tile([.30, .16, .045], (len(f), 1)), np.tile([.86, .56, .12], (len(rim), 1))]}
    np.savez(P / 'work/low_mantle.npz', **out, grid=np.array([R, C]), u=u, s=ROWS)
    hi = {}
    for s, k in (('.L', 1), ('.R', -1)): hi |= {f'Mantle{s}|v': H.reshape(-1, 3) * [k, 1, 1], f'Mantle{s}|f': fh if k > 0 else fh[:, ::-1], f'Mantle{s}|c': np.tile([.86, .56, .12], (len(fh), 1))}
    np.savez(P / 'work/high_mantle.npz', **hi); d, h = fast.nearest(q, BV, BF, .2); print('MANTLE', R, 'x', C, 'triangles per half', len(f) * 2 + len(rim), 'nearest to the body mm', (d.min() * 1000).round(1), 'extent', q.min(0).round(3), q.max(0).round(3))
