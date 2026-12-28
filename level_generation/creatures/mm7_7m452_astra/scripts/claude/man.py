"""Step 3: the body gets the closed hands of hand.py (both sides), the joints of its fingers, goblin ears, the hard face of the sprite and drawn muscles. -> work/claude/man.npz, fingers.npz, handR.npz"""
from geo import *
import skel
d = np.load(P / 'work/claude/base.npz'); v, F, W, G = d['v'].astype(float), d['f'], d['W'].astype(float), d['G']; h = np.load(P / 'work/claude/handshape.npz'); f3 = P / 'work/claude/fingers.npz'; f3.exists() and f3.unlink(); B = skel.rest(); IX = skel.IX; MX = np.array([-1., 1, 1]); T = math.radians(6); TL = np.array([[math.cos(T), -math.sin(T), 0], [math.sin(T), math.cos(T), 0], [0, 0, 1]])
from scipy.spatial import cKDTree
mir = cKDTree(v).query(v * MX)[1]; Hr = {}; fing = {}
H = h['H']; w0 = B[IX['B_L_Hand']]; left = h['hand']; nv = v.copy(); idx = np.flatnonzero(left); nv[idx] = w0 + (h['v'][idx] @ TL) @ H.T; nv[mir[idx]] = nv[idx] * MX; RL = H @ TL.T; Hr['L'] = RL; Hr['R'] = np.stack([RL[:, 0] * MX, RL[:, 1] * MX, np.cross(RL[:, 0] * MX, RL[:, 1] * MX)], 1)
print('hand frame det', np.linalg.det(RL).round(3), np.linalg.det(Hr['R']).round(3), 'mirror error mm', (np.linalg.norm(v[mir] - v * MX, axis=1).max() * 1e3).round(2))
for i in range(5):
    for j in (1, 2, 3): q = w0 + RL @ h[f'p{i}{j}']; fing[f'B_L_Finger{i}{j}'] = q; fing[f'B_R_Finger{i}{j}'] = q * MX
fing['B_R_FingerBase'] = B[IX['B_R_Hand']]; np.savez(f3, **fing); np.savez(P / 'work/claude/handR.npz', **Hr); v = nv
# ---- head -------------------------------------------------------------------------------------------------------------------------------------
def bump(c, r, dv, sym=True, on=None):
    """moves what lies near c (metres, his left) by dv, falling off over the radii r; both sides alike"""
    global v
    for k in ((1, -1) if sym else (1,)):
        m = np.array([k, 1, 1]); q = ((v - np.array(c) * m) / np.array(r)); a = np.exp(-(q * q).sum(1) * 1.5); a = a if on is None else a * on; v = v + a[:, None] * np.array(dv) * m
hw = W[:, [IX['B_Head']]].sum(1); ear = G[:, 1].astype(float)
import json
FJ = json.loads((D / 'face.json').read_text())
for q in FJ['head']: bump(q['c'], q['r'], q['d'], q.get('sym', True), hw)
for q in FJ['body']: bump(q['c'], q['r'], q['d'], q.get('sym', True))
e = np.flatnonzero((ear > .05) & (v[:, 0] > 0)); c0 = v[e].mean(0); zt, zb = v[e, 2].max(), v[e, 2].min(); print('ear', c0.round(3), 'z', zb.round(3), zt.round(3), 'x', v[e, 0].min().round(3), v[e, 0].max().round(3), 'y', v[e, 1].min().round(3), v[e, 1].max().round(3))
for k in (1, -1):
    m = np.array([k, 1, 1]); q = v * m; a = ear * (q[:, 0] > 0); u = np.clip((q[:, 2] - zb) / (zt - zb), 0, 1); up = u ** 1.6
    q2 = q.copy(); q2[:, 2] += a * (up * .037 + (q[:, 2] - c0[2]) * .12); q2[:, 1] += a * (up * .010 - (q[:, 1] - c0[1]) * .55 * u ** 2.2); q2[:, 0] += a * (up * .005 + .001); v = q2 * m
