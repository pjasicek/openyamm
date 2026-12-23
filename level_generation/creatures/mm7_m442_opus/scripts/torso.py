"""Step 1b: vest with trim, stand collar, tapes and toggles, blouse body, sash. Cut from the suit along exact curves, so every cloth
edge is clean. High surfaces; the objects named *Plain are the unsplit cloth that low.py thins. Writes work/torso.blend."""
exec(open(__file__.replace('torso.py', 'helpers.py')).read())
v0, f0, n0 = dense(keep=lambda c: abs(c.x) < .26 and .84 < c.z < 1.44, levels=2); print('dense', len(v0))
SB = BVHTree.FromPolygons(v0.tolist(), f0.tolist())
# ---- cloth spans the hollows: front depth of the trunk as a height map, made convex across and partly downwards
GX, GZ = np.linspace(-.20, .20, 101), np.linspace(.90, 1.40, 126); Y = np.full((len(GZ), len(GX)), np.nan)
for i, z in enumerate(GZ):
    for j, x in enumerate(GX):
        h = SB.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))
        if h[0] and h[3] < .72: Y[i, j] = -.6 + h[3]
def hull(x, y):
    ok = np.isfinite(y); p = np.c_[x[ok], y[ok]]; h = []
    for q in p:
        while len(h) > 1 and np.cross(np.array(h[-1]) - h[-2], q - h[-2]) <= 0: h.pop()
        h.append(q)
    h = np.array(h); r = np.interp(x, h[:, 0], h[:, 1]); r[~ok] = np.nan; return r
from scipy_free import gauss2                              # local helper
HX = np.array([hull(GX[abs(GX) <= .135], r[abs(GX) <= .135]) if 1.0 < GZ[i] < 1.33 else r[abs(GX) <= .135] for i, r in enumerate(Y)]); H2 = Y.copy(); H2[:, abs(GX) <= .135] = HX
k = (GZ > 1.00) & (GZ < 1.34); H3 = H2.copy()
for j in range(len(GX)):
    if abs(GX[j]) < .15 and np.isfinite(H2[k, j]).all(): H3[k, j] = .35 * H2[k, j] + .65 * hull(GZ[k], H2[k, j])
fill = np.where(np.isfinite(H3), H3, np.nanmax(H3)); H3 = np.where(np.isfinite(H3), gauss2(fill, 1.6), np.nan); H2 = np.where(np.isfinite(H2), gauss2(np.where(np.isfinite(H2), H2, 0), 1.0), np.nan)
def bil(G, x, z):
    a = np.clip((x - GX[0]) / (GX[1] - GX[0]), 0, len(GX) - 1.001); b = np.clip((z - GZ[0]) / (GZ[1] - GZ[0]), 0, len(GZ) - 1.001); i, j = b.astype(int), a.astype(int); u, w = a - j, b - i
    return G[i, j] * (1 - u) * (1 - w) + G[i, j + 1] * u * (1 - w) + G[i + 1, j] * (1 - u) * w + G[i + 1, j + 1] * u * w
def span(v, n, G, amount=1.0):
    y = bil(G, v[:, 0], v[:, 2]); w = ss(.150, .115, np.abs(v[:, 0])) * ss(.1, -.35, n[:, 1]) * ss(1.02, 1.07, v[:, 2]) * ss(1.335, 1.29, v[:, 2]) * amount; d = np.where(np.isfinite(y), np.minimum(y - v[:, 1], 0), 0); v = v.copy(); v[:, 1] += d * w; return v
def poly(pts, x, z, n_=400):
    """Signed distance in the front view to an open curve; positive on its left side (the cloth)."""
    c = spline(np.c_[pts, np.zeros(len(pts))], n_)[:, :2]; p = np.c_[x, z]; best = np.full(len(p), 9.); sg = np.ones(len(p))
    for a, b in zip(c[:-1], c[1:]):
        d = b - a; t = np.clip((p - a) @ d / (d @ d), 0, 1); e = p - a - np.outer(t, d); r = np.hypot(*e.T); m = r < best - 1e-9; best[m] = r[m]; sg[m] = np.sign(d[0] * e[m, 1] - d[1] * e[m, 0] + 1e-12)
    return best * sg
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)
def smin(a, b, k): return -smax(-a, -b, k)
def armhole(v, qx, low=1.128):
    x = np.abs(v[:, 0]); return smin(smax(-((x - qx) * .986 + (v[:, 2] - 1.31) * .17), low - v[:, 2], .045), .157 + .035 * ss(1.225, 1.29, v[:, 2]) - x, .012)
