"""Step 1e: hips with the brief, belt, aprons, bracers, anklets, collar with studs, head cloth, crown with ornament, horns in sockets, beard. Every piece is a closed shell with rounded edges. Numbers from the raw stands (review/lead_native/head.png: 963 picture points = 1 m).
Cloth is coloured in stripes in the detailed mesh, so that the clay pictures show their course."""
from shapes import *
from bones import *
import limbs, torso
PI = math.pi
def both(*e): return [Ell(np.array(c) * [k, 1, 1], r, (t[0], k * t[1], k * t[2])) for c, r, t in e for k in (1, -1)]
def interp(keys, u): k = np.array(keys, float); return PchipInterpolator(k[:, 0], k[:, 1:])(u)
def curve(pts, n, closed=False):
    p = np.array(pts, float)
    if closed: p = np.vstack([p, p[:1]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    from scipy.interpolate import CubicSpline
    s = CubicSpline(d / d[-1], p, bc_type='periodic' if closed else 'natural'); return s(np.linspace(0, 1, n, endpoint=not closed))
def gnorm(v, wrap):
    a = (np.roll(v, -1, 1) - np.roll(v, 1, 1)) if wrap else np.gradient(v, axis=1); b = np.gradient(v, axis=0); return unit(np.cross(a, b))
def shell(v, th, wrap, mat, sgn=1, mats=None, caps=(1, 1)):
    """closed shell round the sheet v (rows, columns, 3): outer face, rounded edge, inner face th behind it. mats(rows, columns) -> material of the outer and inner quads"""
    n = gnorm(v, wrap) * sgn; w = v - n * th; R, C = v.shape[:2]; M = mats if mats is not None else np.full((R - 1, C if wrap else C - 1), mat)
    vo, fo = grid(v, wrap); vi, fi = grid(w, wrap); V, F, m = [vo, vi], [fo, flip(fi) + R * C], [M.ravel(), M.ravel()]; o = 2 * R * C
    def edge(a, b, ia, ib, out, closed, mm):
        nonlocal o
        k = len(a); mid = (a + b) / 2 + out * th * .45; V.append(mid); g = [(ia[i], o + i, o + (i + 1) % k, ia[(i + 1) % k]) for i in range(k if closed else k - 1)] + [(o + i, ib[i], ib[(i + 1) % k], o + (i + 1) % k) for i in range(k if closed else k - 1)]; F.append(np.array(g)); m.append(np.r_[mm, mm]); o += k
    I = np.arange(R * C).reshape(R, C)
    if caps[0]: edge(v[0], w[0], I[0], I[0] + R * C, unit(v[0] - v[1]), wrap, M[0])
    if caps[1]: edge(v[-1], w[-1], I[-1], I[-1] + R * C, unit(v[-1] - v[-2]), wrap, M[-1])
    if not wrap: edge(v[:, 0], w[:, 0], I[:, 0], I[:, 0] + R * C, unit(v[:, 0] - v[:, 1]), False, M[:, 0]); edge(v[:, -1], w[:, -1], I[:, -1], I[:, -1] + R * C, unit(v[:, -1] - v[:, -2]), False, M[:, -1])
    return consistent(np.vstack(V), np.vstack([pad(f) for f in F]), np.concatenate(m))
def consistent(v, f, m):                                   # one winding for the whole shell, outwards
    from collections import deque
    E = defaultdict(list); f = pad(f).copy()
    for i, q in enumerate(f):
        q = [x for x in q if x >= 0]
        for a, b in zip(q, q[1:] + q[:1]): E[min(a, b), max(a, b)].append((i, a < b))
    nb_ = defaultdict(list)
    for l in E.values():
        if len(l) == 2: nb_[l[0][0]].append((l[1][0], l[0][1] == l[1][1])); nb_[l[1][0]].append((l[0][0], l[0][1] == l[1][1]))
    s = np.zeros(len(f), int)
    for r in range(len(f)):
        if s[r]: continue
        s[r] = 1; q = deque([r]); comp = [r]
        while q:
            i = q.popleft()
            for j, same in nb_[i]:
                if not s[j]: s[j] = -s[i] if same else s[i]; q.append(j); comp.append(j)
        c = np.array(comp); g = f[c].copy(); b = s[c] < 0; g[b] = flip(g[b])
        if volume(v, g) < 0: g = flip(g)
        f[c] = g
    return v, f, m
def ring(c, ax, up, prof, C, mat, sq=None):
    """closed ring (torus) round an axis: prof(th) -> list of (radius, height) points of its section, one closed loop per angle"""
    ax, f, o = limbs_frame(ax, up); th = np.arange(C) / C * TAU; rows = np.array([[c + ax * h + (f * math.cos(t) + o * math.sin(t)) * r for t in th] for r, h in []]) if False else None
    P_ = np.array([prof(t) for t in th]); v = c + P_[..., 1:2] * ax + P_[..., 0:1] * (np.cos(th)[:, None, None] * f + np.sin(th)[:, None, None] * o); n, k = v.shape[:2]; V = v.reshape(-1, 3); F = np.array([(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)]); return consistent(V, pad(F), np.full(len(F), mat))
def limbs_frame(ax, up): x = unit(np.array(ax, float)); f = np.array(up, float); f = unit(f - x * (f @ x)); return x, f, np.cross(x, f)
def rod(path, rad, S_, mat, up=(0, 0, 1), sect=None, ends=(1, 1)):
    """tube with rounded ends along path; sect(k, th): factor on the radius (rows, angles) or (a, b) half axes"""
    path = np.asarray(path, float); rad = np.asarray(rad, float); t = unit(np.gradient(path, axis=0)); f = np.array(up, float); th = np.arange(S_) / S_ * TAU; rows = []
    for k in range(len(path)):
        f = unit(f - t[k] * (f @ t[k])); o = np.cross(t[k], f); r = rad[k] * (np.ones((S_, 2)) if sect is None else sect(k, th)); rows.append(path[k] + (np.cos(th) * r[:, 0])[:, None] * f + (np.sin(th) * r[:, 1])[:, None] * o)
    v = np.array(rows); vv, ff = grid(v); n = len(vv); vv = np.vstack([vv, path[0] - t[0] * rad[0] * .35 * ends[0], path[-1] + t[-1] * rad[-1] * .35 * ends[1]]); b = (len(rows) - 1) * S_; ff = np.vstack([ff, [(n, (j + 1) % S_, j, j) for j in range(S_)], [(n + 1, b + j, b + (j + 1) % S_, b + j) for j in range(S_)]]); ff = pad([tuple(dict.fromkeys(q)) for q in ff.tolist()]); return consistent(vv, ff, np.full(len(ff), mat))
stripe = lambda x, w: np.where(np.floor(x / w) % 2 < .5, 'clothA', 'clothB')
N = lambda q, a, b: b if q > 1 else a                      # columns or rows: light, detailed
# ---- hips, brief, belt
def pelvis(q):
    E = [Ell((0, .002, .885), (.158, .120, .090))] + both(((.098, -.008, .842), (.096, .108, .088), (0, 0, 0)), ((.080, .062, .815), (.088, .078, .108), (8, 0, 0)), ((.040, -.040, .815), (.052, .075, .070), (0, 0, 0))) + [Ell((0, .0, .955), (.158, .117, .06))]
    c = np.array([0, .004, .870]); C, R = N(q, 40, 120), N(q, 17, 60); th = np.arange(C) / C * TAU; ph = np.linspace(.42, PI - .05, R); Pp, T_ = np.meshgrid(ph, th, indexing='ij'); d = np.stack([np.sin(Pp) * np.sin(T_), -np.sin(Pp) * np.cos(T_), np.cos(Pp)], -1); r = union(E, np.broadcast_to(c, (d.size // 3, 3)), d.reshape(-1, 3), .007).reshape(d.shape[:2]); v = c + d * r[..., None]
    vv, ff = grid(v); n = len(vv); b = (R - 1) * C; vv = np.vstack([vv, c + [0, 0, .03], v[-1].mean(0)]); ff = np.vstack([ff, [(n, (j + 1) % C, j, -1) for j in range(C)], [(n + 1, b + j, b + (j + 1) % C, -1) for j in range(C)]]); m = np.full(len(ff), 'cuff')
    vv[:, :2] *= (1 - .10 * ss(.932, .950, vv[:, 2]))[:, None]; vv[:, 2] = np.minimum(vv[:, 2], .955)       # up to under the belt, and out of the leg openings: there the thigh begins
    from scipy.spatial import cKDTree
    for k in (1, -1):
        l = curve(LEG, 200, True) * [k, 1, 1]; nl = unit(np.linalg.svd(l - l.mean(0))[2][2]); nl = nl * np.sign(nl @ (S['knee'] * [k, 1, 1] - l.mean(0))); d_, i = cKDTree(l).query(vv); h = ((vv - l[i]) * nl).sum(1); w = ss(.000, .014, h) * (vv[:, 0] * k > .004); hp = S['hip'] * [k, 1, 1] + [0, 0, .02]; vv = vv + (hp - vv) * .34 * w[:, None]
    return consistent(vv, pad(ff), m)
def pelvis_tree():
    if not hasattr(pelvis_tree, 't'): v, f, m = pelvis(2.5); pelvis_tree.t = Tree(v, f)
    return pelvis_tree.t
LEG = [(.176, .000, .902), (.158, -.066, .892), (.108, -.108, .868), (.058, -.108, .832), (.022, -.066, .796), (.012, -.004, .776), (.020, .070, .748), (.058, .128, .722), (.108, .130, .735), (.152, .086, .800), (.172, .044, .870)]
def leghem(q):
    """striped hem of the leg opening: a flat band lying on hip and thigh"""
    C = N(q, 26, 110); p = curve(LEG, C, True); t = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0)); v, f, m = limbs_thigh(); T_ = join((v, f, m), pelvis(2.5)); T_ = Tree(T_[0], T_[1]); c = S['hip'] + [0, 0, -.02]; rows = []
    sn = unit(np.array([-.42, .02, .90])); dirs = unit(p - c); rows = [];
    for h in (.0135, 0., -.0135):                          # three lines along the hem, each laid on the skin seen from the hip
        d = unit(p + sn * h - c); far = T_.rays(c + d * .4, -d, .4)[0]; rows.append(c + d * (.4 - np.where(far < .39, far, .28))[:, None])
    v = np.array(rows); from scipy.ndimage import gaussian_filter1d; v = np.array([gaussian_filter1d(r, C / 44, axis=0, mode='wrap') for r in v]); n = gnorm(v, True); n *= np.sign((n * unit(v - c)).sum(-1).mean()); v = v + n * .0075
    if q > 1: v = np.concatenate([v[:1] * 1, (v[:1] + v[1:2]) / 2 + n[:1] * .0008, v[1:2] + n[1:2] * .001, (v[1:2] + v[2:]) / 2 + n[1:2] * .0008, v[2:]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s = s / s[-1] * 22; M = np.tile(stripe(s, 1.), (len(v) - 1, 1)); return shell(v, .012, True, 'clothA', sgn=np.sign((gnorm(v, True) * unit(v - c)).sum(-1).mean()), mats=M)
def limbs_thigh(): p = load('Leg.L'); return p.v, p.f, 'gold'
def belt(q):
    C = N(q, 36, 160); th = np.arange(C) / C * TAU; z = np.linspace(.922, .957, N(q, 3, 7)); T_, Z = np.meshgrid(th, z); b = torso.trunk(T_[0], np.full(C, .94), mus=False); rr = np.linalg.norm(b[:, :2] - [0, 0], axis=1); ang = np.arctan2(b[:, 0], -b[:, 1]); o = np.argsort(ang); 
    a, f_, k = .1735, .1340, .1320; cy = -.001; v = np.stack([a * np.sin(T_) * np.abs(np.sin(T_)) ** -.0, cy - np.where(np.cos(T_) > 0, f_, k) * np.cos(T_), Z], -1); v[..., :2] = v[..., :2] * (1 + .012 * np.sin((Z - .922) / .035 * PI))[..., None]; M = np.tile(stripe(th, TAU / 40), (len(z) - 1, 1)); return shell(v, .012, True, 'clothA', mats=M, sgn=np.sign((gnorm(v, True) * (v * [1, 1, 0])).sum(-1).mean()))
# ---- aprons: stiff heavy cloth; the columns fall in very shallow folds
def apron(q, back):
    C, R = N(q, 5, 40), N(q, 10, 80); u = np.linspace(-1, 1, C); w = np.linspace(0, 1, R); U_, W_ = np.meshgrid(u, w); z = .950 - W_ * (.950 - (.598 if back else .552)); hw = (.125 + .026 * W_) if back else (.073 + .016 * W_); x = U_ * hw
    a, d = (.1665, .1390) if back else (.1665, .1410); y0 = d * np.sqrt(np.maximum(1 - (x / (a * (1.02 if back else 1.05))) ** 2, 0)); bulge = (.030 * ss(0, .30, W_) + .012 * W_) if back else (.012 * ss(0, .25, W_) + .020 * W_); flat = d * (1 - .30 * U_ ** 2); y = (y0 * (1 - ss(0, .5, W_)) + flat * ss(0, .5, W_)) + bulge; fold = .0026 * np.cos(U_ * PI * (3 if back else 2)) * ss(.1, .6, W_) if q > 1 else 0; y = y + fold; v = np.stack([x, y if back else -y, z], -1); M = np.repeat(stripe(np.linspace(0, 1, R - 1) * .999, 1 / (9. if back else 10.))[:, None], C - 1, 1); s = 1 if back else -1; n = gnorm(v, False); return shell(v, .010, False, 'clothA', mats=M, sgn=np.sign(n[..., 1].mean() * s))
# ---- bracer and anklet: a cuff with two rolled edges
def cuff(q, L, a, b, flare, over=.0030):
    C = N(q, 12, 80); th = np.arange(C) / C * TAU; h = b - a; s = np.array([0, .10, .22, .5, .78, .90, 1.]) if q > 1 else np.array([0, .12, .88, 1.]); bump = np.interp(s, [0, .06, .14, .24, .5, .76, .86, .94, 1], [.0, .0035, .0040, .0005, 0, .0005, .0040, .0035, 0]); from scipy.ndimage import gaussian_filter1d as gf; r0 = L.r(th, np.array([[a], [(a + b) / 2], [b]])); r0 = np.maximum(gf(r0, C / 12, axis=1, mode='wrap'), gf(r0, C / 40, axis=1, mode='wrap') + .0005); m3 = np.array([r0[0] + flare[0], r0[1] * .5 + (r0[0] + r0[2]) * .25 + flare[1], r0[2] + flare[2]]); r = np.array([[np.interp(x, [0, .5, 1], c_) for c_ in m3.T] for x in s]) + over + bump[:, None]
    prof = L.p(np.broadcast_to(th, (len(s), C)), (a + s * h)[:, None], r); n = np.sign((gnorm(prof, True) * unit(prof - L.p(0, (a + s * h)[:, None], 0.))).sum(-1).mean()); return shell(prof, .012, True, 'cuff', sgn=n)
# ---- collar
EDGE = [(0, -.196, 1.186), (.050, -.193, 1.190), (.103, -.182, 1.208), (.152, -.162, 1.246), (.198, -.142, 1.292), (.240, -.124, 1.324), (.264, -.099, 1.357), (.272, -.057, 1.390), (.273, .004, 1.401), (.272, .062, 1.390), (.264, .104, 1.356), (.240, .132, 1.322), (.190, .146, 1.296), (.137, .160, 1.256), (.083, .166, 1.231), (.040, .168, 1.222), (0, .168, 1.220)]
def collar_sheet(q, C=None, R=None):
    C = C or N(q, 40, 200); R = R or N(q, 7, 40); half = np.array(EDGE); full = np.vstack([half, half[-2:0:-1] * [-1, 1, 1]]); e = curve(full, C, True); a = np.arctan2(e[:, 0], -(e[:, 1] - .0)); 
    k = np.stack([.090 * np.sin(a), -.030 - .088 * np.cos(a) + .022 * (np.cos(a) < 0) * -np.cos(a), 1.412 - .012 * np.cos(a)], -1); k[:, 2] = 1.420 - .024 * np.maximum(np.cos(a), 0)
    u = np.linspace(0, 1, R)[:, None, None]; side = np.abs(np.sin(a)); bow = np.interp(np.abs(np.degrees(np.arctan2(np.abs(e[:, 0]), -e[:, 1]))), [0, 30, 65, 90, 120, 150, 180], [.62, .60, .50, .36, .46, .58, .60])[None, :, None]
    ho = u ** (1 - .45 * (bow - .36) / .26 * 1.); v = k[None] * (1 - ho) + e[None] * ho; v[..., 2] = (k[None, :, 2] * (1 - u[..., 0] ** (1 + 1.1 * (bow[..., 0] - .36) / .26)) + e[None, :, 2] * u[..., 0] ** (1 + 1.1 * (bow[..., 0] - .36) / .26)); return v, a
def collar(q):
    v, a = collar_sheet(q); body = join(*[(lambda p: (p.v, p.f, 'gold'))(load(n)) for n in ('Trunk', 'ShoulderCap.L', 'ShoulderCap.R')]); T_ = Tree(body[0], body[1]); n = gnorm(v, True); n *= np.sign((n * (v - [0, 0, 1.2])).sum(-1).mean())
    for _ in range(4):                                     # stays clear of chest and shoulders by the thickness of the sheet
        o = v + n * .15; t = T_.rays(o.reshape(-1, 3), (-n).reshape(-1, 3), .30)[0].reshape(v.shape[:2]); need = np.where(t < .29, .15 - t + .0150, -1.); push = np.maximum(need, 0); from scipy.ndimage import gaussian_filter; push = np.maximum(push * 0 + gaussian_filter(push, (R_ := max(v.shape[0] / 14, .6), v.shape[1] / 60), mode=('nearest', 'wrap')), push * .6); v = v + n * push[..., None]
    v = v - n * (.0125 * ss(.125, .070, np.abs(v[..., 0])) * ss(-.080, -.112, v[..., 1]) * ss(1.262, 1.300, v[..., 2]))[..., None]      # room for chin and beard when the head looks down
    if q > 1: d = np.linspace(0, 1, v.shape[0]); v = v + n * (.0030 * np.exp(-((d - .975) / .018) ** 2) + .0016 * np.exp(-((d - .80) / .012) ** 2) - .0008 * np.exp(-((d - .84) / .02) ** 2))[:, None, None]
    return shell(v, .0110, True, 'collar1', sgn=np.sign((gnorm(v, True) * (v - [0, 0, 1.2])).sum(-1).mean())), v, n
def studs(q, v, n):
    e = v[-1] * .0 + v[int(round((v.shape[0] - 1) * .90))]; ne = n[int(round((v.shape[0] - 1) * .90))]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([e, e[:1]]), axis=0), axis=1))]; K = 26; out = []; C, R = N(q, 5, 16), N(q, 2, 8)
    for i in range(K):
        x = (i + .5) / K * d[-1]; j = np.searchsorted(d, x) - 1; t = (x - d[j]) / (d[j + 1] - d[j]); p = e[j] * (1 - t) + e[(j + 1) % len(e)] * t; m = unit(ne[j]); a_, f, o = limbs_frame(m, (0.1, .2, 1)); th = np.arange(C) / C * TAU; r = .0100; rows = [p - m * .002 + (np.cos(th)[:, None] * f + np.sin(th)[:, None] * o) * r]
        for k in range(1, R): b = k / R * PI / 2; rows.append(p + m * (r * .85 * math.sin(b)) + (np.cos(th)[:, None] * f + np.sin(th)[:, None] * o) * r * math.cos(b))
        vv, ff = grid(np.array(rows)); nn = len(vv); vv = np.vstack([vv, p + m * r * .85]); ff = np.vstack([pad(ff), [((R - 1) * C + jj, (R - 1) * C + (jj + 1) % C, nn, -1) for jj in range(C)]]); ff = ff if (np.cross(vv[ff[0, 1]] - vv[ff[0, 0]], vv[ff[0, 2]] - vv[ff[0, 0]]) @ (vv[ff[0, :3]].mean(0) - p)) > 0 else flip(ff); out.append((vv, ff, 'rimg'))
    return join(*out)
# ---- head dress
CB0 = lambda y: 1.5885 + (y + .07) * .144
CB = lambda y: 1.5906 + (y + .2085) * .087
CR = lambda y: 1.6587 + (y + .222) * .149
TOP = [(.0735, -.098, 1.578), (.106, -.050, 1.585), (.111, -.005, 1.593), (.098, .038, 1.600), (.068, .064, 1.605), (.034, .074, 1.607), (0, .077, 1.608)]
TOP = [(x + .004 * ss(.0, .05, x), y, z + CB(y) - CB0(y)) for x, y, z in TOP]
LOW = [(.0760, -.092, 1.412), (.134, -.088, 1.408), (.176, -.042, 1.406), (.180, .030, 1.394), (.155, .100, 1.380), (.090, .154, 1.371), (0, .170, 1.368)]
FOLDS = 11                                                 # upright stripes behind, each one a rounded pleat; the side flaps are pieces of their own that lie over the first pleat
def headsheet(k, R, lift, belly=.017):
    """k: 0 front edge at his left temple .. 1 behind .. 2 the right front edge; rows from the crown to the shoulders"""
    m = np.where(k > 1, 2 - k, k); sg = np.where(k > 1, -1., 1.)[:, None]; T_, L_ = (np.stack([np.interp(m, np.linspace(0, 1, 200), curve(E_, 200)[:, j]) for j in range(3)], 1) for E_ in (TOP, LOW)); T_, L_ = T_ * np.c_[sg, sg * 0 + 1, sg * 0 + 1], L_ * np.c_[sg, sg * 0 + 1, sg * 0 + 1]
    u = np.linspace(0, 1, R)[:, None, None]; o = unit((T_ + L_) / 2 * [1, 1, 0] - [0, -.02, 0]); return T_[None] * (1 - u) + L_[None] * u + o[None] * (belly * np.sin(u * PI) + lift(u, k)[..., None] if callable(lift) else belly * np.sin(u * PI) + lift), u[..., 0]
def headcloth(q):
    per = 2 if q == 1 else 12; C = FOLDS * per + 1; k = np.linspace(.40, 1.60, C); R = N(q, 6, 60); f_ = (k - .40) / 1.20 * FOLDS
    v, u = headsheet(k, R, lambda u, k: -.004 + ss(.0, .45, u[..., 0]) * (.0100 * np.abs(np.sin(f_ * PI)) ** .75)[None] * (.45 + .55 * u[..., 0])); sg = lambda v: np.sign((gnorm(v, False) * (v - [0, -.05, 1.5])).sum(-1).mean()); M = np.where((np.floor((np.arange(C - 1) + .5) / per).astype(int) % 2 == 0)[None], 'clothA', 'clothB') * np.ones((R - 1, 1), dtype=object); out = [shell(v, .010, False, 'clothA', mats=M.astype(str), sgn=sg(v))]
    if q == 1: v_, f_o, m_ = out[0]; m_ = np.array(m_); m_[M.size:] = 'clothA'; out = [(v_, f_o, m_)]      # in the game mesh only the outer pleats keep their colour: rig.py splits the shading there
    for o in (0, 1):
        C = N(q, 6, 44); R = N(q, 7, 72); k = np.linspace(.0, .47, C); k = 2 - k[::-1] if o else k; e = np.abs(np.where(k > 1, 2 - k, k) / .47 * 2 - 1); v, u = headsheet(k, R, lambda u, k: .0105 - .0050 * e[None] ** 4 + (.0016 * np.abs(np.sin(u[..., 0] * 9 * PI)) ** .6 if q > 1 else .0010)); M = np.repeat(stripe((np.arange(R - 1) + .5) / (R - 1), 1 / 9.)[:, None], C - 1, 1) if q > 1 else np.full((R - 1, C - 1), 'clothA'); out.append(shell(v, .0165, False, 'clothA', mats=M, sgn=sg(v)))
    return join(*out)
def crown_ring(k, C):
    """k: 0 base .. 1 rim"""
    th = np.arange(C) / C * TAU; a, b, cy = .1125 + (.1235 - .1125) * k, .1370 + (.1375 - .1370) * k, -.0700 - .0155 * k; x, y = a * np.sin(th), cy - b * np.cos(th); return np.stack([x, y, CB(y) * (1 - k) + CR(y) * k], -1), th
def lathe(C):
    """The crown of the game mesh in one closed skin: base rim, wall, top rim, lid; every point rides on the ring of its own height, so nothing crosses and the lid lies parallel to the rim."""
    c = np.array([0, -.075, 0]); rows = []
    for k, d, h in ((.03, -.0100, -.0060), (.03, .0052, -.0066), (.03, .0080, .0010), (.03, .0010, .0085), (.985, .0008, -.0085), (.985, .0082, -.0030), (.985, .0060, .0062), (.985, -.0030, .0082), (.985, -.0092, .0010), (.985, -.0108, -.0085)):
        p, _ = crown_ring(k, C); t = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0)); ou = unit(np.cross(t, [0, 0, 1.])); ou *= np.sign((ou * (p - c)).sum(1).mean()); w = np.cross(ou, t); w *= np.sign(w[:, 2].mean()); rows.append(p + ou * d + w * h)
    rows = np.array(rows); th = np.arange(C) / C * TAU; vv, ff = grid(rows); n = len(vv); last = (len(rows) - 1) * C; vv = np.vstack([vv, rows[-1].mean(0), rows[0].mean(0) + [0, 0, .006]]); ff = np.vstack([pad(ff), [(n, last + j, last + (j + 1) % C, -1) for j in range(C)], [(n + 1, (j + 1) % C, j, -1) for j in range(C)]]);      # closed below too: whoever looks up at him leaning back saw the sky through the crown
    f, _ = tris(ff); v_ = (np.cross(vv[f[:, 1]] - vv[f[:, 0]], vv[f[:, 2]] - vv[f[:, 0]]) * (vv[f].mean(1) - [0, -.075, 1.60])).sum(); ff = ff if v_ > 0 else flip(ff)
    M = np.concatenate([np.full(C, 'rimg' if i not in (3, 8) else 'clothA') for i in range(len(rows) - 1)] + [np.full(C, 'clothA'), np.full(C, 'lining')]); return vv, pad(ff), M
