"""new_head.py: the new head (user, 2026-12-23: the old head was prettier). Reads work/stateB4/ (installed state), writes work/rig_split.npz, work/cards.npz and drops the old hair.
Face: same triangles and weights, corners moved by landmarks onto the Meshy head made from the head masters (head_src.py), lids and eyeballs keep their build. Hair (user: "similar to the original one", simple): a smooth bob with a centre parting and an inverted V over the forehead, one closed shell, a grid of columns from the
crown to the rims over the outline of the same source, with rounded rims and an inner side that ends in the skin. Strands are paint and relief only (head_paint.py). The version with a fringe and strand cards: work/state_fringe/."""
import sys, numpy as np
from pathlib import Path
from scipy import ndimage
from scipy.interpolate import RBFInterpolator, LinearNDInterpolator, NearestNDInterpolator
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import head_src as hs; ss = hs.ss; g = dict(np.load(P / 'work/stateB4/rig_split.npz')); V0 = g['v']; F = g['f']; fam = g['fam'].astype(str); PT = g['parts'].astype(str); rng = np.random.default_rng(3)
def vn(X, f): e = np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]); n = np.zeros_like(X); [np.add.at(n, f[:, k], e) for k in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
# --- the source, fine: points with normals, skin and hair told apart by the painted 100k version
al = np.load(P / 'work/head_al.npz'); hi = np.load(P / 'work/head_src_hi.npz'); X = hs.place(hi['v'].astype(float)); N = hi['n'].astype(float); k = X[:, 2] > 1.445; X, N = X[k], N[k]; cen = al['v'][al['f']].mean(1); _, i = cKDTree(cen).query(X); ish = al['hair'][i]; isk = al['skin'][i]; SX, SN = hs.soften(X[isk]), N[isk]; HX = X[ish]; print('source points: skin', len(SX), 'hair', len(HX))
# --- face: landmarks, mine -> source (mm, z over 1.5 m), then onto the surface
LM = """14.5 94.8 14.5 93.4|41.3 98 41.0 97.4|27 101.5 28 101.2|26 91 27.5 91.7|12.5 62 14.3 61|7.3 61.5 7.3 58.5|22 32 22.5 33.3|5 45.5 5 42.6|12 42 12 39.6|13 24 13 27|60 150 60 150|64 60 64 60|64 100 64 100"""
C0 = "0 32.5 0 34|0 43.5 0 40.6|0 21.5 0 24.2|0 -5 0 -3.5|0 56 0 56.5|0 98 0 98|0 160 0 160|0 120 0 120"; A = np.array([[float(x) for x in q.split()] for q in (LM + '|' + C0).split('|')]); A = np.r_[A, A[A[:, 0] > 0] * [-1, 1, -1, 1]] / 1000 + [0, 1.5, 0, 1.5]
to = hs.soften(np.c_[A[:, 2], np.full(len(A), -.12), A[:, 3]])[:, [0, 2]]; rbf = RBFInterpolator(A[:, :2], to - A[:, :2], kernel='thin_plate_spline', smoothing=1e-7)
ff = F[fam == 'Face']; fv = np.unique(ff); p = V0[fv]; n0 = vn(V0, ff)[fv]; front = ss(-.02, -.06, p[:, 1]) * ss(1.478, 1.497, p[:, 2]) * (1 - ss(1.655, 1.675, p[:, 2])) * np.where(p[:, 1] > -.098, ss(1.500, 1.520, p[:, 2] + .3 * np.maximum(0, np.abs(p[:, 0]) - .03)), 1); d = np.zeros((len(fv), 3)); d[:, [0, 2]] = rbf(p[:, [0, 2]]) * front[:, None]
ix = np.full(len(V0), -1); ix[fv] = np.arange(len(fv)); key = np.unique(p.round(6), axis=0, return_inverse=True)[1].ravel(); E = np.unique(np.sort(np.r_[key[ix[ff]][:, [0, 1]], key[ix[ff]][:, [1, 2]], key[ix[ff]][:, [2, 0]]], 1), axis=0); E = E[E[:, 0] != E[:, 1]]; nk = key.max() + 1; one = np.zeros(nk, int); one[key] = np.arange(len(key)); q = p[one]; D = d[one]; nq = vn(V0, ff)[fv][one]; fr = front[one]
ey = [V0[np.unique(F[g['part'][F[:, 0]] == list(PT).index(f'Eye.{s}')])] for s in 'LR']; ec = [e.mean(0) for e in ey]; de = np.min([np.hypot((q[:, 0] - c[0]) / 1.35, q[:, 2] - c[2]) for c in ec], 0) + 9 * (q[:, 1] > -.09); lid = 1 - ss(.010, .0145, de); nos = (np.abs(q[:, 0]) < .0165) & (np.abs(q[:, 0]) > .0025) & (np.abs(q[:, 2] - 1.5600) < .0062) & (q[:, 1] < -.10); lips = (np.abs(q[:, 0]) < .024) & (np.abs(q[:, 2] - 1.5325) < .0022) & (q[:, 1] < -.10) | nos; T = cKDTree(SX)
for lam, reach in ((3., .02), (1.2, .012), (.5, .008), (.25, .006)):
    y = q + D; dd, j = T.query(y, k=6); nn = SN[j].mean(1); nn /= np.linalg.norm(nn, axis=1)[:, None]; b = SX[j].mean(1); w = fr * (1 - lid) * ~lips * (dd[:, 0] < reach) * ss(.35, .75, (nn * nq).sum(1)); off = ((b - y) * nn).sum(1)[:, None] * nn; t = D + off; edge = np.linalg.norm(q[E[:, 0]] - q[E[:, 1]], axis=1); we = lam * .004 / np.maximum(edge, .0008); r, c = np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]]; ww = np.r_[we, we]; pin = 50. * (fr < .01)
    dia = np.bincount(r, ww, nk) + w + pin + 1e-4; M = coo_matrix((-ww, (r, c)), (nk, nk)).tocsr() + diags(dia); lap = np.zeros((nk, 3)); base = rbf(q[:, [0, 2]]) * fr[:, None]; base = np.c_[base[:, 0], np.zeros(nk), base[:, 1]]      # smooth is the rest after the landmarks
    R = D - base; tr = t - base; D = base + np.stack([spsolve(M, w * tr[:, a]) for a in range(3)], -1)
    me_, mj = cKDTree(q).query(q * [-1, 1, 1], k=3); mw = 1 / (me_ + 1e-5) ** 2; mw /= mw.sum(1)[:, None]; Dm = (D[mj] * mw[..., None]).sum(1) * [-1, 1, 1]; sy = (me_[:, 0] < .003)[:, None]; D = np.where(sy, .5 * (D + Dm), D)      # both halves alike
