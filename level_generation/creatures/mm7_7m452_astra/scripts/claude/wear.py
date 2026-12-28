"""Step 4: everything he wears, built on the real surface of the body (man.npz): doublet and skirt with four slits, fleece at the armholes and hem, belt with buckle, bracers with
low studs, knitted hose, boots, topknot, eyes. Dense meshes, kept for the bake: work/claude/high.npz (part|v, part|f quads or triangles, part|w weights, part|q weight of the reduction)."""
from geo import *
import skel
from limb import Limb, Trunk, folds, clip
from scipy.ndimage import gaussian_filter, gaussian_filter1d, distance_transform_edt, map_coordinates
from scipy.spatial import cKDTree
d = np.load(P / 'work/claude/man.npz'); V, F, W, G, EYE = d['v'].astype(float), d['f'], d['W'].astype(float), d['G'], d['eye']; B = skel.rest(); IX = skel.IX; N = len(skel.NAMES); pi = math.pi; rng = np.random.default_rng(452); MX = np.array([-1., 1, 1]); OUT = {}
j_ = lambda n: B[IX[n]]
def one(n, *jw):
    w = np.zeros((n, N)); [w.__setitem__((slice(None), IX[a]), w[:, IX[a]] + b) for a, b in jw]; return w / np.maximum(w.sum(1), 1e-9)[:, None]
def put(name, v, f, w, q=1.): OUT[name] = (np.asarray(v, float), np.asarray(f, int), w / np.maximum(w.sum(1), 1e-9)[:, None], np.broadcast_to(np.asarray(q, float), len(v)).copy())
def gridf(R, S, close=True): i = np.arange(R - 1)[:, None] * S; s = np.arange(S if close else S - 1)[None]; t = (s + 1) % S; return np.stack([i + s, i + t, i + S + t, i + S + s], -1).reshape(-1, 4)
def out_(v, f, c=None):
    """faces outward (closed or nearly closed part, seen from its middle)"""
    t = tri(f); n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); q = v[t].mean(1) - (v.mean(0) if c is None else c); return f if (n * q).sum() > 0 else f[:, ::-1]