def crown(q):
    if q == 1: return join(lathe(24), ornament(q))
    C = N(q, 28, 144); R = N(q, 3, 24); k = np.linspace(.0, 1, R); v = np.array([crown_ring(x, C)[0] for x in k]); c = np.array([0, -.075, 0]); inn = lambda x, d: (lambda p: np.c_[p[:, :2] + unit((p - c)[:, :2]) * -d, p[:, 2]])(crown_ring(x, C)[0]); rows = list(v) + [inn(1., .011), inn(.90, .0135)]      # flat lid, 9 mm below the rim
    rows = np.array(rows); th = np.arange(C) / C * TAU; vv, ff = grid(rows); M = [np.tile(stripe(th, TAU / 24), (R - 1, 1)).ravel(), np.full(C, 'rimg'), np.full(C, 'rimg')]
    n = len(vv); last = (len(rows) - 1) * C; f0 = rows[-1].mean(0); b0 = v[0].mean(0) + [0, 0, .02]; vv = np.vstack([vv, f0, b0]); ff = np.vstack([ff, [(n, last + j, last + (j + 1) % C, -1) for j in range(C)], [(n + 1, (j + 1) % C, j, -1) for j in range(C)]]); M += [stripe(th, TAU / 24), np.full(C, 'lining')]; o = [consistent(vv, pad(ff), np.concatenate(M))]
    for kk, r in ((.03, .0078), (.985, .0082)):            # rims
        p, _ = crown_ring(kk, C); t = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0)); up = np.array([0, 0, 1.]); ou = unit(np.cross(t, up)); ou *= np.sign((ou * (p - c)).sum(1).mean()); w = np.cross(ou, t); K = N(q, 6, 14); a = np.arange(K) / K * TAU + PI / 6; vv = p[:, None] + (np.cos(a)[:, None] * ou[:, None] * r + np.sin(a)[:, None] * w[:, None] * r) ; vv = vv - [0, 0, 1.70 * 0]; F = [(i * K + j, ((i + 1) % C) * K + j, ((i + 1) % C) * K + (j + 1) % K, i * K + (j + 1) % K) for i in range(C) for j in range(K)]; o.append(consistent(vv.reshape(-1, 3), pad(F), np.full(len(F), 'rimg')))
    return join(*o, ornament(q))