# lids: the landmark move in the picture plane, the depth of the ball they lie on; the mouth line stays closed
D[:, 1] = D[:, 1] * (1 - lid); ml = np.nonzero(lips & ~nos & (np.abs(q[:, 0]) < .0225))[0]; be = np.sort(key[ix[ff]][:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1); bu, bc = np.unique(be, axis=0, return_counts=True); bv = np.unique(bu[bc == 1]); print('mouth line corners', len(ml), 'of them on an open edge', int(np.isin(ml, bv).sum()), 'z', np.round((q[ml, 2] - 1.5) * 1000, 1).tolist())
dx = np.abs(q[ml, 0][:, None] - q[ml, 0][None]); wx = np.exp(-(dx / .003) ** 2); D[ml] = (wx[..., None] * D[ml][None]).sum(1) / wx.sum(1)[:, None]
# eyes a little larger: the lids open round the middle of each eye and stay on the ball
for e, c in zip(ey, ec):
    A_ = np.c_[2 * e, np.ones(len(e))]; s_ = np.linalg.lstsq(A_, (e ** 2).sum(1), rcond=None)[0]; bc_ = s_[:3]; br = np.sqrt(s_[3] + bc_ @ bc_); y = q + D; o_ = y - [c[0], 0, c[2]]; wl = (1 - ss(.0115, .0165, np.hypot(o_[:, 0] / 1.35, o_[:, 2]))) * (q[:, 1] < -.09); n_ = y.copy(); n_[:, 0] -= .035 * o_[:, 0] * wl; n_[:, 2] += .12 * o_[:, 2] * wl; dep = lambda t: -np.sqrt(np.maximum(br ** 2 - (t[:, 0] - bc_[0]) ** 2 - (t[:, 2] - bc_[2]) ** 2, (br * .35) ** 2)); n_[:, 1] += (dep(n_) - dep(y)) * wl; D = n_ - q; print('ball radius mm', round(br * 1000, 1), 'lids moved up to mm', round(np.linalg.norm(n_ - y, axis=1).max() * 1000, 2))
V = V0.copy(); V[fv] = p + D[key]; 
# lips closed, corners a little up: a calm mouth
W_ = V[fv]; ax_ = np.abs(W_[:, 0]); outer = (W_[:, 1] < np.interp(ax_, [0, .008, .014, .021], [-.1405, -.1397, -.1375, -.1315])) & (ax_ < .026) & (np.abs(W_[:, 2] - 1.535) < .012); t_ = W_[:, 2] - (1.5350 - .0002 * ss(.013, .021, ax_)); mv = np.where(t_ >= 0, -.0016 * (1 - ss(.001, .008, t_)), np.where(t_ > -.0036, -.90 * t_, .00324 * (1 - (-t_ - .0036) / .0075).clip(0, 1))) * (1 - ss(.0165, .0225, ax_)); W_[:, 2] += outer * mv; near_ = (W_[:, 1] < -.10) & (np.abs(W_[:, 2] - 1.534) < .010); W_[:, 2] += near_ * .0019 * np.exp(-((ax_ - .0215) / .006) ** 2) * (1 - ss(.004, .010, np.abs(W_[:, 2] - 1.534))); V[fv] = W_
# triangles that turned over on the way: their corners take the mean move of their neighbours
fn_ = lambda Q: (lambda e: e / np.maximum(np.linalg.norm(e, axis=1), 1e-15)[:, None])(np.cross(Q[ff[:, 1]] - Q[ff[:, 0]], Q[ff[:, 2]] - Q[ff[:, 0]])); f0_ = fn_(V0); D2 = np.zeros((nk, 3)); D2[key] = V[fv] - p; kf = key[ix[ff]]; nb = coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (nk, nk)).tocsr(); dg_ = np.asarray(nb.sum(1)).ravel(); first_ = None
for _ in range(40):
    Q = V0.copy(); Q[fv] = p + D2[key]; b_ = ((fn_(Q) * f0_).sum(1) < .25) & (front[ix[ff]].min(1) > .3); first_ = int(b_.sum()) if first_ is None else first_
    if not b_.any(): break
    k_ = np.unique(kf[b_]); D2[k_] = .4 * D2[k_] + .6 * (nb[k_] @ D2) / dg_[k_][:, None]