arm = W[:, [i for n, i in IX.items() if any(k in n for k in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]].sum(1); leg = W[:, [i for n, i in IX.items() if any(k in n for k in ('Thigh', 'Calf', 'Foot', 'Toe'))]].sum(1); hd = W[:, IX['B_Head']]
# arms: widths across the limb measured on the native bitmap (limbs.py): upper arm wider from the front, forearm stronger all round, both run out at shoulder, elbow and hand
for s_ in 'LR':
    S_0, E_0, H_0 = j_(f'B_{s_}_UpperArm'), j_(f'B_{s_}_Forearm'), j_(f'B_{s_}_Hand'); on = arm * ((V[:, 0] > 0) == (s_ == 'L'))
    for a_, b_, prof, fr, si in ((S_0, E_0, ([-.1, .10, .35, .75, 1.0, 1.12], [0, 0, 1, 1, .45, 0]), .15, 0.), (E_0, H_0, ([-.12, 0, .22, .55, .82, 1.0], [0, .40, 1, 1, .90, .12]), .37, .37)):
        ln_ = np.linalg.norm(b_ - a_); ax_ = un(b_ - a_); t_ = (V - a_) @ ax_; k_ = np.interp(t_ / ln_, *prof, left=0, right=0) * on; q_ = V - a_ - t_[:, None] * ax_; k_ = k_ * (np.linalg.norm(q_, axis=1) < .12); y_ = un(np.array([0, 1., 0]) - ax_ * ax_[1]); x_ = np.cross(ax_, y_); V = V + (k_ * fr * (q_ @ x_))[:, None] * x_ + (k_ * si * (q_ @ y_))[:, None] * y_
nk = np.exp(-((V[:, 2] - 1.462) / .030) ** 2) * ss(.115, .075, np.abs(V[:, 0])) * (arm < .05); V[:, 1] += nk * .08 * (V[:, 1] + .012)      # the neck a little deeper at its base
ch_ = ss(1.25, 1.30, V[:, 2]) * ss(1.44, 1.39, V[:, 2]) * ss(-.03, -.08, V[:, 1]) * ss(.20, .14, np.abs(V[:, 0]))      # the edge of the doublet does not follow the shoulder into a spike
for s_ in 'LR':
    for m_ in (f'B_{s_}_Clavicle', f'B_{s_}_UpperArm'): t_ = W[:, IX[m_]] * ch_ * .55; W[:, IX[m_]] -= t_; W[:, IX['B_Spine2']] += t_
for s_ in 'LR':      # the wrist bends in front of the bracer, not inside it
    E_0, H_0 = j_(f'B_{s_}_Forearm'), j_(f'B_{s_}_Hand'); ax_ = un(H_0 - E_0); t_ = (V - H_0) @ ax_; on = ((V[:, 0] > 0) == (s_ == 'L')) & (arm > .5) & (np.linalg.norm(V - H_0, axis=1) < .12); c_ = [i for n, i in IX.items() if n.startswith(f'B_{s_}_') and ('Hand' in n or 'Finger' in n)]; h_ = W[:, c_].sum(1); g_ = np.where(on, np.minimum(1, ss(-.014, .030, t_) / np.maximum(h_, 1e-6)), 1); W[:, IX[f'B_{s_}_ForearmTwist']] += h_ * (1 - g_); W[:, c_] *= g_[:, None]
full = Tree(V, F); core = Tree(V, F[(arm[F].max(1) < .30) & (V[F][:, :, 2].min(1) > .70)])
def noise(shape, s, seed, wrap=(1, 0)): r = np.random.default_rng(seed).normal(size=shape); g = gaussian_filter(r, s, mode=tuple('wrap' if k else 'nearest' for k in wrap)); return g / g.std()
def trunkw(z, x):
    c1, c2, c3 = ss(.96, 1.05, z), ss(1.06, 1.17, z), ss(1.17, 1.29, z); w = np.zeros((len(z), N)); w[:, IX['B_Pelvis']] = 1 - c1; w[:, IX['B_Spine']] = c1 * (1 - c2); w[:, IX['B_Spine1']] = c1 * c2 * (1 - c3); w[:, IX['B_Spine2']] = c1 * c2 * c3; k = .42 * ss(1.24, 1.36, z) * ss(.09, .17, np.abs(x)); w *= (1 - k)[:, None]; w[:, IX['B_L_Clavicle']] += k * (x > 0); w[:, IX['B_R_Clavicle']] += k * (x <= 0); return w
# ---- doublet: polar map of the trunk, holes of the arms closed, widths of the sprite ------------------------------------------------------------
S_ = 360; an = np.linspace(0, 2 * pi, S_, endpoint=False); zz = np.linspace(.90, 1.42, 261); yc = -.004
def raymap(z): Z, A = np.meshgrid(z, an, indexing='ij'); o = np.stack([0 * A, 0 * A + yc, Z], -1).reshape(-1, 3); q = np.stack([np.sin(A), -np.cos(A), 0 * A], -1).reshape(-1, 3); r = core.ray(o, q, .6)[0].reshape(Z.shape); return r
R = raymap(zz); bad = ~np.isfinite(R) | (np.abs(np.sin(an))[None] * np.nan_to_num(R, nan=9) > .178)
for i in range(len(zz)):
    b = bad[i]
    if b.any() and not b.all(): k = np.flatnonzero(~b); R[i, b] = np.interp(an[b], np.r_[an[k] - 2 * pi, an[k], an[k] + 2 * pi], np.tile(R[i, k], 3), period=None)
R = np.minimum(R, .20); base = gaussian_filter(R, (3, 3), mode=('nearest', 'wrap')); hull = gaussian_filter(np.maximum(base, gaussian_filter(base, (10, 14), mode=('nearest', 'wrap'))), (4, 5), mode=('nearest', 'wrap')); R = .45 * base + .55 * hull + .007
wid = np.interp(zz, [.90, .945, .985, 1.03, 1.10, 1.18, 1.24, 1.36, 1.40], [.176, .166, .158, .1545, .163, .174, .177, .172, .170]); hw_ = np.abs(np.sin(an)[None] * R).max(1); sc = gaussian_filter1d(wid / hw_, 6); xs = 1 + (sc - 1)[:, None] * np.sin(an)[None] ** 2; R = R * xs
Zg, Ag = np.meshgrid(zz, an, indexing='ij'); da = lambda a0: (Ag - a0 + pi) % (2 * pi) - pi
# cloth and body forms: pecs, midline, abs, spine, shoulder blades drawn a little stronger than they show through cloth; pull folds at the belt
G2 = lambda a0, z0, sa, sz: np.exp(-(da(a0) / sa) ** 2 - ((Zg - z0) / sz) ** 2)
pil = lambda x, w: np.clip(1 - (np.abs(x) / w) ** 2.4, 0, 1) ** .7                    # a muscle under tight cloth: full in the middle, a soft crease at its border
def relief(k):
    """chest, belly, flank and back muscles of one side as they press through the tunic, metres"""
    x = da(0) * k; low = 1.196 + .030 * np.clip(x / 1.0, 0, 1.2) ** 2; h = .0150 * ss(.02, .16, x) * ss(1.16, .86, x) * ss(low - .006, low + .026, Zg) * ss(1.375, 1.30, Zg) * (1 - .25 * np.clip((x - .5) / .6, 0, 1)); h -= .0050 * np.exp(-((Zg - low + .010) / .0095) ** 2) * ss(.03, .15, x) * ss(1.10, .85, x)
    for z0, w_, am in ((1.153, .0235, .0100), (1.106, .0225, .0102), (1.059, .0225, .0088)): w1 = .155 - .25 * (1.153 - z0); h += am * np.clip(1 - np.abs((x - .165) / w1) ** 3, 0, 1) * np.exp(-(np.abs(Zg - z0 - .010 * (x - .16)) / (w_ * .78)) ** 2.6)
    h -= .0060 * np.exp(-((x - .365 - .10 * (Zg - 1.10)) / .050) ** 2) * ss(1.02, 1.06, Zg) * ss(1.19, 1.16, Zg)
    for z0 in (1.178, 1.142, 1.106): h += .0055 * np.exp(-((x - .74 - .8 * (z0 - 1.14)) / .20) ** 2) * np.exp(-((Zg - z0 + .055 * (x - .78)) / .0105) ** 2)
    y = da(pi) * -k; h += .0125 * np.exp(-((y - .78) / .30) ** 2 - ((Zg - 1.215 - .05 * (y - .7)) / .070) ** 2) + .0125 * np.exp(-((y - .52 - 1.6 * (Zg - 1.31)) / .20) ** 2 - ((Zg - 1.305) / .045) ** 2) - .0035 * np.exp(-((y - .60) / .30) ** 2 - ((Zg - 1.252 - .06 * (y - .5)) / .012) ** 2) + .0105 * np.exp(-((y - .22) / .10) ** 2 - ((Zg - 1.095) / .075) ** 2); return h * ss(1.012, 1.045, Zg)
R += relief(1) + relief(-1); R += -.0060 * G2(0, 1.27, .045, .085) - .0080 * G2(0, 1.11, .035, .070) - .0150 * G2(pi, 1.17, .07, .15)
fr_ = np.zeros_like(R); r0 = np.random.default_rng(7)
for q in range(46):                                                        # gathers that run out of the belt upward
    a0 = r0.uniform(0, 2 * pi); h = r0.uniform(.035, .10); lean = r0.uniform(-.25, .25); fr_ += r0.uniform(.0010, .0026) * np.exp(-((da(a0 + 0) - lean * (Zg - 1.02) / .1) / r0.uniform(.035, .065)) ** 2) * ss(1.022 + h, 1.022, Zg) * ss(1.0, 1.03, Zg)
for q in range(12):                                                       # soft cross folds at the flanks
    s_ = r0.choice([-1, 1]); a0 = s_ * r0.uniform(1.0, 2.1); z0 = r0.uniform(1.06, 1.18); t_ = r0.uniform(-.09, .09); fr_ += r0.uniform(.0012, .0026) * np.exp(-((Zg - z0 - t_ * da(a0)) / .0085) ** 2 - (da(a0) / .38) ** 2)
Bd = raymap(zz); Bd = np.where(np.isfinite(Bd) & (np.abs(np.sin(an))[None] * np.nan_to_num(Bd, nan=9) < .172), Bd + .0060, 0); R = np.maximum(R, gaussian_filter(np.where(Bd > 0, np.maximum(Bd, R), R), (3, 3), mode=('nearest', 'wrap'))); R = np.maximum(R, Bd)
R += .015 * np.clip(-np.cos(an), 0, 1)[None] * ss(.96, 1.04, Zg) * ss(1.37, 1.27, Zg) + .010 * np.clip(np.cos(an), 0, 1)[None] ** 2 * ss(.98, 1.05, Zg) * ss(1.20, 1.10, Zg)      # depth of the bitmap's side view
R += fr_ - .0035 * ss(1.035, 1.015, Zg) * ss(.92, .955, Zg); R = gaussian_filter(R, (1.2, 1.2), mode=('nearest', 'wrap'))
def Rd(a, z): a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); return map_coordinates(np.pad(R, ((0, 0), (0, 1)), mode='wrap'), [np.clip((np.asarray(z) - zz[0]) / (zz[1] - zz[0]), 0, len(zz) - 1), (np.asarray(a) % (2 * pi)) / (2 * pi) * S_], order=1)
pol = lambda a, r, z: np.stack([np.sin(a) * r, yc - np.cos(a) * r, z + 0 * a], -1)
top = 1.362 + .048 * ss(1.5, 2.15, np.abs((an + pi) % (2 * pi) - pi)) - .030 * np.exp(-((np.abs((an + pi) % (2 * pi) - pi) - 1.45) / .35) ** 2)      # straight in front, a little higher behind, lower in the armpit
nu = 230; u = np.linspace(0, 1, nu); A2 = np.tile(an, (nu, 1)); Z2 = .925 + (top[None] - .925) * u[:, None]; r2 = Rd(A2, Z2)
edge = np.clip((top[None] - Z2) / .019, 0, 1); r2 = r2 + .0026 * ss(1, .8, edge) - .0032 * np.exp(-((edge - 1) / .12) ** 2)      # stitched border at the top
rows = pol(A2, r2, Z2); lip = np.stack([pol(an, r2[-1] - .002, top + .003), pol(an, r2[-1] - .007, top + .002), pol(an, r2[-1] - .010, top - .012), pol(an, r2[-1] - .012, top - .035)]); rows = np.concatenate([rows, lip]); v = rows.reshape(-1, 3); f = gridf(len(rows), S_); f = out_(v[:nu * S_], f[:(nu - 1) * S_]); f = np.vstack([f, gridf(len(rows), S_)[(nu - 1) * S_:][:, ::1 if (f[0] == gridf(2, S_)[0]).all() else -1]]); 
def shared(v, Pv, Pw, cap, sig=.014, k=48):
    """weights taken over from the surface it lies on (mean of the neighbours); the share of the upper arm is capped, the rest goes to the collar bone"""
    d, i = cKDTree(Pv).query(v, k=k); g = np.exp(-((d - d[:, :1]) / sig) ** 2); w = (Pw[i] * g[..., None]).sum(1) / g.sum(1)[:, None]
    for s in 'LR':
        c = [i_ for n, i_ in IX.items() if n.startswith(f'B_{s}_') and any(q in n for q in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]; a = w[:, c].sum(1); w[:, c] = 0; b = np.minimum(a, cap if np.isscalar(cap) else cap); w[:, IX[f'B_{s}_UpperArm']] = b; w[:, IX[f'B_{s}_Clavicle']] += a - b
    for n in ('B_Neck', 'B_Head'): w[:, IX['B_Spine2']] += w[:, IX[n]] * (n == 'B_Head'); w[:, IX[n]] *= n != 'B_Head'
    return w
tw = trunkw(v[:, 2], v[:, 0]); m_ = ss(1.235, 1.335, v[:, 2])[:, None]; put('Doublet', v, f, tw * (1 - m_) + shared(v, V, W, .22) * m_)
# ---- skirt: four panels, open slits, lining ---------------------------------------------------------------------------------------------------
HEM, BELT0, BELT1 = .792, .945, 1.022; NODE = [(0, 'Front'), (36, 'Apron'), (82, 'Skirt'), (117, 'Vent'), (146, 'Vent'), (180, 'SkirtBack')]
def skirtw(a, z):
    a = np.degrees((a + pi) % (2 * pi) - pi); m = np.abs(a); t = ss(.948, .892, z); w = np.zeros((len(a), N)); w[:, IX['B_Pelvis']] = 1 - t; x = [q[0] for q in NODE]
    for i, (_, n) in enumerate(NODE): u_ = np.interp(m, x, np.eye(len(x))[i]) * t; n in ('Front', 'SkirtBack') and w.__setitem__((slice(None), IX[n]), w[:, IX[n]] + u_); n in ('Front', 'SkirtBack') or [w.__setitem__((slice(None), IX[n + s]), w[:, IX[n + s]] + u_ * ((a > 0) if s == 'L' else (a <= 0))) for s in 'LR']
    return w
SL = [math.radians(q) for q in (36.5, 143.5, 216.5, 323.5)]
def Rs(a, z):
    t = np.clip((.965 - z) / (.965 - HEM), 0, 1); r_ = Rd(a, np.maximum(z, .960)); hx, hy = .184, .143; e = (np.abs(np.sin(a) / hx) ** 2.3 + np.abs(np.cos(a) / hy) ** 2.3) ** (-1 / 2.3); fl = .0045 * np.sin(a * 11 + .8 * np.sin(a * 3)) + .003 * np.sin(a * 23 + 1.) ; return r_ * (1 - t ** .85) + (e + fl * t) * t ** .85
zs_ = np.linspace(HEM - .01, .97, 40); LEG = V + vnorm(V, tri(F)) * .0035; Lt = Tree(LEG, F[(arm[F].max(1) < .05) & (V[F][:, :, 2].max(1) < 1.02) & (V[F][:, :, 2].min(1) > .70)]); Zh, Ah = np.meshgrid(zs_, an, indexing='ij'); dh = np.stack([np.sin(Ah), -np.cos(Ah), 0 * Ah], -1).reshape(-1, 3); oh = np.stack([0 * Ah, 0 * Ah + yc, Zh], -1).reshape(-1, 3) + dh * .5; th_ = Lt.ray(oh, -dh, .49)[0].reshape(Zh.shape); Rh = np.where(np.isfinite(th_), .5 - th_, 0) + .0065; Rh = np.maximum(gaussian_filter(Rh, (3, 10), mode=('nearest', 'wrap')), Rh)
Rs0 = Rs
def Rs(a, z): a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); h_ = map_coordinates(np.pad(Rh, ((0, 0), (0, 1)), mode='wrap'), [np.clip((z - zs_[0]) / (zs_[1] - zs_[0]), 0, 39), (a % (2 * pi)) / (2 * pi) * S_], order=1); s_ = Rs0(a, z); k_ = .024; return np.maximum(s_, h_) + k_ / 4 * np.clip(1 - np.abs(s_ - h_) / k_, 0, 1) ** 2      # never inside the thighs
def panels(off, nz=80, na=70, flip=False):
    vs, fs, ws, o = [], [], [], 0
    for k in range(4):
        a0, a1 = SL[k - 1] - (2 * pi if k == 0 else 0), SL[k]; z = np.linspace(HEM, .966, nz); g_ = (-.0010 + .0100 * ss(.944, .80, z)) / np.interp(z, [HEM, .966], [.19, .16]); u_ = np.linspace(0, 1, na); A_ = (a0 + g_)[:, None] * (1 - u_) + (a1 - g_)[:, None] * u_; Z_ = np.tile(z[:, None], (1, na)); ed = np.minimum(u_, 1 - u_) * (a1 - a0) * .18; r_ = Rs(A_, Z_) + off + (.0022 * ss(.010, .005, ed) - .0030 * np.exp(-(ed / .0022) ** 2))[None] * (off == 0) + .003 * ss(.93, .80, Z_) * np.exp(-(ed / .02) ** 2); v = pol(A_, r_, Z_).reshape(-1, 3); f = gridf(nz, na, False); f = f if not flip else f[:, ::-1]; vs.append(v); fs.append(f + o); ws.append(skirtw(A_.ravel(), Z_.ravel())); o += len(v)
    return np.vstack(vs), np.vstack(fs), np.vstack(ws)
