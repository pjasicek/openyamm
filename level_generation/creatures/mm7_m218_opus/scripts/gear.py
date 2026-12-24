"""Belt with gem, loincloth, bracers, strap with stick and knife, spear. Same functions for the detailed and the game mesh (hi)."""
import numpy as np
from scipy.ndimage import gaussian_filter as gf, maximum_filter
from scipy.spatial import cKDTree
from shapes import *
import fast
ZB = .985                                                  # middle of the belt in front
def ring_on(K, C, e1, e2, n, tri_, sm=2):
    """Radii of the skin round the point C in the plane of e1 and e2."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); d = np.cos(a)[:, None] * unit(e1) + np.sin(a)[:, None] * unit(e2); r = K.cast(C, d, tri_); g = np.isfinite(r); r = np.interp(a, a[g], r[g], period=2 * np.pi)
    for k in range(sm): r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2)
    return a, d, r
def band(K, C, e1, e2, n, w, th, tri_, off=.0010, rel=None, prof=None):
    """Flat band round the body: w wide across the plane, th thick, its inner side a little off the skin."""
    a, d, r = ring_on(K, C, e1, e2, max(n, 96), tri_); k = np.arange(n) * len(a) // n; w_ = len(a) // n; r = np.max([np.roll(r, j) for j in range(-(w_ // 2), w_ // 2 + 1)], 0) if w_ > 1 else r; a, d, r = a[k], d[k], r[k]; r = r / np.cos(np.pi / n) if w_ > 1 else r;      # coarse ring: over the whole stretch between two corners outside the skin
    m = unit(np.cross(e1, e2)); prof = prof or [(-1, 0), (-.92, 1), (.92, 1), (1, 0)]; Vv = []
    for s, h in prof: q = C + d * (r + off + h * (th + (rel(a, s) if rel else 0)))[:, None] + m * s * w / 2; Vv.append(q)
    V = np.stack(Vv, 1).reshape(-1, 3); c = len(prof); F = grid(n, c) + [((n - 1) * c + i, (n - 1) * c + i + 1, i + 1, i) for i in range(c - 1)]; q = [V[i] for i in F[(c - 1) // 2 if n > 60 else 0]]; out = np.cross(q[1] - q[0], q[2] - q[0]) @ d[0]; F = F if out > 0 else [f[::-1] for f in F]; return V, F if n > 60 else F + [(a0, b0, b1, a1) for a0, b0, a1, b1 in ((i * c, i * c + c - 1, (i + 1) % n * c, (i + 1) % n * c + c - 1) for i in range(n))]      # game mesh: an inner side, or one looks through between band and skin
def settle(K, V, gap):
    """Moves points that lie deeper than `gap` over the skin out along the skin's normal."""
    V = V.copy(); N = normals(K.V, K.F1)
    for _ in range(3):
        d, h = fast.nearest(V, K.V, K.f, .03); b = (h >= 0) & (d < gap)
        if b.any(): V[b] += unit(N[K.f[h[b]]].sum(1)) * (gap - d[b])[:, None]
    return V
def dome(c, nrm, up, rx, rz, h, n, rings=2):
    nrm = unit(nrm); s = unit(np.cross(up, nrm)); u = np.cross(nrm, s); a = np.arange(n) * 2 * np.pi / n; V = []; 
    for k in range(rings): t = k / rings * np.pi / 2; V += [c + (np.cos(t) * (rx * np.cos(x) * s + rz * np.sin(x) * u)) + nrm * h * np.sin(t) for x in a]
    V.append(c + nrm * h); F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(rings - 1) for i in range(n)] + [((rings - 1) * n + i, (rings - 1) * n + (i + 1) % n, rings * n) for i in range(n)]; return np.array(V), F
