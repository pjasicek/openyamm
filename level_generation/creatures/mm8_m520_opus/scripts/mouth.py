"""mouth.py: the step after the freeze. work/frozen (what was baked and painted, never changed) -> work/panel/{rig,rig_cover,clips,geo_*}.npz (what is exported), work/panel/mouth.json (tiles in the head atlas), and copies of rig, rig_cover, clips in work/ for the gates.
1 belt: taut round the body and close to the hide, the outer side of each rope rounded (faces split lengthways, UVs interpolated)   2 faces no ray leaves in any pose go (work/hidden.npz)
3 mouth: the crease of the lips is cut open; inner lip, dark pocket, two rows of blunt teeth, tongue; joints B_Jaw, B_LipU, B_LipD; curves in Attack, Hit, Death, Dead; shut everywhere else."""
import json, shutil
from geo import *
from limb import border
sys_ = __import__('sys'); sys_.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage
from scipy import ndimage
FZ, PO = P / 'work/fixed', P / 'work/panel'; PO.mkdir(exist_ok=True); g = dict(np.load(FZ / 'rig.npz')); gc = dict(np.load(FZ / 'rig_cover.npz')); c = dict(np.load(FZ / 'clips.npz')); import os; hid = np.load(P / 'work/hidden.npz')['never'] if not os.environ.get('ALL') else None
V, F, W, PART = g['v'].astype(float), g['f'].astype(int), g['w'].astype(float), g['part'].astype(int); pn = [str(x) for x in g['parts']]; nm = [str(x) for x in g['names']]; nb = len(F); SETS = ('Body', 'Head', 'Trim'); ST = np.full(nb, -1); UV = np.zeros((nb, 3, 2)); NO = np.zeros((nb, 3, 3))
for i, s in enumerate(SETS): q = np.load(FZ / f'geo_{s}.npz'); k = q['fid']; assert (np.sort(F[k], 1) == np.sort(q['f'], 1)).all(); F[k] = q['f']; ST[k] = i; UV[k] = q['uv'].reshape(-1, 3, 2); NO[k] = q['n'].reshape(-1, 3, 3)
assert (ST >= 0).all(); COPY = np.zeros(nb, bool); COPY[gc['cover']] = 1; q_ = P / 'work/copies_unseen.npy'; COPY[np.load(q_)[np.load(q_) >= 0]] = 0; SRC = np.arange(nb); hid = np.zeros(nb, bool) if hid is None else hid; hid = hid & (g['part'][g['f'][:, 0]] != [str(x) for x in g['parts']].index('Rope')); alive = ~hid.copy(); dr_ = FZ / 'drop.npy'; alive[np.load(dr_) if dr_.exists() else []] = 0; un = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
def addv(p, w, part): global V, W, PART; n = len(V); p = np.atleast_2d(p); V = np.vstack([V, p]); W = np.vstack([W, np.broadcast_to(w, (len(p), W.shape[1]))]); PART = np.r_[PART, np.full(len(p), part)]; return np.arange(n, n + len(p))
def addf(f, s, uv, no, copy=False): global F, ST, UV, NO, COPY, alive, SRC; f = np.atleast_2d(f); m = len(f); F = np.vstack([F, f]); ST = np.r_[ST, np.full(m, s)]; UV = np.concatenate([UV, np.reshape(uv, (m, 3, 2))]); NO = np.concatenate([NO, un(np.reshape(no, (m, 3, 3)).astype(float))]); COPY = np.r_[COPY, np.full(m, copy)]; SRC = np.r_[SRC, np.full(m, -1)]; alive = np.r_[alive, np.ones(m, bool)]
# ---------------------------------------------------------------- 0 calm planes: the normals of belly, spine and cheeks go part of the way to their own surroundings (the tangent map stays relative to them)
sf0 = np.flatnonzero((PART[F[:, 0]] == pn.index('Skin'))); cp, cn = V[F[sf0]].reshape(-1, 3), NO[sf0].reshape(-1, 3).copy()
def calm(box, sig, amount):
    """box: weight 0..1 of every corner"""
    from scipy.spatial import cKDTree
    i = np.flatnonzero(box > 0); near = np.flatnonzero(box > -1); T_ = cKDTree(cp); src = NO[sf0].reshape(-1, 3)
    for a in i: q = np.array(T_.query_ball_point(cp[a], 2.2 * sig)); q = q[(src[q] @ src[a]) > .1]; w_ = np.exp(-.5 * (np.linalg.norm(cp[q] - cp[a], axis=1) / sig) ** 2); m_ = un((src[q] * w_[:, None]).sum(0)); cn[a] = un(cn[a] * (1 - amount * box[a]) + m_ * amount * box[a])
