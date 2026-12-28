"""Hide shoulder plates, thorns, yoke, armholes, bracers, boots, mail cuffs, helmet and the free locks of the beard as detailed grids whose rows and columns the game mesh keeps;
together with flesh.npz (arms, thighs, hands) and head_parts.npz (head) they replace the pieces of model.py. Bind pose, mm, x his left, y forward, z up.
parts() -> list of (name, colour, low v, low f, weights, detailed v, detailed f); model.py takes the low meshes, the bake the detailed ones."""
import json
import numpy as np
from math import pi, sin, cos, radians as rad
from pathlib import Path
from functools import lru_cache
D = Path(__file__).resolve().parents[2] / 'work/claude'; H, C, B = 'B_Head', 'B_Spine2', 'B_Pelvis'; a = np.asarray
ss = lambda p, q, x: (lambda t: t * t * (3 - 2 * t))(np.clip((a(x, float) - p) / (q - p), 0, 1)); un = lambda v: a(v, float) / np.linalg.norm(v)
COL = dict(skin='a5603c', hair='d9d5c8', iron='514a4a', rim='433f42', brass='c89853', horn='c49f71', hide='6c5548', hide2='5a463c', hide3='78614f', violet='534064', linen='e5dfcb', green='388453', silver='bdc2c0', mail='82705b', fur='493b39', eye='e6dcc4', iris='5a4430', pupil='1a1412')
OUT = []
def mix(p, q, k): k = float(np.clip(k, 0, 1)); return {p: 1 - k, q: k} if 0 < k < 1 else {q: 1} if k == 1 else {p: 1}
def spline(pts, n):
    from scipy.interpolate import CubicSpline
    p = a(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) ** .5)]; return CubicSpline(d, p, bc_type='natural')(np.linspace(0, d[-1], n))
def noise(x, y, seed, k=6, lo=1., hi=3.):
    g = np.random.default_rng(seed); o = 0
    for _ in range(k): p, q, r, w = g.uniform(lo, hi), g.uniform(-hi, hi), g.uniform(0, 6.28), g.uniform(.5, 1); o = o + w * np.sin(p * x + q * y + r)
    return o / k * 1.6
def cells(x, y, nx, seed):
    """irregular cells on a grid that repeats every nx in x: distance to the middle, to the next cell (0 = crack), a height per cell, and a slope that rises along the grain"""
    X, Y = np.floor(x), np.floor(y); h = lambda i, j, k: (np.sin((i % nx) * 127.1 + j * 311.7 + seed * 74.7 + k * 53.3) * 43758.5453) % 1; F1 = np.full(x.shape, 9.); F2 = F1.copy(); H_ = F1 * 0; T_ = F1 * 0
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            i, j = X + di, Y + dj; dx, dy = x - i - .12 - .76 * h(i, j, 0), y - j - .05 - .9 * h(i, j, 1); d = np.sqrt(dx * dx + .8 * dy * dy); n = d < F1; F2 = np.where(n, F1, np.minimum(F2, d)); F1 = np.where(n, d, F1); H_ = np.where(n, h(i, j, 2), H_); T_ = np.where(n, np.clip(dy, -.6, .6), T_)
    return F1, F2 - F1, H_, T_
def faces(R, S, loop, c0, c1):
    f = []; n = S if loop else S - 1
    for r in range(R - 1):
        for i in range(n): p, q = r * S + i, r * S + (i + 1) % S; f += [(p, q, q + S), (p, q + S, p + S)]
    if c0: f += [(R * S, (i + 1) % S, i) for i in range(n)]
    if c1: k = (R - 1) * S; f += [(R * S + int(c0), k + i, k + (i + 1) % S) for i in range(n)]
    return a(f)
def mesh(g, loop, c0, c1, ref, apex=None):
    R, S = g.shape[:2]; v = [g.reshape(-1, 3)] + ([g[0].mean(0)[None]] if c0 else []) + ([(g[-1].mean(0) if apex is None else a(apex))[None]] if c1 else []); v = np.vstack(v); f = faces(R, S, loop, c0, c1); A = v[f]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); f, A = f[ar > .3], A[ar > .3]
    r = v.mean(0) if ref is None else a(ref, float); n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); return v, f if (n * (A.mean(1) - (r if r.ndim == 1 else r[f[:, 0]]))).sum() > 0 else f[:, ::-1]