# slivers in the creases of the lids that stand across their neighbours: pulled into the surface
Y_ = np.zeros((nk, 3)); Y_[key] = p + D2[key]; lid2 = (1 - ss(.018, .023, de)) * (cKDTree(np.concatenate(ey)).query(q)[0] > .0034) * (q[:, 1] < -.05); nsl = None
for _ in range(60):
    e = np.cross(Y_[kf[:, 1]] - Y_[kf[:, 0]], Y_[kf[:, 2]] - Y_[kf[:, 0]]); vn_ = np.zeros((nk, 3)); [np.add.at(vn_, kf[:, k], e) for k in range(3)]; vn_ = nb @ vn_; vn_ /= np.maximum(np.linalg.norm(vn_, axis=1), 1e-15)[:, None]; en = e / np.maximum(np.linalg.norm(e, axis=1), 1e-15)[:, None]; b_ = ((en * vn_[kf].mean(1)).sum(1) < .40) & (lid2[kf] > .5).any(1); nsl = int(b_.sum()) if nsl is None else nsl
    if not b_.any(): break
    k_ = np.unique(kf[b_]); k_ = k_[lid2[k_] > .5]; Y_[k_] += .35 * ((nb[k_] @ Y_) / dg_[k_][:, None] - Y_[k_])