ed0 = lambda x, a, b, w=.03: ss(a - w, a, x) * (1 - ss(b, b + w, x)); fr0 = cn[:, 1] < .1
calm(ed0(abs(cp[:, 0]), -1, .12) * ed0(cp[:, 2], 1.06, 1.26) * fr0, .045, .6); calm(ed0(abs(cp[:, 0]), -1, .06) * ed0(cp[:, 2], 1.06, 1.38) * (cn[:, 1] > .1), .04, .5); calm(ed0(abs(cp[:, 0]), .030, .11, .012) * ed0(cp[:, 2], 1.51, 1.615, .015) * (cp[:, 1] < -.13), .018, .5); NO[sf0] = cn.reshape(-1, 3, 3)
# ---------------------------------------------------------------- 1 belt
RO = pn.index('Rope'); r = np.flatnonzero(PART == RO); _, w = np.unique(V[r].round(5), axis=0, return_inverse=True); w = w.ravel(); wid = np.full(len(V), -1); wid[r] = w; m = w.max() + 1; U = np.array([V[r[w == i][0]] for i in range(m)]); rf = np.flatnonzero(PART[F[:, 0]] == RO); Q = wid[F[rf]]
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
HI = pn.index('Hide'); c0 = np.array([0., V[PART == HI][:, 1].mean(), 0]); e = np.unique(np.sort(np.r_[Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 0]]], 1), axis=0); lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (m, m)), directed=False)[1]; arm_ = W[:, [i for i, x in enumerate(nm) if '_UpperArm' in x or '_Forearm' in x or '_Hand' in x or '_Finger' in x]].sum(1); body = Tree(V, F[np.isin(PART[F[:, 0]], (HI, pn.index('Skin'))) & (arm_[F].max(1) < .05)]); sec = np.full(m, -1); role = np.full(m, -1); U2 = U.copy(); ns = 0
for s in range(lab.max() + 1):
    i = np.flatnonzero(lab == s); a = np.arctan2(U[i, 0], -(U[i, 1] - c0[1])); o = i[np.argsort(a)]; ed = {tuple(x) for x in e}; near_ = lambda x, y: (min(x, y), max(x, y)) in ed
    # a section: four points joined in a ring whose angles lie together
    left = set(i.tolist()); start = min(left, key=lambda q: abs(np.arctan2(U[q, 0], -(U[q, 1] - c0[1])))); ph = lambda q: np.arctan2(U[q, 0], -(U[q, 1] - c0[1])); order = sorted(left, key=ph); G = []
    seam = 2 if len(order) % 4 == 0 and np.degrees(ph(order[0])) < -175 and np.degrees(ph(order[1])) - np.degrees(ph(order[0])) < 3 and np.degrees(ph(order[2])) - np.degrees(ph(order[1])) > 5 else 0; order = order[seam:] + order[:seam]; G = np.array(order).reshape(-1, 4); C = U[G].mean(1); T_ = un(np.roll(C, -1, 0) - np.roll(C, 1, 0)); O_ = un(np.cross(T_, [0, 0, 1.])); O_ *= np.sign((O_ * (C - c0)).sum(1))[:, None]; Z_ = un(np.cross(O_, T_)); Z_ *= np.sign(Z_[:, 2])[:, None]; rad = np.linalg.norm(U[G] - C[:, None], axis=2).mean(1); R0 = np.median(rad)
    for j, q in enumerate(G):
        x, z = (U[q] - C[j]) @ O_[j], (U[q] - C[j]) @ Z_[j]; k = np.argsort(np.arctan2(z, x)); off = np.argmax(x[k]); k = np.roll(k, -off); role[q[k]] = np.arange(4); sec[q] = ns + j      # 0 outside, 1 up, 2 inside, 3 down
    th = np.arctan2(C[:, 0], -(C[:, 1] - c0[1])); D_ = np.stack([np.sin(th), -np.cos(th), 0 * th], 1); rs = np.zeros(len(G))
    for dz in np.linspace(-.5, .5, 5) * R0: o_ = c0 + D_ * .4 + np.array([0, 0, 1.]) * (C[:, 2] + dz)[:, None]; h = body.ray(o_, -D_, .4)[0]; rs = np.maximum(rs, np.where(np.isfinite(h) & (h < .4), .4 - h, 0))
    P0 = np.stack([np.sin(th) * rs, -np.cos(th) * rs], 1); from scipy.spatial import ConvexHull; H = P0[ConvexHull(P0).vertices]; hull = np.zeros(len(G))
    for x0, x1 in zip(H, np.roll(H, -1, 0)):
        d2 = D_[:, :2]; A = x1 - x0; den = d2[:, 0] * A[1] - d2[:, 1] * A[0]; t = (x0[0] * A[1] - x0[1] * A[0]) / np.where(abs(den) < 1e-9, 1e-9, den); u = (x0[0] * d2[:, 1] - x0[1] * d2[:, 0]) / np.where(abs(den) < 1e-9, 1e-9, den); hull = np.maximum(hull, np.where((u > -.001) & (u < 1.001) & (t > 0), t, 0))
    want = rs * .7 + hull * .3; sm = want.copy()
    for _ in range(3): sm = (np.roll(sm, 1) + 2 * sm + np.roll(sm, -1)) / 4
    sm = np.maximum(sm, rs - .001) - R0 * .30; zc = C[:, 2].copy()
    for _ in range(4): zc = (np.roll(zc, 1) + 2 * zc + np.roll(zc, -1)) / 4
    RR = R0 * 1.04
    if s == 0:      # the lower rope gives way where the other one crosses it (about -97 and +68 degrees), so the belt stays as wide as it was
        for c_ in (-97, 68): sm = sm - .6 * RR * np.exp(-(((np.degrees(th) - c_ + 180) % 360 - 180) / 17) ** 2)
    if s == 0: ROPE0 = (th.copy(), sm.copy(), zc.copy())
    else:      # the second rope lies over the first one wherever they come closer than their own thickness (panel 1, V7)
        per_ = lambda y: np.interp(th, np.r_[ROPE0[0] - 2 * np.pi, ROPE0[0], ROPE0[0] + 2 * np.pi][(oo := np.argsort(np.r_[ROPE0[0] - 2 * np.pi, ROPE0[0], ROPE0[0] + 2 * np.pi]))], np.r_[y, y, y][oo]); r0_, z0_ = per_(ROPE0[1]), per_(ROPE0[2]); dz = zc - z0_
        need = np.where(np.abs(dz) < 1.62 * RR, r0_ + np.sqrt(np.maximum((1.62 * RR) ** 2 - dz ** 2, 0)), -1.); lift = np.maximum(need - sm, 0); l0 = lift.copy()
        for _ in range(3): lift = np.maximum(l0, (np.roll(lift, 1) + 2 * lift + np.roll(lift, -1)) / 4)
        sm = sm + lift; print('   second rope lifted by mm', (lift * 1e3).round(1).tolist())
    old = np.hypot(C[:, 0], C[:, 1] - c0[1]); C2 = c0 + D_ * sm[:, None]; C2[:, 2] = zc; T2 = un(np.roll(C2, -1, 0) - np.roll(C2, 1, 0)); O2 = un(np.cross(T2, [0, 0, 1.])); O2 *= np.sign((O2 * D_).sum(1))[:, None]; Z2 = un(np.cross(O2, T2)); Z2 *= np.sign(Z2[:, 2])[:, None]; RR = R0 * 1.04
    for j, q in enumerate(G):
        for x in q: aa = role[x] * np.pi / 2; U2[x] = C2[j] + RR * (math.cos(aa) * O2[j] + math.sin(aa) * Z2[j])
    if s == 0: CEN = np.zeros((0, 3)); OV = CEN.copy(); ZV = CEN.copy()
    CEN = np.vstack([CEN, C2]); OV = np.vstack([OV, O2]); ZV = np.vstack([ZV, Z2]); print(f'belt rope {s}: {len(G)} sections, radius {R0 * 1e3:.1f} mm, distance of the centre from the hide before {np.percentile(old - rs, [0, 50, 100]) * 1e3 // .1 / 10} after {np.percentile(sm - rs, [0, 50, 100]) * 1e3 // .1 / 10} mm; greatest bend between sections before {np.degrees(np.arccos(np.clip((un(np.roll(C, -1, 0) - C) * un(C - np.roll(C, 1, 0))).sum(1), -1, 1))).max():.0f} after {np.degrees(np.arccos(np.clip((un(np.roll(C2, -1, 0) - C2) * un(C2 - np.roll(C2, 1, 0))).sum(1), -1, 1))).max():.0f} deg'); ns += len(G)
