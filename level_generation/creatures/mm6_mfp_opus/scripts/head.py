"""Step 1b: the skin that shows (head, neck, chest above the top) as a fine sculpted surface, the eyeballs and both hands. Reads work/body.npz, scripts/face.json; writes work/head.npz."""
from geo import *
from scipy.ndimage import gaussian_filter1d
SKIN = (.66, .42, .30); S = json.loads((P / 'scripts/face.json').read_text()); B = Mesh.load(P / 'work/body.npz'); rg = np.load(P / 'work/body_rig.npz'); bn = [str(x) for x in rg['bn']]; W = rg['W']; J = {n: j for n, j in zip(bn, rg['J'])}; JB, JT = J, {n: j for n, j in zip(bn, rg['JT'])}
v, f, _ = B.p['Body']; f = np.asarray(f); arm = W[:, [i for i, n in enumerate(bn) if any(k in n for k in ('shoulder', 'upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'))]].sum(1); ey = {s: B.p['Eye.' + s] for s in 'LR'}
E0 = {s: (e[0].min(0) + e[0].max(0)) / 2 for s, e in ey.items()}; ze = E0['L'][2]
# cranium: MakeHuman's oval skull is too narrow above the temples for this face
def skull(p): w = ss(ze + S['skull'][0], ze + S['skull'][1], p[:, 2]); bk = ss(-.02, .06, p[:, 1]); q = p.copy(); q[:, 0] *= 1 + w * (S['skull'][2] - 1); q[:, 1] += S['skull'][3] * bk * w; return q
v = skull(v)
# ears upright, eyes a little further apart
bz = np.load(P / 'work/base.npz'); tn = [str(x) for x in bz['tn']]
for sd, k in (('l', 1), ('r', -1)):
    w = np.linalg.norm(bz['T'][tn.index(f'{sd}-ear-scale-incr')][rg['src']], axis=1); w = ss(.12, .42, w / w.max()); q = v[w > .7]; c = np.array([q[:, 0].mean(), q[:, 1].min() + .008, q[:, 2].mean() - .004]); a = np.radians(S['ear']['rot']) ; r = v - c; y, z = r[:, 1] * math.cos(a) - r[:, 2] * math.sin(a), r[:, 1] * math.sin(a) + r[:, 2] * math.cos(a); n = np.c_[r[:, 0] * S['ear'].get('out', 1), y * S['ear']['wide'], z * S['ear']['tall']] + c + np.array(S['ear']['shift']) * [k, 1, 1] * 1e-3; v = v + (n - v) * w[:, None]
def apart(p):
    for s_, k in (('L', 1), ('R', -1)): d = (p - E0[s_] - np.array([.003 * k, 0, 0])) / [.017, .06, .017]; p = p + np.outer(np.exp(-(d ** 4).sum(1)), np.array(S['eye']['move']) * [k, 1, 1] * 1e-3)
    for s_, k in (('L', 1), ('R', -1)): d = p - E0[s_] - np.array(S['eye']['move']) * [k, 1, 1] * 1e-3; p = p + d * ((S['eye']['r'] - 1) * np.exp(-((d / [.0215, .03, .0165]) ** 4).sum(1)))[:, None]      # lids grow with the eyeball
    return p
v = apart(v)
keep = (v[f].mean(1)[:, 2] > 1.20) & (arm[f].mean(1) < .5); sv, sF, sa = compact(v, f[keep], arm); sF = np.array(sF); sv, sF, sa = cc(sv, sF, 2, sa[:, None]); ed = edges(sF); sT = tri(sF)
def fy(x, z):
    y = -.6 + Tree(sv, sT).ray(np.array([[x, -.6, z]]), [0, 1, 0])[0][0]; return y if np.isfinite(y) and y < .02 else float(Tree(sv, sT).near(np.array([[x, -.05, z]]))[2][0, 1])