def G(name, col, g, ri, ci, w, loop=True, c0=False, c1=False, ref=None, relief=None, apex=None):
    """g: detailed grid (rows, columns, 3); ri, ci: what the game mesh keeps; relief: height in mm for the detailed mesh only; w: weights from a point"""
    ri, ci = a(ri).astype(int), a(ci).astype(int); lv, lf = mesh(g[ri][:, ci], loop, c0, c1, ref, apex); hg = g
    if relief is not None:
        du = (np.roll(g, -1, 1) - np.roll(g, 1, 1)) if loop else np.gradient(g, axis=1); dv = np.gradient(g, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-9; r0 = g.reshape(-1, 3).mean(0) if ref is None else a(ref, float); n *= np.sign((n * (g - r0)).sum()); hg = g + n * relief[..., None]
    hv, hf = mesh(hg, loop, c0, c1, ref, apex); OUT.append((name, COL.get(col, col), lv, lf, [w(*p) for p in lv], hv.astype('f4'), hf))
def raw(name, col, v, f, w, hv=None, hf=None): OUT.append((name, COL.get(col, col), a(v, float), a(f), w, a(v if hv is None else hv, 'f4'), a(f if hf is None else hf)))
def cord(name, col, pts, rad_, w, S=48, R=60, low=(6, 6), sq=1., side=(1, 0, 0), relief=None, c0=True, c1=True, ri=None):
    c = spline(pts, R); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; r = np.interp(np.linspace(0, 1, R), np.linspace(0, 1, len(rad_)), rad_); s_ = un(side); g = np.zeros((R, S, 3)); an = np.arange(S) * 2 * pi / S
    for i in range(R): s_ = un(s_ - t[i] * (s_ @ t[i])); y = np.cross(t[i], s_); g[i] = c[i] + r[i] * (np.outer(np.cos(an), s_) + sq * np.outer(np.sin(an), y))
    G(name, col, g, np.linspace(0, R - 1, low[0]).round() if ri is None else ri, np.arange(low[1]) * S / low[1], w, True, c0, c1, None, None if relief is None else relief(np.linspace(0, 1, R)[:, None], an[None])); return c
def dome(name, col, p, n, r, h, w, S=6):
    n = un(n); x = un(np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0))); y = np.cross(n, x); an = np.arange(24) * 2 * pi / 24; g = np.array([p - n * r * .5 + r * (np.outer(np.cos(an), x) + np.outer(np.sin(an), y))] + [p + n * h * sin(t) + r * cos(t) * (np.outer(np.cos(an), x) + np.outer(np.sin(an), y)) for t in np.linspace(.0, 1.35, 7)])
    G(name, col, g, [1, 4] if S else [1], np.arange(S or 5) * 24 // (S or 5), w, True, False, True, p - n * r, None, p + n * h)
# ---------------------------------------------------------------- shoulders
def plates(s, side):
    """One thick piece of rough hide over each shoulder: round on top, its outer edge rolled under, torn and longer at breast and back, the grain running down and outwards."""
    k = 'Plate' + side; cx, cy = 196., 35.; M = 841; wt = lambda x, y, z: {k: 1}; ph = np.linspace(-pi, pi, M); sp, cp = np.sin(ph), np.cos(ph); sd = 40 if s > 0 else 0      # 0 = outside, 90 degrees = breast, +-180 = neck
    prof = spline([(0, .10, 1.0), (15, .40, .985), (33, .70, .90), (50, .90, .71), (65, .985, .47), (80, 1.0, .22), (92, .985, .05), (100, .955, 0)], 150)[:, 1:]; out = ss(-.35, .25, cp); rx, ry = np.where(cp > 0, 170, 94), np.where(sp > 0, 200, 196)
    lip = 1 + out * .045 * noise(ph * 2.2, 0 * ph, sd, 6); tear = sum(d * np.exp(-(np.abs(ph - c) / w) ** 1.1) for c, w, d in zip((-1.95, -1.15, -.48, .22, .86, 1.62, 2.05), a((.10, .07, .12, .06, .09, .08, .11)), a((20, 34, 17, 29, 15, 31, 18.)[::int(s)]))); zz = out * (15 * noise(ph * 2.6, 0 * ph + 2, sd + 2, 6) + 1.5 * noise(ph * 12, 0 * ph, sd + 3, 6) + tear) * ss(3.1, 2.5, abs(ph))
    drop = 136 - 74 * ss(-.2, -1, cp) + 74 * np.abs(sp) ** 2.6; u = np.linspace(0, 1, len(prof))[:, None]; f_ = prof[:, :1] * (1 + (lip - 1) * u ** 2); g = np.stack([cx + rx * f_ * cp, cy + ry * f_ * sp, 1068 - drop * (1 - prof[:, 1:]) - 10 * np.maximum(0, -cp) + zz * u ** 5], -1)
    e = g[-1]; ctr = np.c_[0 * ph + cx, 0 * ph + cy, e[:, 2]]; g = np.concatenate([g, [ctr + (e - ctr) * m + [0, 0, d] for m, d in ((.945, -5), (.925, -8), (.90, -8), (.87, -3), (.82, 8), (.74, 26), (.66, 44))]]); R = len(g); u = np.linspace(0, 1, R)[:, None]; PH, U_ = np.meshgrid(ph, np.linspace(0, 1, R))
    q = PH + .055 * noise(PH * 2.3, U_ * 5, sd + 5) + .016 * noise(PH * 9, U_ * 9, sd + 6); rid = 1 - np.abs(noise(q * 17, U_ * 2.2, sd + 7, 7)); step = sum(ss(0, .03, U_ - c - .09 * noise(PH * 5, 0 * U_, sd + 20 + n) - .03 * noise(PH * 21, 0 * U_, sd + 30 + n)) * h for n, (c, h) in enumerate(((.30, -2.4), (.52, -3.2), (.74, -2.6))))
    flake = lambda nu, nv, seed: cells(q / (2 * pi) * nu, U_ * nv + .35 * noise(PH * 6, U_ * 3, seed), nu, seed); (f1, e1, c1, t1), (f2, e2, c2, t2) = flake(46, 5.2, sd + 40), flake(104, 11, sd + 41)
    rel = 4.6 * noise(PH * 3.2, U_ * 5, sd + 8, 7) + 2.4 * noise(PH * 8, U_ * 11, sd + 12, 7) + 4.4 * (c1 - .5) + 3.6 * t1 - 4.2 * np.exp(-(e1 / .085) ** 2) + 2.2 * (c2 - .5) + 1.9 * t2 - 1.7 * np.exp(-(e2 / .10) ** 2) + 1.4 * (rid - .5) + .8 * noise(q * 75, U_ * 14, sd + 10, 8) + step      # torn, overlapping flakes and tufts, longer than wide, of every size
    g[..., 0] *= s
    def give(x, y, z):      # stiff hide gives with the arm at its rim, or the raised arm comes through it
        v = .25 * float(ss(.62, 1, np.hypot((abs(x) - cx) / 176, (y - cy) / 205)) * ss(1010, 950, z)); return {k: 1 - v, f'B_{side}_UpperArm': v} if v > .001 else {k: 1}
    G('Bark', 'hide', g, [0, 48, 82, 110, 134, 149, 153, 156], np.linspace(0, M - 1, 22).round()[:-1], give, True, True, False, ref=(s * cx, cy, 940), relief=rel * ss(0, .05, U_) * ss(1.0, .95, U_))
    lv, lw = OUT[-1][2], OUT[-1][4]; q = lv[7 * 21:8 * 21]; q[:] = a([s * cx, cy, 1040]) + (q - [s * cx, cy, 1040]) * [.05, .05, .02]; lw[7 * 21:8 * 21] = [{k: 1}] * 21      # the inner shell closed at the top: it ended at two thirds and one looked through the plate from below
    # thorns grow out of a swollen ring in the hide: the foot of each is set on the surface, its first ring well under it
    sk = g[:150].reshape(-1, 3)
    for n, (x, y, z, dx, dy, dz, r) in enumerate([(276, 104, 1034, 62, 40, 112, 17), (226, 138, 1030, 24, 66, 92, 14), (274, -58, 1036, 70, -44, 98, 17), (246, -112, 1034, 46, -62, 68, 14), (338, 30, 1012, 20, 3, 58, 13)]):
        p, d = a([s * x, y, z], float), a([s * dx, dy, dz], float); p = sk[((sk - p) ** 2).sum(1).argmin()]; q = [p - (17 if n < 4 else 11) * un(d), p - 4 * un(d), p + .10 * d, p + .5 * d + [0, 0, -5], p + d + [0, 0, 6]]
        cord('Spike', 'horn', q, [r * 1.25, r * 1.25, r * .92, r * .52, .6], wt, 35, 60, (4, 5), 1., (0, 1, 0), lambda h, t: (.7 * np.sin(5 * t + 2 * h) + .5 * np.sin(11 * t)) * (1 - h) + 1.2 * np.sin(h * 60) * np.exp(-h * 5), c0=False, ri=[0, 24, 40, 59])
def yoke():
    S = 144; ph = np.arange(S) * 2 * pi / S; sn, cs = np.sin(ph), np.cos(ph); f_ = np.maximum(0, cs); b_ = np.maximum(0, -cs)      # 0 = front, 90 degrees = his left
    key = [(58, 78, 62, 962), (106, 100, 104, 1016), (118, 110, 112, 1030), (130, 122, 122, 1024), (165, 146, 142, 1010), (212, 160, 156, 994), (252, 164, 160, 972), (258, 166, 162, 958), (250, 158, 154, 950), (225, 140, 140, 962)]; rows = []
    for q in spline([(i * 60, *k) for i, k in enumerate(key)], 70)[:, 1:]:
        rx, fy, by, z = q; out = ss(118, 250, rx); rows.append(np.c_[rx * sn, 18 + 14 * out + np.where(cs > 0, fy, by + 9 * out - 11 * (1 - out) * b_ ** 6) * cs, z - out * (26 * f_ ** 2 + 36 * b_ ** 2) - (1 - out) * (16 * f_ + 40 * b_ ** 1.5) + 5 * out * np.sin(5 * ph + 1)])
    g = a(rows); low = np.maximum(0, cs) ** 3 * ss(1, .45, np.linspace(0, 1, 70))[:, None]; g[..., 1] -= 46 * low; g[..., 2] -= 20 * low      # room under the beard for the chin when he looks down
    PH, R_ = np.meshgrid(ph, np.linspace(0, 1, 70)); q = np.sin(PH), np.cos(PH)
    w = lambda x, y, z: mix(C, 'PlateL' if x > 0 else 'PlateR', (abs(x) - 194) / 90)
    G('Yoke', 'hide', g, [0, 10, 20, 31, 46, 54, 62], np.arange(18) * 8, w, ref=(0, 25, 900), relief=(2.4 * noise(q[0] * 3, q[1] * 3 + R_ * 34, 71, 8, .8, 2) + 1.3 * noise(q[0] * 9, q[1] * 9 + R_ * 60, 72, 8, .8, 2)))
    v, w_ = OUT[-1][2], OUT[-1][4]; v[108:126] = np.c_[128 * sn, 34 + 66 * cs, 0 * ph + 922][::8]; w_[108:126] = [{C: 1}] * 18      # the underside runs into the chest: seen from below it was a loose strap with daylight above it
def arm_w(side):
    p = 'B_' + side + '_'; U, F, T = p + 'UpperArm', p + 'Forearm', p + 'ForearmTwist'
    def w(x, y, z): z -= 922; return {U: 1} if z > -209 else mix(U, F, (-209 - z) / 93) if z > -302 else mix(F, T, (-302 - z) / 110)
    return w
def sleeve(s, side):
    """the armhole of the shirt: violet cloth with a torn, folded edge, its light lining showing inside"""
    S = 120; ph = np.arange(S) * 2 * pi / S; U = 'B_' + side + '_UpperArm'; cx = s * 232.; n1 = noise(np.sin(ph) * 3, np.cos(ph) * 3, 81 + (s > 0), 6); fold = np.sin(9 * ph + 1.5 * np.sin(2 * ph)); inn = -np.sin(ph) * s                      # 1 = towards the body
    def ring(z, r, k): return np.c_[cx + s * 0 + (r + k * 3.2 * fold) * np.sin(ph) * .96, 35 + (r * 1.07 + k * 3.2 * fold) * np.cos(ph), z - k * (9 * n1 + 15 * np.maximum(0, inn)) + 0 * ph]
    x_in = lambda x, y: np.hypot(x - cx, (y - 35) / 1.07) < 81      # the inmost rings of the lining stay on the arm however far it is raised
    # the hem follows the arm; the upper edge follows it only outside. Its inner side stays with the chest and is sunk into the mail, as a sewn-in sleeve: with one share all round it either
    # folded over itself on 12 to 21 % of its area under a raised arm or stood 30 to 130 mm clear of the trunk, seen from below
    inner = lambda x: np.clip((cx - x) * s / 83, -1, 1)
    def go(x, z): q = float(ss(-.4, .8, inner(x))); return float(np.interp(z, [838, 884, 930], [.95, .93 - .48 * q, .9 - .9 * q]))
    def sew(v): v = v.copy(); q = ss(0, 1, inner(v[..., 0])); z = v[..., 2].copy(); v[..., 0] -= s * 90 * q * np.interp(z, [838, 884, 930], [0, .5, 1.]); v[..., 2] -= 20 * q * ss(884, 930, z); return v
    U_ = 'B_' + side + '_Clavicle'; w = lambda x, y, z: (lambda k, c: {n: q for n, q in ((U, k), (C, (1 - k) * c), (U_, (1 - k) * (1 - c))) if q > 1e-6})((max(go(x, z), float(ss(81, 68, np.hypot(x - cx, (y - 35) / 1.07)))) if x_in(x, y) else go(x, z)), float(ss(20, 80, (cx - x) * s))); rel = lambda R: 1.6 * np.sin(18 * ph + 2 * np.sin(3 * ph))[None] * np.linspace(.2, 1, R)[:, None]
    z = np.linspace(0, 1, 30); g = a([ring(930 - 92 * q, 86 + 13 * q ** 1.2, q) for q in z]); G('Sleeve', 'violet', g, [0, 15, 29], np.arange(12) * 10, w, ref=(cx, 35, 890), relief=rel(30))
    n_, c_, v_, f_, w_, hv_, hf_ = OUT[-1]; OUT[-1] = (n_, c_, sew(np.asarray(v_, float)), f_, w_, sew(np.asarray(hv_, float)), hf_)
    q = [ring(839, 97, 1), ring(835 , 94, 1), ring(838, 89, 1), ring(848, 82, 1), ring(857, 66, .6), ring(862, 40, 0)]; lin = a([q[0] * (1 - t) + q[1] * t for t in (0, .5)] + [q[i] * (1 - t) + q[i + 1] * t for i in (1, 2, 3, 4) for t in (0, .33, .67)] + [q[5]]); inside = a([cx, 35, 0]) + 0
    G('Lining' + side, 'linen' if s > 0 else 'violet', lin, [0, 2, 5, 11, 14], np.arange(12) * 10, w, ref=(cx, 35, 700)); n_, c_, v_, f_, w_, hv_, hf_ = OUT[-1]; hem = OUT[-2]; v_ = np.asarray(v_, float); v_[:12] = hem[2][24:36]; w_[:12] = hem[4][24:36]      # sewn to the hem of the sleeve: they parted by 2 mm under a swinging arm
    OUT[-1] = (n_, c_, v_, f_[:, ::-1], w_, hv_, hf_[:, ::-1])      # its face looks at the arm
def cap(s, side):
    """the shoulder itself, from inside the mail over the joint into the sleeve: before, sleeve and plate hung on nothing and one looked through between them as soon as the arm rose or fell back.
    Three rings of 11 points (44 triangles): in the chest, over the joint, in the upper arm above the sleeve's lining. The violet cloth of the shirt, dark under the plates: where it comes through the sleeve it is the same cloth"""
    U, K = 'B_' + side + '_UpperArm', 'B_' + side + '_Clavicle'; n = 11; ph = np.arange(n) * 2 * pi / n; v = []; w = []; mid = []
    for (x, y, z), (ax, az), rh, rv, up, q in CAP:      # centre, direction in the ring's plane away from the body's middle, half widths along y and along that direction, weights
        for t in ph: r_ = rv + max(0, np.cos(t)) * up; v.append((s * (x + r_ * ax * np.cos(t)), y + rh * np.sin(t), z + r_ * az * np.cos(t))); w.append({b: k for b, k in zip((C, K, U), q) if k}); mid.append((s * x, y, z))
    v, mid = a(v), a(mid); f = faces(3, n, True, False, False); A = v[f]; nn = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); f = f if (nn * (A.mean(1) - mid[f].mean(1))).sum() > 0 else f[:, ::-1]; raw('Cap', 'violet', v, f, w)