eb = np.clip(4 * ear * (1 - ear), 0, 1) ** .5 * (np.abs(v[:, 0]) > .05); v = smooth(v, edges(F), 10, .5, eb)      # the root of the stretched ear without a fold
# ---- muscles ------------------------------------------------------------------------------------------------------------------------------------
# Drawn on limb coordinates: t from joint to joint, a round the bone (0 = side of the biceps, 90 = outside, 180 = back). Heights in mm; the mean of each ring goes back out, so the limb keeps its girth.
def dang(a, b): return (a - b + 180) % 360 - 180
def lens(t, t0, t1, p=1.): u = np.clip((t - t0) / (t1 - t0), 0, 1); return np.sin(np.pi * u) ** p
pil = lambda x, w: np.clip(1 - (x / w) ** 2, 0, 1) ** .75                                       # a muscle is a round bundle with a crease at its border, not a soft wave
def upper(t, a):
    wd = np.interp(t, [-.35, -.1, .15, .35, .52, .56], [150, 125, 92, 58, 16, 4]); d = np.abs(dang(a, 92)); de = 8.5 * np.clip(1 - (d / wd) ** 2.6, 0, 1) ** .7 * ss(.57, .40, t) * ss(-.40, -.05, t); de -= 7.5 * np.exp(-((d - wd - 5) / 11) ** 2) * ss(.62, .45, t) * ss(-.05, .12, t); de -= 1.3 * (np.exp(-(dang(a, 52) / 7) ** 2) + np.exp(-(dang(a, 135) / 7) ** 2)) * lens(t, -.1, .36)
    bi = 9.5 * pil(dang(a, 2), 50) * lens(t, .24, .99, .75); br = 4.0 * pil(dang(a, 62), 22) * lens(t, .50, 1.0); la = 8.0 * pil(dang(a, 138), 36) * lens(t, .14, .80, .8); lo = 7.0 * pil(dang(a, 207), 38) * lens(t, .10, .86, .8); te = -2.4 * np.exp(-(dang(a, 172) / 13) ** 2) * lens(t, .52, 1.0); gr = -6.0 * np.exp(-(dang(a, 88) / 10) ** 2) * lens(t, .45, .95) - 6.0 * np.exp(-(dang(a, -72) / 11) ** 2) * lens(t, .15, .95)
    return np.maximum.reduce([de, bi, br, la, lo, np.where(de < 0, de, -9)]) + te + gr - 6.5 * np.exp(-(dang(a, 96) / 34) ** 2 - ((t - .60) / .085) ** 2) - 2.7 * np.cos(np.radians(a)) ** 2 * ss(.20, .45, t) * ss(1.02, .9, t)      # the dip in the outline where the deltoid ends; front and back drawn in, or the arm gets deeper than the bitmap's side view
def fore(t, a):
    bra = 8.5 * pil(dang(a, 48), 34) * lens(t, -.22, .66, .8); ex = 7.0 * pil(dang(a, 122), 38) * lens(t, .00, .74, .8); fl = 8.0 * pil(dang(a, -48), 46) * lens(t, -.04, .74, .8); fu = 4.5 * pil(dang(a, 232), 34) * lens(t, .02, .80); gr = -2.6 * np.exp(-(dang(a, 84) / 8) ** 2) * lens(t, .04, .72) - 2.4 * np.exp(-(dang(a, 2) / 9) ** 2) * lens(t, .05, .85) - 2.2 * np.exp(-(dang(a, 178) / 10) ** 2) * lens(t, .05, .8)
    ol = 5.5 * np.exp(-(dang(a, 176) / 26) ** 2 - ((t + .02) / .075) ** 2); return np.maximum.reduce([bra, ex, fl, fu]) + gr + ol
arm_ = lambda s: W[:, [i for n_, i in IX.items() if n_.startswith(f'B_{s}_') and any(q in n_ for q in ('Clavicle', 'UpperArm', 'Forearm'))]].sum(1)
def on_limb(p, S, E, H, f0):
    u = un(E - S); f_ = un(f0 - u * (f0 @ u)); l_ = np.cross(u, f_) ; q_ = p - S; t = q_ @ u / np.linalg.norm(E - S); return t, f_, l_, np.degrees(np.arctan2(q_ @ l_, q_ @ f_)), np.linalg.norm(q_ - np.outer(q_ @ u, u), axis=1)
