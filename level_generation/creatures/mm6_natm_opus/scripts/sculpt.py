"""Step 2: the fine skin (one welded surface, about 53,000 points) with hand-laid muscles, lips and brows -> work/skin.npz and work/skin_w.npz (bone weights). Points are given on the body: F/B = seen from front/back at (x, z); A/L = on arm/leg at (share of upper, or 1 + share of lower; angle in degrees, 0 = front, + = outside)."""
from limb import *
from scipy.spatial import cKDTree
PI = math.pi; m = Mesh.load(P / 'work/body.npz'); r_ = np.load(P / 'work/body_rig.npz'); bn = [str(x) for x in r_['bn']]; J = dict(zip(bn, r_['J'])); v0, f0, SKIN = m.p['Body']; v, f, W = cc(v0, np.asarray(f0) if not isinstance(f0, np.ndarray) else f0, 1, r_['W']); f = np.asarray(f); E = edges(f)
hips = smooth(v, E, 90, .5, ss(1., .55, np.linalg.norm((v - [0, -.06, .845]) / [.055, .10, .060], axis=1))); v = hips            # neutral under the cloth
fl = np.exp(-((np.abs(v[:, 0]) - .085) / .075) ** 4 - ((v[:, 2] - 1.255) / .085) ** 4) * (v[:, 1] < -.03) * (1 - ss(.2, .5, W[:, [i for i, n in enumerate(bn) if any(q in n for q in ('upperarm', 'lowerarm'))]].sum(1))); v = smooth(v, E, 260, .5, fl)      # MakeHuman's soft chest goes, plates come
np_ = np.exp(-(np.linalg.norm(np.c_[np.abs(v[:, 0]) - .109, v[:, 2] - 1.243], axis=1) / .016) ** 4) * (v[:, 1] < -.05) * (1 - ss(.2, .5, W[:, [i for i, n in enumerate(bn) if 'arm' in n]].sum(1))); 
for sx in (1, -1):               # the nipples go: a quadric through the ring round them
    d_ = np.hypot(v[:, 0] - sx * .109, v[:, 2] - 1.243); on = (v[:, 1] < -.05) & (W[:, [i for i, n in enumerate(bn) if 'arm' in n]].sum(1) < .3); b_ = lambda q: np.c_[np.ones(len(q)), q[:, 0], q[:, 2], q[:, 0] ** 2, q[:, 2] ** 2, q[:, 0] * q[:, 2]]; ring = on & (d_ > .026) & (d_ < .040); q_ = np.linalg.lstsq(b_(v[ring]), v[ring, 1], rcond=None)[0]; i_ = on & (d_ < .034); w_ = 1 - ss(.018, .034, d_[i_]); v[i_, 1] += (b_(v[i_]) @ q_ - v[i_, 1]) * w_; v[i_, 0] = v[i_, 0]; v = smooth(v, E, 40, .5, on * (1 - ss(.034, .050, d_)))