D2 = np.zeros((nk, 3)); D2[key] = Y_[key] - p; print('slivers on the lids', nsl, '->', int(b_.sum()))
V[fv] = p + D2[key]; print('folded face triangles', first_, '->', int(b_.sum()))
y = V[fv][one]; dd, j = T.query(y); s_ = fr > .9; print('face moved mm: median, most', np.round(np.percentile(np.linalg.norm(D[fr > .5], axis=1) * 1000, [50, 100]), 1), 'distance to the source mm', np.round(np.percentile(dd[s_ & (lid < .1) & (y[:, 2] < 1.60)] * 1000, [50, 90, 99]), 2))
# normals: smooth over the welded surface; at the neck the old ones, which meet the chest
e = np.cross(V[ff[:, 1]] - V[ff[:, 0]], V[ff[:, 2]] - V[ff[:, 0]]); nk_ = np.zeros((nk, 3)); [np.add.at(nk_, key[ix[ff[:, k]]], e) for k in range(3)]; nk_ /= np.maximum(np.linalg.norm(nk_, axis=1), 1e-12)[:, None]
t = np.clip(fr * 3, 0, 1)[key][:, None]; n2 = nk_[key] * t + g['n'][fv] * (1 - t); g['n'] = g['n'].copy(); g['n'][fv] = n2 / np.maximum(np.linalg.norm(n2, axis=1), 1e-9)[:, None]
# --- hair outline by direction from C: outermost hair of the source, strays taken off
C = np.array([0, -.029, 1.58]); q = HX - C; r = np.linalg.norm(q, axis=1); az = np.degrees(np.arctan2(q[:, 0], -q[:, 1])); el = np.degrees(np.arcsin(q[:, 2] / r)); B = 1.5; na, ne = 240, 110; I = np.clip(((el + 75) / B).astype(int), 0, ne - 1), np.clip(((az + 180) / B).astype(int), 0, na - 1); G = np.zeros((ne, na)); np.maximum.at(G, I, r); ok = G > 0
wrap = lambda a: np.concatenate([a[:, -40:], a, a[:, :40]], 1); G_ = wrap(G); o_ = wrap(ok); fi = ndimage.distance_transform_edt(~o_, return_distances=False, return_indices=True); G_ = G_[tuple(fi)]; G_ = ndimage.median_filter(G_, 5); G_ = np.minimum(G_, ndimage.gaussian_filter(G_, 3) + .003); big, fine = ndimage.gaussian_filter(G_, 2.6), ndimage.gaussian_filter(G_, 1.0); G_ = big + 1.35 * (fine - big)
def env(a, e): a = (np.atleast_1d(np.asarray(a, float)) + 180) % 360 - 180; return ndimage.map_coordinates(G_, [(np.broadcast_to(np.asarray(e, float), a.shape) + 75) / B - .5, (a + 180) / B - .5 + 40], order=1, mode='nearest')
skf = np.isin(fam, ('Face', 'Skin')); sk = np.unique(F[skf]); sk = sk[V[sk, 2] > 1.44]; sn = vn(V, F[skf]); KS = cKDTree(V[sk]); fa = V[sk][V[sk, 1] < -.05]; Yi = LinearNDInterpolator(fa[:, [0, 2]], fa[:, 1]); Yn = NearestNDInterpolator(fa[:, [0, 2]], fa[:, 1])
def skin_y(x, z): y = Yi(x, z); return np.where(np.isfinite(y), y, Yn(x, z))
def inside(p, depth):
    dd, j = KS.query(p, k=5); w = 1 / (dd + 1e-4) ** 2; w /= w.sum(1)[:, None]; b = (V[sk][j] * w[..., None]).sum(1); m = (sn[sk][j] * w[..., None]).sum(1); m /= np.linalg.norm(m, axis=1)[:, None]; return b - m * depth, ((p - b) * m).sum(1), m
dirv = lambda a, e: np.stack([np.sin(np.radians(a)) * np.cos(np.radians(e)), -np.cos(np.radians(a)) * np.cos(np.radians(e)), np.sin(np.radians(e))], -1)
EDGE = np.array([[90, 35.5], [19, 35.5], [12, 38], [6, 41], [0, 44], [-6, 46], [-12, 47], [-18, 46.5], [-24, 45.5], [-36, 44], [-48, 44], [-62, 45]])[::-1].astype(float); aze = lambda e: np.interp(e, EDGE[:, 0], EDGE[:, 1])
NF, NB = 16, 30; UP = [74, 61, 49, 38, 29]; LOW = [24, 18, 7, -4, -14, -24, -34, -43, -51, -58]      # rows as elevations; the last of UP is followed by the rim in front and by LOW at the sides
rim_z = lambda x: 1.6590 - .80 * (np.sqrt(np.abs(x) ** 2 + .004 ** 2) - .004) - .004 * np.exp(-((np.abs(x) - .036) / .014) ** 2)      # the inverted V, a little convex
cols = np.r_[np.linspace(-1, 1, NF + 1)[:-1], 1 + np.arange(NB) / NB]      # -1..1 front between the edges, 1..2 round the back
def azim(c, e): z = aze(e); return np.where(c <= 1, c * z, z + (c - 1) * (360 - 2 * z))
v, f, kind = [], [], []      # kind of a triangle: 0 outer, 1 inner side
def add(p): v.extend(np.atleast_2d(p).tolist()); return np.arange(len(v) - len(np.atleast_2d(p)), len(v))
def strip(a, b, k, close=False):      # quads between two rows of corners, a above b, seen from outside with columns running to the right (+azimuth)
    m = len(a)
    for i in range(m if close else m - 1):
        j = (i + 1) % m; A_, B_, C_, D_ = a[i], a[j], b[j], b[i]; P_ = np.array(v); 
        for t in (((A_, D_, C_), (A_, C_, B_)) if np.linalg.norm(P_[A_] - P_[C_]) <= np.linalg.norm(P_[B_] - P_[D_]) else ((A_, D_, B_), (B_, D_, C_))):
            if len(set(t)) == 3: f.append(t); kind.append(k)