CAP = (((118., 26., 884.), (0., 1.), 84., 54., 0, (1., 0, 0)), ((214., 26., 926.), (.62, .785), 88., 72., 50., (.15, .45, .40)), ((236., 35., 868.), (1., 0.), 80., 72., 0, (0, .06, .94)))
def nostrils():
    """a dark sloping surface behind the opening under the nose: one looked through the head there from below"""
    v = a(NOSE, float); f = a([(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4)]); A = v[f]; n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); raw('Nostril', 'skin', v, f if n[:, 2].sum() < 0 else f[:, ::-1], [{H: 1}] * 6)
NOSE = [(-31.5, 233, 1052), (0, 239, 1044), (31.5, 233, 1052), (-36.5, 211, 1051.5), (0, 217, 1041.5), (36.5, 211, 1051.5)]      # along the open edge of the skin, a little above it
def bracer(s, side):
    T = 'B_' + side + '_ForearmTwist'; S = 112; ph = np.arange(S) * 2 * pi / S; o = a([s * 237., 35, 666]); w = lambda x, y, z: {T: 1}
    ring = lambda z, r, wav=0: np.c_[r * np.sin(ph) * 1.0, r * 1.03 * np.cos(ph), z + wav * np.sin(2 * ph + .6) + 0 * ph] + o
    body = spline([(0, 66, -44), (1, 65, -60), (2, 62, -95), (3, 56, -135), (4, 47.5, -168), (5, 44.5, -178)], 50); dent = 1.1 * noise(np.sin(ph)[None] * 2.5, np.linspace(0, 5, 50)[:, None] + np.cos(ph)[None] * 2, 91 + (s > 0))
    G('Bracer' + side, 'green', a([ring(z, r, 2 * (1 - i / 49)) for i, (_, r, z) in enumerate(body)]), [0, 25, 49], np.arange(14) * 8, w, ref=o - [0, 0, 110], relief=dent + .5 * noise(np.sin(ph)[None] * 9, np.linspace(0, 30, 50)[:, None] + np.cos(ph)[None] * 9, 93))
    for z0, r0, r1, wv in ((-44, 66, 7.0, 2), (-178, 44, 5.6, 0)):      # the light metal edges: a rolled ring
        t = np.linspace(-.5 * pi, 1.5 * pi, 17); g = a([ring(z0 + r1 * .95 * np.sin(q), r0 + r1 * np.cos(q) + (1.5 if np.cos(q) > 0 else -2), wv) for q in t]); G('Rim' + side, 'silver', g, [1, 6, 10, 15], np.arange(14) * 8, w)
        # its two inner rings, never seen before, now close the shell: from the edge inwards to the forearm. Triangles, order and UVs stay
        lv = OUT[-1][2].reshape(4, 14, 3); at_ = lambda r, z: a([ring(z, r)[::8]])[0]
        if z0 > -100: lv[3] = at_(35, -76); lv[0] = at_(61, -52)      # seated on the shell from outside; at the elbow: 35 mm is inside the arm there
        else: lv[3] = lv[0]; lv[2] = at_(20, -150)      # at the wrist: 20 mm is inside the wrist
    for z, m, off in ((-64, 7, 0), (-108, 7, .45), (-157, 6, .2)):
        for i in range(m):
            q = 2 * pi * i / m + off; r = np.interp(-z, body[:, 2] * -1, body[:, 1]); dome('Stud' + side, 'iron', o + [r * sin(q), r * 1.03 * cos(q), z + 0], (sin(q), cos(q), .15), 6.6, 4.6, w, 0); v_ = OUT[-1][2]; v_ -= 2.2 * a([sin(q), cos(q), 0])      # seated: the shell is flat between its 14 edges