CX = lambda px: (px - 640) * S['k']; CZ = lambda py: S['z0'] - (py - 556) * S['k']                    # pixels of references_head/front.png -> metres
FY = {}
def push(px, py, r, a, d=None, sym=True):
    """gaussian push at a point of the front master; r mm (x, y, z), a mm along the normal or a direction (x outward, y back, z up)"""
    global sv
    x, z = CX(px), CZ(py); y = fy(x, z); o = np.zeros(len(sv)); r = np.array(r) * 1e-3
    for s in ((1, -1) if sym and abs(x) > 1e-4 else (1,)): o = np.maximum(o, np.exp(-(((sv - np.array([x * s, y, z])) / r) ** 2).sum(1)))
    D_ = vnorm(sv, sT) if d is None else un(np.array(d, float)) * np.c_[np.sign(sv[:, 0]), np.ones(len(sv)), np.ones(len(sv))]; sv = sv + D_ * (o * a * 1e-3)[:, None]
def crease(pts, w, depth, bulge=0, side=1):
    """a line on the face, pixels of the front master: sinks w mm wide, the flesh on one side swells"""
    global sv
    c = spline(np.array(pts, float), 60); t = Tree(sv, sT); o = np.c_[CX(c[:, 0]), np.full(60, -.6), CZ(c[:, 1])]; q = o + np.outer(t.ray(o, [0, 1, 0])[0], [0, 1, 0]); g = ss(0, .2, np.linspace(0, 1, 60)) * ss(1, .8, np.linspace(0, 1, 60)); w = w * 1e-3; n = vnorm(sv, sT); q = np.where(np.isfinite(q).all(1)[:, None], q, t.near(o + [0, .55, 0])[2])
    for s in (1, -1):
        Q = q * [s, 1, 1]; dd = np.linalg.norm(sv[:, None, [0, 2]] - Q[None, :, [0, 2]], axis=2); i = dd.argmin(1); m = dd[np.arange(len(sv)), i]; near = sv[:, 1] < Q[i, 1] + .02; tt = un(np.gradient(Q, axis=0)[:, [0, 2]]); r = sv[:, [0, 2]] - Q[i][:, [0, 2]]; sg = (r[:, 0] * tt[i, 1] - r[:, 1] * tt[i, 0]) * s * side
        sv = sv - n * (depth * 1e-3 * np.exp(-(m / w) ** 2) * g[i] * near)[:, None] + n * (bulge * 1e-3 * np.exp(-((sg - 1.8 * w) / (1.5 * w)) ** 2) * np.exp(-((m - np.abs(sg)) / w) ** 2) * g[i] * near * (sg > 0))[:, None]
GLOBE = S['globe']; k_ = S['k']
def globe(x, z, s=1):
    """front surface (y) of the eyeball, a slightly wide ellipsoid, at x, z"""
    cx, cz = GLOBE['hw'] * k_ * s, CZ(GLOBE['py']); q = ((x - cx) / GLOBE['r'][0] * 1e3) ** 2 + ((z - cz) / GLOBE['r'][2] * 1e3) ** 2; return TIP + (GLOBE['front'] + GLOBE['r'][1] * (1 - np.sqrt(np.clip(1 - q, .0, 1)))) * 1e-3
def rbf(X_, V_, Q, smooth=1e-3):
    from scipy.interpolate import RBFInterpolator; X_, i = np.unique(np.round(X_, 6), axis=0, return_index=True); V_ = V_[i]; L_ = np.broadcast_to(smooth, len(i) if np.ndim(smooth) == 0 else len(smooth))[i if np.ndim(smooth) else slice(None)]; sy = np.vstack([X_, X_ * [-1, 1]]); sv_ = np.vstack([V_, V_ * ([-1, 1] if V_.shape[1] == 2 else [1])]); g = np.abs(X_[:, 0]) > 1e-6; g = np.r_[np.ones(len(X_), bool), g]; return RBFInterpolator(sy[g] * 1e2, sv_[g], kernel='thin_plate_spline', smoothing=np.r_[L_, L_][g])(Q * 1e2)