top = add(C + dirv(0, 90) * env(0, 89)); rows = []
sc_ = np.clip(1 - np.abs(cols), 0, 1) ** .9
for e in UP: a = azim(cols, e); e_ = 90 - (90 - e) * (1 - sc_ * (47 - UP[-1]) / (90 - UP[-1])); p = C + dirv(a, e_) * env(a, e_)[:, None]; rows.append(add(p))      # the front rows end higher towards the parting
for i in range(len(cols)): f.append((top[0], rows[0][i], rows[0][(i + 1) % len(cols)])); kind.append(0)
for a, b in zip(rows, rows[1:]): strip(a, b, 0, True)
lowcol = np.r_[np.arange(NF, NF + NB), 0]; prev = rows[-1][lowcol]; side = []; hem_j = 1.1 * np.sin(np.arange(NB + 1) * 1.05 + .6); cl = np.r_[1 + np.arange(NB + 1) / NB]
for m, e in enumerate(LOW): e_ = e + hem_j * ss(-40, -58, e); a = azim(cl, e_); r = env(a, e_); p = C + dirv(a, e_) * r[:, None]; t_ = np.zeros(NB + 1); t_[[0, -1]], t_[[1, -2]], t_[[2, -3]] = (.55 if e > 15 else .60), (.28 if e > 15 else .34), .12; t_ *= ss(-34, -14, e); b, dist, nn = inside(p, -.011); p = p + (b - p) * t_[:, None]; side.append(add(p)); strip(prev, side[-1], 0); prev = side[-1]
# fringe: from the last full row to the rim, which lies near the forehead; corner columns belong to the side rows
fr0 = np.r_[rows[-1][:NF], rows[-1][NF]]; Pv = np.array(v); a0 = Pv[fr0]; c1 = Pv[side[1][0]]; c0 = Pv[side[1][-1]]; x = np.linspace(-1, 1, NF + 1); xr = np.where(x < 0, -x * c0[0], x * c1[0]); jit = 0; zr = rim_z(xr) + jit; yr = skin_y(xr, zr) - .0085; w = ss(.72, 1, np.abs(x)); P1 = np.c_[xr, yr, zr]; P1 = P1 * (1 - w)[:, None] + np.where((x < 0)[:, None], c0, c1) * w[:, None]
mid = a0 * .45 + P1 * .55; mid[:, 1] -= .0045 * (1 - w); w2 = ss(.6, 1, np.abs(x))[:, None]; e0 = np.where((x < 0)[:, None], Pv[side[0][-1]], Pv[side[0][0]]); mid = mid * (1 - w2) + (e0 + (mid - e0) * [1, .3, .3]) * w2; m_ = add(mid[1:-1]); u1 = add(P1[1:-1]); mm_ = np.r_[side[0][-1], m_, side[0][0]]; strip(fr0, mm_, 0); rimf = np.r_[side[1][-1], u1, side[1][0]]; strip(mm_, rimf, 0)
# rounded rim of the fringe and back into the forehead
back, _, _ = inside(P1 + [0, .004, .004], .002); lip = P1 * .5 + back * .5 + [0, 0, -.0006]; li = add(lip[1:-1]); ba = add(back); edL, edR = [], []
# side edges and hem: inner side
cut = side[1:]; axis = np.array([0, -.022]); inner = []
for m, (e, r) in enumerate(zip(LOW[1:], cut)):
    p = np.array(v)[r]; h = axis - p[:, :2]; h /= np.linalg.norm(h, axis=1)[:, None]; b, dist, nn = inside(p, .003); inner.append((p, np.c_[h, np.zeros(len(h))], b, dist))