def neckline(v, dz=0): return 1.322 + dz + (v[:, 1] + .06) * .42 - v[:, 2]
EDGE = [(.043, 1.40), (.036, 1.325), (.029, 1.285), (.025, 1.235), (.024, 1.185), (.029, 1.142), (.044, 1.112), (.072, 1.086), (.112, 1.066), (.160, 1.057), (.24, 1.055)]
def vest_field(v):
    x = np.abs(v[:, 0]); fr = poly(EDGE, x, v[:, 2]); bk = v[:, 2] - 1.055; w = ss(-.035, .012, v[:, 1]); return fr * (1 - w) + bk * w
# ---- vest
v = span(v0, n0, H3) ; n = normals(v, f0); n = lap(n, f0, 6); n /= np.linalg.norm(n, axis=1)[:, None]
az = np.arctan2(v[:, 0], -v[:, 1]); fold = .0016 * noise(az * 2.2, v[:, 2] * 26, 5, 6) + .0024 * np.exp(-((v[:, 2] - 1.10) / .035) ** 2) * np.sin(9 * az + 60 * v[:, 2]) * ss(-.02, .02, v[:, 1])
flare = .010 * ss(1.13, 1.055, v[:, 2])                    # the short hem stands off the blouse
vv = v + n * (.0085 + fold + flare)[:, None]
vv = lap(vv, f0, 4); sv, sn, sa = vest_field(vv), neckline(vv), armhole(vv, .141, 1.138); s = np.minimum(np.minimum(sv, sn), sa)
V, F, SV, SN, SA = clip(vv, f0, s, sv, sn, sa); V, F, SV, SN, SA = largest(V, F, SV, SN, SA); V = smooth_loops(V, F, 10); N = normals(V, F)
from mathutils.kdtree import KDTree
kind = lambda i: 'n' if SN[i] < .0012 and SN[i] <= min(SV[i], SA[i]) + 1e-6 else 'a' if SA[i] < SV[i] else 'e'
bd = [(V[a] * (1 - q) + V[b_] * q, kind(a)) for l in loops(F) for a, b_ in zip(l, l[1:] + l[:1]) for q in np.linspace(0, 1, max(2, int(np.linalg.norm(V[a] - V[b_]) / .0006)) + 1)[:-1]]
def dist(kind):
    P_ = [p for p, k in bd if k == kind]; t = KDTree(len(P_)); [t.insert(p, i) for i, p in enumerate(P_)]; t.balance(); return np.array([t.find(p)[2] for p in V])
dE, dA, dN = dist('e'), dist('a'), dist('n'); band = np.maximum(.0210 - dE, .0165 - dA); band = lap(band, F, 8)      # > 0: white trim
prof = ss(0, .0020, band) * .0042 - .0010 * np.exp(-((band + .0006) / .0010) ** 2)
stitch = -.0005 * np.exp(-((np.minimum(dE, dA + .002) - .0170) / .0008) ** 2) * (band > 0) - .0005 * np.exp(-((np.minimum(dE, dA + .002) - .0045) / .0008) ** 2)
VP = V + N * prof[:, None]; VT = V + N * (prof + stitch)[:, None]
def sweep(c_, V, N, F, wd, cl_, PF, first, scale=1.0):
    """A border along the line c_ of the cloth V, F: profile PF given across (from the edge; from the eleventh point on from the inner edge) and above the cloth."""
    ro_ = (lambda x, q: np.roll(x, q, 0)) if cl_ else (lambda x, q: x[np.clip(np.arange(len(x)) - q, 0, len(x) - 1)]); KT = KDTree(len(V)); [KT.insert(p, i) for i, p in enumerate(V)]; KT.balance(); BS_ = BVHTree.FromPolygons(V.tolist(), F.tolist())
    n_ = np.array([N[KT.find(p)[1]] for p in c_]); t_ = ro_(c_, -4) - ro_(c_, 4); t_ /= np.linalg.norm(t_, axis=1)[:, None] + 1e-12; q_ = np.cross(n_, t_)
    for _ in range(25): n_ = .5 * n_ + .25 * (ro_(n_, 1) + ro_(n_, -1)); q_ = .5 * q_ + .25 * (ro_(q_, 1) + ro_(q_, -1))
    n_ /= np.linalg.norm(n_, axis=1)[:, None]; q_ -= n_ * (q_ * n_).sum(1)[:, None]; q_ /= np.linalg.norm(q_, axis=1)[:, None]; R_ = np.empty((len(c_), len(PF), 3))
    for j_, (a_, h_) in enumerate(PF):
        h_ *= scale; a2 = wd / 2 if a_ == .5 else a_ if j_ < 10 else wd + a_
        if j_ <= first: R_[:, j_] = c_ + q_ * a2 + n_ * h_; continue
        e_ = c_ + q_ * a2; z_ = np.array([(lambda r: np.r_[np.array(r[0]), np.array(r[1])])(BS_.find_nearest(Vector(p))) for p in e_]); h2 = ((z_[:, :3] - e_) * n_).sum(1)
        for _ in range(20): h2 = .5 * h2 + .25 * (ro_(h2, 1) + ro_(h2, -1))
        R_[:, j_] = e_ + n_ * (h2 + h_)[:, None]
    g_, h_ = grid(R_, close_u=False, close_v=cl_); LAST.pop('g', None); TF.extend(tuple(x + sum(len(q) for q in TV) for x in p) for p in h_); TV.append(g_); BD.append((R_, cl_))