# ---------------------------------------------------------------- legs
def boots(s, side):
    p = 'B_' + side + '_'; A, E, TO = p + 'Calf', p + 'Foot', p + 'Toe0'; cx = s * 113.; S = 128; ph = np.arange(S) * 2 * pi / S; sn, cs = np.sin(ph), np.cos(ph)      # 0 = toe
    key = [(226, 74, 74, 74), (190, 77, 79, 77), (150, 77, 78, 78), (112, 70, 71, 72), (78, 67, 72, 69), (46, 70, 91, 72), (18, 76, 138, 80), (-6, 79, 188, 82), (-26, 81, 220, 84), (-36, 82, 229, 85), (-39, 82, 230, 85)]
    q = spline([(i * 60, *k) for i, k in enumerate(key)], 90)[:, 1:]; rows = []
    def ring(z, hw, fr, bk, out=0): e = 2.35; r = (np.abs(sn) ** e + np.abs(cs) ** e) ** (-1 / e); long = ss(110, 220, fr); wd = hw * (1 + .07 * long * np.exp(-((cs - .45) / .4) ** 2) - .13 * long * np.exp(-((cs + .8) / .45) ** 2) - .20 * long * ss(.55, 1, cs)); return np.c_[cx + (wd + out) * r * sn + s * 5 * long * np.maximum(cs, 0) ** 2 * (1 - np.maximum(cs, 0)), r * cs * np.where(cs > 0, fr + out, bk + out), z + 0 * ph]
    for z, hw, fr, bk in q: g = ring(z, hw, fr, bk); g[:, 2] += 13 * np.maximum(cs, 0) ** 3 * np.exp(-((z - 0) / 30) ** 2); rows.append(g)
    n = len(rows); rows += [ring(-40, 82, 230, 85, 1.5), ring(-42, 82, 230, 85, 2.5), ring(-50, 82, 230, 85, 2.5), ring(-52, 82, 230, 85, .5)]; g = a(rows); zz = np.linspace(0, 1, n)[:, None]; P_ = ph[None]
    foldz = (5.5 * np.sin((q[:, 0] - 75)[:, None] / 13 + 1.6 * np.sin(P_ + s) + .5 * np.sin(3 * P_)) * np.exp(-((q[:, 0] - 76)[:, None] / 40) ** 2)); lie = P_ + .10 * np.sin(5 * P_ + 9 * zz) + .05 * np.sin(11 * P_ - 14 * zz); fur = (3.0 * np.abs(np.sin(17 * lie + 1.5 * np.sin(8 * zz))) ** .7 - 1.8 + 1.3 * np.sin(41 * lie + 5 * zz)) * (.65 + .55 * np.sin(26 * zz + 2.2 * np.sin(6 * P_) + 1.3 * np.sin(13 * P_)))      # shaggy pelt, combed down in tufts
    hide = 1.6 * noise(np.sin(P_) * 6, np.cos(P_) * 6 + zz * 5, 101 + (s > 0), 8) + fur; toe = -3.2 * np.exp(-((q[:, :1] - 2 - 26 * cs[None] ** 3) / 4) ** 2) * (cs > .1)
    rel = np.zeros(g.shape[:2]); rel[:n] = foldz + hide + toe
    def w(x, y, z): return mix(A, E, (108 - z) / 66) if z > 42 or y < 95 else mix(E, TO, (y - 105) / 60)
    G('Boot' + side, 'fur', g, [0, 16, 30, 42, 51, 60, 69, 80, 91, 93], np.arange(16) * 8, w, True, False, True, (cx, 40, 60), rel)
    S = 576; ph = np.arange(S) * 2 * pi / S; sn, cs = np.sin(ph), np.cos(ph); hem = 7 * np.sin(9 * ph + s) + 5 * np.sin(4 * ph + 2 * s) + 4 * noise(sn * 4, cs * 4, 111 + (s > 0)); top = 6 * np.sin(3 * ph) + 8 * cs
    def cuff(z, r, d, k): return np.c_[cx + r * sn, -3 + r * d * cs, z + (1 - k) * top + k * hem]
    prof = [(220, 44, 1.05, 0), (247, 62, 1.05, 0), (250, 76, 1.03, 0), (240, 88, 1.02, .05), (214, 97, 1.01, .3), (186, 100, 1.01, .75), (170, 100, 1.01, 1), (166, 96, 1.0, 1), (174, 88, 1.0, 1), (196, 82, 1., .6)]; g = a([cuff(*q[1:]) for q in spline([(i * 25, *k) for i, k in enumerate(prof)], 166)])
    G('MailCuff', 'mail', g, [0, 30, 72, 105, 147], np.arange(18) * 32, lambda x, y, z: {A: 1}, ref=(cx, -3, 200), relief=mailrel(np.broadcast_to(ph[None] / (2 * pi) * 17 * 38, g.shape[:2]), np.broadcast_to((np.r_[0, np.cumsum(np.linalg.norm(np.diff(g.mean(1), axis=0), axis=1) + np.abs(np.diff(np.linalg.norm(g[..., :2] - g[..., :2].mean(1, keepdims=True), axis=2).mean(1))))])[:, None], g.shape[:2]), 17.) * 1.15 * ss(165, 138, np.arange(166))[:, None])
    lv = OUT[-1][2].reshape(5, 18, 3); lv[4] = cuff(192, 66, 1.0, .6)[::32]      # the lower edge turned in to the boot: a lifted heel showed it as an open hoop