lin = []; OFF = {8: (.011, .004), 7: (.015, .003), 6: (.019, .002), 5: (.026, .001)}
for m in (8, 7, 5, 4):
    p, h, b, dist = inner[m]
    rr = np.linalg.norm(p[:, :2] - axis, axis=1); o, up = OFF.get(m, (0, 0)); i_ = np.arange(len(h)); o = o + .014 * np.clip(1 - np.minimum(i_, i_[::-1]) / 4, 0, 1) * (np.minimum(i_, i_[::-1]) > 0) * (m > 4); t = p + h * np.minimum(o, np.maximum(rr - .050, .004))[:, None] + [0, 0, up]
    if m == 4: t = np.c_[axis - h[:, :2] * .030, np.full(len(h), 1.552)]      # a ceiling inside the neck closes the inner side
    lin.append(add(t))
hem_out = cut[8]; bul = add(np.array(v)[hem_out] * .5 + np.array(v)[lin[0]] * .5 + [0, 0, -.0030]); strip(hem_out, bul, 0); strip(bul, lin[0], 1)
for a, b in zip(lin, lin[1:]): strip(a, b, 1)
def edge(which):      # the cut edge towards the cheek: outer corner, a rounded middle, then skin (above the jaw) or the inner side (below)
    ou = [r[which] for r in cut]; inn = [None] * 9
    for m in range(9):
        p, h, b, dist = inner[m]
        if m >= 4: inn[m] = lin[{8: 0, 7: 1, 6: 1, 5: 2, 4: 3}[m]][which]
        else: inn[m] = add(b[which] - [0, 0, 0])[0]
    Pn = np.array(v); po, pi = Pn[ou], Pn[inn]; sg = np.sign(po[:, 0].mean()); md = add(po * .5 + pi * .5 + np.c_[-sg * .0035 * np.ones(9), -.0015 * np.ones(9), np.zeros(9)]); md[-1] = bul[which]; a, b, c = np.array(ou), md, np.array(inn)
    if which == 0: strip2(a, b, 0); strip2(b, c, 1)
    else: strip2(b, a, 0); strip2(c, b, 1)
    return md[0], inn[0]
def strip2(a, b, k):      # columns a (right) and b (left) running down
    P_ = np.array(v)
    for i in range(len(a) - 1):
        for t in ((b[i], b[i + 1], a[i + 1]), (b[i], a[i + 1], a[i])):
            if len(set(t)) == 3 and np.linalg.norm(np.cross(P_[t[1]] - P_[t[0]], P_[t[2]] - P_[t[0]])) > 1e-10: f.append(t); kind.append(k)