def bands(name, m):
    q = fix(obj(name, np.vstack(TV), TF, m)); return q
BD = []; TV, TF = [], []; VT_ = KDTree(len(V)); [VT_.insert(p, i) for i, p in enumerate(V)]; VT_.balance()      # the light border is a band of its own, swept along the outline
PF = [(.0095, -.0060), (.0040, -.0050), (.0004, -.0034), (-.0010, -.0010), (-.0011, .0012), (-.0004, .0036), (.0012, .0043), (.0042, .0044), (.0050, .0037), (.0058, .0044), (.5, .0047), (-.0052, .0046), (-.0044, .0038), (-.0036, .0044), (-.0012, .0040), (-.0002, .0028), (.0002, .0008), (.0006, -.0030)]      # across: from under the edge over the top down to the vest; from the eleventh on measured from the inner edge
for l in loops(F):
    kd_ = [kind(i) for i in l]; m_ = len(l); cl_ = kd_.count('a') > .6 * m_
    if cl_: seg, wd = l, .0165
    else: st_ = next(i for i in range(m_) if kd_[i - 1] == 'n' and kd_[i] != 'n' and all(kd_[(i + j_) % m_] != 'n' for j_ in range(20))); r_ = l[st_:] + l[:st_]; nk_ = [kind(i) for i in r_]; en = next(i for i in range(m_) if nk_[i] == 'n' and i > 40); seg, wd = r_[:en], .0210
    c_ = even(V[seg], 420 if cl_ else 800, cl_); ro_ = (lambda x, q: np.roll(x, q, 0)) if cl_ else (lambda x, q: x[np.clip(np.arange(len(x)) - q, 0, len(x) - 1)])
    for _ in range(12): c_ = .5 * c_ + .25 * (ro_(c_, 1) + ro_(c_, -1))
    sweep(c_, V, N, F, wd, cl_, PF, 5)
print('BANDS', [x[0].shape for x in BD]); np.savez(P / 'work/bands.npz', **{f'r{i}': x[0] for i, x in enumerate(BD)}, **{f'c{i}': np.array(x[1]) for i, x in enumerate(BD)})
VL = V - N * (ss(-.004, .004, band) * .0022)[:, None]      # below the band the cloth itself lies a little lower
dR_ = lap(np.minimum(dE, dA), F, 2); VL, FL, NL = clip(VL, F, np.where(dN < .004, .01, dR_ - .0045), N); VL, FL, NL = largest(VL, FL, NL); VL = smooth_loops(VL, FL, 6)      # the cloth ends inside the band
vr, fr_ = rimmed(VL, FL, NL, lip=.016, deep=lambda p: .022 - .017 * ss(1.27, 1.29, p[:, 2:]) * ss(.0, -.03, p[:, 1:2])); o = obj('VestPlain', vr, fr_, 'purple')
np.savez(P / 'work/vest_surface.npz', v=VP, f=F, n=N, band=band)
vr, fr_ = rimmed(VL, FL, NL, lip=.016, deep=lambda p: .022 - .017 * ss(1.27, 1.29, p[:, 2:]) * ss(.0, -.03, p[:, 1:2])); obj('Vest', vr, fr_, 'purple'); q = bands('Vest_trim', 'white')
if q.data.polygons[7].normal @ Vector(N[VT_.find(q.data.polygons[7].center)[1]]) < 0: q.data.flip_normals()
VB = BVHTree.FromPolygons(VT.tolist(), F.tolist())
def on(x, z, back=False, off=0.0):
    h = VB.ray_cast(Vector((x, .6 if back else -.6, z)), Vector((0, -1 if back else 1, 0))); return np.array(h[0]) + np.array(h[1]) * off, np.array(h[1])