T = Tree(v, tri(f)); grp = lambda *k: W[:, [i for i, n in enumerate(bn) if any(q in n for q in k)]].sum(1); aw = grp('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); lw = grp('upperleg', 'lowerleg', 'foot', 'toe')
ARM, LEG = {}, {}
for k in 'LR':
    s, e, w = (J[b + '.' + k] for b in ('upperarm01', 'lowerarm01', 'wrist')); ARM[k] = Limb([s, (s + e) / 2, e, (e + w) / 2, w], (0, -1, 0), T, rmax=.08); ARM[k].Le = np.linalg.norm(e - s); ARM[k].Lw = np.linalg.norm(w - e); s, e, w = (J[b + '.' + k] for b in ('upperleg01', 'lowerleg01', 'foot')); LEG[k] = Limb([s, (s + e) / 2, e, (e + w) / 2, w], (0, -1, 0), T, rmax=.13); LEG[k].Le = np.linalg.norm(e - s); LEG[k].Lw = np.linalg.norm(w - e)
def hit(x, z, g):
    """the trunk seen from the front (g -1) or the back; beside its outline the nearest point of the flank"""
    y = T.ray([[x, g, z]], (0, -g, 0), 3.)[0][0]; return np.array([x, g - g * y, z]) if np.isfinite(y) and y < 1.3 else T.near([[x, g * .10, z]], 9)[2][0]
def Fr(x, z, s): return hit(s * x, z, -1.)
def Ba(x, z, s): return hit(s * x, z, 1.)
def Li(D, t, a, s): L = D['L' if s > 0 else 'R']; x = t * L.Le if t < 1 else L.Le + (t - 1) * L.Lw; x, an = np.array([x]), np.radians([a]) * s; return L.point(x, an, L.R(x, an))[0]
def pts(q, s):
    k, *p = q; g = {'F': Fr, 'B': Ba, 'A': lambda t, a, s: Li(ARM, t, a, s), 'L': lambda t, a, s: Li(LEG, t, a, s)}[k]; return np.array([g(*x, s) for x in p])
VN = vnorm(v, tri(f)); D = np.zeros(len(v)); KT = cKDTree(v)
def stroke(q, w, h, prof='b', both=True, mask=None, end=.35):
    """a rounded muscle ('b') or a crease ('g') along a path; w, h in mm, single or per point; it fades out at both ends"""
    global D
    for s in ((1, -1) if both else (1,)):
        p = pts(q, s); c = spline(p, 60) if len(p) > 1 else np.repeat(p, 2, 0); u = np.linspace(0, 1, len(c)); c = T.near(c, 1.)[2] if q[0] in 'FB' and c[0, 2] < 1.45 else c; wd = np.interp(u, np.linspace(0, 1, np.size(w)), np.atleast_1d(w)) / 1e3; hh = np.interp(u, np.linspace(0, 1, np.size(h)), np.atleast_1d(h)) / 1e3 * (1. if (q[0] == 'F' and q[1][1] > 1.45) else 2.05 if q[0] in 'FB' else 1.85); tn_ = T.near(c, 1.)[4]; tn_ = np.stack([np.convolve(np.r_[[tn_[0, j_]] * 10, tn_[:, j_], [tn_[-1, j_]] * 10], np.ones(21) / 21, 'valid') for j_ in range(3)], 1); ids = np.unique(np.concatenate(KT.query_ball_point(c, wd.max() * (1. if prof == 'b' else 2.6)))).astype(int); d = np.linalg.norm(v[ids, None] - c[None], axis=2); i = (d / wd[None]).argmin(1); x = d[np.arange(len(ids)), i] / wd[i]; al = (VN[ids] * un(tn_[i])).sum(1); g = np.clip(1 - x ** 2, 0, 1) ** 2 if prof == 'b' else -np.exp(-x ** 2); env = np.minimum(1, np.minimum(u, 1 - u) / end) ** .6 if len(p) > 1 else np.ones(len(u)); D[ids] += g * hh[i] * env[i] * ss(.1, .5, al) * (1 if mask is None else mask[ids])
B_, G = 'b', 'g'; tr = 1 - ss(.35, .75, aw)
# chest and belly
def plate(x0, z0, a, b, tilt, h, q=2.6, e=.9, both=True):
    """a flat muscle seen from the front: super-ellipse with a steep edge"""
    for s in ((1, -1) if both else (1,)):
        x, z = v[:, 0] * s - x0, v[:, 2] - z0; c, n = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); X_, Z_ = x * c + z * n, -x * n + z * c; r = (np.abs(X_ / a) ** q + np.abs(Z_ / b) ** q) ** (1 / q); D[:] += h / 1e3 * np.clip(1 - r ** 2.2, 0, 1) ** e * ss(-.12, -.55, VN[:, 1]) * tr