eR, eL = edge(0), edge(-1); l_ = np.r_[eL[0], li, eR[0]]; ba[0], ba[-1] = eL[1], eR[1]; strip(rimf, l_, 0); strip(l_, ba, 1)
v = np.array(v); f = np.array(f); kind = np.array(kind)
# single folds out: two light rounds of smoothing over the outer side, its rims stay
of = f[kind == 0]; e = np.unique(np.sort(np.r_[of[:, [0, 1]], of[:, [1, 2]], of[:, [2, 0]]], 1), axis=0); fixed_ = np.zeros(len(v), bool); fixed_[np.r_[top, rimf, l_, bul, cut[8], [r[k] for r in cut for k in (0, -1)], eR[0], eL[0]].astype(int)] = True; fixed_[np.setdiff1d(np.arange(len(v)), of)] = True
for _ in range(2): m = np.zeros_like(v); ct = np.bincount(e.ravel(), minlength=len(v)); np.add.at(m, e[:, 0], v[e[:, 1]]); np.add.at(m, e[:, 1], v[e[:, 0]]); m /= np.maximum(ct, 1)[:, None]; v = np.where(fixed_[:, None], v, v * .6 + m * .4)
# the corners at the temples, where the V runs into the cheek edge, are rounded; what lies behind them follows
cor = v[[side[1][0], side[1][-1], side[6][0], side[6][-1], side[7][0], side[7][-1]]]; dc = np.min([np.linalg.norm(v - c_, axis=1) for c_ in cor], 0); wc = (1 - ss(.012, .030, dc)) * np.isin(np.arange(len(v)), of); v0_ = v.copy()
for _ in range(6): m = np.zeros_like(v); ct = np.bincount(e.ravel(), minlength=len(v)); np.add.at(m, e[:, 0], v[e[:, 1]]); np.add.at(m, e[:, 1], v[e[:, 0]]); m /= np.maximum(ct, 1)[:, None]; v = v + (m - v) * (.5 * wc)[:, None]
o_ = np.nonzero(wc > .02)[0]; r_ = np.setdiff1d(np.arange(len(v)), of); dd, j = cKDTree(v0_[o_]).query(v0_[r_]); v[r_] += (v - v0_)[o_][j] * (1 - ss(.004, .016, dd))[:, None]
# locks: some columns lie deeper, from the ears' height to the hem
ph_ = np.arange(NB + 1); lk = .0024 * np.sin(ph_ * 2 * np.pi / 6.0 + .5) + .0012 * np.sin(ph_ * 2 * np.pi / 10 + 2); lk *= np.minimum(1, np.minimum(ph_, NB - ph_) / 3)      # few broad waves
for m, r in enumerate(side): u = v[r] - C; u /= np.linalg.norm(u, axis=1)[:, None]; v[r] += u * (lk * ss(30, 0, LOW[m]))[:, None]
# the parting: a shallow furrow from the V to the crown, the hair full on both sides of it
for r, dp in zip(rows, (.0015, .0030, .0040, .0045, .0040)):
    for c_, k_ in ((0, -1.), (1, .35), (-1, .35)): i_ = r[NF // 2 + c_]; u = v[i_] - C; v[i_] += u / np.linalg.norm(u) * dp * k_
# nothing of the outer side within 3.5 mm of the skin
ou = np.unique(f[kind == 0]); b, dist, nn = inside(v[ou], 0); near = np.linalg.norm(v[ou] - b, axis=1) < .02; tuck = np.isin(ou, np.r_[bul, l_]); push = np.where(near & ~tuck, np.clip(.0035 - dist, 0, .004), 0); v[ou] += nn * push[:, None]; print('hair pushed off the skin', int((push > 0).sum()), 'most mm', round(push.max() * 1000, 1))
n = vn(v, f); nout = vn(v, f[kind == 0]); 
# --- strand cards: rows of corners with (along, down) in metres; alpha and paint come from head_paint.py
cv, cf, cn, cst, ctile = [], [], [], [], []
def card(rowsP, rowsN, s, t, tile):
    base = sum(len(x) for x in cv); m = len(rowsP[0]); cv.append(np.concatenate(rowsP)); cn.append(np.concatenate(rowsN)); cst.append(np.concatenate([np.c_[s, np.full(m, q)] for q in t]))
    for r in range(len(rowsP) - 1):
        for i in range(m - 1): a, b, c, d = base + r * m + i, base + r * m + i + 1, base + (r + 1) * m + i + 1, base + (r + 1) * m + i; cf.extend([(a, d, c), (a, c, b)]); ctile.extend([tile] * 2)
un = lambda q: q / np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-9)
cv, cn, cst, cf, ctile = np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 2)), np.zeros((0, 3), int), np.zeros(0, int)      # no cards on this hair
# --- into the rig: old hair out, new hair and cards at the end of the lists
oh = np.unique(F[fam == 'Hair']); keep = (fam != 'Hair') & ~((fam == 'Face') & (V[F][..., 2].min(1) > 1.672)); F2 = F[keep]; b0 = len(V); hv = np.r_[v, cv]; hf = np.r_[f, cf + len(v)] + b0; hn_ = np.r_[n, cn]; dd, j = cKDTree(V0[oh]).query(hv, k=6); w = 1 / (dd + .003) ** 2; w /= w.sum(1)[:, None]; hw = np.einsum('ij,ijk->ik', w, g['w'][oh][j]); hw[hw < .02] = 0; hw /= hw.sum(1)[:, None]
# a plate 3 mm behind the lips: no slit looks into the head (compose.py paints it dark)
mx = np.linspace(-.0225, .0225, 9); my = np.interp(np.abs(mx), [0, .008, .014, .021], [-.1405, -.1397, -.1375, -.1315]) + .0030; mz = 1.5350 - .0002 * ss(.013, .021, np.abs(mx)) + .0010 * ss(.012, .021, np.abs(mx)); mp = np.r_[np.c_[mx, my, mz + .0032], np.c_[mx, my, mz - .0032]]; mt = np.array([t for i in range(8) for t in ((i, i + 9, i + 10), (i, i + 10, i + 1))]); dd, j = cKDTree(V0[fv]).query(mp); mw_ = g['w'][fv][j]; mn = np.tile([0, -1., 0], (18, 1)); mb = b0 + len(hv)
hp_ = list(PT).index('Hair');  nh, nc = len(f), len(cf); hm = g['mat'][np.nonzero(fam == 'Hair')[0][0]]; kk = np.r_[kind == 1, np.zeros(nc, bool)]
g.update(v=np.r_[V, hv, mp], n=np.r_[g['n'], hn_, mn], w=np.r_[g['w'], hw, mw_], part=np.r_[g['part'], np.full(len(hv), hp_), np.full(18, list(PT).index('Face'))], f=np.r_[F2, hf, mt + mb], fam=np.r_[fam[keep], ['Hair'] * nh, ['Strand'] * nc, ['Face'] * 16].astype('U10'), mat=np.r_[g['mat'][keep], np.full(nh + nc, hm), np.full(16, g['mat'][np.nonzero(fam == 'Face')[0][0]])], open=np.r_[g['open'][keep], np.full(nh + nc + 16, .5)], inner=np.r_[g['inner'][keep].astype(bool), kk, np.zeros(16, bool)], wisps=nc); np.savez_compressed(P / 'work/rig_split.npz', **g)
np.savez(P / 'work/cards.npz', st=np.r_[np.zeros((b0 + len(v), 2)), cst, np.zeros((18, 2))], tile=np.r_[ctile, np.full(16, -1)], first=len(g['f']) - nc - 16); print('hair', nh, 'inner', int((kind == 1).sum()), 'cards', nc, 'triangles now', len(g['f']), 'box', hv.min(0).round(4), hv.max(0).round(4)); e = np.sort(np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1); u, ct = np.unique(e, axis=0, return_counts=True); print('open edges', int((ct == 1).sum()), 'edges with 3+', int((ct > 2).sum()))
# hidden faces: nothing that any of these views shows counts as hidden
from rast import raster
k_ = (np.isin(g['fam'], ('Face', 'Hair', 'Eye', 'Skin', 'Choker'))); fk = g['f'][k_]; seen = np.zeros(len(fk), int)
for a_ in range(0, 360, 30):
    for e_ in (-35, 0, 35): idx = raster(g['v'], fk, dirv(a_, e_), np.array([0, -.03, 1.585]), .32, 420, np.zeros((len(fk), 3, 1)))[2]; seen += np.bincount(idx[idx >= 0], minlength=len(fk)) > 2
