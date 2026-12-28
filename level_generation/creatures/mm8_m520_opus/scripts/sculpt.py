"""Step 2: the fine skin with hand-laid muscles, folds and the face -> work/skin.npz, skin_w.npz. F/B = seen from front/back at (x, z); A/L = on arm/leg at (share of upper, or 1 + share of lower; angle in degrees, 0 = front, + = outside)."""
import sys
from limb import *
from scipy.spatial import cKDTree
import eyeball
PI = math.pi; m = Mesh.load(P / 'work/cage.npz'); r_ = np.load(P / 'work/cage_rig.npz'); bn = [str(x) for x in r_['bn']]; J = dict(zip(bn, r_['J'])); v0, f0, SKIN = m.p['Body']; v, f, at = cc(v0, f0, 2, np.c_[r_['W'], r_['lid']]); f = np.asarray(f); W, lid = at[:, :-1], at[:, -1]; E = edges(f)
grp = lambda *k: W[:, [i for i, n in enumerate(bn) if any(q in n for q in k)]].sum(1); aw = grp('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); lw = grp('upperleg', 'lowerleg', 'foot', 'toe')
v = smooth(v, E, 360, .5, ss(1., .55, np.linalg.norm((v - [0, -.06, .895]) / [.06, .11, .070], axis=1)))
fl = np.exp(-((np.abs(v[:, 0]) - .09) / .085) ** 4 - ((v[:, 2] - 1.30) / .09) ** 4) * (v[:, 1] < -.03) * (1 - ss(.2, .5, aw)); v = smooth(v, E, 640, .5, fl)
for sx in (1, -1):               # MakeHuman's nipple ring goes: a quadric through the skin round it (painted later)
    k_ = np.flatnonzero((v[:, 1] < -.05) & (np.abs(v[:, 0] - sx * .11) < .06) & (np.abs(v[:, 2] - 1.27) < .06) & (aw < .3)); v = smooth(v, E, 160, .5, np.isin(np.arange(len(v)), k_) * np.exp(-(np.hypot(v[:, 0] - sx * .11, v[:, 2] - 1.27) / .035) ** 4))
def setup():
    global T, VN, KT, D, ARM, LEG
    T = Tree(v, tri(f)); VN = T.vn; KT = cKDTree(v); D = np.zeros(len(v)); ARM, LEG = {}, {}
    for k in 'LR':
        s, e, w = (J[b + '.' + k] for b in ('upperarm01', 'lowerarm01', 'wrist')); ARM[k] = Limb([s, (s + e) / 2, e, (e + w) / 2, w], (0, -1, 0), T, rmax=.10); ARM[k].Le = np.linalg.norm(e - s); ARM[k].Lw = np.linalg.norm(w - e); s, e, w = (J[b + '.' + k] for b in ('upperleg01', 'lowerleg01', 'foot')); LEG[k] = Limb([s, (s + e) / 2, e, (e + w) / 2, w], (0, -1, 0), T, rmax=.15); LEG[k].Le = np.linalg.norm(e - s); LEG[k].Lw = np.linalg.norm(w - e)
setup()
def hit(x, z, g):
    x = x if abs(x) > 4e-4 else 4e-4; y = T.ray([[x, g, z]], (0, -g, 0), 3.)[0][0]; return np.array([x, g - g * y, z]) if np.isfinite(y) and y < 1.3 else T.near([[x, g * .10, z]], 9)[2][0]
def Li(D_, t, a, s): L = D_['L' if s > 0 else 'R']; x = t * L.Le if t < 1 else L.Le + (t - 1) * L.Lw; x, an = np.array([x]), np.radians([a]) * s; return L.point(x, an, L.R(x, an))[0]
def pts(q, s):
    k, *p = q; g = {'F': lambda x, z, s: hit(s * x, z, -1.), 'B': lambda x, z, s: hit(s * x, z, 1.), 'A': lambda t, a, s: Li(ARM, t, a, s), 'L': lambda t, a, s: Li(LEG, t, a, s), 'P': lambda x, y, z, s: np.array([s * x, y, z])}[k]; return np.array([g(*x, s) for x in p])
def stroke(q, w, h, prof='b', both=True, end=.35, lim=(.1, .5)):
    """a rounded swelling ('b') or a crease ('g') along a path on the skin; w, h in mm, single or per point; it fades out at both ends"""
    for s in ((1, -1) if both else (1,)):
        p = pts(q, s); c = spline(p, 60) if len(p) > 1 else np.repeat(p, 2, 0); u = np.linspace(0, 1, len(c)); c = T.near(c, 1.)[2]; wd = np.interp(u, np.linspace(0, 1, np.size(w)), np.atleast_1d(w)) / 1e3; hh = np.interp(u, np.linspace(0, 1, np.size(h)), np.atleast_1d(h)) / 1e3; tn = T.near(c, 1.)[4]; tn = np.stack([np.convolve(np.r_[[tn[0, j]] * 10, tn[:, j], [tn[-1, j]] * 10], np.ones(21) / 21, 'valid') for j in range(3)], 1) if len(c) > 20 else tn
        ids = np.unique(np.concatenate(KT.query_ball_point(c, wd.max() * (1. if prof == 'b' else 2.6)))).astype(int); d = np.linalg.norm(v[ids, None] - c[None], axis=2); i = (d / wd[None]).argmin(1); x = d[np.arange(len(ids)), i] / wd[i]; al = (VN[ids] * un(tn[i])).sum(1); g = np.clip(1 - x ** 2, 0, 1) ** 2 if prof == 'b' else -np.exp(-x ** 2); env = np.minimum(1, np.minimum(u, 1 - u) / end) ** .6 if len(p) > 1 else np.ones(len(u)); D[ids] += g * hh[i] * env[i] * ss(*lim, al)
def commit(n=3, k=.4, hold=None):
    global v
    v = v + VN * smooth(D[:, None], E, 3, .5); v = smooth(v, E, n, k, np.ones(len(v)) if hold is None else hold); setup()
G = 'g'; tr = 1 - ss(.35, .75, aw)
def plate(x0, z0, a, b, tilt, h, q=2.6, e=.9, both=True):
    for s in ((1, -1) if both else (1,)):
        x, z = v[:, 0] * s - x0, v[:, 2] - z0; c, n = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); X_, Z_ = x * c + z * n, -x * n + z * c; r = (np.abs(X_ / a) ** q + np.abs(Z_ / b) ** q) ** (1 / q); D[:] += h / 1e3 * np.clip(1 - r ** 2.2, 0, 1) ** e * ss(-.12, -.55, VN[:, 1]) * tr