plate(.0945, 1.288, .0905, .080, 11, 27, 3.3, .60)
stroke(('F', (.014, 1.224), (.055, 1.210), (.100, 1.211), (.140, 1.232), (.166, 1.268)), (11, 13, 13, 12, 9), (3, 4, 4, 3, 1), G); stroke(('F', (0, 1.365), (0, 1.29), (0, 1.215)), (8, 7, 9), (2, 5, 5), G, both=False); stroke(('F', (.06, 1.358), (.11, 1.352), (.155, 1.338)), 13, (2, 3, 3), G)
for z, hz, x_ in ((1.180, .027, .036), (1.130, .0265, .037), (1.078, .027, .036)): plate(x_, z, .036, hz * .94, -4, 15, 3.6, .5)
plate(.034, .995, .036, .062, 0, 6, 2.4, 1.); stroke(('F', (.045, 1.248),), 0, 0) if False else None
stroke(('F', (.018, 1.372), (.07, 1.383), (.13, 1.392), (.175, 1.396)), (9, 8, 8, 9), (4, 4.5, 4, 3)); stroke(('F', (.05, 1.408), (.10, 1.412)), 14, 5, G); stroke(('F', (.012, 1.375), (.03, 1.43)), 8, 3)
stroke(('F', (0, 1.20), (0, 1.13), (0, 1.06), (0, 1.00)), 5.5, (2, 3, 2.5, 1.5), G, both=False)
stroke(('F', (.071, 1.195), (.077, 1.13), (.074, 1.06), (.060, .97)), (9, 9, 10, 10), (5, 6, 5, 3), G); stroke(('F', (0, 1.0385),), 5.5, 7, G, both=False)
for a, b in (((.098, 1.175), (.140, 1.200)), ((.098, 1.145), (.138, 1.166)), ((.097, 1.115), (.133, 1.132)), ((.096, 1.085), (.128, 1.098))): stroke(('F', a, b), 13, 4.5)
for a, b in (((.092, 1.160), (.140, 1.183)), ((.092, 1.130), (.136, 1.149)), ((.092, 1.100), (.130, 1.115))): stroke(('F', a, b), 9, 2.2, G)
stroke(('F', (.105, 1.06), (.112, 1.02)), 30, 5); stroke(('F', (.128, 1.000), (.095, .960), (.060, .915)), (13, 14, 13), (2, 3.5, 2.5), G)
# face (the accepted one): brow ridge with a light frown, cheek bones, lips with a bow
FK = 1.
stroke(('F', (.011, 1.5975), (.028, 1.6035), (.045, 1.5985)), (7, 8, 7), 2.4); stroke(('F', (.0062, 1.590), (.0068, 1.606)), 2.6, 1.1, G); stroke(('F', (0, 1.590), (0, 1.606)), 4, 1.2, both=False); stroke(('F', (.0195, 1.556), (.026, 1.545), (.0315, 1.531)), (5, 6, 5), .5, G); stroke(('F', (.050, 1.570), (.060, 1.578)), 17, 2.6); stroke(('F', (.050, 1.543), (.056, 1.530)), 17, 1.2, G)
stroke(('F', (.0030, 1.5246), (.0095, 1.5248), (.0175, 1.5198)), (5.0, 5.6, 3.8), (2.5, 2.6, 1.0), end=.15); stroke(('F', (0, 1.5122), (.009, 1.5118), (.0165, 1.5140)), (6.8, 6.8, 4.4), (3.1, 3.0, 1.1), end=.15); stroke(('F', (.0045, 1.5290), (.011, 1.5298), (.0190, 1.5225)), 2.0, .9, G); stroke(('F', (0, 1.5030), (.012, 1.5035)), (6, 5), 2.1, G, end=.2); stroke(('F', (.0228, 1.5160),), 3.6, .7, G); stroke(('F', (0, 1.5455), (0, 1.533)), 2.6, .9, G, both=False); stroke(('F', (.0045, 1.5455), (.0052, 1.533)), 1.9, .5)
stroke(('F', (0, 1.493),), 15, 1.6, both=False)
# back
stroke(('B', (0, 1.36), (0, 1.25), (0, 1.12), (0, 1.00)), (13, 13, 14, 12), (4, 8, 8, 4), G, both=False); stroke(('B', (.034, 1.18), (.037, 1.08), (.036, .99)), 26, (4, 6.5, 4)); stroke(('B', (.052, 1.33), (.070, 1.26), (.098, 1.205)), 12, (3, 5, 4)); stroke(('B', (.040, 1.33), (.050, 1.25), (.075, 1.19)), 12, 5, G)
stroke(('B', (.105, 1.30), (.150, 1.32)), 34, 6); stroke(('B', (.12, 1.20), (.10, 1.12), (.075, 1.05)), (38, 34, 24), (6, 6, 3)); stroke(('B', (.02, 1.42), (.065, 1.40), (.13, 1.385)), 26, (4, 5, 3)); stroke(('B', (.055, .975), (.085, .985)), 9, 4, G); stroke(('B', (.075, .885),), 70, 5)
# arms: shoulder cap, biceps, triceps, forearm
stroke(('A', (.02, 35), (.22, 45), (.40, 65)), (34, 36, 22), (5, 7, 3)); stroke(('A', (.02, 105), (.22, 100), (.42, 85)), (36, 36, 22), (5, 7, 3)); stroke(('A', (.02, 160), (.20, 145), (.38, 110)), (30, 30, 20), (4, 6, 2)); stroke(('A', (.12, 5), (.30, 25), (.47, 70)), 9, (3, 6, 5), G); stroke(('A', (.12, 178), (.30, 150), (.47, 98)), 9, (3, 6, 5), G); stroke(('A', (.08, 72), (.30, 78)), 7, 2.5, G); stroke(('A', (.08, 130), (.30, 118)), 7, 2.5, G)
stroke(('A', (.36, -8), (.60, -5), (.84, -2)), (24, 29, 20), (5, 9, 4)); stroke(('A', (.40, 45), (.65, 52), (.88, 55)), 8, (3, 5.5, 3), G); stroke(('A', (.36, -58), (.62, -60), (.90, -52)), 9, (3, 6, 4), G)
stroke(('A', (.25, 150), (.45, 140), (.66, 135)), (20, 24, 16), (4, 7, 3)); stroke(('A', (.30, -150), (.50, -145), (.74, -140)), (22, 24, 16), (4, 6.5, 3)); stroke(('A', (.60, 178), (.90, 178)), 12, (3, 4), G)
stroke(('A', (.88, 60), (1.18, 48), (1.45, 30)), (20, 25, 15), (4, 7, 2)); stroke(('A', (1.05, -45), (1.25, -50), (1.5, -40)), (24, 24, 14), (4, 6, 2)); stroke(('A', (1.05, 120), (1.28, 115), (1.6, 100)), (20, 22, 12), (4, 5, 2)); stroke(('A', (1.08, 5), (1.30, 2), (1.55, 0)), 8, (4, 4.5, 2), G); stroke(('A', (1.10, 85), (1.40, 78)), 7, 3.5, G); stroke(('A', (1.02, 178),), 14, 4)
# legs: three heads of the thigh, knee, hamstrings, calf
stroke(('L', (.25, 8), (.50, 8), (.76, 5)), (32, 36, 20), (4, 7, 3)); stroke(('L', (.22, 62), (.52, 58), (.84, 48)), (38, 42, 26), (4, 8, 5)); stroke(('L', (.58, -42), (.76, -42), (.90, -36)), (24, 34, 24), (3, 9.5, 6)); stroke(('L', (.10, -20), (.35, -38), (.62, -72)), 11, (3, 5.5, 3), G); stroke(('L', (.36, 32), (.62, 30), (.84, 24)), 9, (3, 5.5, 4), G); stroke(('L', (.50, -18), (.70, -18), (.86, -14)), 9, (3, 5.5, 4), G); stroke(('L', (.25, 105), (.55, 102), (.88, 95)), 13, (3, 6, 5), G)
stroke(('L', (.965, 0), (1.01, 0)), 36, 4.5); stroke(('L', (.93, -30), (.99, -38), (1.05, -28)), 10, 3, G); stroke(('L', (.93, 30), (.99, 38), (1.05, 28)), 10, 3, G); stroke(('L', (1.10, 0),), 15, 4); stroke(('L', (.915, 0),), 14, 2, G)
stroke(('L', (.25, 145), (.55, 142), (.88, 130)), (32, 34, 16), (4, 6, 4)); stroke(('L', (.25, -150), (.55, -148), (.88, -132)), (32, 34, 16), (4, 6, 4)); stroke(('L', (.80, 180), (.98, 180)), 22, 4, G); stroke(('L', (1.10, 150), (1.30, 145), (1.5, 140)), (22, 32, 18), (4, 7, 3)); stroke(('L', (1.10, -145), (1.33, -140), (1.55, -140)), (24, 34, 18), (4, 8, 3))
v = v + VN * smooth(D[:, None], E, 1, .5); v = smooth(v, E, 1, .35, 1 - ss(.55, .8, grp('head')) - ss(.3, .6, grp('wrist', 'finger', 'metacarpal', 'foot', 'toe')).clip(0, 1) * 1. if False else (1 - ss(.55, .8, grp('head'))) * (1 - ss(.3, .6, grp('wrist', 'finger', 'metacarpal', 'foot', 'toe'))))
# the ears: the base mesh has them pointed at the top; the rim goes to the round outline of the accepted head
ec_ = np.array([-.031, 1.562]); dy, dz = v[:, 1] - ec_[0], v[:, 2] - ec_[1]; re_, ae = np.hypot(dy, dz), np.arctan2(dz, dy); rim = (np.abs(v[:, 0]) > .080) & (re_ < .034); AB = np.linspace(-PI, PI, 49)[:-1]; now = np.array([max([.012, *re_[rim & (np.abs((ae - a + PI) % (2 * PI) - PI) < .10)]]) for a in AB]); want = (np.abs(np.cos(AB) / .0176) ** 2.4 + np.abs(np.sin(AB) / .0268) ** 2.4) ** (-1 / 2.4); front = ss(-.55, .0, np.cos(AB)); gain = 1 + (want / now - 1) * front; gain = np.convolve(np.r_[gain[-2:], gain, gain[:2]], [.1, .2, .4, .2, .1], 'valid'); print('ear outline mm, now -> wanted, back, up:', [(round(1e3 * now[i], 1), round(1e3 * want[i], 1)) for i in range(20, 38, 2)])
ga = np.interp(ae, np.r_[AB, PI], np.r_[gain, gain[0]]); wr = np.interp(ae, np.r_[AB, PI], np.r_[now, now[0]]); ew = ss(.070, .078, np.abs(v[:, 0])) * ss(1.45, 1.05, re_ / wr) * ss(.25, .85, re_ / wr); k_ = 1 + (ga - 1) * ew; v[:, 1] = ec_[0] + dy * k_; v[:, 2] = ec_[1] + dz * k_
q_ = np.abs(v) * [1, 0, 1] + v * [0, 1, 0]; tm = sum(np.exp(-(np.linalg.norm((q_ - c_) / r_c, axis=1)) ** 2) for c_, r_c in (((.056, -.104, 1.614), (.016, .024, .016)), ((.062, -.080, 1.662), (.022, .034, .024)), ((.040, -.118, 1.650), (.024, .024, .024)))).clip(0, 1); v = smooth(v, E, 60, .5, tm * (np.abs(v[:, 0]) > .034 + .012 * (v[:, 2] < 1.603)))      # brow, temple and forehead turn softly
# the lips meet: the open slit between them is drawn shut
T2 = Tree(v, tri(f)); zz = np.arange(1.505, 1.5305, .00025); xs_ = np.linspace(-.019, .019, 21); zc, gp = [], []
for x_ in xs_ + 2e-4: y_ = T2.ray(np.c_[np.full(len(zz), x_), np.full(len(zz), -.3), zz], (0, 1, 0), 1.)[0] - .3; k_ = np.flatnonzero((zz > 1.5135) & (zz < 1.5235) & (y_ > np.interp(zz, [1.512, 1.525], [y_[zz < 1.5145].min(), y_[(zz > 1.521) & (zz < 1.527)].min()]) + .0030)); zc.append(zz[k_].mean() if len(k_) else np.nan); gp.append(np.ptp(zz[k_]) if len(k_) else 0.)
zc = np.interp(xs_, xs_[np.isfinite(zc)], np.array(zc)[np.isfinite(zc)]); zc = (zc + zc[::-1]) / 2; gp = (np.array(gp) + np.array(gp)[::-1]) / 2; print('mouth slit mm', (gp * 1e3).round(1).tolist(), 'at', zc.round(4).tolist()); x_ = v[:, 0]; g_ = np.interp(x_, xs_, gp, 0, 0); d_ = v[:, 2] - np.interp(x_, xs_, zc); lp_ = (v[:, 1] < -.10) & (np.abs(d_) < .012); v[lp_, 2] -= (np.sign(d_) * np.minimum(np.abs(d_) * .9, .46 * g_) * np.exp(-(np.maximum(np.abs(d_) - g_ / 2, 0) / .0035) ** 2))[lp_]
# the upper lid hangs lower, as on the accepted head; it slides over the ball
pre = v.copy()
for s, sx in (('L', 1), ('R', -1)):
    e_ = m.p['Eye.' + s][0]; c_ = e_.mean(0); r_e = np.linalg.norm(e_ - c_, axis=1).max(); q_ = v - c_; x_ = q_[:, 0] * sx; on_ = (np.abs(x_) < .024) & (np.abs(q_[:, 2]) < .022) & (q_[:, 1] < .002) & (grp('head') > .5); up = ss(-.0015, .0035, q_[:, 2]) * ss(.0185, .0080, q_[:, 2]); lo_e = ss(.0005, -.0030, q_[:, 2]) * ss(-.0140, -.0060, q_[:, 2]); wx = np.clip(1 - (x_ / .0185) ** 2, 0, 1) ** .8; dz = on_ * wx * (-.0030 * up + .0007 * lo_e); v[:, 2] += dz; q_ = v - c_; L_ = np.linalg.norm(q_, axis=1); k_ = on_ & (np.abs(dz) > 2e-4) & (L_ < r_e + .0012) & (L_ > r_e * .8) & (q_[:, 1] < -.003) & ((un(q_) * vnorm(v, tri(f))).sum(1) > .25); v[k_] = c_ + q_[k_] / L_[k_][:, None] * (r_e + .0012); print('lid', s, int(k_.sum()), 'ball mm', round(1e3 * r_e, 1), 'centre', c_.round(4))
v[:, 2] = np.maximum(v[:, 2], 0); M_ = np.array([-1., 1, 1]); dd, mi = cKDTree(v).query(v * M_); ok = mi[mi] == np.arange(len(v)); v[ok] = (v[ok] + v[mi[ok]] * M_) / 2; pre[ok] = (pre[ok] + pre[mi[ok]] * M_) / 2; print('mirror pairs', ok.sum(), 'of', len(v), 'largest gap mm', round(1e3 * dd[ok].max(), 1)); o = Mesh(); o.add('Skin', v, f, SKIN)
for s in 'LR': o.p['Eye.' + s] = m.p['Eye.' + s]
o.save(P / 'work/skin.npz'); np.savez_compressed(P / 'work/skin_w.npz', W=W.astype('f4'), bn=np.array(bn), pre=pre); print(len(v), len(f), 'move mm', (np.abs(D).max() * 1e3).round(1))