V[r] = U2[w]; mid = {}
def middle(a, b):
    k = (min(a, b), max(a, b))
    if k not in mid: j = sec[wid[a]]; aa = {(0, 1): 45, (0, 3): -45}[tuple(sorted((role[wid[a]], role[wid[b]])))]; aa = math.radians(aa); mid[k] = addv(CEN[j] + R0 * 1.04 * (math.cos(aa) * OV[j] + math.sin(aa) * ZV[j]), (W[a] + W[b]) / 2, RO)[0]
    return mid[k]
quads = {}
for t in rf: quads.setdefault((tuple(sorted(set(sec[wid[F[t]]].tolist()))), tuple(sorted(set(role[wid[F[t]]].tolist()))), int(lab[wid[F[t, 0]]])), []).append(t)
nq = 0
for (ss_, ro, _), ts in quads.items():
    if len(ss_) != 2 or ro not in ((0, 1), (0, 3)) or len(ts) != 2 or hid[ts].any(): continue
    # corner attributes by vertex; both triangles of a quad agree
    at = {}
    for t in ts:
        for k in range(3): at.setdefault(int(F[t, k]), (UV[t, k], NO[t, k]))
    vs = {(int(sec[wid[x]]), int(role[wid[x]])): x for x in at}
    if len(at) != 4: continue
    s0, s1 = ss_; a0, b0, a1, b1 = vs[(s0, ro[0])], vs[(s0, ro[1])], vs[(s1, ro[0])], vs[(s1, ro[1])]; m0, m1 = middle(a0, b0), middle(a1, b1); mix = lambda x, y: ((at[x][0] + at[y][0]) / 2, un(at[x][1] + at[y][1])); at[m0], at[m1] = mix(a0, b0), mix(a1, b1); fn = np.cross(V[F[ts[0], 1]] - V[F[ts[0], 0]], V[F[ts[0], 2]] - V[F[ts[0], 0]])
    for q in ((a0, m0, m1, a1), (m0, b0, b1, m1)):
        q = q if np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]]) @ fn > 0 else q[::-1]
        for tr in ((q[0], q[1], q[2]), (q[0], q[2], q[3])): addf(tr, ST[ts[0]], [at[x][0] for x in tr], [at[x][1] for x in tr])
    alive[ts] = 0; nq += 1
