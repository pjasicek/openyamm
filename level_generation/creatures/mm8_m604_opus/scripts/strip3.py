"""Front and rear strip after panel 1 (K4, K5, K6) in Walk2, Jog, Sprint, Attack, Hit, Fidget: ropes in the plane of the stride against the outline of legs, knee guards (hull with spikes) and heels, so the strip stays broad and cannot turn edge on.
One rope clear of both legs, three clear of their own third; the strip is their mean. The outline of the next two frames counts already, that of the last one still. strip3.py <clip> <F|B> -> work/tmp/sim_<clip>_Loin<F|B>.npz. GAPS, OWN, DA, WI, WD, KB"""
import os, sys
from anim import *
from PIL import Image, ImageDraw
from scipy.ndimage import binary_closing, binary_fill_holes, distance_transform_edt, map_coordinates
from scipy.spatial import ConvexHull
from scipy.interpolate import CubicSpline
E_ = lambda k, d: float(os.environ.get(k, d)); name, q_ = sys.argv[1], sys.argv[2]; part = 'Loin' + q_; sg = -1. if q_ == 'F' else 1.; d = dict(np.load(P / 'work/clips.npz')); MV = np.flatnonzero(BASE == part); R, p = d[name + '|R'], d[name + '|p']; n = len(R); loop = name in ('Standing', 'Walk2', 'Jog', 'Sprint'); S = r.skin(R, p); R0, p0 = d['Standing|R'][0], d['Standing|p'][0]
def frame(R, p):      # upright frame that turns with the hips: origin at the pelvis joint
    x = (R @ R0[0].T)[..., :, 0].copy(); x[..., 2] = 0; x = unit(x); z = np.zeros_like(x); z[..., 2] = 1; return np.stack([x, np.cross(z, x), z], -1), p
A, o = frame(R[:, 0], p[:, 0]); A0, o0 = frame(R0[0], p0[0]); X0 = (r.skin(R0[None], p0[None])[0][MV] - o0) @ A0; loc = np.einsum('fba,fvb->fva', A, S - o[:, None])
fc = lambda *b: F[np.isin(BASE[F[:, 0]], b)]; low = fc('Skin'); low = low[(r.V[low][:, :, 2].max(1) < 1.25) & (r.W[low][:, :, [i for i, x in enumerate(NM) if 'Hand' in x or 'Finger' in x or 'Forearm' in x or 'Thumb' in x]].sum(2).max(1) < .2)]; hulls = []
for s in 'LR':
    s1 = 1 if s == 'L' else -1; hulls += [np.flatnonzero((BASE == 'Knee') & (np.sign(r.V[:, 0]) == s1)), np.flatnonzero(((BASE == 'Skin') & (r.W[:, ix[f'B_{s}_Foot']] > .5)) | ((BASE == 'AnkleRing') & (np.sign(r.V[:, 0]) == s1)))]
G, X1, Z1 = .004, -.95, -1.25; NX, NZ = int(1.9 / G), int(1.6 / G)
def outline(f, lo, hi):      # signed distance to what lies between two planes across, seen from the side
    im = Image.new('L', (NX, NZ), 0); dr = ImageDraw.Draw(im)
    def poly(T):
        T = np.asarray(T)
        for t in T[(T[:, :, 0].max(1) > lo) & (T[:, :, 0].min(1) < hi)]:
            for side, lim in ((1, lo), (-1, hi)):      # cut at the plane
                out = []
                for a, b in zip(t, np.roll(t, -1, 0)):
                    da, db = side * (a[0] - lim), side * (b[0] - lim)
                    if da >= 0: out.append(a)
                    if da * db < 0: out.append(a + (b - a) * da / (da - db))
                t = np.array(out)
                if len(t) < 3: break
            if len(t) >= 3: dr.polygon([((y - X1) / G, (z - Z1) / G) for _, y, z in t], fill=1, outline=1)
    poly(loc[f][low]); [poly(loc[f][h][ConvexHull(loc[f][h]).simplices]) for h in hulls]; im = np.array(im) > 0; m = binary_fill_holes(im); return (distance_transform_edt(~m) - distance_transform_edt(m)) * G
