"""Step 3b: webbing with its three spines on each arm, fangs, teeth, gums, tongue and the two bone clasps of the belt. Writes work/parts.npz and work/web.npz (how the webbing hangs on arm and spines; read by the game mesh and the rig)."""
from tear import *
r_ = np.load(P / 'work/body_rig.npz'); bn = [str(x) for x in r_['bn']]; J = dict(zip(bn, r_['J'])); S = Mesh.load(P / 'work/skin.npz', ['Skin']).p['Skin']; SK = Tree(S[0], tri(S[1]))
WEB, HORN, BONE, GUM, TOOTH, TONGUE = (.52, .43, .32), (.24, .10, .07), (.80, .70, .52), (.30, .08, .09), (.90, .87, .76), (.42, .12, .13)
def noise(p, s, seed=0): q = np.random.default_rng(seed); k = q.normal(0, 1 / s, (24, 3)); a = q.uniform(0, 6.283, 24); return np.sin(p @ k.T + a).sum(1) / 5.
# spines: place on the arm (share of upper arm, or 1 + share of forearm), angle round the arm (0 front, 90 outside, 180 back), lean towards the hand, length, bend towards the hand, root radius
SP = {1: (.22, 186, .00, .185, .032, .0108), 2: (.84, 185, .30, .335, .090, .0138), 3: (1.56, 186, .33, .195, .050, .0112)}
LINE = [(-.02, 182), (.22, 186), (.55, 185), (.84, 185), (1.0, 185), (1.30, 186), (1.56, 186), (1.90, 182)]      # where the webbing sits on the arm
REACH = [(-.02, .035), (.06, .075), (.20, .60 * .150 / .150), (.82, .66), (1.58, .70), (1.76, .30), (1.90, .02)]
class Web:
    """one arm's webbing: point(t, m): m metres out along the fan at place t of the arm"""
    def __init__(s, sd):
        k = 'L' if sd > 0 else 'R'; s.sd = sd; a, e, w = (J[b + '.' + k] for b in ('upperarm01', 'lowerarm01', 'wrist')); s.L = Limb([a, (a + e) / 2, e, (e + w) / 2, w], (0, -1, 0), SK, rmax=.08); s.a, s.b = np.linalg.norm(e - a), np.linalg.norm(w - e)
    def x(s, t): t = np.asarray(t, float); return np.where(t < 1, t * s.a, s.a + (t - 1) * s.b)
    def frame(s, t, ang): T, f, b = s.L.frame(s.x(t)); a = np.radians(ang) * s.sd; return T, un(np.cos(a)[..., None] * f + np.sin(a)[..., None] * b)
    def base(s, t, sink=.004): t = np.asarray(t, float); ang = np.interp(t, *zip(*LINE)); T, o = s.frame(t, ang); a = np.radians(ang) * s.sd; return s.L.at(s.x(t)) + o * (s.L.R(s.x(t), a) - sink)[..., None]
    def curve(s, t, m):
        """lean, bend and length are interpolated between the spines, so that the sheet runs exactly along them"""
        t, m = np.broadcast_arrays(np.asarray(t, float), np.asarray(m, float)); K = sorted(SP); tt = [-.05] + [SP[k][0] for k in K] + [1.92]; I = lambda c, e0, e1: np.interp(t, tt, [e0] + [SP[k][c] for k in K] + [e1]); lean, bend, ln = I(2, -.25, .75), I(4, .02, .02), I(3, .15, .13); T, o = s.frame(t, np.interp(t, *zip(*LINE))); T = np.where((t < .9)[..., None], T, T); d = un(o + T * lean[..., None]); q = np.maximum(m / ln, 0); return s.base(t) + d * m[..., None] + T * (bend * q ** 2.0)[..., None] - o * (bend * .35 * q ** 2.6)[..., None]
def reach(t, seed):
    """how far the sheet goes out, metres: up to a share of each spine, hollow between them, a little ragged"""
    K = sorted(SP); kt = np.array([-.04, .03] + [SP[k][0] for k in K] + [1.92]); kr = np.array([.030, .055] + [SP[k][3] * f for k, f in zip(K, (.62, .60, .66))] + [.004]); i = np.clip(np.searchsorted(kt, t, 'right') - 1, 0, len(kt) - 2); u = np.clip((t - kt[i]) / (kt[i + 1] - kt[i]), 0, 1); sag = np.array([.0, .10, .36, .36, .22])[i]; r = kr[i] * (1 - u) + kr[i + 1] * u; return r * (1 - sag * np.sin(math.pi * u) ** .8) + fray(t * .30 + .3, seed, .004, .014, .8) * np.sin(math.pi * u)