print('belt: outer quads rounded', nq)
# ---------------------------------------------------------------- 3 mouth: cut
SK = pn.index('Skin'); hd, nk = nm.index('B_Head'), nm.index('B_Neck'); a_ = abs(V[:, 0]); lip = [57, 1670, 561, 296, 1667, 558, 1160, 5, 2035, 938, 1216, 71]; inn = (a_ < .0475) & (V[:, 2] > 1.5375) & (V[:, 2] < 1.547) & (V[:, 1] > -.222) & (V[:, 1] < -.195) & (PART == SK); inn[lip] = 1; cut = (PART[F[:, 0]] == SK) & inn[F].all(1); alive[cut] = 0
def split(a, b):
    """the edge a-b gets a middle point in every living face that has it; colours and normals stay interpolated"""
    n = addv((V[a] + V[b]) / 2, (W[a] + W[b]) / 2, SK)[0]
    for t in np.flatnonzero(alive & (F == a).any(1) & (F == b).any(1)):
        f = F[t].tolist(); k = next(i for i in range(3) if {f[i], f[(i + 1) % 3]} == {a, b}); i, j, l = k, (k + 1) % 3, (k + 2) % 3; um, nm_ = (UV[t, i] + UV[t, j]) / 2, NO[t, i] + NO[t, j]
        addf([f[i], n, f[l]], ST[t], [UV[t, i], um, UV[t, l]], [NO[t, i], nm_, NO[t, l]]); addf([n, f[j], f[l]], ST[t], [um, UV[t, j], UV[t, l]], [nm_, NO[t, j], NO[t, l]]); alive[t] = 0
    return n
up = [2035, split(2035, 1670), 1670, split(1670, 57), 57, split(57, 561), 561, split(561, 938), 938]; lo = [1160, split(1160, 1667), 1667, split(1667, 296), 296, split(296, 558), 558, split(558, 5), 5]; CR = [1423, 295]
ux = np.array([-.0465, -.036, -.0252, -.0126, 0, .0126, .0252, .036, .0465]); uy = np.array([-.2100, -.2200, -.2262, -.2284, -.2290, -.2284, -.2262, -.2200, -.2100]); uz = np.array([1.5424, 1.5424, 1.5422, 1.5416, 1.5412, 1.5416, 1.5422, 1.5424, 1.5424]); V[up] = np.c_[ux, uy, uz]
lx = np.array([-.0482, -.0405, -.0325, -.0165, 0, .0165, .0325, .0405, .0482]); V[lo] = np.c_[lx, np.interp(lx, ux, uy) + np.r_[.0056, .0006 * np.ones(7), .0056], np.interp(lx, ux, uz) + np.r_[-.0010, .0016 * np.ones(7), -.0010]]
LOOP = lo + [295] + up[::-1] + [1423]; bl = [l for l in border(F[alive & (PART[F[:, 0]] == SK)]) if set(lip[:6]) & set(l)]; assert len(bl) == 1 and set(bl[0]) == set(LOOP), (len(LOOP), [len(b) for b in bl], set(bl[0]) ^ set(LOOP))
# joints
HINGE = np.array([0, -.085, 1.572]); PU, PD = np.array([0, -.222, 1.546]), np.array([0, -.222, 1.536]); J0 = len(nm); nm += ['B_Jaw', 'B_LipU', 'B_LipD']; JW, LU, LD = J0, J0 + 1, J0 + 2; W = np.hstack([W, np.zeros((len(W), 3))]); EX = lambda j: np.eye(J0 + 3)[j]
mz = lambda x: np.interp(abs(x), ux[4:], uz[4:]); ang = lambda p: np.degrees(np.arctan2(HINGE[2] - p[..., 2], -(p[..., 1] - HINGE[1])))
def jaw(p):
    """how much a point of the head skin goes with the jaw"""
    x = abs(p[:, 0]); q = np.stack([np.clip(p[:, 0], -.0475, .0475), np.interp(np.clip(x, 0, .0475), ux[4:], uy[4:]), mz(np.clip(x, 0, .0465))], -1); d = np.linalg.norm(p - q, axis=1); lat = np.linalg.norm((p - q) * [1, .55, 0], axis=1); half = 1.2 + 15 * ss(.004, .050, lat); a = ang(p) - ang(q); out = ss(-half, half, a); return out * (1 - ss(-.155, -.082, p[:, 1])) * ss(1.435, 1.475, p[:, 2])