def wrap():
    """landmark warp in the front plane, then depth: profile line of the master, cheeks turning back, lids on the globe"""
    global sv, TIP
    A, B_ = [], []
    for c in S['wrap']:
        f_, t_ = np.array(c['from'], float), np.array(c['to'], float); n = c.get('n', 14); f_, t_ = (spline(q, n) if len(q) > 1 else q for q in (f_, t_)); A.append(f_); B_.append(t_)
    A, B_ = np.vstack(A), np.vstack(B_); X_ = np.c_[(640 - A[:, 0]) * k_, CZ(A[:, 1])]; V_ = np.c_[-(B_[:, 0] - A[:, 0]) * k_, -(B_[:, 1] - A[:, 1]) * k_]
    # thin out points closer than 1.2 mm
    ok = []; [ok.append(i) for i in range(len(X_)) if not ok or np.linalg.norm(X_[ok] - X_[i], axis=1).min() > .0010]; X_, V_ = X_[ok], V_[ok]; X_[np.abs(X_[:, 0]) < .0006, 0] = 0; V_[X_[:, 0] == 0, 0] = 0
    dep = sv[:, 1] - TIP; m = ss(.075, .052, dep) * ss(CZ(845), CZ(800), sv[:, 2]) * ss(CZ(290), CZ(340), sv[:, 2]); i = np.nonzero(m > 0)[0]; d = rbf(X_, V_, sv[i][:, [0, 2]], 1e-3); sv[i, 0] += d[:, 0] * m[i]; sv[i, 2] += d[:, 1] * m[i]
    # jaw and chin: narrower toward the bottom
    py = 556 + (S['z0'] - sv[:, 2]) / k_; a = np.interp(py, *np.array(S['jaw']).T); dep = sv[:, 1] - TIP; sv[:, 0] *= 1 - a * ss(.150, .100, dep)
    # depth
    t = Tree(sv, sT); X_, V_, L_ = [], [], []
    def want(x, z, y, l=2e-3):
        c = t.ray(np.array([[x, -.6, z]]), [0, 1, 0])[0][0] - .6
        if np.isfinite(c) and abs(y - c) < (.030 if l == 9 else .0075): X_.append((x, z)); V_.append(y - c); L_.append(2e-3 if l == 9 else l)
    for py_, mm in S['profile']: want(0., CZ(py_), TIP + mm * 1e-3)
    for hw, py_, mm in S['depth']: want(hw * k_, CZ(py_), TIP + mm * 1e-3, S['loose'])
    for hw, py_, mm in S['lips']: want(hw * k_, CZ(py_), TIP + mm * 1e-3, .004)
    for hw, py_, mm in S['socket']: want(hw * k_, CZ(py_), TIP + mm * 1e-3, .06)       # brow to lid crease: full, no ridge
    for hw, py_ in S['hold']: X_.append((hw * k_, CZ(py_))); V_.append(0.); L_.append(.05)
    lids = [c for c in S['wrap'] if 'lid' in c]
    for c in lids:
        for x, y in spline(np.array(c['to'], float), 14)[1:-1]: x_, z_ = (640 - x) * k_, CZ(y + c['lid'][0]); want(x_, z_, globe(x_, z_) - c['lid'][1] * 1e-3, 9)
    for x, y in spline(np.array(S['lidfold'][0], float), 12)[1:-1]:                    # the lid lies on the globe up to its fold
        for f_ in (.45, 1.): yy = y + (1 - f_) * 17; x_, z_ = (640 - x) * k_, CZ(yy); want(x_, z_, globe(x_, z_) - (1.5e-3 if f_ < 1 else 2.1e-3), 9)
    X_, V_ = np.array(X_), np.array(V_); dep = sv[:, 1] - TIP; m = ss(.085, .055, dep) * ss(CZ(850), CZ(800), sv[:, 2]) * ss(CZ(290), CZ(340), sv[:, 2]); i = np.nonzero(m > 0)[0]; d = rbf(X_, V_[:, None], sv[i][:, [0, 2]], np.array(L_)); sv[i, 1] += d[:, 0] * m[i]; e_ = rbf(X_, V_[:, None], X_, np.array(L_))[:, 0] - V_; print('wrap: depth', len(X_), 'points, residual mm', [tuple(np.r_[np.round((x_[0] / k_, 556 + (S['z0'] - x_[1]) / k_)), q_.round(1)].tolist()) for x_, q_ in zip(X_, e_ * 1e3) if abs(q_) > 1.5], (V_.min() * 1e3).round(1), (V_.max() * 1e3).round(1))