UP, LOW = [], []      # teeth: root, tip, radius, bow, is a fang (mm frame of the head, metres)
for sd in (1, -1):
    UP += [((sd * .0140, -.1610, 1.6790), (sd * .0138, -.1665, 1.6300), .0050, (sd * .0006, -.0030, 0), 1), ((sd * .0052, -.1690, 1.6780), (sd * .0050, -.1695, 1.6665), .0034, (0, 0, 0), 0), ((sd * .0180, -.1520, 1.6740), (sd * .0176, -.1530, 1.6620), .0036, (0, 0, 0), 0), ((sd * .0192, -.1430, 1.6710), (sd * .0188, -.1440, 1.6610), .0036, (0, 0, 0), 0)]
    LOW += [((sd * .0118, -.1555, 1.6130), (sd * .0112, -.1585, 1.6455), .0044, (sd * .0008, -.0025, 0), 1), ((sd * .0044, -.1590, 1.6140), (sd * .0043, -.1600, 1.6235), .0030, (0, 0, 0), 0), ((sd * .0160, -.1470, 1.6170), (sd * .0160, -.1485, 1.6275), .0034, (0, 0, 0), 0), ((sd * .0178, -.1390, 1.6210), (sd * .0176, -.1400, 1.6305), .0034, (0, 0, 0), 0)]