def ornament(q):
    # ornament in front: a standing oval plate with a raised middle
    p0, p1 = crown_ring(.02, 4)[0][0], crown_ring(1.03, 4)[0][0]; up = unit(p1 - p0); n_ = unit(np.cross((1, 0, 0), up)); n_ = n_ if n_[1] < 0 else -n_; H_ = np.linalg.norm(p1 - p0) / 2; c0 = (p0 + p1) / 2; K, R = N(q, 10, 48), N(q, 2, 16); rows = []
    for t in np.linspace(1, .0, R, endpoint=False): a = np.arange(K) / K * TAU; ex = 2 / 2.8; x = .0195 * t * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** ex; y = H_ * t * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** ex; z = .0100 + .0055 * (1 - t ** 4) - (.0025 * math.exp(-((t - .68) / .07) ** 2) if q > 1 else 0); rows.append(c0 + x[:, None] * [1, 0, 0] + y[:, None] * up + z * n_)
    rows = [rows[0] - n_ * .014] + rows; vv, ff = grid(np.array(rows)); nn = len(vv); vv = np.vstack([vv, c0 + n_ * .0160]); ff = np.vstack([pad(ff), [((len(rows) - 1) * K + j, (len(rows) - 1) * K + (j + 1) % K, nn, -1) for j in range(K)]]); s_ = (np.cross(vv[ff[-1, 1]] - vv[ff[-1, 0]], vv[ff[-1, 2]] - vv[ff[-1, 0]]) @ n_) > 0; return vv, ff if s_ else flip(ff), 'rimg'