def belt(K, hi):
    C = np.array([0, 0, ZB + .004]); e1 = np.array([0, -1, -.10]); e2 = np.array([1., 0, 0]); rel = (lambda a, s: .0007 * np.sin(23 * a + 4 * s) * np.sin(9 * a + 2) + .0004 * np.sin(61 * a + 7 * s)) if hi else None
    pr = [(-1, 0), (-1, .8), (-.86, 1.15), (-.72, .85), (-.3, 1.0), (.3, 1.0), (.72, .85), (.86, 1.15), (1, .8), (1, 0)] if hi else [(-1, 0), (-.95, 1), (.95, 1), (1, 0)]; b = band(K, C, e1, e2, 200 if hi else 30, .036, .0050, K.torso, off=.0040, rel=rel, prof=pr)
    f = K.cast(C, unit(np.array([[0, -1, -.10]])), K.torso)[0]; g = C + unit(np.array([0, -1, -.10])) * (f + .0100); n = np.array([0, -1, .06]); up = np.array([0, 0, 1.]); N = 28 if hi else 10; parts = [b]; mount = dome(g, n, up, .0285, .0215, .0060, N, 4 if hi else 2); gem = dome(g + unit(n) * .0042, n, up, .0205, .0145, .0085, N, 6 if hi else 2); studs = []
    for x in (-.056, .056):
        d = unit(np.array([x, -.085 - .35 * (.08 - abs(x)) ** 1, -.008])); r = K.cast(C, d[None], K.torso)[0]; studs.append(dome(C + d * (r + (.0068 if hi else .0098)), d, up, .0080, .0070, .0045, 18 if hi else 6, 5 if hi else 1))
    return b, mount, join(gem, *studs)
def off_skin(K, V, n, m, gap=.0010):
    """The coarse cloth's faces, not only its corners, keep off the skin: 5 x 5 points of every face in the upper rows; the corners give way sideways out of the skin."""
    V = V.copy(); N = n * m; a, b = [x.ravel() for x in np.meshgrid(np.linspace(0, 1, 5), np.linspace(0, 1, 5), indexing='ij')]; w = np.stack([(1 - a) * (1 - b), (1 - a) * b, a * b, a * (1 - b)], 1); f = K.f[~(K.arm[K.f] > .5).any(1)]
    for _ in range(14):
        mv = np.zeros((N, 3)); worst = 9.
        for r_ in range(3):
            for c in range(m - 1):
                q = np.array([r_ * m + c, r_ * m + c + 1, (r_ + 1) * m + c + 1, (r_ + 1) * m + c]); p = np.minimum.reduce([w @ V[q]]); lo = p.copy(); d1 = fast.nearest(lo, K.V, f, .05)[0]; k = d1.argmin(); worst = min(worst, d1[k])
                if d1[k] < gap: o = unit(V[q].mean(0) * [1, 1, 0] - [0, .01, 0]); s = o * (gap - d1[k]) * .8; i = q[np.linalg.norm(V[q[None][0]][:, None][:, 0] - p[k], axis=1).argsort()[:3]]; m_ = np.linalg.norm(mv[i], axis=1) < np.linalg.norm(s); mv[i[m_]] = s
        if worst >= gap * .9: break
        V[:N] += mv; V[N:] += mv
    print('cloth faces off the skin mm', round(1000 * float(worst), 2)); return V