isk = (PART == SK) & (V[:, 2] > 1.44) & (V[:, 2] < 1.62) & (V[:, 1] < -.06); jw = np.zeros(len(V)); jw[isk] = jaw(V[isk]); jw[up] = 0; jw[lo] = [.62, .80, .92, .985, 1, .985, .92, .80, .62]; jw[[2035, 938]] = .32; jw[CR] = .47; lat_ = lambda x: 1 - ss(.026, .062, abs(x)); uw, dw = np.zeros(len(V)), np.zeros(len(V))
hz = V[:, 2] - mz(np.clip(V[:, 0], -.0465, .0465)); k = isk & (V[:, 1] < -.19); uw[k] = (1 - ss(.005, .027, hz[k])) * lat_(V[k, 0]) * (1 - jw[k]) * (hz[k] > -.002); dw[k] = (1 - ss(.006, .024, -hz[k])) * lat_(V[k, 0]) * jw[k]; uw[lo] = 0; dw[up] = 0; uw[up] = lat_(V[up, 0]) * (1 - jw[up]); dw[lo] = lat_(V[lo, 0]) * jw[lo]
WJ = .35; WH = np.flatnonzero(PART == pn.index('Whisker')); from scipy.spatial import cKDTree; ks = np.flatnonzero(isk); dd, ii = cKDTree(V[ks]).query(V[WH], k=4); ww = 1 / (dd + .004); jw[WH] = WJ * ss(1.44, 1.53, V[WH, 2]) * (jw[ks][ii] * ww).sum(1) / ww.sum(1) * (1 - ss(.02, .06, dd[:, 0])); mv = isk.copy(); mv[WH] = 1; H0 = W[mv, hd].copy(); W[mv, JW] = H0 * (jw[mv] - dw[mv]); W[mv, LU] = H0 * uw[mv]; W[mv, LD] = H0 * dw[mv]; W[mv, hd] = H0 * (1 - jw[mv] - uw[mv]); print('jaw: skin points', int((W[:, JW] > .01).sum()), 'whisker points', int((jw[WH] > .02).sum()), 'most there', jw[WH].max().round(2))
# tiles in the head atlas: what the dead faces left free
hf = alive & (ST == 1); cov = coverage(UV[hf] * [1, -1] + [0, 1], 1024, 1024) > 0; blocked = ndimage.binary_dilation(cov, np.ones((3, 3)), 3); blocked[:3] = blocked[-3:] = True; blocked[:, :3] = blocked[:, -3:] = True
def tile(wd, hg):
    I = np.pad(np.cumsum(np.cumsum(blocked, 0), 1), ((1, 0), (1, 0))); wd2, hg2 = wd + 6, hg + 6; s = I[hg2:, wd2:] - I[:-hg2, wd2:] - I[hg2:, :-wd2] + I[:-hg2, :-wd2]; y, x = np.nonzero(s == 0)
    if not len(y) and os.environ.get('ALL'): return (10, 10, wd, hg)
    if not len(y): return None
    assert len(y), ('no room for', wd, hg, 'free', round(1 - blocked.mean(), 3), 'widest at this height', max(w for w in range(8, 200) if (lambda a: (a == 0).any())(I[hg2:, w:] - I[:-hg2, w:] - I[hg2:, :-w] + I[:-hg2, :-w]))); y, x = int(y[0]) + 3, int(x[0]) + 3; blocked[y - 3:y + hg + 3, x - 3:x + wd + 3] = True; return (x, y, wd, hg)
TT = {}; b0_ = blocked.copy()
for sc_ in np.arange(1, .55, -.04):                            # the largest common size at which all six find room
    blocked = b0_.copy(); TT = {}
    for n_, wd_, hg_ in (('cave', 72, 40), ('teeth00', 50, 27), ('teeth01', 50, 27), ('teeth10', 50, 27), ('teeth11', 50, 27), ('tongue', 32, 28)): TT[n_] = tile(int(round(wd_ * sc_)), int(round(hg_ * sc_)))
    if all(TT.values()): print('tiles of the mouth at', round(float(sc_), 2)); break
