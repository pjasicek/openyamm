"""Hair, gold headband and leafy twigs. The hair is one closed height field round the head, combed from the hairline back over the crown and hanging behind the ears
down to the base of the neck: its lines run from ear to ear, its locks are ridges in that field, so nothing floats and no skin shows."""
import sys
import numpy as np
from scipy.ndimage import gaussian_filter as gf, map_coordinates
from shapes import *
class Hair:
    """Radii from the point C between the ears: p = angle to his left, t = the way round from the forehead (0) over the crown (90) and the back (180) down (270). Outer hull = skull plus volume, joined with a hanging mass."""
    ZE = 1.461                                             # the lower edge
    def __init__(s, K):
        s.K = K; s.C = np.array([0, -.020, K.EZ - .002]); s.ph = np.linspace(-88, 88, 89); s.th = np.linspace(-110, 290, 201); p, t = np.meshgrid(s.ph, s.th); D = s.dir(p, t); c = K.V[K.head]; hd = K.head[(c[:, :, 2].min(1) > s.ZE + .002) & (np.abs(c[:, :, 0]).max(1) < .080)]; R = K.cast(s.C, D, hd)
        for i in range(len(R)): g = np.isfinite(R[i]); R[i] = np.interp(s.ph, s.ph[g], R[i][g]) if g.sum() > 3 else R[i - 1]
        s.R = gf(np.where(np.isfinite(R), R, .1), 1.); lo, up = np.full(p.shape, .02), np.full(p.shape, .30)      # the hanging mass, by halving
        for _ in range(22): m = (lo + up) / 2; q = s.C + D * m[..., None]; i = s.mass(q); lo, up = np.where(i, m, lo), np.where(i, up, m)
        s.B = gf(np.where(s.mass(s.C + D * .03), lo, 0), 1.2); s.line()
        P_, T_ = np.meshgrid(np.linspace(-1, 1, 81), np.linspace(205, 285, 161)); pp = P_ * s.side(T_); r = s.skin(pp, T_); X = s.C + s.dir(pp, T_) * (r + s.rise(P_, 1.) * (s.outer(pp, T_) - r))[..., None]; s.eu = np.linspace(-1, 1, 81); s.et = np.array([T_[max(1, np.argmax(X[:, i, 2] < s.ZE + .013 * np.abs(u) ** 2.5) or 160), 0] for i, u in enumerate(s.eu)]); s.et = gf(s.et, 1.5)
    def dir(s, p, t): p, t = np.radians(p), np.radians(t); return np.stack([np.sin(p), -np.cos(p) * np.cos(t), np.cos(p) * np.sin(t)], -1)
    def look(s, A, p, t): return map_coordinates(A, [(np.asarray(t) + 110) / 2, (np.asarray(p) + 88) / 2], order=1, mode='nearest')
    def skin(s, p, t): return s.look(s.R, p, t)
    def mass(s, q):
        z = q[..., 2] - s.K.EZ; a = np.interp(z, [-.115, -.06, -.01, .03, .06], [.068, .075, .080, .076, .055]); b = np.interp(z, [-.115, -.07, -.035, -.005, .025, .06], [.061, .069, .0750, .0780, .0770, .064]) - .008; return (np.abs(q[..., 0]) / a) ** 2.5 + (np.abs(q[..., 1] - .008) / b) ** 2.5 < 1
    def outer(s, p, t):
        """Hull without the rim: skull plus volume, softly joined with the hanging mass at the back."""
        vol = .0135 + .0025 * np.sin(np.radians(np.clip(t, 0, 180))); a = s.skin(p, t) + vol * (1 - .7 * ss(180, 215, t)); b = s.look(s.B, p, t) * ss(110, 175, t); k = .013; return np.where(b > .03, k * np.logaddexp(a / k, b / k), a)
    def line(s):
        """Hairline: front points as (x, height over the eyes), temple ones as (y, height)."""
        q = []; E = s.K.EZ
        for x, h in ((0, .0500), (.008, .0502), (.020, .0500), (.034, .0494), (.045, .0482)): r = s.K.cast(np.array([[x, 0, E + h]]), np.array([[0, -1., 0]]), s.K.head)[0]; q.append([x, -r, E + h])
        for y, h in ((-.076, .047), (-.068, .036), (-.062, .026)): r = s.K.cast(np.array([[0, y, E + h]]), np.array([[1., 0, 0]]), s.K.head)[0]; q.append([r, y, E + h])
        d = unit(np.array(q) - s.C); p = np.degrees(np.arcsin(d[:, 0])); t = np.degrees(np.arctan2(d[:, 2], -d[:, 1])); k = [0]; [k.append(i) for i in range(1, len(p)) if p[i] > p[k[-1]] + .5]; s._f = PchipInterpolator(np.r_[p[k], 90], np.r_[t[k], t[k][-1]])
    def front(s, p): return s._f(np.abs(p))
    _t = np.arange(-120, 300, 2.); _s = gf(np.interp(_t, [-95, 20, 30, 54, 90, 130, 176, 225, 247, 260, 275], [54, 54, 56, 68, 73, 69, 67, 57, 40, 25, 20]), 4.); side = staticmethod(lambda t, a=_t, b=_s: np.interp(t, a, b))      # how far the hair reaches: over the root of the ear, down behind it
    def end(s, u): return np.interp(np.abs(u), s.eu[40:], s.et[40:])
    def place(s, u, v):
        """u -1..1 from his right ear over the top to the left, v 0 hairline .. 1 lower edge -> angles."""
        t = 45 + v * 190; p = u * s.side(t); t1 = s.end(u)
        for _ in range(16): t0 = s.front(p); t = .5 * t + .5 * (t0 + v * (t1 - t0)); p = .5 * p + .5 * u * s.side(t)
        return p, t
    def rise(s, u, v):
        """How far the hull stands off: nothing at the rims, full a little inside."""
        e = np.sqrt(np.clip(1 - np.abs(u), 0, 1) / np.interp(v, [.45, .75], [.20, .11])).clip(0, 1); return np.minimum(.20 + .80 * ss(0, .30, v), 1) * np.interp(v, [0, .015, .05], [0, .75, 1]) * np.sin(e * np.pi / 2) ** .8
    def at(s, u, v, h=0.):
        """h: relief on the full hull; at the rims the hair comes down to the skin."""
        p, t = s.place(u, v); d = s.dir(p, t); r = s.skin(p, t); rise = s.rise(u, v); H = s.outer(p, t) - r; return s.C + d * (r - .0012 + rise * (H + .0012) + h * ss(0, .05, v) * ss(0, .02, 1 - np.abs(u)))[..., None], d, r
    def relief(s, U, W):
        """Broad locks, strands on them, fine hair; a shallow parting in front."""
        w = U + .035 * np.sin(5 * W + 2 * U) * W + .012 * noise(4 * U, 5 * W, 7); a = .5 + .5 * np.sin(2 * np.pi * (w * 6 + .35 * noise(3 * U, 2 * W, 5))); q = 23 * w + .7 * noise(6 * U, 4 * W, 3); b = np.abs(np.sin(np.pi * q)); c = np.sin(2 * np.pi * (87 * w + .6 * noise(9 * U, 6 * W, 9))); return .0042 * (a ** .7 - .55) * ss(0, .25, W) + .0016 * (b ** .6 - .6) * (.7 + .5 * noise(5 * U, 3 * W, 21)) + .00035 * c - .0022 * np.exp(-(U / .035) ** 2) * ss(.45, .1, W) + .0022 * (np.abs(np.sin(np.pi * 3.5 * (1 - np.abs(U)) / .11 + 2 * W)) ** .6 - .6) * ss(.14, .09, 1 - np.abs(U)) * ss(.40, .60, W), a, b
    # the lower edge: six pointed locks, each (where it begins, its tip, where it ends, how far the tip hangs below the edge, how high the notch at its end is)
    LOCKS = [(-1., -.80, -.62, .010, .010), (-.62, -.46, -.27, .023, .012), (-.27, -.12, .10, .013, .007), (.10, .24, .40, .027, .013), (.40, .57, .70, .014, .009), (.70, .86, 1., .017, .010)]
    def lock(s, u):
        """How far the edge hangs below its level line at u (negative in a notch), and how close to a tip."""
        o, near = np.zeros_like(u), np.zeros_like(u); up = 0.
        for a, t, b, l, n in s.LOCKS:
            m = (u >= a) & (u <= b); x = np.where(u < t, (t - u) / (t - a), (u - t) / (b - t))[m]; e = np.where(u[m] < t, up, n if b < 1 else 0.); y = (1 - x) ** .85; o[m] = l * y - e * (1 - y); near[m] = y; up = n
        return o, near
    def cap(s, nu, nv, hi):
        if hi: u = np.linspace(-1, 1, nu)
        else:                                              # columns on every tip and notch, the others in the widest gaps
            u = sorted({q for l in s.LOCKS for q in l[:3]} | {-.94, .94})
            while len(u) < nu: g = np.diff(u); i = int(np.argmax(g)); u.insert(i + 1, (u[i] + u[i + 1]) / 2)
            u = np.array(u)
        v = np.r_[0, .012, (np.linspace(.05, 1, nv - 2) if hi else .05 + .95 * np.linspace(0, 1, nv - 2) ** 1.22)]; U, W = np.meshgrid(u, v); h, a, b = s.relief(U, W) if hi else (0 * U + .0012, .5 + 0 * U, 0 * U); X, d, r = s.at(U, W, h); hang, near = s.lock(u)
        X[..., 2] += (s.ZE + .013 * np.abs(u) ** 2.5 - X[-1, :, 2])[None] * ss(.55, 1, W); X[..., 2] -= hang[None] * ss(.62, 1, W) ** 1.3      # a level line, then the locks
        # the ends grow thinner and curve in towards the neck, most at the sides
        q = X[..., 2] < s.K.EZ - .030; O = np.stack([0 * X[..., 0], 0 * X[..., 0] + .004, np.clip(X[..., 2], s.ZE - .010, None)], -1); D = (X - O) * [1, 1, 0]; R = np.linalg.norm(D, axis=-1); D = D / R[..., None]; n = np.full(R.shape, np.nan); n[q] = s.K.cast(O[q], D[q], s.K.torso); n = np.where(np.isfinite(n), n, R)
        t = ss(s.K.EZ - .030, s.ZE - .012, X[..., 2]); k = (.42 + .40 * ss(.35, .85, np.abs(U))) * t ** 1.5 * (.80 + .20 * near[None]); thin = np.minimum(R, n + .0070 + .0010 * (1 - near[None])); X[..., :2] += (D * ((thin - R) * k)[..., None])[..., :2]
        if hi: X[-1, :, 2] -= .0030 * (a[-1] - .5) + .0012 * (b[-1] - .5)      # fine hair at the ends
        E = X[-1] - D[-1] * .0022 + [0, 0, .0015]; X = np.concatenate([X, E[None], s.neck(X[-1])[None]]); return X.reshape(-1, 3), grid(nv + 2, nu)
    def neck(s, E):
        """Inner ring of the flat underside: just inside the skin of the neck."""
        c = np.array([0, .0, s.ZE + .010]); d = (E - c) * [1, 1, 0]; q = np.linalg.norm(d, axis=1); d = unit(d); r = s.K.cast(np.tile(c, (len(d), 1)), d, s.K.head[s.K.V[s.K.head][:, :, 2].min(1) > s.ZE - .004]); r = np.where(np.isfinite(r), r, np.nanmedian(r)); return c + d * (np.minimum(r, q) - .003)[:, None]
    def sideburn(s, sg, hi):
        """The temple hair runs out in a point in front of the ear."""
        n, m = (50, 25) if hi else (4, 3); x = np.linspace(0, 1, n); y = np.linspace(-1, 1, m); c = curve([[-.0530, .042], [-.0530, .012], [-.0508, -.013]], n); w = np.interp(x, [0, .35, .75, 1], [.0170, .0115, .0058, .0004]); Y = c[:, :1] + w[:, None] * y; Z = c[:, 1:] - .004 * y * (1 - x[:, None]); O = np.stack([0 * Y, Y, s.K.EZ + Z], -1); r = s.K.cast(O, np.broadcast_to([1., 0, 0], O.shape), s.K.head); r = np.array([np.interp(Y[i], Y[i][np.isfinite(q)], q[np.isfinite(q)]) if np.isfinite(q).any() else q for i, q in enumerate(r)]); r = np.where(np.isfinite(r), r, np.nanmean(r)); pr = 1 - np.abs(y) ** 1.6; h = -.0008 + pr * np.interp(x, [0, .5, 1], [.0058, .0040, .0010])[:, None] + (.0005 * np.sin(16 * y + 5 * x[:, None]) * pr if hi else 0); X = np.stack([(r + h), Y, O[..., 2]], -1); f = grid(n, m, flip=True); q = X.reshape(-1, 3)[list(f[0])]; f = f if np.cross(q[1] - q[0], q[2] - q[0])[0] > 0 else [k[::-1] for k in f]; o = (X.reshape(-1, 3), f); return o if sg > 0 else mirror(o)
    def parts(s, hi): return [s.cap(*((481, 220) if hi else (29, 13)), hi), s.sideburn(1, hi), s.sideburn(-1, hi)]
    def mesh(s, nu, nv, relief=1.): return join(*s.parts(relief != 0))
    def covered(s, X):
        """Skin points at least 4 mm under the hair, well inside its rim."""
        d = X - s.C; r = np.linalg.norm(d, axis=1); d = d / r[:, None]; p = np.degrees(np.arcsin(np.clip(d[:, 0], -1, 1))); t = np.degrees(np.arctan2(d[:, 2], -d[:, 1])); t = np.where(t < -90, t + 360, t); u = p / s.side(t); w = (t - s.front(np.clip(p, -54, 54))) / (s.end(np.clip(u, -1, 1)) - s.front(np.clip(p, -54, 54))); return (np.abs(u) < .84) & (w > .12) & (w < .86) & (r > s.skin(p, t) - .006) & (r < s.outer(p, t) - .004) & (X[:, 2] > s.ZE + .024)