def mailrel(u, z, size):
    """fine horizontal rows of wire rings as they show on worn mail: every row leans the other way, each ring half hidden by the next. u, z in mm; size = pitch of two rows"""
    s, h = size * .56, size * .56; p = z / h; j = np.floor(p); v = (p - j - .5) * 2; way = 1 - 2 * (j % 2); o = -2.4 + 0 * p
    for k in (-1, 0, 1): d = u / s + .5 * (j % 2) + way * .50 * (1 - v * v); q = (d - np.floor(d) - .5 + k) * s; w = .155 * s * (1 + .25 * (1 - v * v)); o = np.maximum(o, 2.5 * np.sqrt(np.maximum(0, 1 - (q / (2.05 * w)) ** 2)) * (1 - .55 * np.abs(v) ** 5) - 1.2 + .5 * q / s)
    return o
# ---------------------------------------------------------------- helmet
def helmet():
    S = 160; ph = np.arange(S) * 2 * pi / S; sn, cs = np.sin(ph), np.cos(ph); w = lambda x, y, z: {H: 1}; o = a([0, 84, 1089.])
    prof = [(53, -6, 139, 145), (88, -7, 137, 143), (127, -8, 128, 134), (167, -7, 109, 116), (201, -4, 78, 87), (223, -2, 44, 55), (232, 0, 16, 20)]; q = spline([(i * 40, *k) for i, k in enumerate(prof)], 70)[:, 1:]; g = a([np.c_[rx * sn, y + ry * cs, 0 * ph + z] + o for z, y, rx, ry in q]); Z = np.linspace(0, 1, 70)[:, None]
    G('Helm', 'iron', g, [0, 14, 26, 38, 49, 60, 69], np.arange(20) * 8, w, c1=True, ref=o + [0, 0, 60], relief=2.6 * noise(sn[None] * 5 + Z * 3, cs[None] * 5 + Z * 5, 121, 9) - 1.4 * np.maximum(0, noise(sn[None] * 9 + Z * 7, cs[None] * 9 + Z * 9, 124, 9)) + 1.0 * noise(sn[None] * 12, cs[None] * 12 + Z * 14, 122, 9))
    t = [(46, 128, 134), (50, 137, 143), (52, 147, 150.5), (57, 152, 155), (66, 152.5, 155.5), (76, 152.5, 155.5), (86, 152, 155), (92, 149, 152), (95, 141, 147), (94, 134, 140)]; q = spline([(i * 25, *k) for i, k in enumerate(t)], 50)[:, 1:]; g = a([np.c_[rx * sn, -3 + ry * cs, 0 * ph + z] + o for z, rx, ry in q])
    G('Rim', 'rim', g, [0, 6, 15, 36, 45], np.arange(20) * 8, w, ref=o + [0, 0, 70], relief=.9 * noise(sn[None] * 9, cs[None] * 9 + np.linspace(0, 3, 50)[:, None], 123, 8))
    for i in np.arange(12) * pi / 6: n = a([sin(i) / 152, cos(i) / 155, .0]); dome('Boss', 'brass', o + [152.5 * sin(i), -3 + 155.5 * cos(i) + 7 * (cos(i) > .99), 71], n, 12.5, 9, w, 6)