print('tiles', TT); px = lambda t, u, v: np.array([(TT[t][0] + u * TT[t][2]) / 1024, 1 - (TT[t][1] + v * TT[t][3]) / 1024])      # u right, v down, 0..1
MO, TO, TG = len(pn), len(pn) + 1, len(pn) + 2; pn += ['Mouth', 'Tooth', 'Tongue']; L0 = np.array(LOOP); n0 = len(L0); isup = np.array([x in up for x in LOOP]); sgn = np.where(isup, 1., -1.); sgn[[LOOP.index(x) for x in CR]] = 0
def lin(j): return EX(j)
R1 = V[L0] + np.c_[-V[L0, 0] * .03, np.full(n0, .0075), sgn * .0030]; i1 = np.array([addv(R1[k], W[L0[k]], MO)[0] for k in range(n0)]); th = np.array([math.atan2(s * 1.0, x / .046) if s else (0. if x > 0 else math.pi) for s, x in zip(sgn, V[L0, 0])]); th = np.array([math.atan2(s * math.sqrt(max(0, 1 - min(1, abs(x) / .0483) ** 2)) + 1e-9 * (s or 1), x / .0483) for s, x in zip(sgn, V[L0, 0])])
def cave(xr, zu, zd, y, zc): return np.c_[xr * np.cos(th), y + .018 * np.cos(th) ** 2, zc + np.where(np.sin(th) > 0, zu, zd) * np.sin(th)]
mixj = lambda t: np.clip(.5 - .75 * np.sin(t), 0, 1); wave = lambda t: np.array([EX(hd) * (1 - mixj(x)) + EX(JW) * mixj(x) for x in t]); i2 = np.array([addv(p, q, MO)[0] for p, q in zip(cave(.040, .020, .018, -.172, 1.541), wave(th))]); ic = addv([0, -.112, 1.538], (EX(hd) + EX(JW)) / 2, MO)[0]
per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[np.r_[L0, L0[0]]], axis=0), axis=1))]; per /= per[-1]; cen = np.array([0, -.17, 1.541])
def inward(p): return un(cen - p) + 1e-6
rows = [(L0, 0.), (i1, .22), (i2, .78)]
for (a, va), (b, vb) in zip(rows[:-1], rows[1:]):
    for k in range(n0):
        l = (k + 1) % n0
        for q in ([(a, k, k, va), (a, l, k + 1, va), (b, l, k + 1, vb)], [(a, k, k, va), (b, l, k + 1, vb), (b, k, k, vb)]):
            f = [int(z[0][z[1]]) for z in q]; uv = [px('cave', per[z[2]], z[3]) for z in q];
            addf(f, 1, uv, [inward(V[x]) for x in f])
for k in range(n0): l = (k + 1) % n0; f = [int(i2[k]), int(i2[l]), int(ic)]; uv = [px('cave', per[k], .78), px('cave', per[k + 1], .78), px('cave', (per[k] + per[k + 1]) / 2, 1)]; addf(f, 1, uv, [inward(V[x]) for x in f])
# the lip strip runs against the skin along the loop, as a closed surface does
sd = {(int(t[i]), int(t[(i + 1) % 3])) for t in F[alive & (PART[F] == SK).all(1)] for i in range(3)}; ls = [t for t in range(len(F)) if alive[t] and (F[t] >= i1[0]).any() and np.isin(F[t], np.r_[L0, i1]).all()]
wrong = any((int(F[t][i]), int(F[t][(i + 1) % 3])) in sd and F[t][i] in LOOP for t in ls for i in range(3))
if wrong:
    assert 0, 'the pocket is inside out'
    for t in ls: F[t] = F[t][::-1].copy(); UV[t] = UV[t][::-1].copy(); NO[t] = NO[t][::-1].copy()
alive_m = np.flatnonzero(alive & np.isin(PART[F[:, 0]], (SK, MO))); de = {}
for t in alive_m:
    for i in range(3): de.setdefault((int(F[t][i]), int(F[t][(i + 1) % 3])), []).append(t)