def headband(K, H, n, hi):
    """Flat gold band on the skin right at the hairline; at the temples it goes under the hair and ends there."""
    a = np.radians(np.linspace(-61, 61, n)); C = np.array([0, -.020, 0.]); z = K.EZ + .0490 + .0035 * (1 - np.cos(a)) - .012 * np.abs(np.sin(a)) ** 3; d = np.stack([np.sin(a), -np.cos(a), 0 * a], -1); hw = .0055; sec = [(-.0010, -1.), (.0022, -.92), (.0028, 0), (.0022, .92), (-.0010, 1.)] if hi else [(-.0010, -1.), (.0024, -.9), (.0024, .9), (-.0010, 1.)]; R = []
    for o, s in sec: O = C + np.stack([0 * a, 0 * a, z + s * hw], -1); r = K.cast(O, d, K.head); R.append((O, r))
    if not hi: f = 8; aa = np.interp(np.arange((n - 1) * f + 1) / f, np.arange(n), a); dd = np.stack([np.sin(aa), -np.cos(aa), 0 * aa], -1); zz = np.interp(aa, a, z)
    V = []
    for (o, s), (O, r) in zip(sec, R):
        if not hi and o > 0:                               # between two corners the straight edge must stay outside the skin
            q = K.cast(C + np.stack([0 * aa, 0 * aa, zz + s * hw], -1), dd, K.head); r = np.array([max(q[max(0, i * f - f // 2):i * f + f // 2 + 1]) for i in range(n)]) / np.cos((a[1] - a[0]) / 2)
        if not hi: r[[0, -1]] -= .0075; r[[1, -2]] -= .0012
        else: r -= .0075 * ss(56, 61, np.abs(np.degrees(a)))  # the ends dive under the hair
        V.append(O + d * (r + o)[:, None])
    m = len(sec); V = np.stack(V, 1).reshape(-1, 3); return V, grid(n, m, flip=True)
def leaf(at, d, nrm, L, w, k, hi):
    """Pointed leaf folded along the middle rib. Game mesh: a folded kite, two triangles, one sheet; detailed: toothed, with both sides."""
    d = unit(d); nrm = unit(nrm - d * (nrm @ d)); s = np.cross(nrm, d)
    if not hi: return np.array([at, at + d * L * .42 + s * w / 2 + nrm * w * .16, at + d * L - nrm * L * .12, at + d * L * .42 - s * w / 2 + nrm * w * .16]), [(0, 2, 1), (0, 3, 2)]
    r = [(0, .04), (.10, .52), (.24, .80), (.30, 1.0), (.44, .80), (.52, .90), (.70, .48), (.76, .55), (1, 0)]; t = np.array([q[0] for q in r]); W = np.array([q[1] for q in r]) * w / 2; bend = -.12 * L * t ** 2 + .03 * L * np.sin(k + 3 * t)
    c = at + d * (t * L)[:, None] + nrm * bend[:, None]; l = c + s * W[:, None] + nrm * (.35 * W)[:, None]; rr = c - s * W[:, None] + nrm * (.35 * W)[:, None]; n = len(t); V = np.vstack([c, l, rr]); F = []
    for i in range(n - 1): F += [(i, i + 1, n + i + 1, n + i), (i + 1, i, 2 * n + i, 2 * n + i + 1)]
    F = [tuple(dict.fromkeys(q)) for q in F]; b = len(V); return np.vstack([V, V - nrm * .0005]), [q[::-1] for q in F] + [tuple(b + i for i in q) for q in F]
STALKS = [([[.066, .004, .046], [.078, .004, .085], [.088, .006, .135], [.093, .010, .185], [.103, .014, .232]], .0050, .0016), ([[.074, .004, .070], [.100, .000, .078], [.122, -.002, .104], [.120, .004, .138]], .0032, .0012), ([[.080, .006, .092], [.066, .000, .122], [.050, .000, .140]], .0028, .0012), ([[.076, .002, .062], [.098, -.012, .056], [.112, -.016, .040]], .0026, .0012)]
def twig(K, sg, hi, n=None):
    """A bush of many small leaves at the temple: broad beside the head, down to the top of the ear, narrowing upwards to a point. Each leaf is one thin folded sheet of two triangles (the material shows both sides); brown stalks inside."""
    r = np.random.default_rng(3 if sg > 0 else 8); n = n or 170; st = []; C = []
    for q, r0, r1 in STALKS: c = curve(np.array(q) + r.normal(0, .002, (len(q), 3)), 60); m = 30 if hi else 5 if len(q) > 4 else 3; k = np.linspace(0, 59, m).astype(int); st.append(tube(c[k], np.linspace(r0, r1, m) * (1 + (.12 * np.sin(np.arange(m) * 1.7) if hi else 0)), 9 if hi else 3, cap=(False, hi))); C.append(c)
    lv = []; w = np.array([1.5, 1.35, .95, .75]); w = np.repeat(np.arange(4), np.round(w / w.sum() * n).astype(int)); cnt = {i: (w == i).sum() for i in range(4)}
    for i in range(4):
        for j in range(cnt[i]):
            u = (j + r.uniform(0, 1)) / cnt[i]; u = .12 + .88 * u if i else .24 + .76 * u; c = C[i]; k = min(int(u * 59), 58); T = unit(c[k + 1] - c[k]); a = j * 2.39996 + r.uniform(-.5, .5); e1 = unit(np.cross(T, [0, 1, .2])); e2 = np.cross(T, e1); o = np.cos(a) * e1 + np.sin(a) * e2
            z = c[k][2]; rad = np.interp(z, [.05, .10, .150, .19, .235], [.017, .021, .015, .010, .003]) * r.uniform(.15, 1.) ** .6; L = np.interp(z, [.05, .12, .235], [.027, .026, .019]) * r.uniform(.85, 1.15); at = c[k] + o * rad; d = unit(o * r.uniform(.5, 1) + T * r.uniform(.1, .9) + [0, 0, .15] + r.normal(0, .25, 3)); nr = unit(np.array([.2 * np.sign(o[0]), -.9 if r.random() < .6 else .8, .5]) + r.normal(0, .35, 3)); lv.append(leaf(at, d, nr, L, L * .62, 6 * u, hi))
    s, l = join(*st), join(*lv); up = lambda v: v + [0, 0, K.EZ]; s, l = (up(s[0]), s[1]), (up(l[0]), l[1]); return (s, l) if sg > 0 else (mirror(s), mirror(l))
def all_(K, hi):
    H = Hair(K); A, B = twig(K, 1, hi), twig(K, -1, hi)
    return {'hair': join(*H.parts(hi)), 'band': headband(K, H, 121 if hi else 15, hi), 'stalks': join(A[0], B[0]), 'twigs': join(A[1], B[1])}
COL = {'skin': (.50, .36, .28), 'hair': (.085, .050, .032), 'band': (.42, .34, .08), 'twigs': (.13, .25, .04), 'stalks': (.13, .08, .04), 'eyes': (.70, .70, .66)}
def bush_normals(K, v):
    """Soft normals for the leaves: outward from the middle of their bush and up, the same for both sides of a sheet."""
    c = np.stack([np.sign(v[:, 0]) * .086, 0 * v[:, 0] + .002, K.EZ + .06 + .55 * (v[:, 2] - K.EZ - .06)], 1); return unit((v - c) * [1, 1.6, .8] + [0, 0, .012])
def eyeballs(K):
    """White balls for the detailed mesh (the game mesh has its own patches, low.py)."""
    import json; R = json.loads((P / 'scripts/face_ids.json').read_text())['R1']; out = []
    for s in ('.L', '.R'):
        e = K.J['eye' + s][0]; q = K.B[R] if s == '.L' else K.B[K.M[R]]; l = np.linalg.norm(q - e, axis=1); a, b = np.meshgrid(np.linspace(0, 1.42, 32), np.linspace(0, 2 * np.pi, 48, endpoint=False), indexing='ij'); d = np.stack([np.sin(a) * np.cos(b), -np.cos(a), np.sin(a) * np.sin(b)], -1); g = np.exp(((d @ unit(q - e).T) - 1) / .045); r = (g @ l) / g.sum(-1) - .0007; v = e + r[..., None] * d; f = grid(32, 48, True); v = v.reshape(-1, 3); t = v[list(f[600])]; out.append((v, f if np.cross(t[1] - t[0], t[2] - t[0]) @ (t[0] - e) > 0 else [k[::-1] for k in f]))
    return join(*out)
if __name__ == '__main__':
    import fast
    K = Skin(); rows = []
    for hi in (True, False):
        G = all_(K, hi); print({k: len(tri(f)) for k, (v, f) in G.items()}); V = [K.V]; F = [K.f]; c = [np.tile(COL['skin'], (len(K.f), 1))]; n = len(K.V); N = [vn for vn in [normals(K.V, K.F1)]]
        for k, (v, f) in G.items(): f = tri(f); f = np.vstack([f, f[:, ::-1]]) if k == 'twigs' and not hi else f; V.append(v); F.append(f + n); c.append(np.tile(COL[k], (len(f), 1))); n += len(v); N.append(bush_normals(K, v) if k == 'twigs' and not hi else normals(v, f))
        rows.append([fast.draw(np.vstack(V), np.vstack(F), np.vstack(c), az, el, (0, -.02, 1.625), .42, 640, 2, N=np.vstack(N)) for az, el in ((0, 0), (-40, 0), (-90, 0), (180, 0), (150, 35))])
        if hi: fast.save([[fast.draw(np.vstack(V), np.vstack(F), np.vstack(c), az, el, (0, -.02, 1.60), .27, 1000, 2, N=np.vstack(N)) for az, el in ((-20, 0), (-90, 0), (-140, 15))]], P / 'work/clay/headgear_close.png')
    fast.save(rows, P / 'work/clay/headgear.png')