def belt():
    for t in np.arange(1, 14) * pi / 7:                         # round studs where the first model had four-sided ones
        n = a([sin(t) / 230, cos(t) / 180, .02 / 200]); from model import waist; dome('BeltStud', 'a48b6a', a([230 * waist(610) * sin(t), 17 + 180 * cos(t) - 6 * max(0, -cos(t)) ** 2, 610 - 7 * max(0, -cos(t)) ** 12]) + un(n) * 2.5, n, 11, 7, lambda x, y, z: {B: 1} if False else mix(B, C, 24 / 235), 0)
def strands():
    """two thin side strands beside the beard and uneven free tips along its edge"""
    fib = lambda h, t: 1.5 * np.abs(np.sin(3 * t + 5 * h)) + .8 * np.sin(8 * t + 9 * h)
    for s, side in ((-1, 'R'), (1, 'L')):
        W_ = 'Whisker' + side; cord('Strand', 'hair', [(s * 95, 112, 1034), (s * 112, 164, 996), (s * 123, 236, 930), (s * 121, 256, 862), (s * 114, 254, 802), (s * (107 if s < 0 else 112), 246, 752 if s < 0 else 786)], [5, 11, 11, 9, 6.5, .6], lambda x, y, z: mix(W_, H, (z - 925) / 95), low=(7, 5), relief=fib, c0=False)
    for x, z0, z1, y0, y1, r, dx in ((-86, 900, 772, 222, 232, 15, 12), (92, 890, 758, 220, 230, 15, -14), (-62, 836, 712, 240, 246, 15, 20), (68, 840, 700, 238, 244, 14, -16), (-30, 770, 662, 250, 246, 13, 16), (34, 780, 668, 250, 248, 13, -10)):
        cord('Tip', 'hair', [(x * .94, y0 - 6, z0), (x, y0 + 4, z0 * .62 + z1 * .38), (x + dx * .3, y1 + 4, z0 * .28 + z1 * .72), (x + dx, y1 - 4, z1)], [r * .8, r, r * .62, .6], beard_w, low=(4, 5), sq=.7, relief=fib, c0=False)
def beard_w(x, y, z): return {H: 1} if z >= 985 else mix('Lock1', H, (z - 900) / 85) if z > 900 else mix('Lock2', 'Lock1', (z - 830) / 70) if z > 830 else mix('Lock3', 'Lock2', (z - 740) / 90)
def braid_w(x, y, z): z -= 922; return mix('Braid1', H, (z - 60) / 95) if z > 45 else mix('Braid1', 'Braid2', (45 - z) / 275)
def skin_w(x, y, z): top = 985 - .35 * y; return mix('B_Neck', H, (z - top + 20) / 62) if z > top - 20 else mix(C, 'B_Neck', (z - top + 90) / 70)
def braid():
    """One closed skin over three crossing strands: no gaps between them and no cut ends; the root tapers into the hair."""
    from scipy.ndimage import gaussian_filter1d
    R, S = 230, 96; zs = np.linspace(1092, 596, R); rad_ = np.zeros((R, S)); rel = np.zeros((R, S)); us = np.linspace(-.6, 15.2, 1500); f = 1 - .025 * us
    cy = lambda z: -76 - 96 * ss(0, 10, (1078 - z) / 32)
    for i in range(3):
        t = us * 1.23 + i * 2 * pi / 3; q = np.c_[np.sin(t) * 26 * f, -76 - 96 * ss(0, 10, us) + np.cos(2 * t + .45) * 12 * f, 1078 - 32 * us]; tg = np.gradient(q, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]
        for an in np.arange(120) * 2 * pi / 120:
            sd = np.array([1., 0, 0]) - tg * tg[:, :1]; sd /= np.linalg.norm(sd, axis=1)[:, None]; y = np.cross(tg, sd); p = q + (29 * f)[:, None] * np.cos(an) * sd + (24 * f)[:, None] * np.sin(an) * y
            k = np.clip(((1092 - p[:, 2]) / 496 * (R - 1)).round().astype(int), 0, R - 1); dx, dy = p[:, 0], p[:, 1] - cy(p[:, 2]); m = (np.arctan2(dx, -dy) / (2 * pi) * S).round().astype(int) % S; r = np.hypot(dx, dy); fi = 2.2 * np.abs(np.sin(5 * an + us * 2.7)) ** .8 + 1.0 * np.sin(13 * an + us * 4)
            for kk, mm, rr, ff in zip(k, m, r, fi):
                if rr > rad_[kk, mm]: rad_[kk, mm] = rr; rel[kk, mm] = ff
    for k in range(R):                                     # fill what no strand reached
        ok = rad_[k] > 4; rad_[k] = np.interp(np.arange(S), np.flatnonzero(ok), rad_[k][ok], period=S) if ok.any() else rad_[k - 1]
    rad_ = gaussian_filter1d(gaussian_filter1d(rad_, 1.2, 0), 1.2, 1, mode='wrap'); ll, lr = rad_[:, 22:27].mean(1), rad_[:, 70:75].mean(1); bg = gaussian_filter1d(rad_, 14, 0); rad_ = rad_ + .9 * (rad_ - bg) * ss(1070, 1030, zs)[:, None]; u = np.arange(S) * 2 * pi / S; root = .30 + .70 * ss(1092, 1046, zs); tip = .55 + .45 * ss(596, 622, zs); thin = np.interp(zs, [596, 625, 765, 930, 1000, 1060], [.92, .84, .70, .68, .80, 1.]); rr = rad_ * (root * tip * thin)[:, None]      # thin: 28 to 32 px behind the shoulders and 24 to 28 px at the belt in the sprite
    g = np.stack([rr * np.sin(u), cy(zs)[:, None] - rr * np.cos(u) + 26 * ss(1056, 1092, zs)[:, None], np.repeat(zs[:, None], S, 1)], 2); g[..., 1] = np.minimum(g[..., 1], (cy(zs) + 24)[:, None] + 26 * ss(1056, 1092, zs)[:, None])
    from scipy.signal import argrelmax
    lo = np.unique(np.r_[0, 12, [k for q in (ll, lr) for k in argrelmax(gaussian_filter1d(q, 4))[0] if 18 < k < R - 9], R - 1]); lo = lo[np.r_[True, np.diff(lo) > 5]]      # one row on every lobe, left and right in turn
    G('Plait', 'hair', g, lo, np.array([0, 9, 19, 30, 48, 66, 77, 87]), braid_w, True, True, True, None, rel)