v, f, w = panels(0); t = tri(f[:10]); n = np.cross(v[t[0, 1]] - v[t[0, 0]], v[t[0, 2]] - v[t[0, 0]]); fl = (n @ (v[t[0]].mean(0) - [0, yc, .85])) < 0; f = f[:, ::-1] if fl else f; put('Skirt', v, f, w); v, f, w = panels(-.0105, 24, 24); LV, LF, LW = v, (f if fl else f[:, ::-1]), w; o0, e0 = OUT['Skirt'][0], []       # the rim between cloth and lining
nz, na, mz, ma = 80, 70, 24, 24; rv, rf, rw, o = [], [], [], 0
for k in range(4):
    a_ = o0[k * nz * na:(k + 1) * nz * na].reshape(nz, na, 3); b_ = v[k * mz * ma:(k + 1) * mz * ma].reshape(mz, ma, 3); wa = OUT['Skirt'][2][k * nz * na:(k + 1) * nz * na].reshape(nz, na, N); z_ = np.linspace(0, 1, nz)
    for col, sg in ((0, 1), (-1, -1)): q = np.stack([np.interp(z_, np.linspace(0, 1, mz), b_[:, col, c]) for c in range(3)], 1); x = np.stack([a_[:, col], q], 1).reshape(-1, 3); g = gridf(nz, 2, False); rv.append(x); rw.append(np.repeat(wa[:, col], 2, 0)); n = np.cross(x[1] - x[0], x[2] - x[0]); want = pol(np.array([SL[k] if sg < 0 else SL[k - 1]]), np.array([.2]), np.array([.85]))[0] - x[0]; t_ = np.cross(x[2] - x[0], [x[0][0], x[0][1] - yc, 0]); t_ = t_ * np.sign(t_ @ (x[0] - a_[0, na // 2])); ft = tri(g[:1]); fn = np.cross(x[ft[0, 1]] - x[ft[0, 0]], x[ft[0, 2]] - x[ft[0, 0]]); rf.append((g if fn @ t_ > 0 else g[:, ::-1]) + o); o += len(x)
put('Lining', np.vstack([LV] + rv), np.vstack([LF, np.vstack(rf) + len(LV)]), np.vstack([LW] + rw))
# ---- wool: tufts as leaning cones over a strip (along, around) ----------------------------------------------------------------------------------
def wool(U, T, L, H, n, seed, size=.011, wrapu=True):
    """height 0..1 of tufts on a strip of length L and girth H (metres)"""
    g = np.random.default_rng(seed); c = np.c_[g.uniform(0, L, n), g.uniform(0, H, n)]; di = g.uniform(-pi, pi, n); p = np.c_[U.ravel(), T.ravel()]; pts = np.vstack([c + [i * L, j * H] for i in ((-1, 0, 1) if wrapu else (0,)) for j in (-1, 0, 1)]); m = len(pts) // n; di = np.tile(di, m); am = np.tile(g.uniform(.55, 1, n), m); q, k = cKDTree(pts).query(p, k=9); h = np.zeros(len(p))
    for c_ in range(9): e = p - pts[k[:, c_]]; a = di[k[:, c_]]; x, y = e[:, 0] * np.sin(a) + e[:, 1] * np.cos(a), e[:, 0] * np.cos(a) - e[:, 1] * np.sin(a); r_ = np.sqrt((x / 1.35 + size * .22) ** 2 + y ** 2) / size; h = np.maximum(h, am[k[:, c_]] * np.clip(1 - r_, 0, 1) ** .62 * (1 + .10 * np.cos(y / size * 16)))
    return h.reshape(U.shape)
def fleece(ctrl, wd, th, name, seed, wfun, lift=.006, nu=520, nt=120, surf=None, close=True, amp=.0105):
    """a fur trim: a flat oval that lies on the surface under it, with an uneven edge"""
    c = np.asarray(ctrl, float); c = spline(np.vstack([c, c[:1]]) if close else c, 400); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; uu = np.linspace(0, L[-1], nu + (1 if close else 0))[:nu]; c = np.stack([np.interp(uu, L, c[:, k]) for k in range(3)], 1); m = 'wrap' if close else 'nearest'; sm = lambda x, s: gaussian_filter1d(x, s, axis=0, mode=m)
    _, _, q, _, n = surf.near(c, 1.); n = un(sm(n, 26)); sg = ((c - q) * n).sum(1); c = sm(q, 15) + n * lift; t = un(np.gradient(np.vstack([c[-2:], c, c[:2]]), axis=0)[2:-2]) if close else un(np.gradient(c, axis=0)); n = un(n - t * (n * t).sum(1)[:, None]); b = np.cross(t, n); th_ = np.linspace(0, 2 * pi, nt, endpoint=False); U, T = np.meshgrid(uu, th_, indexing='ij'); wob = 1 + .10 * noise((nu, 2), (9, .4), seed, (close, 1))[:, :1] + .05 * noise((nu, 2), (3, .4), seed + 5, (close, 1))[:, :1]
    if not close: e_ = np.minimum(uu, L[-1] - uu); wob = wob * (.35 + .65 * np.sqrt(np.clip(e_ / .012, 0, 1)))[:, None]
    ca, sa = np.cos(T), np.sin(T); w_ = wd / 2 * wob; h_ = th * wob; H = 2 * (wd + th) * .82; w2 = np.maximum(wool(U, T / (2 * pi) * H, L[-1], H, int(L[-1] * H / 1.0e-4), seed, size=.0100, wrapu=close), .72 * wool(U, T / (2 * pi) * H, L[-1], H, int(L[-1] * H / .35e-4), seed + 3, size=.0062, wrapu=close)); out = np.clip(.35 + sa, 0, 1) ** .6; lat = np.sign(ca) * np.abs(ca) ** .85 * w_; up = np.where(sa > 0, np.abs(sa) ** .8 * h_, -np.abs(sa) * .004); k = (w2 - .30) * amp * (.35 + .65 * out); v = c[:, None] + b[:, None] * (lat + ca * k)[..., None] + n[:, None] * (up + np.maximum(sa, 0) * k)[..., None]; v = v.reshape(-1, 3)
    f = np.vstack([gridf(nu, nt)] + ([np.stack([np.full(nt, (nu - 1) * nt) + np.arange(nt), (nu - 1) * nt + (np.arange(nt) + 1) % nt, (np.arange(nt) + 1) % nt, np.arange(nt)], 1)] if close else []))
    if not close: v = np.vstack([v, c[0], c[-1]]); i = np.arange(nt); j = (i + 1) % nt; z0, z1 = nu * nt, nu * nt + 1; f = np.vstack([f, np.stack([z0 + 0 * i, j, i, i], 1), np.stack([z1 + 0 * i, (nu - 1) * nt + i, (nu - 1) * nt + j, (nu - 1) * nt + j], 1)])
    t_ = tri(f[:nu]); nn_ = np.cross(v[t_[:, 1]] - v[t_[:, 0]], v[t_[:, 2]] - v[t_[:, 0]]); q_ = v[t_].mean(1) - c[(t_[:, 0] // nt).clip(0, nu - 1)]; f = f if (nn_ * q_).sum() > 0 else f[:, ::-1]; return v, f, wfun(v), 1.
FUR = {}
def pelt(ctrl, wd, th, name, seed, wfun, pitch, surf, lift=.006, close=True, jag=.34, sag=0., rows=(-1., -.52, 0., .52, 1.), dense=(560, 90), under=-.003, conform=1.):
    """a strip of long wool in broad overlapping tufts: two tiers on each side of the crest, the tips of the lower tier stand between those of the upper one. The strip follows the
    surface under it, its edges are ragged, its underside is closed. The game mesh is the same form taken at the tips and between them, so nothing has to be reduced."""
    c = np.asarray(ctrl, float); c = spline(np.vstack([c, c[:1]]) if close else c, 400); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; g = np.random.default_rng(seed); m = 'wrap' if close else 'nearest'; sm = lambda x, s: gaussian_filter1d(x, s, axis=0, mode=m)
    n_ = max(3, int(round(L[-1] / pitch))); st = np.cumsum(g.uniform(.62, 1.42, n_)); st = np.r_[0, st] / st[-1] * L[-1]; am = g.uniform(.15, 1., (4, n_ + 2)); lean = g.normal(0, .17 * pitch, (4, n_ + 2));  hi = g.uniform(.80, 1.12, n_ + 2); pk = g.uniform(.36, .64, n_)
    if close: am[:, n_:] = am[:, :2]; lean[:, n_:] = lean[:, :2]; hi[n_:] = hi[:2]
    def tuft(u, off):
        """share 0..1 of the way from the gap between two tufts to a tip, and the number of the tuft; off = half a tuft for the other tier"""
        x = (np.interp(u, st, np.arange(n_ + 1)) + off); i = np.floor(x).astype(int); f = x - i; i = i % n_ if close else np.clip(i, 0, n_); q = pk[i % n_]; x_ = np.where(f < q, 1 - f / q, (f - q) / (1 - q)); return 1 - x_ ** 1.25, i
    uu = np.linspace(0, L[-1], 400); _, _, q, _, n = surf.near(c, 1.); n = un(sm(n, 20)); C0 = sm(q, 11) + n * lift; T0 = un(np.gradient(np.vstack([C0[-2:], C0, C0[:2]]), axis=0)[2:-2]) if close else un(np.gradient(C0, axis=0)); n = un(n - T0 * (n * T0).sum(1)[:, None]); b_ = np.cross(T0, n)
    def shape(u, S, fine):
        """points at u along the strip and S across it (-1 .. 1 on top, |S| > 1: underside back to the middle)"""
        i3 = lambda x: np.stack([np.interp(u, uu, x[:, k]) for k in range(3)], -1); cc_, nn, bb = i3(C0), un(i3(n)), un(i3(b_)); aS = np.abs(S); lo_ = (S > 0).astype(int); f0, i0 = tuft(u, 0.); f1, i1 = tuft(u, .5); low_ = 1 - jag * (1 - f0) - .40 * (1 - am[lo_, i0]); up_ = (1 - jag * 1.25 * (1 - f1) - .34 * (1 - am[2 + lo_, i1])) * .66
        top = np.clip(aS, 0, 1); lat = np.where(top < .52, top / .52 * up_, up_ + (top - .52) / .48 * (low_ - up_)); h = np.interp(top, [0, .20, .40, .50, .52, .56, .62, .80, .92, 1.], [1., .97, .86, .72, .62, .55, .55, .45, .30, .08]) * ((.76 if fine else .58) + (.24 if fine else .42) * np.where(top < .52, f1, f0) * np.clip(top / .3, 0, 1) ** .5) * np.where(top < .52, hi[i1], hi[i0])
        if not close: e_ = np.minimum(u, L[-1] - u); k_ = .55 + .45 * np.sqrt(np.clip(e_ / .012, 0, 1)); lat = lat * k_; h = h * k_
        und = aS > 1; lat = np.where(und, lat * (2 - aS), lat); lat = lat * np.sign(S + 1e-9) * wd / 2; tt_ = np.cross(bb, nn); ln_ = lean[np.where(aS < .52, 2 + lo_, lo_), np.where(aS < .52, i1, i0)] * np.clip(top, 0, 1) ** 1.6 * (1 - und); p = cc_ + bb * lat[..., None] - tt_ * ln_[..., None]; o = p + nn * .045; d_ = surf.ray(o.reshape(-1, 3), -nn.reshape(-1, 3), .110)[0].reshape(lat.shape); hs = np.where(np.isfinite(d_), .045 - d_, -.030); hs = np.clip(hs, -.030, .012) * conform * np.clip(np.abs(lat) / (wd * .22), 0, 1)
        if fine: k1 = noise(u.shape, (1.3, 9), seed + 7, (close, 0)); k2 = noise(u.shape, (2.6, 7), seed + 8, (close, 0)); k3 = noise((u.shape[0], 2), (1.5, .3), seed + 9, (close, 0))[:, lo_[0]]; h = h + (np.abs(k1) ** .7 * np.sign(k1) * .0011 + k2 * .0013) / th * (1 - und) * np.clip(1.25 - top, 0, 1); p = p + bb * (np.sign(S) * k3 * .0022 * np.clip((top - .3) / .7, 0, 1) * (1 - und))[..., None]      # single locks and strands, their ends uneven
        z = np.where(und, under * (aS - 1) + .0004, h * th); hs = gaussian_filter(hs, (2.0, .1), mode='wrap' if close else 'nearest') if not fine else gaussian_filter(hs, (8, 2), mode=('wrap' if close else 'nearest', 'nearest')); return p + nn * (hs + z)[..., None] + np.array([0, 0, -1.]) * (sag * np.clip(top, 0, 1) ** 2 * (1 - und))[..., None]
    out = []
    for fine in (True, False):
        if fine: us = np.linspace(0, L[-1], dense[0] + (0 if close else 1), endpoint=not close); s_ = np.r_[np.linspace(-1, 1, dense[1]), 1.5, 2., -1.5]
        else: us = np.sort(np.r_[st[:-1], st[:-1] + pk * np.diff(st)]); us = us if close else np.r_[us, L[-1]]; s_ = np.r_[np.array(rows), 2.]
        U, S_ = np.meshgrid(us, s_, indexing='ij')
        if fine: P_ = shape(U, S_, True)
        else: P_ = shape(U, np.where(np.abs(np.abs(S_) - .52) < 1e-6, np.sign(S_) * .5199, S_), False)
        nu_, nt_ = len(us), len(s_); v = P_.reshape(-1, 3); f = gridf(nu_, nt_); i = np.arange(nt_); j = (i + 1) % nt_
        if close: f = np.vstack([f, np.stack([(nu_ - 1) * nt_ + i, (nu_ - 1) * nt_ + j, j, i], 1)])
        else: v = np.vstack([v, P_[0].mean(0), P_[-1].mean(0)]); z0 = nu_ * nt_; f = np.vstack([f, np.stack([0 * i + z0, j, i, i], 1), np.stack([0 * i + z0 + 1, (nu_ - 1) * nt_ + i, (nu_ - 1) * nt_ + j, (nu_ - 1) * nt_ + j], 1)])
        t_ = tri(f); t_ = t_[(t_[:, 0] != t_[:, 1]) & (t_[:, 1] != t_[:, 2]) & (t_[:, 0] != t_[:, 2])]; ce = np.vstack([np.repeat(P_.mean(1), nt_, 0), v[nu_ * nt_:]]); nn_ = np.cross(v[t_[:, 1]] - v[t_[:, 0]], v[t_[:, 2]] - v[t_[:, 0]]); t_ = t_ if (nn_ * (v[t_].mean(1) - ce[t_[:, 0]])).sum() > 0 else t_[:, ::-1]
        if not fine: q_ = np.cross(v[t_[:, 1]] - v[t_[:, 0]], v[t_[:, 2]] - v[t_[:, 0]]); u_ = np.minimum(t_.min(1) // nt_, nu_ - 1); nq = np.stack([np.interp(us, uu, n[:, k]) for k in range(3)], -1)[u_]; top_ = (t_ % nt_ < len(rows)).all(1); print('wool', name, len(t_), 'triangles, folded over on top:', int((((q_ * nq).sum(1) < 0) & top_).sum()))
        out.append((v, t_, wfun(v)))
    return out
dt = OUT['Doublet']; keep = (arm[F].max(1) < .97) & (V[F][:, :, 2].min(1) > 1.12); shell = Tree(np.vstack([dt[0], V]), np.vstack([tri(dt[1]), tri(F[keep]) + len(dt[0])]))
from roll import roll
RING = np.array([[.184, .004, 1.448], [.174, -.080, 1.416], [.164, -.118, 1.345], [.162, -.104, 1.285], [.174, -.054, 1.246], [.177, .030, 1.238], [.182, .116, 1.274], [.179, .145, 1.345], [.182, .098, 1.424]])
for s, k in (('L', 1), ('R', -1)):
    m = np.array([k, 1, 1])
    def fw(v): x = v * m; o = ss(.165, .225, x[:, 0]); dw = shared(v, dt[0], dt[2], .30); sw = shared(v, V, W, .34); u = (ss(1.33, 1.40, x[:, 2]) * ss(.10, .16, x[:, 0]))[:, None]; w = dw * (1 - u) + sw * u; return w
    hi_, lw_ = roll(RING * m, shell, fw, 31, .033, .032, .014, .0275, 8, bump=.125, thin=(1.245, 1.36, .66)); put('Fleece' + s, *hi_); FUR['Fleece' + s] = lw_
hem, heml = [], []; sk = Tree(OUT['Skirt'][0], OUT['Skirt'][1])
for k in range(4): a0, a1 = SL[k - 1] - (2 * pi if k == 0 else 0), SL[k]; g_ = .0035 / .19; a_ = np.linspace(a0 + g_, a1 - g_, 26); z = np.full(26, HEM + .014); h_, l_ = roll(pol(a_, Rs(a_, z), z), sk, lambda v: skirtw(np.arctan2(v[:, 0], -(v[:, 1] - yc)), v[:, 2]), 61 + k, .0215, .0130, .0165, .031, 7, close=False, conform=0., mid=np.array([0, yc, 0]), curl=.0072, amp=.0028, bump=.13); hem.append(h_); heml.append(l_)
for H_, D_ in ((hem, None), (heml, 1)):
    o = np.cumsum([0] + [len(h[0]) for h in H_]); q_ = (np.vstack([h[0] for h in H_]), np.vstack([h[1] + a for h, a in zip(H_, o)]), np.vstack([h[2] for h in H_])); D_ or put('Hem', *q_); D_ and FUR.__setitem__('Hem', q_)
# ---- belt, buckle --------------------------------------------------------------------------------------------------------------------------------
zb = np.linspace(BELT0, BELT1, 27); rb = np.maximum(Rd(an[None], zb[:, None]), Rs(np.tile(an, (27, 1)), np.tile(zb[:, None], (1, S_)))); rl = np.linspace(0, 1, 27)[:, None]; b0_, b1_ = rb[:3].mean(0), Rd(an, np.full(S_, BELT1)); rl_ = b0_ * (1 - rl) + b1_ * rl; b0_, b1_ = [gaussian_filter1d(q, 4, mode='wrap') + .0024 for q in (b0_, b1_)]; rbz = lambda z: b0_ + (b1_ - b0_) * np.clip((z - BELT0) / (BELT1 - BELT0), -.1, 1.1); rb = (b0_ + b1_) / 2; 
for n_ in ('Doublet', 'Skirt', 'Lining'):                                          # what lies under the belt is pressed flat by it
    v = OUT[n_][0]; a_ = np.arctan2(v[:, 0], -(v[:, 1] - yc)) % (2 * pi); r_ = np.hypot(v[:, 0], v[:, 1] - yc); t_ = (v[:, 2] - BELT0) / (BELT1 - BELT0); lim = (np.interp(a_, np.r_[an, 2 * pi], np.r_[b0_, b0_[0]]) * (1 - t_) + np.interp(a_, np.r_[an, 2 * pi], np.r_[b1_, b1_[0]]) * t_) - .0010 - (.004 if n_ == 'Lining' else 0) + .02 * np.clip(-t_ - .02, 0, 1) + .05 * np.clip(t_ - 1.0, 0, 1); s_ = np.where((t_ > -.25) & (t_ < 1.25), np.minimum(1, lim / r_), 1); v[:, 0] *= s_; v[:, 1] = yc + (v[:, 1] - yc) * s_
prof = [(BELT0 + .006, -.026), (BELT0 + .003, -.005), (BELT0, 0), (BELT0 + .0005, .0040), (BELT0 + .004, .0056), (BELT0 + .007, .0050), (BELT0 + .010, .0058)] ; mid = [(z, .0058 + .0012 * math.sin(pi * (z - BELT0) / (BELT1 - BELT0))) for z in np.linspace(BELT0 + .012, BELT1 - .012, 24)]; prof = prof + mid + [(BELT0 + BELT1 - z, r) for z, r in prof[::-1]]
wear_ = noise((len(prof), S_), (1.5, 5), 3, (0, 1)) * .00035; rows = np.stack([pol(an, rbz(z) + r + wear_[i], z + .0012 * np.sin(an * 3 + 1)) for i, (z, r) in enumerate(prof)]); hole = np.zeros((len(prof), S_))
for q in range(5): a0 = -.22 - .125 * q; P0 = pol(np.array([a0]), np.interp(a0 % (2 * pi), an, rb), np.array([.9835]))[0]; dd = np.linalg.norm(rows - P0, axis=-1); hole += .0050 * ss(.0085, .0050, np.sqrt(np.maximum(dd ** 2 - .0062 ** 2, 0)))
rows = np.stack([pol(an, np.hypot(rows[i, :, 0], rows[i, :, 1] - yc) - hole[i], rows[i, :, 2]) for i in range(len(prof))]); v = rows.reshape(-1, 3); f = out_(v, gridf(len(prof), S_)); put('Belt', v, f, one(len(v), ('B_Pelvis', .62), ('B_Spine', .38))); ib = np.arange(24) * 15; ir = [0, 2, 6, len(prof) - 7, len(prof) - 3, len(prof) - 1]; bl_ = np.stack([pol(an[ib], (rbz(prof[i][0]) + prof[i][1] + (.0016 if i not in (0, len(prof) - 1) else 0))[ib], prof[i][0] + .0012 * np.sin(an[ib] * 3 + 1)) for i in ir]); FUR['Belt'] = (bl_.reshape(-1, 3), tri(gridf(len(ir), 24) if (f[0] == gridf(2, S_)[0]).all() else gridf(len(ir), 24)[:, ::-1]), one(len(ir) * 24, ('B_Pelvis', .62), ('B_Spine', .38)))
rbe = lambda a: np.interp(np.asarray(a) % (2 * pi), np.r_[an, 2 * pi], np.r_[rb, rb[0]]); parts = []
def sweep(pts, w_, h_, nor, close=True, n=120, S=14):
    """flat bar with round edges along a curve on the belt; nor: outward normals function of the point"""
    c = spline(np.vstack([pts, pts[:1]]) if close else np.asarray(pts, float), n + 1)[:n if close else n + 1]; t = un(np.roll(c, -1, 0) - np.roll(c, 1, 0)) if close else un(np.gradient(c, axis=0)); nn = nor(c); nn = un(nn - t * (nn * t).sum(1)[:, None]); b = np.cross(t, nn); a = np.linspace(0, 2 * pi, S, endpoint=False); ca, sa = np.cos(a), np.sin(a); sq = lambda x: np.sign(x) * np.abs(x) ** .6; r = c[:, None] + b[:, None] * (sq(ca) * w_ / 2)[None, :, None] + nn[:, None] * (sq(sa) * h_ / 2)[None, :, None]; v = r.reshape(-1, 3); m = len(c); f = gridf(m, S)
    i = np.arange(S); f = np.vstack([f, np.stack([(m - 1) * S + i, (m - 1) * S + (i + 1) % S, (i + 1) % S, i], 1)]) if close else f
    if not close: v = np.vstack([v, c[0], c[-1]]); q = (i + 1) % S; f = np.vstack([f, np.stack([m * S + 0 * i, q, i, i], 1), np.stack([m * S + 1 + 0 * i, (m - 1) * S + i, (m - 1) * S + q, (m - 1) * S + q], 1)])
    t_ = tri(f[:S * 3]); nx = np.cross(v[t_[:, 1]] - v[t_[:, 0]], v[t_[:, 2]] - v[t_[:, 0]]); return v, f if (nx * (v[t_].mean(1) - c[(t_[:, 0] // S).clip(0, m - 1)])).sum() > 0 else f[:, ::-1]
bn = lambda c: np.stack([c[:, 0], c[:, 1] - yc, 0 * c[:, 2]], 1); rz_ = lambda a, z: (lambda t, q: q[0] * (1 - t) + q[1] * t)((np.asarray(z) - BELT0) / (BELT1 - BELT0), [np.interp(np.asarray(a) % (2 * pi), np.r_[an, 2 * pi], np.r_[b, b[0]]) for b in (b0_, b1_)]); onb = lambda a, z, o_: pol(np.asarray(a, float), rz_(a, z) + o_, np.asarray(z, float))
def rect(a0, a1, z0, z1, o_, r=.18, n=9): x, z = [], []; [(x.append(np.linspace(-1, 1, n)[1:-1] if s else np.full(n - 2, k)), z.append(np.full(n - 2, k) if s else np.linspace(-1, 1, n)[1:-1])) for s, k in ((1, -1), (0, 1))]; x += [-x[0], np.full(n - 2, -1.)]; z += [np.full(n - 2, 1.), -z[1]]; x, z = np.concatenate(x), np.concatenate(z); return onb((a0 + a1) / 2 + (a1 - a0) / 2 * x, (z0 + z1) / 2 + (z1 - z0) / 2 * z, o_)
BA = (-.24, .20); parts = [sweep(rect(BA[0], BA[1], BELT0 - .006, BELT1 + .006, .0105), .0125, .0085, bn, n=160), sweep(onb(np.linspace(BA[1] - .005, BA[0] - .015, 9), np.full(9, .9835), .0115 + .0035 * np.sin(np.linspace(0, pi, 9))), .0095, .0075, bn, close=False, n=50), sweep(onb([BA[1] - .02, BA[1] - .02, BA[1] - .02], [BELT0 + .004, .9835, BELT1 - .004], [.0095, .0095, .0095]), .012, .009, bn, close=False, n=20), sweep(rect(.40, .485, BELT0 - .003, BELT1 + .003, .0085), .0085, .0055, bn, n=120)]
o = np.cumsum([0] + [len(q[0]) for q in parts]); v = np.vstack([q[0] for q in parts]); put('Buckle', v, np.vstack([q[1] + a for q, a in zip(parts, o)]), one(len(v), ('B_Pelvis', .62), ('B_Spine', .38)))
def gauss_rows(a): from scipy.ndimage import gaussian_filter1d as g1; return g1(a, 4, axis=0, mode='nearest')
# ---- bracers and studs -----------------------------------------------------------------------------------------------------------------------------
fore = F[arm[F].min(1) > .5]
for s, k in (('L', 1), ('R', -1)):
    e, h = j_(f'B_{s}_Forearm'), j_(f'B_{s}_Hand'); ln = np.linalg.norm(h - e); ax = un(h - e); tf = Tree(V, fore[V[fore].mean(1)[:, 0] * k > 0]); Lm = Limb([e + ax * .06, e + ax * ln * .6, e + ax * (ln + .012)], np.array([0, -1., 0]), tf, n=120, S=144, rmax=.07, blur=(5, 5)); x0, x1 = Lm.len - .136, Lm.len - .025; nx = 90; x = np.linspace(x0, x1, nx); a = np.linspace(0, 2 * pi, 144, endpoint=False); X_, A_ = np.meshgrid(x, a, indexing='ij'); u_ = (X_ - x0) / (x1 - x0)
    # stiff leather: smooth ovals from rim to rim, wider at both mouths so that arm and hand stand free in them
    r = Lm.R(X_, A_); q_ = np.fft.rfft(r, axis=1); q_[:, 3:] = 0; lo_ = np.fft.irfft(q_, 144, axis=1); lo_ += .6 * np.maximum(0, (r - lo_).max(1, keepdims=True)); lo_ = gauss_rows(lo_); r = lo_ + .0050 + .0022 * ss(.22, 0, u_) + .0062 * ss(.80, 1., u_); base_ = r.copy()
    st = np.zeros_like(r)
    for c_, w_ in ((.20, .085), (.77, .085)): st += ss(w_ + .02, w_, np.abs(u_ - c_)) * .0030                             # two straps over the leather
    roll = .0016 * (np.exp(-(u_ / .035) ** 2) + np.exp(-((1 - u_) / .035) ** 2)); cr = noise(r.shape, (2.2, 7), 11, (0, 1)) * .0006 + noise(r.shape, (6, 3), 13, (0, 1)) * .0004; r = r + st + roll + cr * (st < .001) * ss(0, .06, u_) * ss(1, .94, u_); th = .0052; ski = lambda x_: Lm.R(np.full(144, x_), a) - .0065
    rows = np.concatenate([np.stack([Lm.point(np.full(144, x0 + .030), a, ski(x0 + .030)), Lm.point(np.full(144, x0 + .012), a, base_[0] - th), Lm.point(np.full(144, x0 + .0008), a, base_[0] - th * .9)]), Lm.point(X_, A_, r), np.stack([Lm.point(np.full(144, x1 - .0008), a, base_[-1] - th * .9), Lm.point(np.full(144, x1 - .012), a, base_[-1] - th), Lm.point(np.full(144, x1 - .030), a, ski(x1 - .030))])]); v = rows.reshape(-1, 3); f = gridf(len(rows), 144); t_ = tri(f[60 * 144:61 * 144]); nn_ = np.cross(v[t_[:, 1]] - v[t_[:, 0]], v[t_[:, 2]] - v[t_[:, 0]]); fl_ = (nn_ * (v[t_].mean(1) - Lm.at(x[60]))).sum() > 0; put('Cuff' + s, v, f if fl_ else f[:, ::-1], one(len(v), (f'B_{s}_ForearmTwist', 1)))
    ia = np.round(np.arange(14) * 144 / 14).astype(int) % 144; iu = [int(round(q * (nx - 1))) for q in (.0, .30, .55, .66, 1.)]; low_ = np.concatenate([rows[[0, 2]][:, ia], np.stack([rows[3 + i][ia] for i in iu]), rows[[-3, -1]][:, ia]]); low_[[0, -1]] = low_[[0, -1]].mean(1, keepdims=True) + .62 * (low_[[0, -1]] - low_[[0, -1]].mean(1, keepdims=True)); f = gridf(len(low_), 14); lf_ = tri(f if fl_ else f[:, ::-1]); eg_ = {tuple(x) for x in np.vstack([lf_[:, [0, 1]], lf_[:, [1, 2]], lf_[:, [2, 0]]])}; i_ = np.arange(14); j_n = (i_ + 1) % 14; cap_ = np.stack([j_n, i_, np.full(14, len(low_) * 14)], 1); cap_ = cap_ if (0, 1) in eg_ else cap_[:, [1, 0, 2]]; FUR['Cuff' + s] = (np.vstack([low_.reshape(-1, 3), low_[0].mean(0)]), np.vstack([lf_, cap_]), one(len(low_) * 14 + 1, (f'B_{s}_ForearmTwist', 1)))      # closed across the arm inside the elbow mouth: a bent elbow opens a view into it      # the game mesh of the bracer: the same rims with 14 sides
    vs, fs, o = [], [], 0
    for row, c_ in enumerate((.20, .77)):
        for q in range(7):
            a_ = 2 * pi * (q + .5 * row) / 7; xq = x0 + c_ * (x1 - x0); ri = float(np.interp((c_), np.linspace(0, 1, nx), r[:, int(round(a_ / (2 * pi) * 144)) % 144])); c = Lm.point(np.array([xq]), np.array([a_]), np.array([ri]))[0]; _, f_, b_ = Lm.frame(np.array([xq])); n_ = un(math.cos(a_) * f_[0] + math.sin(a_) * b_[0]); t1 = un(np.cross(n_, ax)); t2 = np.cross(n_, t1); rr = np.array([1.1, 1.0, .92, .70, .40, .15]) * .0066; hh = np.array([-.62, .06, .30, .62, .84, .93]) * .0042; th = np.linspace(0, 2 * pi, 16, endpoint=False); rw = c + n_ * hh[:, None, None] + rr[:, None, None] * (np.cos(th)[None, :, None] * t1 + np.sin(th)[None, :, None] * t2); vv = np.vstack([rw.reshape(-1, 3), c + n_ * .0040]); ff = gridf(6, 16); ff = np.vstack([ff, np.stack([80 + np.arange(16), 80 + (np.arange(16) + 1) % 16, np.full(16, 96), np.full(16, 96)], 1)]); vs.append(vv); fs.append(out_(vv, ff, c - n_ * .01) + o); o += len(vv)
    v = np.vstack(vs); put('Stud' + s, v, np.vstack(fs), one(len(v), (f'B_{s}_ForearmTwist', 1)))
# ---- hose: the legs of the body with a skin of knit ----------------------------------------------------------------------------------------------------
nor = vnorm(V, tri(F)); z = V[:, 2]; kn = np.zeros(len(V)); hv = V + nor * .0035
for s, k in (('L', 1), ('R', -1)):
    H0, K0, F0 = j_(f'B_{s}_Thigh'), j_(f'B_{s}_Calf'), j_(f'B_{s}_Foot'); L2 = lambda p: np.stack([(p[:, 0] - K0[0]) * k, p[:, 1] - K0[1], p[:, 2] - K0[2]], 1); q = L2(V); on = V[:, 0] * k > 0; a = np.arctan2(q[:, 0], -q[:, 1])
    for z0, tl, am_ in ((-.055, .10, .0028), (-.025, -.12, .0026), (.055, .10, .0022), (.095, -.08, .0018), (-.085, -.06, .0020)): kn += on * am_ * np.exp(-((q[:, 2] - z0 - tl * q[:, 0]) / .008) ** 2) * (.35 + .65 * np.abs(np.sin(a * .5)))
    for z0, tl, am_ in ((.400, .5, .0030), (.375, .42, .0026), (.345, .30, .0020)): kn += on * am_ * np.exp(-((q[:, 2] - z0 - tl * (q[:, 0] - .02)) / .009) ** 2) * np.exp(-((q[:, 0] + .03) / .05) ** 2)
hv = hv + nor * kn[:, None]; E = edges(F); 
for s, k in (('L', 1), ('R', -1)):                                                 # under the skirt the thigh is drawn slimmer, so that the cloth does not have to climb over it when he strides
    H0, K0 = j_(f'B_{s}_Thigh'), j_(f'B_{s}_Calf'); on = V[:, 0] * k > 0; t = (V[:, 2] - K0[2]) / (H0[2] - K0[2]); c = K0 + (H0 - K0) * t[:, None]; g_ = 1 - .28 * ss(.785, .87, z) * ss(.99, .94, z); n_ = 1 - .075 * np.exp(-((z - .450) / .055) ** 2); hv = np.where(on[:, None], c + (hv - c) * np.stack([g_ * n_, g_, 1 + 0 * g_], 1), hv)      # n_: knee and below it as narrow from the front as in the native bitmap
hv = smooth(hv, E, 3, .4, ss(.80, .92, z)); fz = V[F][:, :, 2]; h_ = F[(fz.min(1) > .285) & (fz.max(1) < .990) & (arm[F].max(1) < .02)]; vv, ff, ww = compact(hv, h_, W); ww = ww.copy()                                      # the crease of the hip: in front, under the skirt, the trousers stay with the pelvis; a thigh that comes up level no longer pushes up under the belt
for s_ in 'LR': i_ = IX[f'B_{s_}_Thigh']; keep_ = 1 - ss(.80, .925, vv[:, 2]) * ss(.03, -.03, vv[:, 1]); d_ = ww[:, i_] * (1 - np.clip(keep_ / np.maximum(ww[:, i_], 1e-6), 0, 1)) ; ww[:, i_] -= d_; ww[:, IX['B_Pelvis']] += d_
put('Hose', vv, np.array(ff), ww)
# ---- skin: head, neck, shoulders, arms to under the bracers, hands ----------------------------------------------------------------------------------------
a = np.arctan2(V[:, 0], -(V[:, 1] - yc)); tp = np.interp(a % (2 * pi), np.r_[an, 2 * pi], np.r_[top, top[0]]); vis = np.where(arm > .30, 1., np.where((z > tp - .085) | ((np.abs(V[:, 0]) > .125) & (z > 1.15) & (z < 1.40)), 1., 0.))
for s, k in (('L', 1), ('R', -1)): e, h = j_(f'B_{s}_Forearm'), j_(f'B_{s}_Hand'); t = ((V - e) @ un(h - e)); ln = np.linalg.norm(h - e); vis = np.where((V[:, 0] * k > .3) & (t > ln - .070) & (t < ln - .058) & (arm > .5), 0., vis)
rr_ = np.hypot(V[:, 0], V[:, 1] - yc); lim_ = Rd(a, np.clip(V[:, 2], .92, 1.38)) - .0150; un_ = (V[:, 2] < tp - .004) & (np.abs(V[:, 0]) < .162) & (arm < .75) & (rr_ > lim_); V[un_, :2] = np.c_[V[un_, 0], V[un_, 1] - yc] * (lim_ / rr_)[un_][:, None] + [0, yc]; print('skin drawn under the doublet', un_.sum())
fs_ = F[vis[F].max(1) > .5]; q = 1 + 5 * np.clip(hd, 0, 1) * (V[:, 1] < -.08) + 2.5 * np.clip(W[:, [i for n, i in IX.items() if 'Finger' in n]].sum(1), 0, 1); vv, ff, ww, qq = compact(V, fs_, W, q); put('Skin', vv, np.array(ff), ww, qq)
# ---- eyes --------------------------------------------------------------------------------------------------------------------------------------------------
v, f = [], []; r = .0128
for s, k in enumerate((1, -1)): m = np.array([k, 1, 1]); c = EYE * m; th = np.linspace(0, 1.25, 12); ph = np.linspace(0, 2 * pi, 24, endpoint=False); rw = c + r * np.stack([np.sin(th)[:, None] * np.cos(ph), -np.cos(th)[:, None] + 0 * ph, np.sin(th)[:, None] * np.sin(ph)], -1); vv = rw.reshape(-1, 3); ff = gridf(12, 24); ff = out_(vv, ff, c); f.append(ff + len(vv) * s); v.append(vv)
put('Eye', np.vstack(v), np.vstack(f), one(2 * len(v[0]), ('B_Head', 1)))
np.savez(P / 'work/claude/wear_a.npz', **{f'{n}|{c}': q for n, p_ in OUT.items() for c, q in zip('vfwq', p_)}); np.savez(P / 'work/claude/fur_low.npz', **{f'{n}|{c}': q for n, p_ in FUR.items() for c, q in zip('vfw', p_)}); print({n: len(p_[1]) for n, p_ in OUT.items()}, 'game mesh typed in:', {n: len(p_[1]) for n, p_ in FUR.items()})