from scipy.ndimage import gaussian_filter1d as g1
for s, k in (('L', 1), ('R', -1)):
    S, E, H_ = (B[IX[f'B_{s}_{b}']] for b in ('UpperArm', 'Forearm', 'Hand')); m = np.array([k, 1, 1]); q = v * m; S, E, H_ = S * m, E * m, H_ * m; w_ = arm_(s); nr = vnorm(q, tri(F) if k > 0 else tri(F)[:, ::-1]); side = q[:, 0] > .08
    for A0, A1, fn, rng_, lim in ((S, E, lambda t, a: 1.85 * upper(t, a), (-.45, 1.06), .13), (E, H_, lambda t, a: 1.55 * fore(t, a), (-.28, .95), .09)):
        t, f_, l_, a, r = on_limb(q, A0, A1, H_, np.array([-.25, -1., -.15])); l_out = np.sign(l_[0] + l_[2]); a = a * l_out; on = side & (t > rng_[0]) & (t < rng_[1]) & (r < lim); e_ = ss(rng_[0], rng_[0] + .12, t) * ss(rng_[1], rng_[1] - .12, t) * np.clip(w_ * 1.3, 0, 1) * on
        tt = np.linspace(-.5, 1.1, 81)[:, None]; aa = np.arange(0, 360, 5.)[None]; me = fn(tt + 0 * aa, aa + 0 * tt).mean(1); hgt = fn(t, a) - .72 * np.interp(t, tt[:, 0], me); q = q + nr * (1e-3 * hgt * e_)[:, None]
    v = np.where(side[:, None], q * m, v)
for s, k in (('L', 1), ('R', -1)):      # the round of the shoulder slopes down to the arm under the wool, it does not stand out square (front bitmap)
    S, E = B[IX[f'B_{s}_UpperArm']], B[IX[f'B_{s}_Forearm']]; u_ = un(E - S); t = (v - S) @ u_ / np.linalg.norm(E - S); x = v[:, 0] * k; o_ = np.clip(x - .212, 0, None); v[:, 0] -= k * o_ * .34 * ss(.46, .02, t) * (arm_(s) > .2)
v = smooth(v, edges(F), 3, .45, np.clip(arm_('L') + arm_('R'), 0, 1))
def ridge(P_, r, h, sym=True):
    """a strand of h mm along a line laid on the skin: collar bones, neck muscles, hollows (h < 0)"""
    global v
    nr = vnorm(v, tri(F)); T_ = cKDTree(v); P_ = np.array(P_, float); on = W[:, [i for n_, i in IX.items() if any(q_ in n_ for q_ in ('Spine', 'Neck', 'Head', 'Clavicle'))]].sum(1); L_ = np.vstack([np.linspace(P_[i], P_[i + 1], 24) for i in range(len(P_) - 1)]); dv = np.zeros(len(v))
    for k in ((1, -1) if sym else (1,)): l = v[T_.query(L_ * [k, 1, 1])[1]]; l = g1(l, 2, axis=0, mode='nearest'); dd, ii = cKDTree(l).query(v); u_ = ii / (len(l) - 1); dv += np.exp(-(dd / r) ** 2) * (np.sin(np.pi * np.clip(u_ * .9 + .05, 0, 1)) ** .5)
    v = v + nr * (1e-3 * h * np.clip(dv, 0, 1) * on)[:, None]