EAR = (40., 1128., 6.)      # where the hair stood out of the left ear (y, z) and how far it goes in
NEW = dict(BeltStud=0, Face=0, Nose=0, Nostril=0, Eye=0, Iris=0, Pupil=0, Spark=0, Lid=0, Cheek=0, Brow=0, Moustache=0, Temple=0, Mouth=0, Lip=0, Hair=0, Beard=0, Helm=0, Rim=0, Boss=0, Plait=0, Neck=0, Yoke=0, Bark=0, Spike=0, Sleeve=0, BicepsR=0, BicepsL=0, BracerR=0, BracerL=0, RimR=0, RimL=0, StudR=0, StudL=0, LegR=0, LegL=0, ShaftR=0, ShaftL=0, MailCuff=0, BootR=0, BootL=0, PalmR=0, PalmL=0)      # pieces of the first model that these replace
HAND = (1., 1., 1.)      # palm to back, heel to knuckles, across the knuckles; the frozen size, see handsize.py
def grow(p, s):
    """the hand in the frame of the grip, larger than flesh.py made it: what touches the wood (20.6 mm) stays on it, the wrist joint stays where it is, so the heel of the hand moves up into the cuff"""
    q = a(p, float) * [-s, 1, 1]; x, y, z = np.moveaxis(q, -1, 0); b = ss(-100, -42, y); k = 1 - np.exp(-np.maximum(np.hypot(x, y) - 20.6, 0) / 13); u = [1 + (h - 1) * b for h in HAND]
    return np.stack([x * (1 + (u[0] - 1) * k), y * (1 + (u[1] - 1) * k), -10 + (z + 10) * u[2]], -1) * [-s, 1, 1]