def cloth(K, back, hi):
    """One pleated piece of the loincloth: hangs from behind the belt over the body, narrows downward, torn lower edge, a thin shell with its own inner side."""
    sg = 1 if back else -1; xs = np.linspace(-.17, .17, 69); zs = np.linspace(1.0, .60, 81); X, Z = np.meshgrid(xs, zs); O = np.stack([X, 0 * X, Z], -1); Y = sg * K.cast(O, np.broadcast_to([0., sg, 0], O.shape), K.torso); Y = np.where(np.isfinite(Y), Y * sg, .02)
    Y = gf(Y, (1, 2)); mid = np.abs(xs) < .10; H = np.zeros_like(Y); H[0] = Y[0]                                                                          # the cloth hangs: never nearer the body than it was higher up, except slowly
    for i in range(1, len(zs)): H[i] = np.maximum(Y[i], H[i - 1] - .0009); top = H[i][mid].max(); H[i] = np.maximum(H[i], top - .010 - 1.1 * np.maximum(np.abs(xs) - .06, 0))
    H = np.maximum(gf(H, (1.5, 2.5)), maximum_filter(Y, (9, 7))); H = gf(H, 1.); Y1 = np.maximum(gf(Y, 1.), Y); n, m = (120, 121) if hi else (7, 14); u = np.linspace(-1, 1, m); v = np.linspace(0, 1, n); U, W = np.meshgrid(u, v); L = (.275 if back else .255); w0, w1 = (.140, .098) if back else (.130, .074); r = 3 if back else 1
    wd = w0 + (w1 - w0) * W ** .8; edge = .020 * np.sin(5.1 * U + r) * 1 + .012 * np.sin(11 * U + 2.2 * r) + (.006 * np.sin(29 * U + r) if hi else 0); z = ZB + (.004 if back else -.008) - (L + edge * W ** 2 - .030 * np.abs(U) ** 2) * W; x = U * wd + .006 * np.sin(3 * W + r) * W + .010 * W * r * .3 * (1 if back else -1)
    from scipy.ndimage import map_coordinates as mc
    y = mc(H, [(1.0 - z) / .005, (x + .17) / .005], order=1, mode='nearest'); y0_ = mc(Y1, [(1.0 - z) / .005, (x + .17) / .005], order=1, mode='nearest'); y = y0_ + (y - y0_) * ss(.05, .30, W); q = U * 3.6 * np.pi + .9 * np.sin(2.2 * W + r) + .35 * np.sin(5 * U + r); pl = (1 - np.abs(np.sin(q / 2))) ** 1.15; amp = (.0045 + .0115 * W ** .7) * ss(.02, .22, W) + .0008; y = y + np.interp(W, [0, .10, 1], [.0032, .0062, .0060]) + amp * pl * (1 - .35 * np.abs(U) ** 4)
    if hi: y = y + .0012 * noise(6 * U, 9 * W, 11 + r) * W + .0010 * (1 - np.abs(np.sin(q * 1.5 + 1.7 * W))) ** 2 * W ** .5
    fr = np.stack([x, sg * y, z], -1); bk = np.stack([x, sg * (y - .0026), z], -1); V = np.vstack([settle(K, fr.reshape(-1, 3), .0045), settle(K, bk.reshape(-1, 3), .0022)]); N = n * m; V = V if hi else off_skin(K, V, n, m); F = grid(n, m, flip=not back); t_ = V[list(F[len(F) // 2])]; F = F if np.cross(t_[1] - t_[0], t_[2] - t_[0])[1] * sg > 0 else [f[::-1] for f in F]; D_ = {(a, b) for f in F for a, b in zip(f, f[1:] + f[:1])}; F += [tuple(N + i for i in f[::-1]) for f in F]; rim = [r_ * m for r_ in range(n)] + [(n - 1) * m + c for c in range(1, m)] + [r_ * m + m - 1 for r_ in range(n - 2, -1, -1)]
    F += [(b, a, N + a, N + b) if (a, b) in D_ else (a, b, N + b, N + a) for a, b in zip(rim, rim[1:])]; return V, F
def bracer(K, sg, hi):
    """Plaited sleeve on the forearm."""
    s = '.L' if sg > 0 else '.R'; A, Bw = K.J['lowerarm01' + s][0], K.J['wrist' + s][0]; ax = unit(Bw - A); L = np.linalg.norm(Bw - A); n, m = (140, 96) if hi else (6, 10); t = np.r_[0, 0, np.linspace(0, 1, n - 4), 1, 1] if hi else np.array([0, 0, .33, .67, 1, 1]); e1 = unit(np.cross(ax, [0, 1, 0])); e2 = np.cross(ax, e1); a = np.linspace(0, 2 * np.pi, m, endpoint=False)
    arm = K.f[((K.arm[K.f] > .5) & (K.V[K.f][:, :, 0] * sg > 0)).all(1)]; Tt, Aa = np.meshgrid(t, a, indexing='ij'); c = A + ax * (L * (.40 + .54 * Tt))[..., None]; d = np.cos(Aa)[..., None] * e1 + np.sin(Aa)[..., None] * e2; r = K.cast(c, d, arm); r = np.where(np.isfinite(r), r, np.nanmedian(r)); r = gf(r, (2 if hi else 0, 2 if hi else 0), mode=('nearest', 'wrap')); th = np.full(Tt.shape, .0052)
    if hi: p, q = 6 * Aa + 26 * Tt, 6 * Aa - 26 * Tt; w1, w2 = np.abs(np.sin(p / 2)), np.abs(np.sin(q / 2)); over = np.sin(p) * np.sin(q) > 0; th = th + .0022 * np.where(over, w1 ** .6, w2 ** .6) - .0010 + .0003 * np.sin(5 * p) * over + .0003 * np.sin(5 * q) * ~over; th += .0018 * (ss(.05, .02, Tt) + ss(.95, .98, Tt))
    th[0] = th[-1] = -.0010; V = (c + d * (r + th)[..., None]).reshape(-1, 3); F = grid(n, m, True); q = [V[i] for i in F[len(F) // 2]]; out = np.cross(q[1] - q[0], q[2] - q[0]) @ d.reshape(-1, 3)[F[len(F) // 2][0]]; return V, F if out > 0 else [f[::-1] for f in F]
SH, RB = np.array([.098, .0, 1.402]), np.array([-.140, .0, 1.105])      # the strap: left shoulder, right lower ribs
def stick_line(K):
    """The stick is straight: from the free upper end over the left shoulder down to the right side of the back, as close to the skin as a straight line allows."""
    A, Bq, r = np.array([.158, 1.518]), np.array([-.072, 1.150]), .0112; s = np.linspace(0, 1, 60); q = A + (Bq - A) * s[:, None]; w = np.linspace(-1, 1, 5) * r; T = unit(np.array([Bq[1] - A[1], A[0] - Bq[0]])); need = np.full(60, -9.)
    for d in w: p = q + T * d; h = K.cast(np.c_[p[:, 0], 0 * s, p[:, 1]], np.tile([0., 1, 0], (60, 1)), K.torso); need = np.maximum(need, np.nan_to_num(h, nan=-9.) + np.sqrt(r * r - d * d * .98))
    need += .0035; best = min((np.mean((y0 := (need - k * s).max()) + k * s - np.maximum(need, 0)) + .15 * abs(k), k, y0) for k in np.linspace(-.12, .12, 97)); k, y0 = best[1:]; print('stick: y', round(y0, 3), 'to', round(y0 + k, 3)); return np.array([A[0], y0, A[1]]), np.array([Bq[0], y0 + k, Bq[1]]), r
def hip(K):
    """Mouth of the sheath, its direction down along the hip, outward."""
    y0 = -.014; z = np.linspace(.99, .81, 12); r = K.cast(np.array([[0, y0, q] for q in z]), np.tile([-1., 0, 0], (12, 1)), K.torso); r = np.where(np.isfinite(r), r, np.nanmax(r)); s = max(np.max((r - r[0])[1:] / (z[0] - z[1:])), .02); return np.array([-(r[0] + .0230), y0, .992]), unit(np.array([-s - .035, .10, -1])), unit(np.array([-1, 0, s]))
def strap(K, hi):
    """Thin strap from the left shoulder over the chest round the right lower ribs, the short hanger of the knife, and the pale stick on the back with its two ties."""
    C = (SH + RB) / 2; e1 = unit(SH - RB); e2 = np.array([0, 1., 0]); b = band(K, C, e1, e2, 140 if hi else 28, .012, .0030, K.torso, prof=[(-1, 0), (-1, .7), (-.6, 1.1), (.6, 1.1), (1, .7), (1, 0)] if hi else [(-1, 0), (0, 1.2), (1, 0)]); b = (settle(K, b[0], .0002), b[1])
    top, d, out = hip(K); v = b[0]; i = np.argmin(np.linalg.norm((v - top - [0, 0, .11]) * [1, 1.5, .3], axis=1)); hang = tube(np.array([v[i] + [.001, 0, .002], (v[i] + top) / 2 + [-.004, 0, .02], top - d * .012 - out * .004]), .0042, 10 if hi else 3, cap=(False, False))
    A, B_, r = stick_line(K); n = 40 if hi else 2; k = np.linspace(0, 1, n); rad = r * (1 + (.06 * np.sin(k * 23) + .05 * np.sin(k * 57 + 1) + .10 * np.exp(-((k - .33) / .012) ** 2) + .09 * np.exp(-((k - .68) / .012) ** 2) if hi else 0)); st = tube(A + (B_ - A) * k[:, None], rad, 16 if hi else 7); ties = []; T = unit(B_ - A)
    for u in (.36, .80): q = A + (B_ - A) * u; ties.append(tube(np.array([q - T * .009, q + T * .009]), r * 1.22, 14 if hi else 7))
    return join(b, hang), st, join(*ties)
def sheath(K, hi):
    """Short broad knife in a black laced sheath at the right hip: mouth and cross guard at the height of the belt, handle above, hung from the strap."""
    top, d, out = hip(K); L = .158; n = 60 if hi else 4; t = np.linspace(0, 1, n); k = 28 if hi else 6; C = top + d * (t * L)[:, None]; w = np.interp(t, [0, .72, .92, 1], [.0300, .0268, .0180, .0055]) if hi else np.array([.0300, .0286, .0253, .0080]); C = C if hi else top + d * (np.array([0, .45, .80, 1]) * L)[:, None]; th = np.interp(t, [0, .8, 1], [.0100, .0085, .0035]); a = np.arange(k) * 2 * np.pi / k; sd = np.cross(d, out); sq = lambda x: np.sign(x) * np.abs(x) ** (.72 if hi else .85)
    rim = 1 + (.10 * ss(.06, .03, t) + .05 * np.exp(-((t - .93) / .02) ** 2) if hi else 0 * t); V = (C[:, None] + ((w * rim)[:, None] * sq(np.sin(a)))[..., None] * sd + ((th * rim)[:, None] * sq(np.cos(a)))[..., None] * out).reshape(-1, 3); F = grid(n, k, True); q = [V[i] for i in F[0]]; F = F if np.cross(q[1] - q[0], q[2] - q[0]) @ out > 0 else [f[::-1] for f in F]; V = np.vstack([V, C[-1] + d * .003, C[0]]); e = (n - 1) * k; cl = [(len(V) - 2, e + i, e + (i + 1) % k) for i in range(k)] + [(len(V) - 1, (i + 1) % k, i) for i in range(k)]
    def fix(f, o): q = V[list(f)]; return f if np.cross(q[1] - q[0], q[2] - q[0]) @ o > 0 else f[::-1]
    F += [fix(f, d if i < k else -d) for i, f in enumerate(cl)]; h = np.linspace(0, 1, 24 if hi else 3); hc = top - d * (.006 + h * .080)[:, None] + out * (.001 + .008 * h)[:, None]; hr = np.interp(h, [0, .1, .5, .85, 1], [.0085, .0100, .0088, .0112, .0088]) * (1 + (.07 * np.sin(h * 60) if hi else 0)); g = np.array([top - d * .005 - sd * .036, top - d * .005 + sd * .036]); kn = join(tube(hc, hr, 14 if hi else 5), tube(g, .0058, 12 if hi else 4)); lace = []
    if hi:                                                 # crossed lacing down the outer side
        z = lambda s_, x: C[0] + d * L * s_ + sd * x + out * (np.interp(s_, [0, .8, 1], [.0100, .0085, .0035]) * (1 - (abs(x) / .027) ** 2.6) ** .38 + .0004)
        for i in range(6): s0, s1 = .10 + i * .125, .10 + (i + 1) * .125; [lace.append(tube(np.array([z(s0 + (s1 - s0) * q, x * (1 - 2 * q)) for q in np.linspace(0, 1, 14)]), .0011, 6)) for x in (-.012, .012)]
    return (V, F), kn, join(*lace) if hi else None
def spear(hi):
    """Along +z, the grip at the origin: crooked branch, lashing with pale rings, single-edged blade. 1.62 m."""
    z = np.array([-.72, -.55, -.36, -.18, 0, .18, .36, .52, .63]); x = np.array([.014, -.007, .010, -.004, 0, .003, -.007, .003, 0]); y = np.array([-.004, .007, -.003, .005, 0, -.002, .006, -.002, 0]); c = curve(np.c_[x, y, z], 160 if hi else 13); u = np.linspace(0, 1, len(c)); r = np.interp(u, [0, .1, .55, 1], [.0152, .0164, .0152, .0136]); r = r * (1 + (.05 * np.sin(u * 41) + .10 * np.exp(-((u - .28) / .010) ** 2) + .12 * np.exp(-((u - .70) / .010) ** 2) if hi else 0)); sh = tube(c, r, 18 if hi else 7)
    lash = tube(np.array([[0, 0, q] for q in (np.linspace(.555, .668, 60) if hi else (.555, .668))]), (.0180 + .0018 * np.abs(np.sin(np.linspace(0, 9 * np.pi, 60)))) if hi else .0190, 18 if hi else 7); rings = join(*[tube(np.array([[0, 0, q - .005], [0, 0, q + .005]]), 0.0216, 20 if hi else 7) for q in (.560, .612, .664)])
    pr = np.array([(.655, -.011, .010), (.690, -.013, .018), (.740, -.015, .027), (.800, -.013, .029), (.850, -.006, .024), (.885, .004, .014), (.905, .012, .012)]); pr = CubicSpline(pr[:, 0], pr[:, 1:])(np.linspace(.655, .905, 40)) if hi else pr[:, 1:]; q = np.linspace(.655, .905, len(pr)); V, F = [], []; n = len(q)      # back of the blade, edge of the blade
    for zz, (b, e) in zip(q, pr): m = b + .30 * (e - b); t = .0042 * min(1, (.905 - zz) / .10 + .12); V += [(b, 0, zz), (m, -t, zz), (e, 0, zz), (m, t, zz)]
    F = grid(n, 4, True) + [(0, 3, 2, 1), ((n - 1) * 4, (n - 1) * 4 + 1, (n - 1) * 4 + 2, (n - 1) * 4 + 3)]; return sh, join(lash, rings), (np.array(V, float), F)
COL = {'belt': (.16, .09, .05), 'mount': (.42, .05, .04), 'gem': (.05, .42, .12), 'cloth': (.20, .19, .52), 'bracers': (.24, .20, .15), 'strap': (.08, .06, .05), 'stick': (.52, .42, .28), 'sheath': (.030, .027, .026), 'lace': (.42, .36, .26), 'knife': (.09, .06, .05), 'shaft': (.25, .21, .09), 'lash': (.55, .55, .50), 'blade': (.50, .52, .55)}
def all_(K, hi):
    b, m, g = belt(K, hi); st, sk, ti = strap(K, hi); sh, kn, la = sheath(K, hi); return {'belt': b, 'mount': m, 'gem': g, 'cloth': join(cloth(K, False, hi), cloth(K, True, hi)), 'bracers': join(bracer(K, 1, hi), bracer(K, -1, hi)), 'strap': join(st, ti), 'stick': sk, 'sheath': sh, 'knife': kn, **({'lace': la} if hi else {})}