# the deep upper back of the bitmap's side view: shoulder blades and the great back muscles stand 2.6 cm further out than on the base body
tor_ = W[:, [i for n_, i in IX.items() if any(q_ in n_ for q_ in ('Spine', 'Clavicle'))]].sum(1); v[:, 1] += .026 * ss(1.10, 1.27, v[:, 2]) * ss(1.475, 1.40, v[:, 2]) * ss(-.01, .055, v[:, 1]) * np.clip(tor_, 0, 1) * ss(.21, .15, np.abs(v[:, 0]))
# the slope from neck to shoulder (native 0 and 4): the skin is pushed out to the surface of a round bundle laid under it, then smoothed into neck and shoulder
trap = FJ['trapezius']; A_, B_, R_ = np.array(trap['from']), np.array(trap['to']), trap['r']; near_ = np.zeros(len(v))
for k in (1, -1):
    q = v * [k, 1, 1]; S3 = np.array([1, trap['flat'], 1]); u = np.clip((q - A_) @ (B_ - A_) / ((B_ - A_) @ (B_ - A_)), -.1, 1.05); c_ = A_ + u[:, None] * (B_ - A_); dv_ = (q - c_) * S3; d_ = np.linalg.norm(dv_, axis=1); on = (d_ < R_) & (q[:, 2] > c_[:, 2] + .012) & (q[:, 0] > .02); r_ = R_ * np.interp(u, [-.1, .1, .85, 1.05], [.80, 1, 1, .80]); mv = np.where(on & (d_ < r_), r_ - d_, 0); v = v + mv[:, None] * un(dv_) / S3 * [k, 1, 1]; near_ = np.maximum(near_, np.clip(1.5 - np.linalg.norm(v * [k, 1, 1] - c_, axis=1) / (R_ * 1.25), 0, 1) ** .5 * (np.linalg.norm(v * [k, 1, 1] - c_, axis=1) < R_ * 1.8))
v = smooth(v, edges(F), 14, .5, near_ * (v[:, 2] > 1.38) * (hw < .9))
# ears: 3 to 4 mm of flesh, a turned rim and a shell, not a blade
nr = vnorm(v, tri(F)); e2 = np.clip((ear - .25) / .5, 0, 1); outw = np.clip(nr @ np.array([0, -.55, 0]) + np.abs(nr[:, 0]) * np.sign(nr[:, 0] * v[:, 0]) * .8, 0, 1); v = v + nr * (.0019 * e2)[:, None]
for k in (1, -1):
    i = np.flatnonzero((ear > .5) & (v[:, 0] * k > 0)); q = v[i]; zc, h_ = (q[:, 2].max() + q[:, 2].min()) / 2, np.ptp(q[:, 2]) / 2; yc_ = np.interp(q[:, 2], np.linspace(q[:, 2].min(), q[:, 2].max(), 12), g1([np.mean(q[np.abs(q[:, 2] - z) < h_ * .16, 1]) for z in np.linspace(q[:, 2].min(), q[:, 2].max(), 12)], 1.)); wd = np.interp(q[:, 2], np.linspace(q[:, 2].min(), q[:, 2].max(), 12), g1([np.ptp(q[np.abs(q[:, 2] - z) < h_ * .16, 1]) / 2 for z in np.linspace(q[:, 2].min(), q[:, 2].max(), 12)], 1.)); rr = np.hypot((q[:, 1] - yc_) / (wd + 1e-4), (q[:, 2] - zc + .003) / h_); f_ = outw[i] > .25
    v[i] -= nr[i] * (np.where(f_, .0042 * ss(.78, .45, rr) - .0012 * np.exp(-((rr - .92) / .13) ** 2), 0))[:, None]
for r_ in FJ['ridges']: ridge(r_['p'], r_['r'], r_['h'], r_.get('sym', True))
from mouth import shut
F = shut(v, F)
np.savez_compressed(P / 'work/claude/man.npz', v=v, f=F, W=W, G=G, eye=d['eye'])
if __name__ == '__main__':
    t = tri(F); c = np.full((len(t), 3), .55); z = v[:, 2]; i = hw > .5; print('head width', np.ptp(v[i & (ear < .02) & (z > 1.62), 0]).round(3), 'depth', np.ptp(v[i & (z > 1.60), 1]).round(3), 'crown', z.max().round(3), 'eye', d['eye'])
    sheet([view(v, t, c, az, el, (0, -.045, 1.60), .36, 900, wh=.8, persp=1.3) for az, el in ((0, 0), (-45, 0), (-90, 0), (-135, 0), (180, 0), (-30, 25))], 3, P / 'work/tmp/headg.png')
    sheet([view(v, t, c, az, 0, (0, 0, .87), 1.8, 900, wh=.7) for az in (0, -45, -90, 180)], 4, P / 'work/tmp/man.png')