def soften(boxes):
    """smooths where the base has hard folds: hw0, hw1, py0, py1, depth0, depth1 (mm behind the tip), rounds"""
    global sv
    for h0, h1, p0, p1, d0, d1, it in boxes:
        x, py, dp = np.abs(sv[:, 0]) / k_, 556 + (S['z0'] - sv[:, 2]) / k_, (sv[:, 1] - TIP) * 1e3; e = lambda q, a, b, w: ss(a - w, a + w, q) * ss(b + w, b - w, q); m = e(x, h0, h1, 12) * e(py, p0, p1, 12) * e(dp, d0, d1, 5); sv = smooth(sv, ed, it, .5, m)
TIP = sv[np.abs(sv[:, 0]) < .001][:, 1].min()
for p in S['push']: push(*p)
TIP = sv[(np.abs(sv[:, 0]) < .004) & (np.abs(sv[:, 2] - CZ(556)) < .02)][:, 1].min(); wrap(); soften(S['soften']); print('tip', TIP); (P / 'work/face_tip.json').write_text(json.dumps(float(TIP)))
def close_lips():
    """the lips meet: what lies near the closing line is drawn together until the gap between the two edges is gone"""
    global sv
    L = spline(np.array(next(c['to'] for c in S['wrap'] if c.get('name') == 'stomion'), float), 60); hw, py = np.abs(sv[:, 0]) / k_, 556 + (S['z0'] - sv[:, 2]) / k_; c = np.interp(hw, (640 - L[:, 0])[::-1], L[::-1, 1]); w = (hw < 84) & (sv[:, 1] < TIP + .034); d = py - c
    x = np.linspace(2, 74, 37); t = Tree(sv, sT); cx = np.interp(x, (640 - L[:, 0])[::-1], L[::-1, 1]); gu, gl = [], []
    for a, b in zip(x, cx):
        yy = np.arange(-9, 9.01, .25); h = t.ray(np.c_[np.full(len(yy), a * k_), np.full(len(yy), -.6), CZ(b + yy)], [0, 1, 0])[0] - .6 - TIP; h = np.where(np.isfinite(h), h, 9); op = h > np.interp(a, [0, 40, 76], [.019, .024, .032]); q = yy[op & (np.abs(yy) < 8)]; gu.append(-q.min() if len(q) else 0); gl.append(q.max() if len(q) else 0)
    gu, gl = (gaussian_filter1d(np.maximum(g, 0) + .5, 2) for g in (np.array(gu), np.array(gl))); print('lip gap px', gu.max().round(1), gl.max().round(1)); g = np.where(d < 0, np.interp(hw, x, gu), np.interp(hw, x, gl)); a = np.abs(d); f = ss(14, 4, a); sv[:, 2] += np.where(w, np.sign(d) * np.minimum(g * f, a + .3) * k_, 0)
close_lips()
for p in S['push2']: push(*p)
for c in S['crease']: crease(**c)
for s in (1, -1):                                          # visible lids stay clear of the globe
    e = np.nonzero((np.abs(sv[:, 0] * s - GLOBE['hw'] * k_) < .0142) & (np.abs(sv[:, 2] - CZ(GLOBE['py'])) < .0125) & (sv[:, 1] < globe(sv[:, 0], sv[:, 2], s) + .0025))[0]; g = globe(sv[e, 0], sv[e, 2], s) - .0005; n = vnorm(sv, sT)[e]; e_ = (sv[e, 1] > g) & (n[:, 1] < -.35); sv[e[e_], 1] = g[e_]