bad = [k for k, v in de.items() if len(v) > 1 and (set(F[v].ravel().tolist()) & set(range(i1[0], ic + 1)))]; print('edges run twice the same way in the mouth', len(bad), {(int((np.array(k) >= i1[0]).sum()), int((np.array(k) >= i2[0]).sum())) for k in bad}); print('lip strip', len(ls), 'faces, turned' if wrong else 'faces, as built')
# teeth: 8 blunt blocks a row, from the gum to the biting line; the upper row bites 1.5 mm in front of the lower one
wt = np.array([.0082, .0092, .0098, .0108]); xe = np.r_[-np.cumsum(wt[::-1])[::-1], 0, np.cumsum(wt[::-1])]; arc = lambda x, d: np.interp(abs(x), ux[4:], uy[4:]) + d; rng = np.random.default_rng(4)
for row, (d, z0, z1, j) in enumerate(((.0125, 1.5555, 1.5400, hd), (.0142, 1.5292, 1.5402, JW))):
    for t in range(8):
        a, b = xe[t] + .0004, xe[t + 1] - .0004; zz = z1 + rng.uniform(-.0009, .0009) * (1 if row == 0 else .8); zz = zz - .0006 if row == 0 else zz; s_ = .0007; cx = (a + b) / 2
        fr = np.array([[a + s_, arc(a, d + .001), z0], [b - s_, arc(b, d + .001), z0], [b, arc(b, d), zz + (.0016 if row == 0 else -.0016) * 1.0], [a, arc(a, d), zz + (.0016 if row == 0 else -.0016)]]); bk = np.array([[a + s_, arc(a, d + .009), z0], [b - s_, arc(b, d + .009), z0], [b - .001, arc(b, d + .0065), zz], [a + .001, arc(a, d + .0065), zz]]); fm = np.array([[b - .0015, arc(b, d + .0014), zz], [a + .0015, arc(a, d + .0014), zz]]); I = addv(np.vstack([fr, fm, bk]), EX(j), TO); fc = np.array([0, -1., .1]); du, dv = (t, row); u0, u1 = (t % 4 + .06) / 4, (t % 4 + .94) / 4; v0, v1, v2, v3 = np.array([.03, .62, .76, .95]); c_ = np.array([cx, arc(cx, d + .02), (z0 + zz) / 2])
        TX = {0: (u0, v0), 1: (u1, v0), 2: (u1, v1), 3: (u0, v1), 4: (u1, v2), 5: (u0, v2), 8: (u1, v3), 9: (u0, v3)}; Fq = [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 8, 9)]
        for q in Fq + ([(1, 6 + 1, 8, 2)] if t == 7 else []) + ([(0, 6, 9, 3)] if t == 0 else []):      # the sides between two teeth are never seen: the gap is dark
            X = V[I[list(q)]]; fn = np.cross(X[1] - X[0], X[2] - X[0]); q = q if fn @ (X.mean(0) - c_) > 0 else q[::-1]; edge = {6: (u0, v0), 7: (u1, v0)}
            if set(q) & {6, 7}: side = u0 + .02 if 0 in q else u1 - .02; tx = {x: (side, v0 if x in (0, 1, 6, 7) else v1) for x in q}
            else: tx = TX
            for tr in ((q[0], q[1], q[2]), (q[0], q[2], q[3])): addf(I[list(tr)], 1, [px(f'teeth{row}{t // 4}', *tx[x]) for x in tr], [un(V[I[x]] - c_) + ((0, -.8, 0) if x < 6 else (0, 0, 0)) for x in tr])
# tongue: a plain low hump on the floor of the mouth
gx = np.linspace(-1, 1, 4); gy = np.linspace(0, 1, 4); tong = np.array([[x * .021 * (1 - .55 * t ** 4), -.150 - .052 * t, 1.5275 + .0095 * (1 - x * x) + .004 * math.sin(math.pi * min(1, t * 1.05))] for t in gy for x in gx]); I = addv(tong, EX(JW), TG).reshape(4, 4)
for a in range(3):
    for b in range(3):
        for tr in (((a, b), (a, b + 1), (a + 1, b + 1)), ((a, b), (a + 1, b + 1), (a + 1, b))):
            f = [int(I[x]) for x in tr]; s_ = 1 if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])[2] > 0 else -1; tr = tr[::s_]; addf([int(I[x]) for x in tr], 1, [px('tongue', .03 + .94 * x[1] / 3, .03 + .94 * x[0] / 3) for x in tr], [un(np.array([gx[x[1]] * .5, -.35 * gy[x[0]], 1])) for x in tr])
# ---------------------------------------------------------------- clips
KEYS = dict(Attack=[(0, 0, 0, 0), (7, 0, 0, 0), (11, 8, 8, 6), (14, 6, 9, 7), (17, 1, 9.5, 8), (24, 1, 10, 8.5), (27, 9, 10, 8), (30, 21, 9, 6), (33, 19, 8, 6), (36, 9, 6, 4), (40, 0, 0, 0), (48, 0, 0, 0)], Hit=[(0, 0, 0, 0), (1, 0, 0, 0), (4, 6, 9, 7), (7, 4, 8, 6), (12, 0, 0, 0), (19, 0, 0, 0)], Death=[(0, 0, 0, 0), (2, 0, 0, 0), (7, 9, 8, 6), (13, 8, 7, 5), (18, 8, 6, 4), (23, 13, 5, 4), (28, 12, 4, 3), (38, 7, 1.5, 2), (54, 7, 1.5, 2)], Dead=[(0, 7, 1.5, 2), (1, 7, 1.5, 2)])      # frame, jaw in degrees, upper lip and lower lip in mm
Rh, ph = g['R'][hd], g['pos'][hd]; from scipy.interpolate import PchipInterpolator
for k in [x[:-2] for x in c if x.endswith('|R')]:
    R, p = c[k + '|R'].astype(float), c[k + '|p'].astype(float); n = len(R); K_ = np.array(KEYS.get(k, [(0, 0, 0, 0), (max(1, n - 1), 0, 0, 0)]), float); a, u, d = np.clip(PchipInterpolator(K_[:, 0], K_[:, 1:])(np.arange(n)), 0, None).T; q = R[:, hd] @ Rh.T; X = np.stack([rx(np.array(math.radians(x))) if False else np.array([[1, 0, 0], [0, math.cos(math.radians(x)), -math.sin(math.radians(x))], [0, math.sin(math.radians(x)), math.cos(math.radians(x))]]) for x in a]); o = np.zeros((n, 3)); pj = p[:, hd] + q @ (HINGE - ph); up_, dn_ = o.copy(), o.copy(); up_[:, 2] = u / 1e3; up_[:, 1] = u / 1e3 * .15; dn_[:, 2] = -d / 1e3; dn_[:, 1] = d / 1e3 * .1
    pu = p[:, hd] + np.einsum('fab,fb->fa', q, PU - ph + up_); pd = pj + np.einsum('fab,fb->fa', q @ X, PD - HINGE + dn_); c[k + '|R'] = np.concatenate([R, (q @ X @ Rh)[:, None], R[:, hd][:, None], (q @ X @ Rh)[:, None]], 1); c[k + '|p'] = np.concatenate([p, pj[:, None], pu[:, None], pd[:, None]], 1)
