"""Step 2: the detailed skin, one welded surface of about 213,000 points: two Catmull-Clark steps of the cage with hand-laid bone, sinew and folds between them.
Writes work/skin.npz ('Skin', eyes) and work/skin_w.npz (bone weights, displacement).
Stroke points: F/B = seen from the front/back at (x, z); S = from his side at (y, z); A/G = on arm/leg at (share of the upper, or 1 + share of the lower part; degrees, 0 = front, + = outside)."""
import sys
from limb import *
from scipy.spatial import cKDTree
m = Mesh.load(P / 'work/body.npz'); r_ = np.load(P / 'work/body_rig.npz'); bn = [str(x) for x in r_['bn']]; J = dict(zip(bn, r_['J'])); v0, f0, SKIN = m.p['Body']; HO = np.array([0, -.052, .028])
class Clay:
    """a level of the skin that takes strokes; everything is laid on both sides unless both=False"""
    def __init__(s, v, f, W):
        s.v, s.f, s.W = v, np.asarray(f), W; s.t = tri(s.f); s.E = edges(s.f); s.update(); g = lambda *k: W[:, [i for i, n in enumerate(bn) if any(q in n for q in k)]].sum(1)
        s.arm = g('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); s.hand = g('wrist', 'finger', 'metacarpal'); s.leg = g('upperleg', 'lowerleg', 'foot', 'toe'); s.foot = g('foot', 'toe'); s.head = W[:, bn.index('head'):].sum(1); s.A, s.G = {}, {}
        for k in 'LR':
            for D, names, rm in ((s.A, ('upperarm01', 'lowerarm01', 'wrist'), .08), (s.G, ('upperleg01', 'lowerleg01', 'foot'), .13)):
                a, e, w = (J[b + '.' + k] for b in names); D[k] = Limb([a, (a + e) / 2, e, (e + w) / 2, w], (0, -1, 0), s.T, rmax=rm); D[k].Le = np.linalg.norm(e - a); D[k].Lw = np.linalg.norm(w - e)
    def update(s): s.n = vnorm(s.v, s.t); s.T = Tree(s.v, s.t); s.K = cKDTree(s.v); s.d = np.zeros(len(s.v))
    def hit(s, p, d, far=3.):
        t = s.T.ray([p], d, far)[0][0]; return np.asarray(p) + np.asarray(d, float) * t if np.isfinite(t) else None
    def point(s, k, q, sd):
        if k == 'F' or k == 'B':
            g = -1. if k == 'F' else 1.; h = s.hit([sd * q[0], g, q[1]], (0, -g, 0)); return h if h is not None and abs(h[1]) < .45 else s.T.near([[sd * q[0], g * .1, q[1]]])[2][0]
        if k == 'S': h = s.hit([sd * .004, q[0], q[1]], (sd, 0, 0)); return h if h is not None else s.T.near([[sd * .1, q[0], q[1]]])[2][0]
        if k == 'H': return s.point('F', (q[0] / 1e3, q[1] / 1e3 + HO[2]), sd)                 # face, mm in the head's own frame
        if k == 'P': return s.point('S', (q[0] / 1e3 + HO[1], q[1] / 1e3 + HO[2]), sd)         # head from the side
        L = (s.A if k == 'A' else s.G)['L' if sd > 0 else 'R']; t = q[0]; x = np.array([t * L.Le if t < 1 else L.Le + (t - 1) * L.Lw]); a = np.radians([q[1]]) * sd; return L.point(x, a, L.R(x, a))[0]
    def stroke(s, k, pts, w, h, kind='ridge', both=True, end=.35, snap=True, limit=None):
        """w, h: half width and height in mm, single or along the path. ridge: round; groove: soft-edged crease; both fade at the ends"""
        for sd in ((1, -1) if both else (1,)):
            p = np.array([s.point(k, q, sd) for q in pts]); c = spline(p, 48) if len(p) > 1 else np.repeat(p, 2, 0); c = s.T.near(c)[2] if snap else c; u = np.linspace(0, 1, len(c)); I = lambda a: np.interp(u, np.linspace(0, 1, np.size(a)), np.atleast_1d(a)) / 1e3; wd, ht = I(w), I(h)
            cn = s.T.near(c)[4]; ids = np.unique(np.concatenate([np.asarray(q, int) for q in s.K.query_ball_point(c, wd.max() * (1. if kind == 'ridge' else 2.4))])); 
            if not len(ids): continue
            d = np.linalg.norm(s.v[ids, None] - c[None], axis=2); i = (d / wd).argmin(1); x = d[np.arange(len(ids)), i] / wd[i]; al = (s.n[ids] * un(cn[i])).sum(1)
            g = np.clip(1 - x * x, 0, 1) ** 2 if kind == 'ridge' else -np.exp(-x * x); fade = np.minimum(1, np.minimum(u, 1 - u) / end) ** .6 if len(p) > 1 else np.ones(len(u)); q = g * ht[i] * fade[i] * ss(.05, .5, al); s.d[ids] += q if limit is None else q * limit[ids]
    def press(s, relax=1):
        s.v = s.v + s.n * smooth(s.d[:, None], s.E, relax, .5); print('moved mm', round(1e3 * float(np.abs(s.d).max()), 1)); s.update()
def ridge(c, k, p, w, h, **a): c.stroke(k, p, w, h, 'ridge', **a)
def groove(c, k, p, w, h, **a): c.stroke(k, p, w, h, 'groove', **a)
# ------------------------------------------------------------------ level 1: masses
v, f, W = cc(v0, f0, 1, r_['W']); c = Clay(v, f, W); trunk = (1 - ss(.2, .6, c.arm)) * (1 - ss(.3, .7, c.leg))
soft = np.exp(-((np.abs(c.v[:, 0]) - .095) / .080) ** 4 - ((c.v[:, 2] - 1.36) / .085) ** 4) * (c.v[:, 1] < -.03) * trunk; c.v = smooth(c.v, c.E, 200, .5, soft)      # MakeHuman's chest goes
for sd in (1, -1):                    # and its nipples: a quadric through the ring round them
    i0 = np.flatnonzero((c.v[:, 0] * sd > .05) & (c.v[:, 0] * sd < .16) & (np.abs(c.v[:, 2] - 1.35) < .05) & (c.v[:, 1] < -.05) & (c.arm < .3)); dens = cKDTree(c.v[i0]).query(c.v[i0], k=12)[0][:, -1]; o_ = c.v[i0[dens.argmin()]]; r = np.hypot(c.v[:, 0] - o_[0], c.v[:, 2] - o_[2]); on = (c.v[:, 1] < -.04) & (c.arm < .3); ring = on & (r > .024) & (r < .040); B = lambda q: np.c_[np.ones(len(q)), q[:, 0], q[:, 2], q[:, 0] ** 2, q[:, 2] ** 2, q[:, 0] * q[:, 2]]; k_ = np.linalg.lstsq(B(c.v[ring]), c.v[ring, 1], rcond=None)[0]; i = on & (r < .032); c.v[i, 1] += (B(c.v[i]) @ k_ - c.v[i, 1]) * (1 - ss(.018, .032, r[i])); print('nipple at', o_.round(3))
groin = ss(1., .5, np.linalg.norm((c.v - [0, -.07, .90]) / [.07, .11, .09], axis=1)); c.v = smooth(c.v, c.E, 90, .5, groin); c.update()
# trunk: narrow sunken belly under a rib cage that stands out
x, y, z = c.v.T; belly = np.exp(-((z - 1.165) / .070) ** 2) * trunk * ss(.02, -.05, y) * np.exp(-(x / .10) ** 4); c.v[:, 1] += .020 * belly; waist = np.exp(-((z - 1.15) / .06) ** 2) * trunk; c.v[:, 0] *= 1 - .05 * waist; c.update()
ridge(c, 'F', [(.012, 1.250), (.045, 1.232), (.085, 1.190), (.120, 1.150)], (13, 15, 15, 14), (3, 6, 7, 4)); groove(c, 'F', [(.030, 1.215), (.065, 1.180), (.100, 1.130)], 16, (3, 5, 3))       # costal arch
ridge(c, 'F', [(.022, 1.527), (.070, 1.534), (.125, 1.548), (.180, 1.545)], (9, 9, 9, 11), (7, 7.5, 7, 4)); groove(c, 'F', [(.040, 1.560), (.085, 1.572), (.125, 1.578)], 17, (5, 8, 4)); groove(c, 'F', [(.050, 1.508), (.110, 1.515), (.165, 1.505)], 15, (3, 5, 4))   # collar bone and its hollows
groove(c, 'F', [(0, 1.530)], 13, 7, both=False); groove(c, 'F', [(0, 1.49), (0, 1.40), (0, 1.30)], 9, (3, 5, 4), both=False)
ridge(c, 'F', [(.040, 1.450), (.100, 1.430), (.165, 1.455)], (34, 42, 26), (4, 6, 3)); groove(c, 'F', [(.030, 1.368), (.075, 1.355), (.125, 1.372), (.160, 1.410)], 11, (3, 5, 5, 2))        # flat, weak chest muscle
ridge(c, 'F', [(.142, 1.085), (.120, 1.045), (.090, 1.010)], (14, 13, 12), (6, 7, 3)); groove(c, 'F', [(.115, 1.085), (.088, 1.035)], 14, 4)                                                   # hip bones
# back: shoulder blades, spine in its furrow
ridge(c, 'B', [(.055, 1.485), (.110, 1.500), (.170, 1.515)], 13, (3, 6, 4)); ridge(c, 'B', [(.050, 1.475), (.058, 1.41), (.085, 1.345)], 14, (4, 7, 6)); ridge(c, 'B', [(.090, 1.35), (.130, 1.42)], 20, 4); groove(c, 'B', [(.035, 1.46), (.045, 1.38), (.070, 1.32)], 14, (3, 6, 3))
groove(c, 'B', [(0, 1.56), (0, 1.40), (0, 1.22), (0, 1.06)], (15, 16, 17, 15), (2, 6, 8, 5), both=False); ridge(c, 'B', [(.032, 1.27), (.034, 1.16), (.036, 1.06)], 20, (3, 6, 4))
# neck: the two cords from behind the ears to the pit of the throat, windpipe, nape cords
ridge(c, 'S', [(-.078, 1.705), (-.070, 1.655), (-.066, 1.610)], 13, (4, 7, 7), end=.2); ridge(c, 'S', [(-.080, 1.640), (-.098, 1.600), (-.112, 1.560)], (12, 12, 10), (4, 6, 5), end=.3); ridge(c, 'F', [(0, 1.590), (0, 1.572), (0, 1.552)], (11, 13, 11), (2, 5, 2), both=False)
ridge(c, 'B', [(.020, 1.700), (.024, 1.645), (.045, 1.590)], 12, (4, 6, 4)); groove(c, 'B', [(0, 1.70), (0, 1.62)], 9, 5, both=False); ridge(c, 'B', [(.035, 1.605), (.085, 1.575), (.150, 1.550)], 20, (4, 6, 3))
# arms: thin and sinewy
ridge(c, 'A', [(.02, 40), (.20, 50), (.38, 68)], (26, 28, 18), (4, 5, 2)); ridge(c, 'A', [(.02, 120), (.20, 112), (.38, 90)], (26, 28, 18), (4, 5, 2)); groove(c, 'A', [(.10, 5), (.26, 28), (.44, 72)], 8, (3, 5, 4)); groove(c, 'A', [(.10, 175), (.28, 150), (.44, 100)], 8, (3, 5, 4))
ridge(c, 'A', [(.38, -10), (.62, -6), (.86, -2)], (18, 21, 14), (4, 6, 3)); groove(c, 'A', [(.40, 45), (.65, 52), (.90, 58)], 8, (3, 5, 3)); groove(c, 'A', [(.38, -58), (.62, -62), (.90, -55)], 8, (3, 5, 3)); ridge(c, 'A', [(.30, 165), (.55, 160), (.82, 172)], (20, 21, 12), (3, 5, 3))
ridge(c, 'A', [(.985, 178), (1.03, 178)], 14, 7); ridge(c, 'A', [(1.03, 172), (1.30, 160), (1.70, 150), (1.94, 150)], (10, 9, 8, 9), (4, 4, 3, 4)); ridge(c, 'A', [(.90, 58), (1.16, 52), (1.45, 34)], (17, 20, 11), (4, 6, 2)); ridge(c, 'A', [(1.04, -45), (1.24, -48), (1.5, -36)], (19, 19, 11), (3, 5, 2)); groove(c, 'A', [(1.06, 8), (1.30, 4), (1.62, 0)], 7, (4, 4, 2)); groove(c, 'A', [(1.08, 105), (1.35, 110), (1.7, 115)], 7, (3, 4, 2))
ridge(c, 'A', [(1.50, 2), (1.78, 0), (1.97, 0)], 4.5, (2, 3.5, 2)); ridge(c, 'A', [(1.52, -14), (1.78, -18), (1.96, -20)], 4, (1.5, 2.5, 1.5)); ridge(c, 'A', [(1.955, 128)], 9, 4)
# legs: knee, shin edge, calf high and small, ankle
ridge(c, 'G', [(.30, 10), (.55, 12), (.78, 8)], (30, 32, 18), (3, 5, 3)); ridge(c, 'G', [(.30, 62), (.55, 58), (.84, 46)], (32, 34, 20), (3, 5, 4)); ridge(c, 'G', [(.60, -42), (.78, -42), (.91, -35)], (20, 24, 18), (3, 6, 5)); ridge(c, 'G', [(.965, 0), (1.01, 0)], 27, 7); groove(c, 'G', [(.90, -32), (.985, -40), (1.05, -28)], 9, 4); groove(c, 'G', [(.90, 32), (.985, 40), (1.05, 28)], 9, 4); ridge(c, 'G', [(1.09, 0)], 14, 5)
ridge(c, 'G', [(1.12, -6), (1.40, -10), (1.75, -12)], (8, 7, 6), (4, 4.5, 3)); groove(c, 'G', [(1.15, -30), (1.45, -34), (1.75, -36)], 11, (3, 4, 2)); ridge(c, 'G', [(1.08, 150), (1.26, 146), (1.46, 145)], (18, 24, 14), (3, 6, 2)); ridge(c, 'G', [(1.08, -145), (1.28, -142), (1.50, -145)], (20, 26, 14), (3, 7, 2)); groove(c, 'G', [(1.12, 178), (1.40, 180)], 7, 4); ridge(c, 'G', [(1.55, 180), (1.80, 180), (1.97, 180)], (9, 7, 8), (2, 4, 4)); groove(c, 'G', [(1.70, 145), (1.92, 145)], 9, 4); groove(c, 'G', [(1.70, -145), (1.92, -145)], 9, 4)
# face: straight heavy brow, deep eye pits, high cheek bones over hollow cheeks, folds beside nose and mouth, long lip, round chin
ridge(c, 'H', [(9, 1771), (28, 1774), (50, 1777), (72, 1775)], (8, 9, 8, 7), (2.5, 3.5, 3.5, 2), end=.2); groove(c, 'H', [(24, 1765), (43, 1768), (62, 1768)], (5, 5, 5), (3, 4, 3)); groove(c, 'H', [(0, 1790), (0, 1800)], 8, 1.5, both=False)
ridge(c, 'H', [(40, 1728), (58, 1732), (72, 1742)], (12, 13, 11), (4, 7, 4), end=.3); groove(c, 'H', [(47, 1712), (53, 1690), (47, 1660)], (17, 21, 17), (3, 5.5, 2.5), end=.3); groove(c, 'H', [(21, 1710), (29, 1692), (32, 1664)], (4, 5, 4.5), (2.5, 4, 2.5)); ridge(c, 'H', [(27, 1706), (38, 1688), (40, 1664)], (7, 8, 7), (2, 3, 2))
groove(c, 'H', [(27, 1741), (43, 1735), (58, 1741)], 4, (1.5, 2.6, 1.5)); groove(c, 'H', [(24, 1734), (36, 1724), (50, 1722)], 5, (1.5, 2.4, 1)); ridge(c, 'H', [(0, 1748), (0, 1730)], 6, 2.5, both=False); ridge(c, 'H', [(0, 1589)], 13, 3, both=False); groove(c, 'H', [(0, 1602), (12, 1601)], 6, 3, end=.1); groove(c, 'H', [(18, 1607), (21, 1594)], 6, 2); groove(c, 'H', [(0, 1692), (0, 1683)], 3, 1.6, both=False)
groove(c, 'P', [(-138, 1810), (-128, 1788)], 20, 6); groove(c, 'P', [(-96, 1716), (-104, 1690)], 14, 4); ridge(c, 'P', [(-74, 1684), (-80, 1654), (-90, 1624), (-112, 1601), (-138, 1588)], (12, 14, 14, 13, 11), (3, 5, 6, 5, 2)); groove(c, 'P', [(-52, 1690), (-54, 1655), (-62, 1618), (-80, 1590)], (14, 18, 19, 15), (3, 5.5, 7, 5), end=.3); ridge(c, 'P', [(-68, 1716), (-104, 1732)], 9, 4)
c.press(2)
# the ear: MakeHuman's is paper thin after the warp; the back side moves out to give the rim 4 to 5 mm
q = np.abs(c.v) * [1, 0, 1] + c.v * [0, 1, 0]; ear = (q[:, 0] > .087) & (q[:, 2] > 1.715) & (np.abs(q[:, 1] + .102) < .045); bk = ear * ss(.15, .55, np.sign(c.v[:, 0]) * -c.n[:, 0] + .8 * c.n[:, 1]); c.v += c.n * (.0022 * smooth(bk[:, None] * 1., c.E, 2)); c.v = smooth(c.v, c.E, 2, .3, ear * 1.); c.update()
# ------------------------------------------------------------------ level 2: bones and creases close to the surface
v, f, W = cc(c.v, c.f, 1, c.W); c = Clay(v, f, W); body_only = 1 - ss(.08, .35, c.arm); spot = np.exp(-(np.hypot(np.abs(c.v[:, 0]) - .102, c.v[:, 2] - 1.345) / .030) ** 4) * (c.v[:, 1] < -.04) * body_only; c.v = smooth(c.v, c.E, 260, .5, spot); c.update()
for i, (x0, z0) in enumerate(((.030, 1.482), (.028, 1.450), (.027, 1.418), (.026, 1.386), (.030, 1.352), (.040, 1.316), (.060, 1.276))):                                   # ribs, front to flank to back
    a = (.35, .55, .75, .9, 1.1, 1.2, 1.1)[i]; ridge(c, 'F', [(x0, z0 + .010), (x0 + .035, z0 - .004), (x0 + .075, z0 - .008), (min(x0 + .115, .150), z0 + .004)], (8, 10, 10, 9), (1.6 * a, 2.8 * a, 3.0 * a, 2.6 * a), end=.45, limit=body_only)
    if i > 1: ridge(c, 'S', [(-.100, z0 - .004), (-.060, z0 + .012), (-.010, z0 + .034), (.040, z0 + .060)], (9, 9, 9, 8), (2.2, 3.2, 3.2, 2.2), end=.4, limit=body_only)
    if i > 1: ridge(c, 'B', [(.130, z0 + .050), (.090, z0 + .070), (.045, z0 + .082)], 9, (2.0, 2.2, 1.0), end=.4, limit=body_only)
for i, zz in enumerate(np.arange(1.075, 1.60, .0335)): ridge(c, 'B', [(0, zz - .006), (0, zz + .006)], (13 if zz < 1.5 else 13), 2.0 if zz < 1.5 else 3.2, both=False, end=.05)      # vertebrae
for k_, a in enumerate((.985, 1.06, 1.13)): groove(c, 'A', [(a, -20), (a + .01, 18)], 2.2, 1.2) if k_ == 0 else None
# backs of the hands: tendons to the knuckles; knuckles and joints of the fingers
for s_ in 'LR':
    w = J['wrist.' + s_]; K = {k: J[f'finger{k}-1.{s_}'] for k in range(2, 6)}; al = un(np.mean(list(K.values()), 0) - w); ax = un(K[2] - K[5]); pn = un(np.cross(al, ax)); th = r_['JT'][bn.index('finger1-3.' + s_)]; pn = pn * -np.sign(pn @ (th - w))      # back of the hand
    for k in range(2, 6):
        a = w * .45 + K[k] * .55; path = np.array([a, K[k]]); p = c.T.near(path + pn * .03)[2]; q = spline(p, 24); d = np.linalg.norm(c.v[:, None] - q[None], axis=2) if False else None
        for (pt, wd, h) in [(q_, 3.4, 1.7) for q_ in q[::1]]: pass
        near = c.K.query_ball_point(q, .006); ids = np.unique(np.concatenate([np.asarray(i, int) for i in near])); dd = np.linalg.norm(c.v[ids, None] - q[None], axis=2).min(1); c.d[ids] += .0019 * np.clip(1 - (dd / .0038) ** 2, 0, 1) ** 2 * ss(.1, .5, c.n[ids] @ pn)
    for k in range(1, 6):
        for j in (1, 2, 3):
            q = J[f'finger{k}-{j}.{s_}']; on = c.T.near([q + pn * .02])[2][0] if k > 1 else c.T.near([q + (pn + ax * .8) * .015])[2][0]; ids = np.asarray(c.K.query_ball_point(on, .0095), int); dd = np.linalg.norm(c.v[ids] - on, axis=1); c.d[ids] += (.0026 if j == 1 else .0017) * np.clip(1 - (dd / .0090) ** 2, 0, 1) ** 2
# foot: tendons to the toes, ankle bones
for s_, sd in (('L', 1), ('R', -1)):
    a = J['foot.' + s_]
    for k in range(1, 6):
        q = spline(c.T.near(np.array([a * .6 + J[f'toe{k}-1.{s_}'] * .4, J[f'toe{k}-1.{s_}']]) + [0, 0, .03])[2], 20); ids = np.unique(np.concatenate([np.asarray(i, int) for i in c.K.query_ball_point(q, .007)])); dd = np.linalg.norm(c.v[ids, None] - q[None], axis=2).min(1); c.d[ids] += .0022 * np.clip(1 - (dd / .0048) ** 2, 0, 1) ** 2 * ss(.2, .6, c.n[ids, 2])
    for sx, h in ((1, 4.), (-1, 5.)): on = c.T.near([a + [sx * .05, .004, .012]])[2][0]; ids = np.asarray(c.K.query_ball_point(on, .017), int); dd = np.linalg.norm(c.v[ids] - on, axis=1); c.d[ids] += h / 1e3 * np.clip(1 - (dd / .016) ** 2, 0, 1) ** 2
# face, fine: lids, lip rims, wrinkles of brow and nose root, crow's feet, throat rings
groove(c, 'H', [(25, 1762.5), (43, 1766), (60, 1763)], 1.6, (1, 1.8, 1)); ridge(c, 'H', [(25, 1756.5), (43, 1763), (61, 1758.5)], 1.8, (.6, 1.0, .5)); ridge(c, 'H', [(25, 1751), (43, 1746.5), (61, 1753)], 1.8, (.5, .9, .5))
ridge(c, 'H', [(0, 1677.5), (8, 1679), (17, 1668), (22, 1652)], (2.4, 2.6, 2.4, 2.0), (.8, 1.0, .8, .4), end=.1); ridge(c, 'H', [(0, 1613), (9, 1615), (18, 1626), (22, 1642)], (2.8, 2.8, 2.6, 2.0), (1.3, 1.2, .9, .4), end=.1)
for zz, amp, bow in ((1808, .4, 3),): groove(c, 'H', [(0, zz), (22, zz + bow), (46, zz - 1)], 2.2, (amp, amp, amp * .4), end=.25)
groove(c, 'H', [(-7, 1757), (7, 1757)], 1.7, 1.2, both=False); groove(c, 'H', [(66, 1757), (76, 1764)], 1.6, .9); groove(c, 'H', [(66, 1753), (76, 1751)], 1.6, .9); groove(c, 'H', [(28, 1650), (31, 1625), (27, 1604)], 2.4, 1.6)
c.press(1); v = c.v
# after the fine strokes: calm skin over the upper lip and round the eyes, lids laid on the eyeball, everything inside the lid slit sunk behind it
O_ = np.array([0, -.052, .028]); ed_ = edges(c.f); h_ = (np.abs(v) * [1, 0, 1] + v * [0, 1, 0] - O_) * 1e3; hw = c.W[:, bn.index('head'):].sum(1) if 'head' in bn else 1.
lip = np.exp(-(np.linalg.norm((h_ - [0, -176, 1688]) / [19, 16, 10], axis=1)) ** 4); v = smooth(v, ed_, 40, .5, lip * .9)
for s_ in 'LR':
    e_ = m.p['Eye.' + s_][0]; ce = (e_.min(0) + e_.max(0)) / 2; r1 = .0185; sg = np.sign(ce[0]); h_ = (v - O_) * 1e3; xa = h_[:, 0] * sg; u_ = np.clip((xa - 24) / 36, 0, 1); hi, lo_ = 1754 + 3 * u_ + 13 * 4 * u_ * (1 - u_) * .62, 1754 + 3 * u_ - 13 * 4 * u_ * (1 - u_) * .40; x_ = v - ce; L_ = np.linalg.norm(x_, axis=1); fr = (x_[:, 1] < -.003) & (L_ < r1 + .010); band = fr & (h_[:, 2] < hi + 6) & (h_[:, 2] > lo_ - 5) & (xa > 19) & (xa < 65); v = smooth(v, ed_, 25, .5, band * .8); x_ = v - ce; L_ = np.linalg.norm(x_, axis=1); h_ = (v - O_) * 1e3
    ins = fr & (h_[:, 2] < hi) & (h_[:, 2] > lo_) & (xa > 24.5) & (xa < 59.5); lid = band & ~ins & (L_ > .010); v[lid] = ce + x_[lid] / L_[lid][:, None] * np.maximum(L_[lid], r1 + .0016)[:, None]; v[ins] = ce + x_[ins] / L_[ins][:, None] * (r1 - .0035); print('eye', s_, int(ins.sum()), int(lid.sum()))
v[:, 2] = np.maximum(v[:, 2], 0); M_ = np.array([-1., 1, 1]); dd, mi = cKDTree(v).query(v * M_); ok = mi[mi] == np.arange(len(v)); v[ok] = (v[ok] + v[mi[ok]] * M_) / 2; print('mirror pairs', ok.sum(), 'of', len(v))
o = Mesh(); o.add('Skin', v, c.f, SKIN)
for n in ('Eye.L', 'Eye.R', 'Tongue', 'TeethU', 'TeethL'): o.p[n] = m.p[n]
o.save(P / 'work/skin.npz'); np.savez_compressed(P / 'work/skin_w.npz', W=c.W.astype('f4'), bn=np.array(bn)); print(len(v), len(c.f))