# ---- chest: heavy, a little fallen, folds under it and at the armpit
plate(.103, 1.335, .102, .092, 9, 25, 3.4, .55); plate(.105, 1.288, .084, .048, 6, 6, 2.6, .9)
stroke(('F', (.010, 1.262), (.055, 1.246), (.105, 1.245), (.150, 1.264), (.186, 1.308)), (10, 12, 12, 12, 10), (6, 10, 11, 9, 5), G); stroke(('F', (.020, 1.236), (.07, 1.224), (.125, 1.228)), 9, (2, 4, 2)); stroke(('F', (.03, 1.220), (.08, 1.212), (.13, 1.218)), 6, (2, 3.5, 2), G)
stroke(('F', (0, 1.41), (0, 1.33), (0, 1.262)), (9, 8, 9), (3, 8, 7), G, both=False); stroke(('F', (.05, 1.418), (.11, 1.412), (.165, 1.395)), 14, (3, 5, 4), G)
stroke(('F', (.150, 1.37), (.176, 1.330), (.192, 1.290)), 8, (4, 8, 6), G); stroke(('F', (.130, 1.365), (.155, 1.325), (.172, 1.285)), 6, (2, 4, 2), G)
for a, b, h in (((.035, 1.345), (.075, 1.365), 2.5), ((.03, 1.315), (.085, 1.335), 2), ((.05, 1.29), (.10, 1.300), 2)): stroke(('F', a, b), 5, h, G)
# ---- belly: three rows of muscle under soft old skin, uneven left and right, side folds, a heavy lower belly
for z, hz, x_, a, h, t_ in ((1.192, .033, .045, .044, 11, -6), (1.126, .033, .047, .046, 13, -3), (1.058, .034, .045, .045, 12, 2)): plate(x_, z, a, hz, t_, h, 2.7, .8)
for s_, x_, z, h in ((1, .043, 1.196, 2.5), (-1, .049, 1.124, 3), (1, .050, 1.062, 2.5), (-1, .042, 1.054, 2)): d_ = np.hypot((v[:, 0] * s_ - x_) / .04, (v[:, 2] - z) / .028); D += h / 1e3 * np.clip(1 - d_ ** 2, 0, 1) ** 2 * (v[:, 1] < 0)
stroke(('F', (0, 1.235), (.003, 1.16), (-.002, 1.09), (0, 1.03)), 9, (3, 5, 5, 3), G, both=False); stroke(('F', (.088, 1.225), (.097, 1.15), (.095, 1.08), (.080, 1.00)), (14, 15, 15, 14), (5, 8, 8, 5), G)
stroke(('F', (.004, 1.156), (.045, 1.161), (.090, 1.170)), (7, 8, 7), (3, 7, 4), G); stroke(('F', (.004, 1.088), (.045, 1.093), (.092, 1.098)), (7, 8, 7), (3, 7, 4), G)
stroke(('F', (.02, 1.206), (.06, 1.202)), 4.5, 1.6, G); stroke(('F', (.025, 1.138), (.07, 1.141)), 4.5, 1.8, G); stroke(('F', (.02, 1.072), (.055, 1.070)), 4.5, 1.8, G)
stroke(('F', (.112, 1.205), (.150, 1.228), (.182, 1.275)), (18, 20, 16), (3, 5, 3)); stroke(('F', (.114, 1.158), (.152, 1.176), (.186, 1.216)), (19, 21, 16), (3, 4, 3)); stroke(('F', (.112, 1.108), (.152, 1.120), (.186, 1.150)), (20, 23, 18), (2, 4, 3))
stroke(('F', (.110, 1.180), (.150, 1.199), (.186, 1.243)), 8, (2, 5, 3), G); stroke(('F', (.110, 1.133), (.150, 1.147), (.188, 1.182)), 8, (2, 5, 3), G)
stroke(('F', (.10, 1.045), (.15, 1.042), (.185, 1.058)), 30, 4); stroke(('F', (.03, 1.026), (.09, 1.018), (.15, 1.024)), 10, (2, 4, 2), G); stroke(('F', (.12, 1.00), (.085, .955), (.05, .905)), 16, 4, G); plate(0, 1.075, .15, .10, 0, 9, 2., 1.2, both=False)
# ---- collar bones, neck cords, trapezius slopes
stroke(('F', (.022, 1.437), (.08, 1.450), (.14, 1.462), (.185, 1.462)), (10, 9, 9, 10), (6, 7, 6, 4)); stroke(('F', (.05, 1.476), (.11, 1.482)), 14, 6, G); stroke(('F', (.018, 1.440), (.035, 1.475), (.052, 1.51)), 9, 6)
stroke(('P', (.055, .010, 1.545), (.095, .000, 1.510), (.150, -.004, 1.475), (.20, -.005, 1.455)), (30, 38, 38, 26), (6, 12, 10, 4)); stroke(('P', (.03, -.115, 1.475), (.045, -.10, 1.50), (.06, -.07, 1.52)), 8, 4, G)
# ---- back: deep furrow, long cords beside it, shoulder blades, broad muscle, rib shadows
stroke(('B', (0, 1.42), (.003, 1.32), (-.002, 1.18), (0, 1.02)), (17, 17, 18, 15), (6, 15, 17, 9), G, both=False); stroke(('B', (.036, 1.36), (.042, 1.22), (.043, 1.10), (.040, 1.01)), (24, 33, 36, 28), (5, 13, 15, 8)); stroke(('B', (.090, 1.21), (.094, 1.13), (.084, 1.02)), 16, (4, 7, 4), G)
stroke(('B', (.050, 1.405), (.066, 1.33), (.100, 1.255)), 15, (6, 11, 8)); stroke(('B', (.100, 1.255), (.150, 1.275), (.19, 1.32)), 14, (8, 8, 5)); stroke(('B', (.042, 1.39), (.052, 1.31), (.080, 1.235), (.12, 1.225)), 9, (4, 8, 8, 4), G); stroke(('B', (.085, 1.375), (.14, 1.392), (.19, 1.402)), 11, (6, 9, 6)); stroke(('B', (.10, 1.345), (.15, 1.355)), 14, 6, G); stroke(('B', (.110, 1.305), (.165, 1.33)), 34, 6)
stroke(('B', (.15, 1.24), (.125, 1.16), (.098, 1.07)), (38, 34, 26), (9, 10, 5)); stroke(('B', (.03, 1.47), (.08, 1.45), (.15, 1.43)), 30, (7, 9, 5)); stroke(('B', (.06, 1.42), (.12, 1.41)), 10, 3, G)
stroke(('B', (.115, 1.190), (.150, 1.200), (.178, 1.222)), 9, (2, 4, 2), G); stroke(('B', (.105, 1.120), (.140, 1.122), (.172, 1.138)), 10, (2, 5, 3), G)
stroke(('B', (.075, .930),), 70, 5)
# ---- arms: shoulder cap in three heads, biceps, triceps, elbow, forearm bundles, veins
stroke(('A', (-.08, 40), (.18, 45), (.42, 66)), (38, 42, 24), (7, 10, 4)); stroke(('A', (-.06, 100), (.20, 98), (.46, 84)), (38, 42, 24), (6, 9, 4)); stroke(('A', (-.04, 160), (.18, 145), (.40, 112)), (32, 34, 22), (5, 8, 3)); stroke(('A', (.06, 8), (.28, 26), (.50, 70)), 10, (5, 10, 8), G); stroke(('A', (.08, 178), (.28, 150), (.50, 98)), 10, (5, 9, 8), G); stroke(('A', (.02, 72), (.32, 78)), 8, 4, G); stroke(('A', (.02, 130), (.32, 116)), 8, 4, G)
stroke(('A', (.34, -10), (.60, -6), (.86, -2)), (28, 34, 24), (7, 13, 6)); stroke(('A', (.40, 46), (.65, 54), (.90, 58)), 9, (5, 9, 5), G); stroke(('A', (.34, -58), (.62, -62), (.90, -54)), 10, (4, 8, 5), G)
stroke(('A', (.24, 150), (.45, 140), (.70, 132)), (24, 28, 18), (6, 11, 5)); stroke(('A', (.28, -150), (.50, -145), (.76, -140)), (24, 27, 18), (6, 9, 4)); stroke(('A', (.62, 178), (.92, 178)), 13, (5, 6), G); stroke(('A', (.86, -20), (.97, 0), (.86, 30)), 6, (3, 6, 3), G); stroke(('A', (.99, -25), (1.03, 0), (.99, 30)), 6, 4, G)
stroke(('A', (.86, 62), (1.14, 50), (1.45, 30)), (24, 29, 17), (7, 11, 4)); stroke(('A', (1.03, -45), (1.22, -50), (1.5, -40)), (26, 27, 15), (6, 9, 3)); stroke(('A', (1.04, 120), (1.26, 115), (1.6, 100)), (22, 24, 13), (5, 8, 3)); stroke(('A', (1.07, 5), (1.30, 2), (1.55, 0)), 9, (6, 7, 3), G); stroke(('A', (1.08, 86), (1.42, 78)), 8, 6, G); stroke(('A', (1.05, 165), (1.4, 160)), 8, 4, G); stroke(('A', (1.01, 178),), 17, 7); stroke(('A', (.95, 165), (1.0, 190)), 7, 3, G)
stroke(('A', (.50, 8), (.75, 18), (.98, 24), (1.22, 10), (1.5, 18)), 3.6, 2.6); stroke(('A', (1.05, 60), (1.25, 72), (1.55, 62)), 3.4, 2.4)
# ---- legs: three heads of the thigh, knee with its cap, tendons, calf (hidden by the boot)
stroke(('L', (.20, 8), (.48, 8), (.76, 5)), (38, 42, 24), (7, 12, 5)); stroke(('L', (.16, 64), (.50, 60), (.84, 48)), (44, 48, 30), (7, 13, 8)); stroke(('L', (.54, -44), (.74, -42), (.90, -36)), (28, 40, 28), (5, 15, 10)); stroke(('L', (.08, -20), (.35, -38), (.62, -72)), 13, (5, 9, 5), G); stroke(('L', (.32, 34), (.60, 31), (.84, 24)), 10, (4, 8, 6), G); stroke(('L', (.46, -18), (.68, -18), (.86, -14)), 10, (4, 8, 6), G); stroke(('L', (.2, 105), (.52, 102), (.88, 95)), 15, (5, 9, 7), G)
stroke(('L', (.955, 0), (1.01, 0)), 40, 9); stroke(('L', (.91, -28), (.98, -38), (1.06, -26)), 11, 6, G); stroke(('L', (.91, 28), (.98, 38), (1.06, 26)), 11, 6, G); stroke(('L', (1.12, 0),), 20, 4); stroke(('L', (.900, -20), (.895, 0), (.900, 20)), 9, 5, G); 
stroke(('L', (.22, 145), (.55, 142), (.90, 130)), (38, 40, 20), (7, 11, 7)); stroke(('L', (.22, -150), (.55, -148), (.90, -132)), (38, 40, 20), (7, 10, 7)); stroke(('L', (.78, 180), (.98, 180)), 24, 8, G); stroke(('L', (.98, 150), (1.0, 180), (.98, 210)), 6, 4, G); stroke(('L', (.25, 180), (.7, 178)), 9, 5, G); stroke(('L', (.45, 20), (.62, 48), (.78, 40), (.88, 62)), 3.8, 2.6); stroke(('L', (1.1, 150), (1.3, 145), (1.5, 140)), (22, 32, 18), (4, 7, 3)); stroke(('L', (1.1, -145), (1.33, -140), (1.55, -140)), (24, 34, 18), (4, 8, 3))
hd = ss(.4, .8, grp('head', 'neck03', 'jaw', 'oris', 'levator', 'special', 'temporalis', 'orbicularis', 'risorius', 'oculi', 'tongue')); hf = ss(.3, .6, grp('wrist', 'finger', 'metacarpal', 'foot', 'toe')).clip(0, 1); commit(3, .4, (1 - hd) * (1 - hf)); print('body strokes mm', round(1e3 * np.abs(D).max(), 1))
exec((P / 'scripts/face.py').read_text())
v[:, 2] = np.maximum(v[:, 2], 0); M_ = np.array([-1., 1, 1]); dd, mi = cKDTree(v).query(v * M_); ok = (mi[mi] == np.arange(len(v))) & (dd < .004); v[ok] = (v[ok] + v[mi[ok]] * M_) / 2; print('mirror pairs', ok.sum(), 'of', len(v))
o = Mesh(); o.add('Skin', v, f, SKIN); ev, ef = eyeball.ball(); o.add('Eye', ev, ef, (.86, .83, .76)); o.save(P / 'work/skin.npz'); np.savez_compressed(P / 'work/skin_w.npz', W=W.astype('f4'), bn=np.array(bn), lid=lid); print(len(v), len(f))