# ---------------------------------------------------------------- write
_, kw = np.unique(V.round(5), axis=0, return_inverse=True); kw = kw.ravel(); al = np.flatnonzero(alive); e = kw[np.r_[F[al][:, [0, 1]], F[al][:, [1, 2]]]]; lb = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (kw.max() + 1,) * 2), directed=False)[1]; cnt = np.bincount(lb[kw[F[al][:, 0]]]); small = al[cnt[lb[kw[F[al][:, 0]]]] <= 3]; xp = P / 'work/extra_copies.npy'; room = 11990 - int(alive.sum()) - int((alive & COPY).sum()) + len(small); al_ = alive.copy(); al_[small] = 0; back_ = {int(x): i for i, x in enumerate(SRC) if x >= 0 and al_[i] and not COPY[i]}; ex = [back_[x] for x in (np.load(xp).tolist() if xp.exists() else []) if x in back_][:max(room, 0)]; COPY[ex] = 1; print('turned copies added where the party looked through', len(ex)); print('crumbs left by the hidden faces', len(small), [pn[i] for i in PART[F[small][:, 0]]]); alive[small] = 0
use = np.flatnonzero(alive); F2, ST2, UV2, NO2, CP = F[use], ST[use], UV[use], NO[use], np.flatnonzero(COPY[use]); W[W < .004] = 0; n5 = 0
for v_ in np.flatnonzero((W > 0).sum(1) > 4):      # four joints a point: the smallest new share goes back to what it was taken from, never a share of the neck
    while (W[v_] > 0).sum() > 4 and W[v_, [JW, LU, LD]].any(): j_ = min((x for x in (JW, LU, LD) if W[v_, x] > 0), key=lambda x: W[v_, x]); W[v_, JW if j_ == LD and W[v_, JW] > 0 else hd] += W[v_, j_]; W[v_, j_] = 0; n5 += 1
print('points brought back to four joints', n5); keep = np.unique(F2); mp = np.full(len(V), -1); mp[keep] = np.arange(len(keep)); F2 = mp[F2]; W = W[keep]; W /= W.sum(1)[:, None]
if 'col' in g: g['col'] = np.vstack([g['col'], [(.35, .12, .1), (.85, .75, .55), (.6, .25, .22)]])
g.update(v=V[keep], f=F2, w=W, part=PART[keep], parts=np.array(pn), names=np.array(nm), parent=np.r_[g['parent'], hd, hd, JW], pos=np.vstack([g['pos'], HINGE, PU, PD]), R=np.concatenate([g['R'], np.repeat(Rh[None], 3, 0)]))
if 'donor' in g and np.ndim(g['donor']) and len(g['donor']) == J0: g['donor'] = np.concatenate([g['donor'], g['donor'][[hd] * 3]])
g.update(vold=keep, src=SRC[use]); np.savez(PO / 'rig.npz', **g); g2 = dict(g); u_, inv = np.unique(F2[CP], return_inverse=True); g2['f'] = np.vstack([F2, inv.reshape(-1, 3)[:, ::-1] + len(g['v'])]); g2.update(cover=CP, cover_v=u_)
for k in ('v', 'part', 'w'): g2[k] = np.concatenate([g[k], g[k][u_]])
np.savez(PO / 'rig_cover.npz', **g2); np.savez(PO / 'clips.npz', **c)
for i, s in enumerate(SETS): k = np.flatnonzero(ST2 == i); np.savez(PO / f'geo_{s}.npz', v=g['v'], f=F2[k], uv=UV2[k], n=NO2[k], fid=k)
json.dump(TT, open(PO / 'mouth.json', 'w'))
if os.environ.get('ALL'): shutil.copy2(PO / 'rig_cover.npz', P / 'work/full_cover.npz'); print('full mesh', len(g2['f'])); sys_.exit()
for f in ('rig', 'rig_cover', 'clips'): shutil.copy2(PO / f'{f}.npz', P / f'work/{f}.npz')
print('triangles', len(F2), 'with turned copies', len(g2['f']), 'joints', len(nm), 'cut at the lips', int(cut.sum()), 'hidden faces gone', int(hid.sum()), 'influences', int((W > .004).sum(1).max()))