m = Mesh(); m.add('Skin', sv, sF, SKIN)
for s, k in (('L', 1), ('R', -1)):                          # eyeball: rings round the iris laid on the globe
    a = np.linspace(0, 2 * math.pi, 48, endpoint=False); ic = np.array([GLOBE['iris'][0] * k_ * k, CZ(GLOBE['iris'][1])]); gc = np.array([GLOBE['hw'] * k_ * k, CZ(GLOBE['py'])]); ri, rp = GLOBE['iris'][2] * k_, GLOBE['iris'][3] * k_; rows = []
    for q in (.02 * rp, .6 * rp, rp, rp + .3 * (ri - rp), rp + .7 * (ri - rp), ri * .93, ri): xy = ic + q * np.c_[np.cos(a) * k, np.sin(a)]; rows.append(np.c_[xy[:, 0], globe(xy[:, 0], xy[:, 1], k) + (.0004 if q < ri * .97 else 0), xy[:, 1]])
    lim = lambda t_: gc + np.c_[np.cos(a) * k * GLOBE['r'][0], np.sin(a) * GLOBE['r'][2]] * 1e-3 * t_
    for t_, w in ((.97, .25), (.97, .5), (.97, .75), (.97, 1.)): r0 = ic + ri * np.c_[np.cos(a) * k, np.sin(a)]; xy = r0 + (lim(t_) - r0) * w; rows.append(np.c_[xy[:, 0], globe(xy[:, 0], xy[:, 1], k), xy[:, 1]])
    e, F = grid(np.array(rows), cap1=False); F = np.array(F); r = np.repeat(np.arange(len(rows) - 1), 48)
    if np.cross(e[F[0][1]] - e[F[0][0]], e[F[0][2]] - e[F[0][0]])[1] > 0: F = F[:, ::-1]
    for nm, lo, hi, col in (('Pupil.', 0, 2, (.02, .02, .02)), ('Iris.', 2, 6, (.24, .13, .07)), ('White.', 6, 99, (.92, .90, .87))): q_, f_ = compact(e, F[(r >= lo) & (r < hi)]); m.add(nm + s, q_, np.array(f_), col)
ha = W[:, [i for i, n in enumerate(bn) if any(k in n for k in ('wrist', 'finger', 'metacarpal', 'lowerarm', 'upperarm'))]].sum(1)      # the whole bare arm in one skin
for s, k in (('L', 1), ('R', -1)):
    g = (ha[f].mean(1) > .5) & (v[f].mean(1)[:, 0] * k > 0); q_, f_ = compact(v, f[g]); q_, f_ = cc(q_, np.array(f_), 2)
    for i in range(1, 6):                                   # rounded tips, nails a little longer than a finger's own: long and pointed, as on the master
        a_, b_ = JB[f'finger{i}-3.{s}'], JT[f'finger{i}-3.{s}']; d_ = un(b_ - a_); L_ = np.linalg.norm(b_ - a_); t = (q_ - a_) @ d_ / L_; c_ = a_ + np.outer(np.clip(t, 0, 9) * L_, d_); rr = np.linalg.norm(q_ - c_, axis=1); w_ = ss(.50, 1.10, t) * ss(.016, .011, rr); q_ = q_ + np.outer(w_ * S['nail'] * 1e-3, d_) - (q_ - c_) * (ss(.72, 1.15, t) * ss(.016, .011, rr) * .34)[:, None]
        t = (q_ - a_) @ d_; c_ = a_ + np.outer(t, d_); e = q_ - c_; rr = np.linalg.norm(e, axis=1); on = (rr < .012) & (t > .5 * L_); te = t[on].max(); rb = float(np.percentile(rr[on & (t > te - .012) & (t < te - .006)], 85)); A_ = 1.15 * rb; x_ = t - (te - A_); m_ = on & (x_ > 0); k_ = np.minimum(1, 1 / np.maximum(np.hypot(x_ / A_, rr / rb), 1e-6)); q_[m_] = (c_ - np.outer(x_, d_) + np.outer(x_ * k_, d_) + e * k_[:, None])[m_]      # the end itself is a round cap, not a cut
    m.add('Arm.' + s, q_, f_, SKIN)
m.save(P / 'work/head.npz'); print('nose', sv[np.abs(sv[:, 0]) < .001][:, 1].min(), 'skin', len(sF), 'chin..crown', sv[:, 2].max())