HORN = [(.106, -.046, 1.594), (.128, -.047, 1.599), (.150, -.046, 1.613), (.1635, -.042, 1.636), (.1665, -.034, 1.662), (.1625, -.025, 1.685), (.1560, -.017, 1.7030)]
def horn(q): n = N(q, 8, 40); p = curve(HORN, n); u = np.linspace(0, 1, n); return rod(p, np.interp(u, [0, .15, .4, .7, .9, 1], [.0190, .0190, .0165, .0110, .0058, .0016]), N(q, 7, 24), 'ivory')
def socket(q):
    n = N(q, 5, 26); p = curve([HORN[0], HORN[1], (.139, -.0468, 1.605)], 30); u = np.linspace(0, 1, n); r = np.interp(u, [0, .55, .72, .86, 1], [.0245, .0235, .0262, .0262, .0215]); return rod(p[(u * 29).round().astype(int)], r, N(q, 9, 28), 'rimg', ends=(1, -.2))
BEARD = [(0, -.1660, 1.4300), (0, -.1785, 1.4060), (0, -.1880, 1.3800), (0, -.1970, 1.3540), (0, -.2070, 1.3300), (0, -.2200, 1.3100)]
def beard(q):
    n = N(q, 8, 70); p = curve(BEARD, n); u = np.linspace(0, 1, n); wd = .0225 + .0070 * u; dp = .0165 + .0045 * u; B = 6; bump = (.0024 * np.abs(np.sin(u * B * PI)) ** .6 - .0012) if q > 1 else 0 * u
    def sect(k, th): e = 2 / 3.2; c, s = np.cos(th), np.sin(th); q_ = 1 / (np.abs(c) ** 3.2 + np.abs(s) ** 3.2) ** (1 / 3.2); tw = .0012 * math.cos(u[k] * B * TAU) * np.sign(s) if q > 1 else 0; return np.c_[q_ * (dp[k] + bump[k]), q_ * (wd[k] + bump[k] + tw)]
    v, f, m = rod(p, np.ones(n), N(q, 8, 40), 'clothA', up=(0, -1, 0), sect=sect, ends=(.008 / .35, .008 / .35)); z = (v[pad(f)[:, 0]][:, 2] + v[pad(f)[:, 2]][:, 2]) / 2; m = stripe((1.430 - z) / .120 + .001, 1 / 6.); return v, f, m