was = g['inner'].copy(); m = np.zeros(len(g['f']), bool); m[np.nonzero(k_)[0]] = seen > 0; g['inner'] = g['inner'] & ~(m & (g['fam'] == 'Face')); np.savez_compressed(P / 'work/rig_split.npz', **g); print('face triangles that count as open now', int((was & ~g['inner']).sum()))
# the head's UVs stay as long as its triangles are the same ones: only places and normals change
if (P / 'work/geo_Head.npz').exists():
    qh = dict(np.load(P / 'work/geo_Head.npz')); t_ = qh['tri']
    if len(qh['v']) == len(g['v']) and t_.max() < len(g['f']) and (g['fam'][t_] == qh['fam']).all() and (g['f'][t_] != qh['f']).any(1).mean() < .03: print('diagonals taken from the frozen UVs:', int((g['f'][t_] != qh['f']).any(1).sum())); g['f'][t_] = qh['f']; np.savez_compressed(P / 'work/rig_split.npz', **g)
    same = qh['tri'].max() < len(g['f']) and (g['f'][qh['tri']] == qh['f']).all() and len(qh['tri']) == np.isin(g['fam'], ('Face', 'Hair', 'Eye', 'Strand')).sum(); print('head UVs kept' if same else 'HEAD UVs: run uv.py')
    if same: qh.update(v=g['v'], n=g['n'][qh['f']], inner=g['inner'][qh['tri']]); np.savez(P / 'work/geo_Head.npz', **qh)
# the body keeps its UVs: same triangles, new places in the lists
qb = dict(np.load(P / 'work/stateB4/geo_Body.npz')); m = np.full(len(F), -1); m[np.nonzero(keep)[0]] = np.arange(keep.sum()); qb['tri'] = m[qb['tri']]; assert (qb['tri'] >= 0).all() and (g['f'][qb['tri']] == qb['f']).all(); qb['v'] = g['v']; np.savez(P / 'work/geo_Body.npz', **qb)