W2 = E_('W2', .06); cols = [(-W2, W2), (-W2, -W2 / 3), (-W2 / 2, W2 / 2), (W2 / 3, W2)]; raw = np.stack([[outline(f, *c) for c in cols] for f in range(n)]).astype(np.float32)      # f, c, z, y
f_ = np.arange(n); wr = (lambda k: np.where(k >= n - 1, k - (n - 1), np.where(k < 0, k + n - 1, k))) if loop else (lambda k: np.clip(k, 0, n - 1)); SDF = np.minimum.reduce([raw, raw[wr(f_ + 1)] + .02, raw[wr(f_ + 2)] + .05, raw[wr(f_ - 1)] + .02])
def sdf(f, a, c, q):      # value and direction at (y, z) points
    g = [(q[:, 1] - Z1) / G, (q[:, 0] - X1) / G]; f2 = min(f + 1, n - 1); V = lambda g: map_coordinates(SDF[f, c], g, order=1, mode='nearest') * (1 - a) + map_coordinates(SDF[f2, c], g, order=1, mode='nearest') * a; v = V(g); e = 1.5; dy = V([g[0], g[1] + e]) - V([g[0], g[1] - e]); dz = V([g[0] + e, g[1]]) - V([g[0] - e, g[1]]); w = np.stack([dy, dz], 1); return v, w / np.maximum(np.linalg.norm(w, axis=1), 1e-6)[:, None]
# centre line at rest
zt, zb = X0[:, 2].max(), X0[:, 2].min(); lv = np.unique(np.round(X0[:, 2], 2))[::-1]; yc = np.array([np.median(X0[np.abs(X0[:, 2] - z) < .02, 1]) for z in lv]); K = 15; zz = np.linspace(zt, zb, K); yy = gaussian_filter1d(np.interp(-zz, -lv, yc), 1); q0 = np.stack([yy, zz], 1); L = np.linalg.norm(np.diff(q0, axis=0), axis=1); arc = np.r_[0, np.cumsum(L)]; pin = int(np.sum(zz > zt - .075)); Q = R[:, 0] @ R0[0].T
def top(f, a):      # the pinned upper end with the hips
    g = min(f + 1, n - 1); y = []
    for k in (f, g): y.append((np.einsum('ab,sb->sa', A[k].T @ Q[k] @ A0, np.c_[np.zeros(K), q0]))[:, 1:])
    return y[0] * (1 - a) + y[1] * a