def tape(name, pts, back=False, w=.0105):
    c = spline(np.c_[pts, np.zeros(len(pts))], 40); q = [on(x, z, back, .0004) for x, z, _ in c]; p = np.array([a for a, _ in q]); nn = np.array([b for _, b in q])
    for _ in range(6): p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4; nn[1:-1] = (nn[:-2] + 2 * nn[1:-1] + nn[2:]) / 4
    p += nn * .0006; return strip(name, p, nn, w, 'white', .0021)
for s_, k in (('.L', 1), ('.R', -1)):
    tape('Tape_f' + s_, [(k * .094, 1.292), (k * .100, 1.235), (k * .112, 1.17), (k * .124, 1.092)]); tape('Tape_h' + s_, [(k * .0885, 1.2905), (k * .098, 1.2925), (k * .107, 1.2885)])
    tape('Tape_b1' + s_, [(k * .034, 1.285), (k * .034, 1.24), (k * .035, 1.195)], True); tape('Tape_b2' + s_, [(k * .068, 1.215), (k * .068, 1.15), (k * .070, 1.085)], True)
    for j, (x, z) in enumerate(((.1005, 1.232), (.1155, 1.158))):
        p, nn = on(k * x, z, off=.0045); t = np.cross(nn, (0, 0, 1)); t /= np.linalg.norm(t); u = np.cross(t, nn)
        tube(f'Toggle_bar{j}{s_}', [p - t * .017, p + nn * .0012, p + t * .017], [.0042, .0052, .0042], 'leather', up=nn, S=14)
        for e in (-1, 1):
            c = p + t * .0195 * e + nn * .0016; r = .0074; th = np.linspace(0, math.pi, 12)[1:-1]; al = np.linspace(0, 2 * math.pi, 18, endpoint=False)
            a, b = grid(np.array([c + nn * math.cos(q) * r * .9 + np.outer(np.cos(al) * math.sin(q) * r, t) + np.outer(np.sin(al) * math.sin(q) * r, u) for q in th]), cap0=True, cap1=True); fix(obj(f'Toggle_ball{j}{"ab"[e > 0]}{s_}', a, b, 'brass'))