def finger_joints(s, i, grip): J = json.loads((D / 'flesh_joints.json').read_text())['joints']; return [grip + grow(a([-s * 1., 1, 1]) * J[f'{i}{j}'][0], s) for j in range(3)]
@lru_cache(None)
def parts():
    OUT.clear(); d = dict(np.load(D / 'head_parts.npz')); e = np.load(D / 'flesh.npz')
    for k in ('Beard|v', 'Beard|hv'): b = d[k].astype(float); m = ss(40, 12, abs(b[:, 0])) * ss(960, 982, b[:, 2]) * (b[:, 1] > 187); b[:, 1] += 6 * m; b[:, 2] += 5 * m * ss(985, 994, b[:, 2]); d[k] = b      # the chin stays behind the beard
    for k in ('Brow.L|v', 'Brow.R|v'): b = d[k].astype(float).reshape(6, 5, 3); b[:, 2:4, 1] = np.minimum(b[:, 2:4, 1], b[:, [0, 1, 4], 1].min(1)[:, None] - 5); d[k] = b.reshape(-1, 3)      # back edges behind the front again (thinning had crossed them)
    b = d['Beard|v'].astype(float); b[[27 * r + c for r in range(2, 11) for c in (19, 20, 24, 25)], 0] *= .85; b[[27 * r + c for r in range(3, 11) for c in (0, 18)], 0] *= 1.05; b[[27 * r + 26 for r in range(2, 11)], 0] *= .93; d['Beard|v'] = b      # its inner layer inside the outer one beside the neck
    for k in ('Brow.L|v', 'Brow.R|v'): b = d[k].reshape(6, 5, 3); b[1:5, [0, 1, 4], 1] += 2.6; d[k] = b.reshape(-1, 3)
    # the edge of the lower lip meets the upper one: 1.5 mm up (it left a slit one could see through)
    v, f = d['Skin|v'].astype(float), d['Skin|f']; E_ = {(int(t[i]), int(t[(i + 1) % 3])): int(t[(i + 2) % 3]) for t in f for i in range(3)}; lip = [p for (p, q), t in E_.items() if (q, p) not in E_ and abs(v[p, 0]) < 36.5 and 1014 < v[p, 2] < 1020 and v[p, 1] > 186 and v[t, 2] < v[p, 2] - 1.]; assert len(lip) == 11, len(lip); v[lip, 2] += 1.5; d['Skin|v'] = v
    # hair grows out under the lower lip: the smooth step of the first rows becomes one slope, the strands below run up to its root
    b = d['Beard|hv'].astype(float); U = 209; fr = b[:170 * 2 * U].reshape(170, 2 * U, 3); q = fr[:, :U].copy(); T = 34; m = ss(62, 34, np.abs(q[T, :, 0])); strand = q[T, :, 1] - np.convolve(np.pad(q[T, :, 1], 12, 'edge'), np.ones(25) / 25, 'valid')
    for r in range(T): k_ = r / T; flat = q[0] * (1 - k_) + q[T] * k_; flat[:, 1] += 5 * sin(pi * k_) + strand * (ss(0, .25, k_) - k_); fr[r, :U] = q[r] * (1 - m[:, None]) + flat * m[:, None]
    fr[0, :U, 2] += m * 2.2 * noise(np.arange(U) * .5, 0 * np.arange(U), 5, 8); d['Beard|hv'] = b
    lo = d['Beard|v'].astype(float); top = fr[:60, :U].reshape(-1, 3)
    for i in range(27, 27 * 4):
        if abs(lo[i, 0]) < 66 and lo[i, 1] > 186 and lo[i, 2] > 930 and i % 27 < 19: n_ = ((top[:, [0, 2]] - lo[i, [0, 2]]) ** 2).sum(1); lo[i, 1] = max(lo[i, 1], top[n_.argsort()[:9], 1].mean())
    d['Beard|v'] = lo
    for k in ('HairCap|v', 'HairCap|hv'): b = d[k].astype(float); m = np.exp(-(np.hypot(b[:, 1] - EAR[0], b[:, 2] - EAR[1]) / 26) ** 2) * (np.abs(b[:, 0]) > 80); b[:, 0] -= np.sign(b[:, 0]) * EAR[2] * m; d[k] = b      # behind the fold of the ear, not through it
    f = d['Beard|f']; ed = {(int(t[i]), int(t[(i + 1) % 3])) for t in f for i in range(3)}; nx = {q: p for p, q in ed if (q, p) not in ed}; lp = [next(iter(nx))]
    while nx[lp[-1]] != lp[0]: lp.append(nx[lp[-1]])
    d['Beard|f'] = np.vstack([f, [(lp[-j - 1], lp[j], lp[j + 1]) for j in range(len(lp) // 2 - 1)] + [(lp[-j - 1], lp[j + 1], lp[-j - 2]) for j in range(len(lp) // 2 - 1)]])      # the open hem closed
    for n in ('Skin', 'Brow.L', 'Brow.R', 'Moustache.L', 'Moustache.R', 'Beard', 'HairCap'):
        w = dict(Skin=skin_w, HairCap=lambda x, y, z: mix('Braid1', H, (z - 990) / 45)).get(n, (lambda x, y, z: {H: 1}) if n[0] == 'B' and n[1] == 'r' else beard_w); raw(n.replace('.', ''), 'skin' if n == 'Skin' else 'hair', d[n + '|v'], d[n + '|f'], [w(*p) for p in d[n + '|v']], d[n + '|hv'], d[n + '|hf'])
    for side in 'LR':
        for m, (n, c) in enumerate((('Eye', 'eye'), ('Iris', 'iris'), ('Pupil', 'pupil'))):
            q = []
            for h in ('', 'h'): v, f, mm = (d[f'Eye.{side}|{h}{x}'] for x in 'vfm'); f = f[mm == m]; u, i = np.unique(f, return_inverse=True); q += [v[u], i.reshape(-1, 3)]
            raw(n, c, q[0], q[1], [{H: 1}] * len(q[0]), q[2], q[3])
    for s, side in ((-1, 'R'), (1, 'L')):
        k = 'B_' + side + '_'; aw = arm_w(side); lw = lambda x, y, z: mix(k + 'Thigh', k + 'Calf', (314 - z) / 80) if z < 342 else mix(k + 'Thigh', B, (z - 339) / 216)
        for n, w, cx, cy, z0, z1, q in (('Arm', aw, s * 237., 35., 816, 880, .40), ('Leg', lw, s * 113., 0., 496, 566, .36)):
            full = lambda v: (lambda k, c: np.c_[c + (v[:, :2] - c) * k[:, None] * np.c_[np.ones(len(v)), np.interp(v[:, 2], *(([625, 655, 692, 730, 768, 807, 850, 890], [1, 1.13, 1.32, 1.18, .98, .88, .92, 1]) if n == 'Arm' else ([330, 370, 430, 480], [1, .95, .95, 1])))], v[:, 2]])(np.interp(v[:, 2], *(([600, 640, 690, 740, 800, 850], [1, 1.06, 1.15, 1.17, 1.09, 1]) if n == 'Arm' else ([205, 240, 270, 300, 345, 390, 445], [1, 1.10, 1.27, 1.32, 1.28, 1.13, 1]))), a([s * 240., 40]) if n == 'Arm' else a([s * 120., 5]))      # as thick as in the sprite at elbow and knee
            if n == 'Arm': full = (lambda g: lambda v: (lambda q: np.c_[q[:, 0], 40 + (q[:, 1] - 40) * (1 + .13 * ss(668, 716, v[:, 2]) * ss(846, 812, v[:, 2])), q[:, 2]])(g(v)))(full)      # 80 px deep in profile, not 70
            else:
                def full(v, g=full):      # the knee fills the top of the boot: 84 px across above the cuff, the first one 60
                    q = g(v); d = q[:, :2] - [cx, 0]; r = np.hypot(*d.T) + 1e-9; t = np.interp(v[:, 2], [170, 215, 245, 262, 285, 315, 345, 372], [60, 64, 71, 78, 84, 86, 84, 0]); k = np.where(r < t, .82 * (t - r), 0); return np.c_[q[:, :2] + d / r[:, None] * k[:, None], q[:, 2]]
            slim = lambda v: np.c_[(lambda k: a([cx, cy]) + (v[:, :2] - [cx, cy]) * (1 - q * k)[:, None])(ss(z0, z1, v[:, 2]) + (1.0 * ss(850, 895, v[:, 2]) if n == 'Arm' else 0)), v[:, 2] - (34 * ss(z0, z1, v[:, 2]) if n == 'Arm' else 0)]      # the hidden ends stay inside plate and belt
            v = e[f'{n}{side}|v'].astype(float); raw(n + side, 'skin', slim(full(v)), e[f'{n}{side}|f'], [w(*p) for p in v], slim(full(e[f'{n}{side}|hv'].astype(float))), e[f'{n}{side}|hf'])
        g = a([s * 189., 133, 488]); v = e[f'Palm{side}|v']; nm = [str(x)[:-2] for x in e[f'Palm{side}|g']]; ws = []
        for p, q in zip(v, e[f'Palm{side}|w']):
            fi, r = {}, 0.
            for x, n in zip(q, nm):
                if n.startswith('finger') and x > .01: i, j = int(n[6]) - 1, int(n[8]) - 1; fi[k + f'Finger{i}{j}'] = fi.get(k + f'Finger{i}{j}', 0) + float(x)
                else: r += float(x)
            t = float(ss(-62, -112, p[1])); hold = float(ss(-58, 18, p[1])) if s < 0 else 0; fi[k + 'Wrist'] = r * t; fi[k + 'Hand'] = r * (1 - t) * (1 - hold)
            if s < 0: fi[k + 'Grip'] = r * (1 - t) * hold
            fi = dict(sorted(((n, x) for n, x in fi.items() if x > .02), key=lambda t: -t[1])[:4]); z = sum(fi.values()); ws.append({n: x / z for n, x in fi.items()})
        raw('Palm' + side, 'skin', grow(v, s) + g, e[f'Palm{side}|f'], ws, grow(e[f'Palm{side}|hv'], s) + g, e[f'Palm{side}|hf'])
        plates(s, side); sleeve(s, side); bracer(s, side); boots(s, side)
    yoke(); helmet(); strands(); braid(); belt()
    for s, side in ((-1, 'R'), (1, 'L')): cap(s, side)
    nostrils()      # last, so that all other triangles keep their numbers
    for i, (n, c, v, f, w, hv, hf) in enumerate(OUT): u, g = np.unique(f, return_inverse=True); OUT[i] = (n, c, v[u], g.reshape(-1, 3), [w[j] for j in u], hv, hf)      # drop points no triangle uses
    return list(OUT)
if __name__ == '__main__':
    from collections import Counter
    c = Counter(); h = Counter()
    for n, _, v, f, w, hv, hf in parts(): c[n] += len(f); h[n] += len(hf); assert abs(sum(sum(q.values()) for q in w) - len(v)) < 1e-6 and max(map(len, w)) <= 4, n
    print(sum(c.values()), dict(c)); print('detailed', sum(h.values()))