def save(n, D, L_):
    for s in (1, -1) if n[-1] == '+' else (1,):
        (v, f, m), (lv, lf, lm) = D, L_; m, lm = (np.full(len(b), a) if isinstance(a, str) else a for a, b in ((m, f), (lm, lf)))
        if s < 0: v, f = mirror(v, f); lv, lf = mirror(lv, lf)
        Part(n.rstrip('+') + (('.L' if s > 0 else '.R') if n[-1] == '+' else ''), v, f, m, lv, lf, lm).save()
    print(n, 'detail', len(tris(D[1])[0]), 'game', len(tris(L_[1])[0]))
if __name__ == '__main__':
    for n, fn in (('Pelvis', pelvis), ('LegHem+', leghem), ('Belt', belt), ('ApronFront', lambda q: apron(q, 0)), ('ApronBack', lambda q: apron(q, 1)), ('Bracer+', lambda q: cuff(q, limbs.FORE, .155, .253, (.0038, .0022, .0038))), ('Anklet+', lambda q: cuff(q, limbs.SHIN, .236, .343, (.001, 0, .001))),
                  ('HeadCloth', headcloth), ('Crown', crown), ('Horn+', horn), ('Socket+', socket), ('Beard', beard)): save(n, fn(2.5), fn(1.))
    (c, v, n), (cl, vl, nl) = collar(2.5), collar(1.); save('Collar', c, cl); save('Studs', studs(2.5, v, n), studs(1., v, n))