if __name__ == '__main__':
    M = Mesh(); out = {}
    for s_, sd in (('L', 1), ('R', -1)):
        w = Web(sd); t = np.unique(np.concatenate([np.linspace(-.04, 1.92, 190), [SP[k][0] for k in SP]])); m = np.linspace(0, 1, 44); R = reach(t, 5 if sd > 0 else 9); G = w.curve(t[:, None], R[:, None] * m[None]); V, F = grid(G, close_u=False); F = tri(F); uv = np.stack(np.broadcast_arrays(t[:, None], m[None]), -1).reshape(-1, 2); mm = (R[:, None] * m[None]).ravel()
        if np.einsum('ij,ij->', vnorm(V, F), np.tile([0, 0, 1.], (len(V), 1))) < 0: F = F[:, ::-1]
        n = vnorm(V, F); dist = np.min([np.abs(uv[:, 0] - SP[k][0]) for k in SP], axis=0) * .27; sag = np.sin(math.pi * np.clip(dist / .10, 0, 1) / 2) * np.sin(math.pi * uv[:, 1] * .9) * .006
        vein = sum(np.exp(-((uv[:, 0] - t0 - .10 * uv[:, 1] ** 2 * k_ - .02 * np.sin(uv[:, 1] * 9 + i)) / .012) ** 2) * h for i, (t0, k_, h) in enumerate(((.34, 1, .9), (.47, 1.3, 1.1), (.62, .7, .9), (.95, .5, .9), (1.10, .6, 1.2), (1.27, .4, 1.0), (1.43, .3, .8), (1.70, .3, .7)))) * (1 - uv[:, 1] * .5) * ss(0, .1, uv[:, 1])
        V = V - n * sag[:, None] + n * (.0009 * noise(V, .02, 4 + sd) + .0012 * vein)[:, None]; cut = np.ones(len(V))
        for tm, sm, r1 in (): j = np.linalg.norm((uv - tm) * [.27, .15], axis=1).argmin(); cut = np.minimum(cut, hole(V, n, V[j], sm + (sd < 0), 4, .003, r1 * (1 if sd > 0 else .8), 1.6, .4))
        V, F, uv, mm = clip(V, F, cut, uv, mm); th = .0016 + .0030 * np.exp(-np.min([np.abs(uv[:, 0] - SP[k][0]) for k in SP], axis=0) * .27 / .006) + .003 * np.exp(-mm[:, 0] / .012); V, F, K, uv, mm = shell(V, F, th, uv, mm); M.add('Web.' + s_, V, F, WEB); out[f'uv.{s_}'] = uv; out[f'mm.{s_}'] = mm[:, 0]
        for k, (t0, ang, lean, ln, bend, rad) in SP.items():
            q = np.linspace(-.05, 1, 44); c = w.curve(np.full(44, t0), q * ln); rr = rad * (1 - .90 * np.clip(q, 0, 1) ** 1.6) * (1 + .22 * np.exp(-(q / .05) ** 2) + .05 * np.sin(q * 40) * (1 - q)); V, F = tube(c, rr, 14, up=(0, 0, 1)); V, F = cc(V, F, 1); V = V + vnorm(V, tri(F)) * (.0005 * noise(V, .008, k))[:, None]; M.add(f'Spine{k}.{s_}', V, F, HORN); out[f'spine{k}.{s_}'] = c[[2, 10, 21, 32, 43]]
    # ---- mouth: long upper fangs, shorter lower ones outside them, small teeth, gums, tongue
    O = np.array([0, -.052, .028])
    def tooth(root, tip, r, bow=(0, 0, 0), flat=.8, n=12): c = spline([root, (np.asarray(root) + tip) / 2 + np.asarray(bow), tip], n) + O; q = np.linspace(0, 1, n); return tube(c, r * (1 - .93 * q ** 1.5), 12, up=(0, 1, 0), sq=flat)
    def join(P_): V, F, o = [], [], 0; [(V.append(v), F.extend([[i + o_ for i in p] for p in f])) for (v, f), o_ in zip(P_, np.cumsum([0] + [len(p[0]) for p in P_])[:-1])]; return np.vstack(V), F
    up, lo = ([tooth(a_, np.array(b_), r_, w_, .8 if big else .7) for a_, b_, r_, w_, big in q] for q in (UP, LOW))
    V, F = join(up); M.add('TeethUp', V, F, TOOTH); V, F = join(lo); M.add('TeethLow', V, F, TOOTH)
    arc = lambda z0, y0, w, d, n=24: np.array([(w * math.sin(a), y0 + d * (1 - math.cos(a)), z0 + .006 * (1 - math.cos(a))) for a in np.linspace(-1.35, 1.35, n)])
    V, F = tube(arc(1.6815, -.1665, .0205, .045) + O, .0050, 10, up=(0, 0, 1)); M.add('GumUp', V, F, GUM); V, F = tube(arc(1.6110, -.1565, .0185, .043) + O, .0050, 10, up=(0, 0, 1)); M.add('GumLow', V, F, GUM)
    u, a = np.linspace(0, 1, 22), np.linspace(0, 2 * math.pi, 20, endpoint=False); wd = .0145 * np.sin(math.pi * np.clip(u * .80 + .19, 0, 1)) ** .6; rows = np.stack([np.stack([w_ * np.cos(a), np.full(20, y_), z_ + np.sin(a) * w_ * (.42 if True else 1) - .0009 * np.exp(-(np.cos(a) / .35) ** 2) * (np.sin(a) > 0)], -1) for w_, y_, z_ in zip(wd, -.080 - .073 * u, 1.634 + .006 * np.sin(math.pi * u) - .010 * u ** 2)]) + O; V, F = grid(rows, cap0=True, cap1=True); M.add('Tongue', V, outward(V, F), TONGUE)
    # ---- two little bones on the belt, a hand apart: a double knuckle on top, a thin shaft, the foot turned outwards
    B = np.load(P / 'work/belt_rows.npz')
    for s_, sd in (('L', 1), ('R', -1)):
        i = np.abs(np.where(B['a'] > math.pi, B['a'] - 2 * math.pi, B['a']) - sd * math.asin(.046 / B['r'][0])).argmin(); d = np.array([math.sin(B['a'][i]), -math.cos(B['a'][i]), 0]); ex = np.array([math.cos(B['a'][i]), math.sin(B['a'][i]), 0]) * sd; y0 = B['yc'][i]; q0 = lambda e, h: np.array([0, y0, B['z'][i]]) + d * (float(np.interp(h, [-.028, 0, .028], [B['rb'][i], B['r'][i], B['rt'][i]])) + .0125) + ex * e + [0, 0, h]; k_ = .003 if sd > 0 else -.002
        c = spline([q0(-.007, .032 + k_), q0(-.003, .016 + k_), q0(.000, -.002 + k_), q0(.004, -.020 + k_), q0(.013, -.031 + k_), q0(.024, -.032 + k_)], 26); q = np.linspace(0, 1, 26); r = .0076 * (1 + .75 * np.exp(-((q - .03) / .07) ** 2) - .18 * np.exp(-((q - .36) / .16) ** 2) + .30 * np.exp(-((q - .70) / .10) ** 2)) * (1 - .55 * ss(.80, 1.02, q)); out['c_Clasp.' + s_], out['r_Clasp.' + s_] = c, r; V, F = tube(c, r, 12, up=(0, 1, 0), sq=.9); V, F = cc(V, F, 1); M.add('Clasp.' + s_, V, F, BONE)
    M.save(P / 'work/parts.npz'); np.savez_compressed(P / 'work/web.npz', **out); print({k: len(tri(q[1])) for k, q in M.p.items()})