# ---- stand collar along the neck edge
l = next(l for l in loops(F) if sum(1 for i in l if SN[i] < .0012) > 40); fl = np.array([SN[i] < .0015 for i in l]); st = next(i for i in range(len(l)) if not fl[i - 1] and fl[i] and fl[(i + 12) % len(l)]); l = l[st:] + l[:st]; m = [i for i in l if SN[i] < .0015]
q = V[m]; q = q if q[0][0] > 0 else q[::-1]; path = even(q, 100, False)
for _ in range(10): path[1:-1] = (path[:-2] + 2 * path[1:-1] + path[2:]) / 4
c0 = np.array([0, path[:, 1].mean(), 0]); o_ = path - c0; o_[:, 2] = 0; o_ /= np.linalg.norm(o_, axis=1)[:, None]; g = np.abs(np.linspace(-1, 1, 100)); hgt = np.interp(g, [0, .5, .85, 1], [.034, .033, .029, .026]); lean = np.interp(g, [0, .6, 1], [.14, .10, .22]); fwd = np.zeros((100, 3)); fwd[:, 1] = -.20 * ss(.8, 1, g)
up = np.array([0, 0, 1.]) + o_ * lean[:, None] + fwd; up /= np.linalg.norm(up, axis=1)[:, None]; tt = np.gradient(path, axis=0); tt /= np.linalg.norm(tt, axis=1)[:, None]; nn = np.cross(tt, up); nn *= np.sign((nn * o_).sum(1))[:, None]; nn /= np.linalg.norm(nn, axis=1)[:, None]
wav = .0010 * np.sin(np.linspace(0, 19, 100))[:, None] * nn; sk_ = np.interp(g, [0, .75, .95, 1], [.013, .013, .012, .011])[:, None]; base = path + nn * np.interp(g, [0, .8, .92, 1], [.0005, .0005, .0048, .0052])[:, None] - up * sk_; rows = []
for h, d in [(0, .0024), (.35, .0030), (.36, .0030), (.7, .0030), (.93, .0026), (1.0, .0012), (1.01, 0), (1.0, -.0012), (.93, -.0022), (.6, -.0024), (0, -.0026)]: rows.append(base + up * (hgt[:, None] + sk_) * h + nn * d + wav * h)
a, b = grid(np.array(rows).transpose(1, 0, 2), close_u=True, cap0=True, cap1=True); fix(obj('Collar', a, b, 'white'))
# ---- blouse: V opening with a turned edge, gathered into the sash
v = span(v0, n0, H2, .85); n = lap(normals(v, f0), f0, 5); n /= np.linalg.norm(n, axis=1)[:, None]; az = np.arctan2(v[:, 0], -v[:, 1]); ga = ss(1.105, 1.03, v[:, 2])
fold = ga * (.0034 * np.sin(21 * az + 2.0 * noise(az * 1.5, v[:, 2] * 9, 3) * 3) + .0016 * np.sin(34 * az + 1)) + .0022 * ss(1.15, 1.06, v[:, 2]) * noise(az * 3, v[:, 2] * 40, 8)
bv = v + n * (.0010 + (.0025 + .0055 * np.exp(-((v[:, 2] - 1.068) / .026) ** 2) + fold) * ss(1.026, 1.050, v[:, 2]))[:, None]      # drawn in where the sash holds it
VEE = [(.075, 1.40), (.062, 1.30), (.047, 1.225), (.031, 1.172), (.014, 1.124), (.0, 1.098), (-.012, 1.075)]
sv = np.where(bv[:, 1] > -.02, .1, poly(VEE, np.abs(bv[:, 0]), bv[:, 2])); s = np.minimum(np.minimum(sv, neckline(bv, -.008 + .06 * ss(.062, .082, np.abs(bv[:, 0])))), np.minimum(.182 - np.abs(bv[:, 0]), np.minimum(bv[:, 2] - .985, .5)))
V2, F2, S2 = clip(bv, f0, s, sv); V2, F2, S2 = largest(V2, F2, S2); V2 = smooth_loops(V2, F2, 10); N2 = normals(V2, F2)
hem = ss(0, .002, S2) * ss(.0135, .0115, S2) * .0012 - .0006 * np.exp(-((S2 - .0128) / .0010) ** 2)
pl = np.where((V2[:, 1] < 0) & (V2[:, 2] < 1.10), ss(.0085, .0068, np.abs(V2[:, 0])), 0) * .0013       # button placket under the point
VB2 = V2 + N2 * pl[:, None]; TV.clear(); TF.clear(); BD.clear(); lb = max(loops(F2), key=lambda l: sum(1 for i in l if S2[i] < .0012 and V2[i, 1] < 0)); m_ = len(lb); fl = [bool(S2[i] < .0012 and V2[i, 1] < 0 and V2[i, 2] < 1.285) for i in lb]; st_ = next(i for i in range(m_) if fl[i] and not any(fl[i - j_] for j_ in range(1, 9))); r_ = [i for i, x in zip(lb[st_:] + lb[:st_], fl[st_:] + fl[:st_]) if x]; c_ = even(V2[r_], 420, False)
for _ in range(4): c_[1:-1] = .5 * c_[1:-1] + .25 * (c_[2:] + c_[:-2])
sweep(c_, V2, N2, F2, .0125, False, PF, 5, .45); a, b = clip(VB2, F2, np.where((V2[:, 1] < 0) & (V2[:, 2] < 1.285), S2 - .0040, .01)); a, b = largest(a, b); obj('Blouse', *rimmed(a, b, normals(a, b), .003, .010, .009), 'linen'); q = bands('Blouse_hem', 'linen'); print('V tip', c_[c_[:, 2].argmin()].round(4)); np.savez(P / 'work/band_v.npz', r0=BD[0][0], c0=np.array(False))
if q.data.polygons[7].normal.y > 0: q.data.flip_normals()
np.savez(P / 'work/rims.npz', vest=np.vstack([V[l] for l in loops(F)]), blouse=np.vstack([VB2[l] for l in loops(F2)]))      # the visible folds of the cloth
BB = BVHTree.FromPolygons(VB2.tolist(), F2.tolist())
h = BB.ray_cast(Vector((0, -.6, 1.082)), Vector((0, 1, 0))); c, nn = np.array(h[0]), np.array(h[1]); th = np.linspace(0, 2 * math.pi, 20, endpoint=False); t, u = np.array([1., 0, 0]), np.cross(nn, (1, 0, 0))
a, b = grid(np.array([c + nn * d + np.outer(np.cos(th) * r, t) + np.outer(np.sin(th) * r, u) for r, d in [(.0058, 0), (.0060, .0022), (.0050, .0032), (.0035, .0022), (.0015, .0020)]]), cap1=True); fix(obj('Button', a, b, 'white'))
# ---- sash, wound twice, purple and white panels
S = 200; u = np.linspace(0, 2 * math.pi, S, endpoint=False)
def ring(z):
    r = ring0(z); q = np.c_[np.cos(u) * r, np.sin(u) * r]; th = (u[:, None] - u[None]); s = (q @ np.c_[np.cos(u), np.sin(u)].T).max(0); r2 = np.min(s[None] / np.maximum(np.cos(th), .05), 1); hu = .75 - .45 * float(ss(1.008, 1.030, z)); r = (1 - hu) * r + hu * r2; Fq = np.fft.rfft(r); Fq[12:] = 0; return np.fft.irfft(Fq, S)      # cloth wound tight spans the hollow of the back