sp_ = dict(Walk2=1.3, Jog=3.2, Sprint=4.4051 / .6).get(name, 0) * E_('WI', .5); SUB = 20; H = 1 / 30 / SUB; DA, WD, KB, GAPS = E_('DA', 5), E_('WD', 5), E_('KB', .15), E_('GAPS', .014); turn = [Q[f] for f in range(n)]
gap_rest = None
def rope(c):
    order = [*range(n - 1)] * 3 + [*range(n)] if loop else list(range(n)); x = top(order[0], 0); v = np.zeros((K, 2)); out = [x.copy()]; want = np.minimum(np.full(K, GAPS), np.maximum(sdf(0, 0, c, x)[0], .004) if name not in ('Walk2', 'Jog', 'Sprint') else 9); want[:pin + 1] = 0; oy = np.einsum('fab,fa->fb', A[:-1], np.diff(o, axis=0))[:, 1:] / SUB; first = True
    for fa, fb in zip(order[:-1], order[1:]):
        if fb < fa: fa, fb = n - 2, n - 1
        for k in range(SUB):
            a = (k + 1) / SUB; tp = top(fa, a); xp = x - oy[fa]; t = np.gradient(xp, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; N = np.stack([-t[:, 1], t[:, 0]], 1); air = np.array([sp_, 0]) - v; v = (v + H * (np.array([0, -9.81]) + WD * (air * N).sum(1)[:, None] * N)) * math.exp(-DA * H); x = xp + H * v; x[:pin] = tp[:pin]
            for it in range(14):
                for i in range(pin - 1, K - 1): dl = x[i + 1] - x[i]; l = np.linalg.norm(dl); e = (l - L[i]) / l * dl; (x.__setitem__(i + 1, x[i + 1] - e) if i < pin else (x.__setitem__(i, x[i] + .35 * e), x.__setitem__(i + 1, x[i + 1] - .65 * e)))
                for i in range(pin - 1, K - 2): m = KB * (x[i] + x[i + 2] - 2 * x[i + 1]) / 4; x[i + 1] += 2 * m; x[i + 2] -= m; x[i] -= m * (i >= pin)
                x[:pin] = tp[:pin]; s, g = sdf(fa, a, c, x); push = np.clip(want - s, 0, .02); push[:pin] = 0
                g[:, 0] = np.where(np.abs(g[:, 0]) < .3, sg * .3, g[:, 0]); g[:, 0] = np.where(g[:, 0] * sg < 0, -g[:, 0] * (s < 0) + g[:, 0] * (s >= 0), g[:, 0]); g /= np.linalg.norm(g, axis=1)[:, None]; x += push[:, None] * g
            v = (x - xp) / H; s, g = sdf(fa, a, c, x); v -= (.9 * np.maximum((v * g).sum(1), 0) * (s < want + .01))[:, None] * g; vv = np.linalg.norm(v, axis=1); v *= np.minimum(1, 6 / np.maximum(vv, 1e-6))[:, None]
        out.append(x.copy())
    out = np.array(out[-n:])
    if loop: out -= (out[-1] - out[0])[None] * (np.arange(n) / (n - 1))[:, None, None]
    return out
ropes = np.stack([rope(c) for c in range(4)]); T_ = np.stack([top(f, 0) for f in range(n)]); dv = ropes - T_; sgm = E_('SG', 1.1); dv = np.concatenate([gaussian_filter1d(np.concatenate([dv[:, :-1]] * 3, 1), sgm, axis=1)[:, n - 1:2 * n - 2]] * 2, 1)[:, :n] if loop else gaussian_filter1d(dv, sgm, axis=1, mode='nearest')
ramp = 16 if name == 'Fidget' else 2 if name == 'Hit' else 4
if not loop: dv *= (ss(0, ramp, f_) * ss(0, 8, n - 1 - f_))[None, :, None, None]
ropes = T_ + dv; OWN = E_('OWN', .5); own = ropes[1:]; full = ropes[0]
# the surface: across it goes with the hips above, level below
s_ = np.interp(-X0[:, 2], -q0[:, 1], arc); t0 = np.gradient(q0, arc, axis=0); n0 = np.stack([-t0[:, 1], t0[:, 0]], 1); base = CubicSpline(arc, q0)(s_); nb_ = CubicSpline(arc, n0)(s_); nb_ /= np.linalg.norm(nb_, axis=1)[:, None]; off = ((X0[:, 1:] - base) * nb_).sum(1); u = X0[:, 0]; lam = np.stack([np.interp(u, [-.06, 0, .06], e) for e in np.eye(3)], 1); out = np.zeros((n, len(MV), 3)); low_ = ss(0, .3, s_)
xl = np.einsum('fba,fb->fa', A, (Q @ A0)[:, :, 0]); xl = xl.copy()
if loop: xl_s = np.concatenate([gaussian_filter1d(np.concatenate([xl[:-1]] * 3), 1.5, axis=0)[n - 1:2 * n - 2]] * 2)[:n]
else: xl_s = gaussian_filter1d(xl, 1.5, axis=0, mode='nearest')
for f in range(n):
    c3 = OWN * own[:, f] + (1 - OWN) * full[f]; pts = np.zeros((len(MV), 2)); nr = np.zeros((len(MV), 2))
    for c in range(3): cs = CubicSpline(arc, c3[c]); pts += lam[:, c, None] * cs(s_); t = cs(s_, 1); nr += lam[:, c, None] * np.stack([-t[:, 1], t[:, 0]], 1)
    nr /= np.linalg.norm(nr, axis=1)[:, None]; pts += off[:, None] * nr; ax = xl[f] * (1 - low_)[:, None] + (xl_s[f] * [1, 1, .4])[None] * low_[:, None]; ax = unit(ax); q = np.c_[np.zeros(len(MV)), pts] + u[:, None] * ax; roll = xl[f, 2]; q[:, 0] += roll * s_ * .35 * low_; out[f] = o[f] + q @ A[f].T
if not loop: k_ = np.clip(ss(0, 3, f_) * ss(0, 3, n - 1 - f_), 0, 1)[:, None, None]; out = out * k_ + S[:, MV] * 0 + (1 - k_) * (np.einsum('fab,vb->fva', Q, r.skin(R0[None], p0[None])[0][MV] - p0[0]) + p[:, None, 0])
rel = np.einsum('fba,fvb->fva', R[:, 0], out - p[:, None, 0]); st = np.linalg.norm(np.diff(rel, axis=0), axis=2).max(1) * 1e3; print('off the hips least/most angle', np.degrees(np.arctan2(sg * (ropes[0][:, -1, 0] - ropes[0][:, pin, 0]), ropes[0][:, pin, 1] - ropes[0][:, -1, 1])).round().astype(int).tolist()); print(name, part, 'step to the hips mm', st.round().astype(int).tolist()); np.savez(P / f'work/tmp/sim_{name}_{part}{os.environ.get("TAG", "")}.npz', X=out)