def ring0(z):
    r = np.empty(S); c = Vector((0, .0, z))
    for i, a in enumerate(u): d = Vector((math.cos(a), math.sin(a), 0)); h = SB.ray_cast(c + d * .30, -d); r[i] = .30 - h[3]
    Fq = np.fft.rfft(r); Fq[9:] = 0; return np.fft.irfft(Fq, S)
PR = [(1.004, -.020, 0), (1.020, .002, 0), (1.031, .0060, .3), (1.034, .0110, .6), (1.027, .0170, 1), (1.015, .0150, 1), (1.0065, .0115, 1), (.999, .0170, 1), (.989, .0215, 1), (.978, .0170, 1), (.970, .0130, 1), (.962, .0185, 1), (.951, .0215, .8), (.940, .0180, .5), (.932, .0165, .3), (.918, .0205, .1), (.9065, .0215, 0), (.9045, .0185, 0), (.910, .0150, 0), (.928, .0120, 0), (.934, .0010, 0)]
KEY = [0, 2, 3, 4, 6, 8, 10, 12, 14, 16, 17, 20]; pr = spline(np.array(PR) * [1, 1, .02], 170) / [1, 1, .02]; kr = [int(np.linalg.norm((pr - np.array(PR[i])) * [1, 1, .02], axis=1).argmin()) for i in KEY]
rows = []
for q_, (z, off, m) in enumerate(pr):
    dz = .0055 * np.sin(u + 2.2) * m + .0045 * np.sin(2 * u + .8 + z * 40) * m + .003 * np.cos(2 * u) * (1 - m); r = ring(z); am_ = 1 + .30 * np.sin(2 * u + 90 * z) + .22 * np.sin(3 * u - 60 * z + 1); q = z * 330; w1 = np.sin(q * 1.9 + 1.3 * np.sin(u + .4) + 1.5 * np.sin(2 * u + 1)); fo = m * .0016 * w1
    rr = r + .003 + np.where(off > .012, .012 + (off - .012) * am_, off) + fo + (1 - m) * .0016 * noise(np.cos(u) * 2, np.sin(u) * 2 + z * 8, 21)
    if .904 < z < .93: rr -= .0008 * np.exp(-((z - .9145) / .0010) ** 2)
    rows.append(np.c_[np.cos(u) * rr, np.sin(u) * rr, z + dz])
a, b = grid(np.array(rows)); o = fix(obj('Sash', a, b, 'linen')); o['rows'] = sorted(set(kr))
save('torso')
