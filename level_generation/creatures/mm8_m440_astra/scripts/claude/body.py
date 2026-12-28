"""Claude round, step 1: the ogre's skin, rebuilt from the MPFB man by a spine sweep instead of horizontal shears.
Works in the BIND pose (arms spread 36 degrees), millimetres, X to his left, Y up, Z forward. Trunk, neck, shoulders, arms and legs are new; hands, feet and
the front of the face come from the earlier pass on the same vertex order. Writes work/c/rig.json and work/c/skin.npz (dense, 53,514 points)."""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from headform import headform, skull, underjaw
from scipy.interpolate import PchipInterpolator as Curve
from scipy.sparse import coo_matrix
P = Path(__file__).resolve().parents[2]; sys.path.append(str(P / 'scripts'))
A = np.array; X, Y, Z = np.eye(3)
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def smooth(a, b, t): f = np.clip((t - a) / (b - a), 0, 1); return f * f * (3 - 2 * f)
def g(t, w): return np.exp(-(t / w) ** 2)
def curve(rows): r = A(rows, float); r = r[np.argsort(r[:, 0])]; c = Curve(r[:, 0], r[:, 1:]); return lambda t: c(np.clip(t, r[0, 0], r[-1, 0]))
def c1(rows): f = curve(rows); return lambda t: f(t)[..., 0]
def Rz(a): a = np.radians(a); return A([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
def mix(a, b, t): return a + (b - a) * t[:, None]
SPREAD = 36.
# ---------------------------------------------------------------- rig: neck and head back over the chest, shoulders back beside the rib cage
SHOULDER = A([262., 1284., 62.]); HEAD = A([0., 1371., 252.]); NECK = A([0., 1292., 118.])
old = {k: (p, A(v) * 1000) for k, (p, v) in json.loads((P / 'scripts/rig.json').read_text()).items()}
rig = {k: (p, v.copy()) for k, (p, v) in old.items() if k not in ('SkirtR', 'SkirtL', 'Front')}
for s, side in ((-1, 'R'), (1, 'L')):
    d = SHOULDER * [s, 1, 1] - old[f'B_{side}_UpperArm'][1]
    for k in rig:
        if k.startswith(f'B_{side}_') and any(q in k for q in ('Arm', 'Forearm', 'Hand', 'Finger')) or (s < 0 and k == 'Club'): rig[k][1][:] += d
    rig[f'B_{side}_Clavicle'][1][:] = [s * 70, 1280, 60]
rig['B_Neck'][1][:] = NECK
jaw = old['Jaw'][1] - old['B_Head'][1]; rig['B_Head'][1][:] = HEAD; rig['Jaw'][1][:] = headform(HEAD + jaw * [1, 1.1, .8])
for k, v in (('B_Spine', (0, 940, -8)), ('B_Spine1', (0, 1060, -6)), ('B_Spine2', (0, 1170, 8))): rig[k][1][:] = v
for side in 'RL': k = rig[f'B_{side}_Toe0'][1]; k[2] += 30 * float(smooth(60, 190, k[2]))           # forefoot 3 cm longer
J = list(rig); B = {k: v for k, (p, v) in rig.items()}

m = np.load(P / 'work/base.npz')
def xyz(v): return v[:, [0, 2, 1]] * [1000., 1000., -1000.]
N = len(m['g_body']); V0 = xyz(m['co'])[:N]; F = m['faces']; F = F[(F < N).all(1)]
bn = m['bn'].tolist(); W0 = m['W'][:N].astype(float); W0 /= W0.sum(1, keepdims=True)
H = dict(zip(bn, xyz(m['head']))); T1 = dict(zip(bn, xyz(m['tail'])))
tn = m['tn'].tolist(); T = m['T']
V = V0.copy()
for name, val in {'torso-muscle-pectoral-incr': .35, 'torso-muscle-dorsi-incr': .8, 'torso-vshape-incr': .5, 'neck-scale-horiz-incr': .6, 'neck-scale-depth-incr': .4}.items():
    if name in tn: V += val * xyz(T[tn.index(name)])[:N]
    else: print('no target', name)
# ---------------------------------------------------------------- dense topology, the same two-step order as the first pass (points, edges, faces)
E, inv = np.unique(np.sort(np.stack([F, np.roll(F, -1, 1)], 2).reshape(-1, 2), 1), axis=0, return_inverse=True)
ef = inv.reshape(-1, 4) + N; ff = np.arange(len(F)) + N + len(E)
quad = np.stack([F, ef, np.broadcast_to(ff[:, None], F.shape), np.roll(ef, 1, 1)], 2).reshape(-1, 4)
def average(f, n):
    i, j = f.ravel(), np.roll(f, 1, 1).ravel(); i, j = np.r_[i, j], np.r_[j, i]
    return coo_matrix((1 / np.bincount(i, minlength=n)[i], (i, j)), shape=(n, n)).tocsr()
adj = average(F, N)
def sub(d):
    """Catmull-Clark points, so that the muscles of the base mesh stay round."""
    if d.ndim == 1: d = d[:, None]
    fp = d[F].mean(1); n = len(d)
    cnt = np.bincount(F.ravel(), minlength=n)[:, None]; Q = np.zeros_like(d); np.add.at(Q, F.ravel(), np.repeat(fp, 4, 0)); Q /= cnt
    ei = np.r_[E[:, 0], E[:, 1]]; val = np.bincount(ei, minlength=n)[:, None]; em = d[E].mean(1); R = np.zeros_like(d); np.add.at(R, E[:, 0], em); np.add.at(R, E[:, 1], em); R /= val
    s = np.zeros((len(E), d.shape[1])); np.add.at(s, inv, np.repeat(fp, 4, 0)); en = (d[E].sum(1) + s) / 4
    return np.vstack([(Q + 2 * R + (val - 3) * d) / val, en, fp])
def group(names, side=None):
    return W0[:, [i for i, k in enumerate(bn) if k.startswith(names) and (side is None or k.endswith('.' + side))]].sum(1)

# ---------------------------------------------------------------- earlier pass on the same vertices: face, hands, feet
import anatomy
fine = dict(np.load(P / 'work/fine.npz')); Bold = {k: (p, v) for k, (p, v) in old.items()}
anatomy.refit(fine, Bold, False)
K = fine['v']; parts = fine['parts'].copy(); jold = list(old); wold = np.zeros((len(K), len(jold))); np.add.at(wold, (np.arange(len(K))[:, None], fine['j']), fine['w'])
raw = dict(np.load(P / 'work/skin.npz'))
Dv = sub(V); Dw = sub(W0); x, y, z = Dv.T; ax = abs(x); s = np.sign(x)
def grp(names, side=None): return Dw[:, [i for i, k in enumerate(bn) if k.startswith(names) and (side is None or k.endswith('.' + side))]].sum(1)
ARM = ('upperarm', 'lowerarm', 'wrist', 'metacarpal', 'finger'); LEG = ('upperleg', 'lowerleg', 'foot', 'toe')
arm = grp(ARM); leg = grp(LEG)

# ---------------------------------------------------------------- trunk and neck: cross-sections stay square to a curved spine
C = curve([(860, 760, -14), (944, 842, -16), (1044, 936, -16), (1120, 1005, -14), (1185, 1064, -9), (1325, 1190, 12), (1433, 1278, 52), (1539, 1342, 122), (1607, 1384, 182), (1700, 1445, 250)])
tilt = c1([(860, 0), (944, 0), (1120, 3), (1185, 6), (1325, 17), (1433, 33), (1539, 50), (1607, 50), (1700, 40)])
sx = c1([(860, 1.12), (944, 1.10), (1044, 1.16), (1185, 1.38), (1325, 1.50), (1433, 1.46), (1500, 1.45), (1560, 1.62), (1700, 1.6)])
sd = c1([(860, 1.55), (944, 1.62), (1044, 1.78), (1185, 1.62), (1325, 1.58), (1433, 1.62), (1500, 1.6), (1560, 1.72), (1700, 1.7)])
zc = c1([(860, 6), (944, 6), (1044, 28), (1120, 32), (1185, 30), (1325, 27), (1433, 18), (1539, 10), (1607, 34), (1700, 50)])
# the parameter runs along the neck, which leaves the shoulders forwards under the jaw
par = y + .55 * np.maximum(0, z - 60) * smooth(1470, 1560, y) * smooth(120, 60, ax)
def sweep(par, x, z):
    th = np.radians(tilt(par)); c = C(par); d = (z - zc(par)) * sd(par)
    return np.c_[x * sx(par), c[:, 0] - d * np.sin(th), c[:, 1] + d * np.cos(th)]
trunk = sweep(par, x, z)

# ---------------------------------------------------------------- arms and legs: one frame per bone, the joints blend by the MPFB weights
def frame(a, b, hint): t = unit(a - b); u = unit(np.cross(t, hint)); return np.stack((u, t, np.cross(u, t)), 1)
p = trunk * (1 - arm - leg)[:, None]
for side, sg in (('R', -1.), ('L', 1.)):
    sk = '.' + side; b = f'B_{side}_'; jt = lambda k: H[k + sk]; R = Rz(sg * SPREAD); piv = B[b + 'UpperArm']
    U, El, Wr = jt('upperarm01'), jt('lowerarm01'), jt('wrist')
    tU, tE, tW = piv, piv + R @ (B[b + 'Forearm'] - piv), piv + R @ (B[b + 'Hand'] - piv)
    up, lo, ha = (grp(q, side) for q in ('upperarm', 'lowerarm', ('wrist', 'metacarpal', 'finger')))
    def seg(a0, a1, b0, b1, rx, rz, h0, h1):
        M0 = frame(a0, a1, h0); M1 = frame(b0, b1, h1); q = (Dv - a0) @ M0; L = np.linalg.norm(b1 - b0) / np.linalg.norm(a1 - a0)
        t = -q[:, 1] / np.linalg.norm(a1 - a0); return b0 + np.c_[q[:, 0] * rx(t), q[:, 1] * L, q[:, 2] * rz(t)] @ M1.T
    slim = 1. if side == 'R' else 1.05                                             # rounder than in the earlier passes: wider from the front, less deep from the side
    u1 = seg(U, El, tU, tE, c1([(-.5, 1.42), (0, 1.38 * slim), (.35, 1.32 * slim), (.7, 1.28 * slim), (1, 1.27)]), c1([(-.5, 1.32), (0, 1.36), (.5, 1.39), (1, 1.37)]), Z, Z)
    l1 = seg(El, Wr, tE, tW, c1([(0, 1.36), (.3, 1.58), (.7, 1.66), (1, 1.7)]), c1([(0, 1.45), (.3, 1.62), (.7, 1.66), (1, 1.66)]), Y, Z)
    kb = piv + (K + (piv - old[b + 'UpperArm'][1]) - piv) @ R.T                      # the earlier hand, carried to the new shoulder
    p += u1 * up[:, None] + l1 * lo[:, None] + kb * ha[:, None]
    L0, L1, L2 = jt('upperleg01'), jt('lowerleg01'), jt('foot'); t0, t1, t2 = (B[b + q] for q in ('Thigh', 'Calf', 'Foot'))
    th, ca, fo = (grp(q, side) for q in ('upperleg', 'lowerleg', ('foot', 'toe')))
    tt = seg(L0, L1, t0, t1, c1([(-.4, .95), (0, .98), (.4, 1.08), (1, 1.26)]), c1([(-.4, 1.2), (0, 1.3), (.4, 1.38), (1, 1.36)]), Z, Z)
    cc = seg(L1, L2, t1, t2, c1([(0, 1.32), (.4, 1.24), (1, 1.42)]), c1([(0, 1.34), (.4, 1.26), (1, 1.42)]), Z, Z)
    p += tt * th[:, None] + cc * ca[:, None] + K * fo[:, None]
    lowfoot = smooth(.25, .75, fo + smooth(150, 90, y) * (ca + fo)) * (leg > .5) * (s == sg)
    p = mix(p, K, lowfoot); an_ = B[b + 'Foot']; kf = .13 * g(p[:, 1] - 122, 34) * (leg > .5) * (s == sg); p[:, 0] += (p[:, 0] - an_[0]) * kf; p[:, 2] += (p[:, 2] - an_[2]) * kf * .5; toe_ = 30 * smooth(60, 190, p[:, 2]) * smooth(150, 100, p[:, 1]) * (leg > .5) * (s == sg); p[:, 2] += toe_; hand = smooth(.35, .9, ha + smooth(.90, 1.0, -((Dv - El) @ frame(El, Wr, Z))[:, 1] / np.linalg.norm(Wr - El)) * (lo + ha)) * (s == sg)
    p = mix(p, kb, hand)
    dw_ = R @ A([0, -1., 0]); rel = p - tW; dd = rel @ dw_; rad = rel - np.outer(dd, dw_); p = p + rad * (.64 * np.where(dd < 0, g(dd, 70), g(dd, 40)) * smooth(.3, .9, hand) * (arm > .5) * (s == sg))[:, None]          # wrist as thick as on the sprite
# ---------------------------------------------------------------- head: narrower and longer in the face than the first pass, back over the chest
hs = A([.84, 1., .85]); kh = K - old['B_Head'][1]; low = np.minimum(kh[:, 1] - 45, 0); kh = np.c_[kh[:, 0] * hs[0], np.minimum(kh[:, 1], 45) * 0 + np.maximum(kh[:, 1], 45) + low * 1.13, kh[:, 2] * hs[2]]
headp = underjaw(headform(HEAD + kh))
sel = parts == 'Face'
hm = smooth(1548, 1640, y + np.maximum(0, z - 60) * .75) * (arm < .01)
# affine of the head for the points of the neck that only partly follow it, taken from the front of the face
fr = sel & (z > 60) & (y > 1610); aff, *_ = np.linalg.lstsq(np.c_[Dv[fr], np.ones(fr.sum())], headp[fr], rcond=None); headq = np.c_[Dv, np.ones(len(Dv))] @ aff
full = smooth(.6, .95, hm) * smooth(-75, -10, z); p = mix(p, mix(headq, headp, full), hm)

# ---------------------------------------------------------------- fair the seams: the neck, wrists and ankles are solved between their fixed neighbours
from scipy.sparse import diags, identity
from scipy.sparse.linalg import splu
M = len(p); avg = average(quad, M); Lap = identity(M, format='csr') - avg; BL = (Lap.T @ Lap).tocsc()
def fair(p, keep, stiff=1.):
    """Thin-plate surface: points with keep = 1 stay, the others follow curvature from both sides."""
    W = diags(keep ** 3 * 4 + 1e-5); return splu((BL * stiff + W).tocsc()).solve(W @ p)
def relax(p, w, n):
    for _ in range(n): p = p + (avg @ p - p) * (w[:, None] if np.ndim(w) else w)
    return p
nk = smooth(1455, 1500, par + .35 * np.maximum(0, -z - 20)) * (arm < .3)                 # leaves the trunk
hk = smooth(1592, 1650, y + .95 * np.maximum(0, z - 45) - .95 * np.maximum(0, 18 - z)) * (arm < .01)                    # arrives at the skull and the jaw
keep = np.clip(np.maximum(1 - nk, hk), 0, 1)
fo = grp(('foot', 'toe')); ha = grp(('wrist', 'metacarpal', 'finger'))
wr = np.exp(-((arm > .5) * (np.linalg.norm(p - A([0, 0, 0]), axis=1) * 0 + 1) * 0)) * 0   # filled below
for side, sg in (('R', -1.), ('L', 1.)):
    b = f'B_{side}_'; R = Rz(sg * SPREAD); piv = B[b + 'UpperArm']; tW = piv + R @ (B[b + 'Hand'] - piv); ax_ = R @ A([0, -1., 0]); d = (p - tW) @ ax_
    wr = np.maximum(wr, g(d + 22, 26) * (arm > .5) * (s == sg)); d = p[:, 1] - 172; wr = np.maximum(wr, g(d, 30) * (leg > .5) * (s == sg))
keep = np.minimum(keep, 1 - smooth(.25, .75, wr))
CAPZ = c1([(-236, 1150), (-198, 1222), (-150, 1296), (-114, 1338), (-54, 1378), (20, 1402), (90, 1404), (300, 1392)])
def ceiling(p, wt):
    """The shoulders fall away from the neck in one slope: nothing of trunk or deltoid stands above this roof."""
    u = np.maximum(abs(p[:, 0]) - 105, 0); cap = CAPZ(p[:, 2]) - .0016 * u * u; soft = 26.; over = np.maximum(p[:, 1] - (cap - soft), 0); q = p.copy()
    q[:, 1] -= wt * (over - soft * (1 - np.exp(-over / soft))); return q
# the bull neck: a tube of its own, forwards and up out of the chest; the trapezius runs into its sides
N0, N1 = A([0., 1262., 66.]), A([0., 1408., 236.]); axis = unit(N1 - N0); nf = unit(np.cross(X, axis)) * -1; nf = nf if nf[2] > 0 else -nf
tt = np.clip((par + .3 * np.maximum(0, -z) - 1470) / (1640 - 1470), 0, 1); phi = np.arctan2(x, z - c1([(1450, 10), (1540, 12), (1620, 30)])(y))
rw = c1([(0, 172), (.3, 140), (.6, 118), (1, 100)])(tt); rf = c1([(0, 126), (.35, 122), (.7, 116), (1, 102)])(tt)
ribs = 1 + .045 * np.cos(2 * phi) ** 2 * 0
tube_ = N0 + np.outer(tt, N1 - N0) + np.outer(np.sin(phi) * rw, X) + np.outer(np.cos(phi) * rf * (1 + .38 * np.maximum(np.cos(phi), 0)), nf)
col = (1 - keep) * smooth(118, 78, np.hypot(x * .92, z - 10)); free = (1 - hk) * (1 - col); p = ceiling(p, free); p = mix(p, tube_, np.clip(col * 1.0, 0, 1)); hold = np.maximum(keep, .16 * col * smooth(1, .72, tt))
p = fair(p, hold)

# ---------------------------------------------------------------- outline: front, back and width of the trunk by height, measured on the sprite (work/c/sprite_grid.png)
FRONT = c1([(840, 120), (870, 162), (900, 172), (950, 184), (1000, 194), (1050, 203), (1100, 210), (1150, 215), (1200, 222), (1240, 234), (1270, 246)])
BACK = c1([(870, -216), (900, -212), (950, -204), (1000, -204), (1050, -212), (1100, -219), (1150, -226), (1200, -212), (1250, -186), (1300, -144), (1335, -94), (1360, -34), (1382, 34), (1400, 88)])
WIDTH = c1([(850, 196), (900, 163), (950, 143), (1000, 148), (1050, 172), (1100, 204), (1150, 235)])
def outline(p, k=1.):
    x, y, z = p.T.copy(); u = abs(x); t = (arm < .25) & (hk < .2); Y_ = np.arange(850, 1405, 12.); mid = c1([(850, -10), (1000, -8), (1200, 5), (1300, 60), (1400, 140)])
    fz = A([np.max(z[t & (u < 60) & (abs(y - h) < 14) & (z > mid(h))], initial=-1e3) for h in Y_]); bz = A([np.min(z[t & (u < 75) & (abs(y - h) < 14) & (z < mid(h))], initial=1e3) for h in Y_])
    wx = A([np.max(u[t & (arm < .1) & (abs(y - h) < 14)], initial=0) for h in Y_]); m0 = mid(y)
    from scipy.ndimage import gaussian_filter1d as gf
    df = np.where(Y_ < 1275, FRONT(Y_) - fz, 0); db = np.where(Y_ > 865, BACK(Y_) - bz, 0); df[abs(df) > 300] = 0; db[abs(db) > 300] = 0; ex = np.where(Y_ < 1155, WIDTH(Y_) / np.maximum(wx, 1), 1)
    df, db, ex = (gf(q, 2.6) for q in (df, db, ex)); wt = (1 - smooth(.05, .5, arm)) * (1 - smooth(.3, .8, leg) * .6) * (1 - hk)
    fr = smooth(0, 1, (z - m0) / np.maximum(FRONT(y) - m0, 60)); bk = smooth(0, 1, (m0 - z) / np.maximum(m0 - BACK(y), 60)); side = np.exp(-(u / 210) ** 4)
    q = p.copy(); q[:, 2] += k * wt * (fr * np.interp(y, Y_, df) + bk * np.interp(y, Y_, db)) * (.35 + .65 * side); q[:, 0] *= 1 + k * wt * (np.interp(y, Y_, ex) - 1); return q
def vn(p):
    f = np.vstack([quad[:, [0, 1, 2]], quad[:, [2, 3, 0]]]); a, b, c = p[f].transpose(1, 0, 2); n = np.cross(b - a, c - a); r = np.zeros_like(p)
    for k in range(3): np.add.at(r, f[:, k], n)
    return unit(r)
body = np.clip(1 - hk - .8 * grp(('foot', 'toe')) - grp(('wrist', 'metacarpal', 'finger')) - np.clip(1 - hold, 0, 1), 0, 1); body = relax(body[:, None], .5, 12)[:, 0]
# muscle relief of the base mesh, as a height over its own blurred surface
q = sweep(par, x, z); q = mix(q, p, np.clip(arm + leg, 0, 1)); blur = relax(q, .8, 45); height = ((q - blur) * vn(blur)).sum(1)
limb = np.clip(arm + leg, 0, 1); upper = (1 - leg) * (1 - smooth(.55, 1., arm)) * (1 - hk) * smooth(840, 900, p[:, 1])
for i in range(4): p = outline(p, .8)
p = relax(p, .8 * upper * np.clip(hold + .4, 0, 1), 45); p = ceiling(p, free); p = relax(p, .8 * upper, 14)
for i in range(3): p = outline(p, .8)
pecs = g(p[:, 1] - 1200, 60) * smooth(60, 150, p[:, 2]); gain = 1.25 - .15 * limb - .55 * pecs
p = p + vn(p) * (height * gain * body * np.clip(1 - .85 * limb * (1 - upper), 0, 1))[:, None]
p = p + vn(p) * (height * .45 * body * limb * (1 - upper))[:, None]

p[:, 2] -= 27 * np.exp(-(abs(p[:, 1] - 805) / 72) ** 2.4) * smooth(-10, -110, p[:, 2]) * (1 - smooth(.05, .5, arm))                       # the seat stands out behind the belt
# the finished front seen from the side: one deep, almost straight line from the throat to the belt (sprite sa2), read off every point of the breast, relief included
LINE = c1([(880, 184), (900, 188), (962, 197), (1012, 204), (1062, 210), (1112, 215), (1172, 221), (1212, 231), (1232, 243), (1260, 262)])
for _ in range(5):
    from scipy.ndimage import gaussian_filter1d as gf_
    Y_ = np.arange(870, 1262, 8.); t = (arm < .25) & (hk < .2) & (abs(p[:, 0]) < 200) & (p[:, 2] > 60); fz = A([np.max(p[t & (abs(p[:, 1] - h) < 9), 2], initial=-1e3) for h in Y_]); d_ = gf_(np.where(abs(LINE(Y_) - fz) < 150, LINE(Y_) - fz, 0), 1.6); h = p[:, 1]
    p[:, 2] += .85 * np.interp(h, Y_, d_) * smooth(860, 890, h) * smooth(1290, 1235, h) * smooth(20, 170, p[:, 2]) * (1 - smooth(.05, .5, arm)) * (1 - hk) * np.exp(-(abs(p[:, 0]) / 215) ** 4)
    p = relax(p, .6 * smooth(1165, 1205, p[:, 1]) * smooth(1330, 1270, p[:, 1] - .35 * np.maximum(0, p[:, 2] - 200)) * smooth(60, 120, p[:, 2]) * (arm < .1) * (1 - hk), 8)          # throat into breast without a fold

p = relax(p, .8 * smooth(1150, 1200, p[:, 1]) * smooth(1345, 1285, p[:, 1] - .35 * np.maximum(0, p[:, 2] - 200)) * smooth(40, 100, p[:, 2]) * smooth(190, 150, abs(p[:, 0])) * (arm < .1) * (1 - smooth(.1, .6, hk)), 40)

# ---------------------------------------------------------------- cheeks: the first pass cut a ledge from the mouth corners to the jaw angle
lip = y - (V0[468, 1] + V0[494, 1]) * .5; face = hk > .9
ledge = face * smooth(26, 36, ax) * np.maximum(g(lip + 1, 13), 0) * smooth(30, 60, z); side = face * g(ax - 60, 14) * g(lip - 20, 42) * smooth(20, 50, z)
p = fair(p, 1 - np.clip(1.6 * ledge, 0, 1)); p = relax(p, .7 * np.clip(side + ledge, 0, 1), 10)
HIP = c1([(640, 236), (690, 222), (720, 212), (765, 198), (812, 184), (850, 178), (875, 174), (900, 168), (930, 163)]); u = abs(p[:, 0]); lim = HIP(p[:, 1]); over = np.maximum(u - lim + 12, 0) * (arm < .1) * smooth(610, 670, p[:, 1]) * smooth(950, 925, p[:, 1]) * smooth(-150, -60, p[:, 2]); p[:, 0] -= np.sign(p[:, 0]) * (over - 12 * (1 - np.exp(-over / 12)))          # one slope from the belt to the hip, no shelf
p = relax(p, .6 * smooth(640, 700, p[:, 1]) * smooth(960, 920, p[:, 1]) * (arm < .1), 8)
# breast and belly, bare between the straps: breast muscles with a lower edge and a furrow between them, arch of the ribs, two rows of the belly
u, h = abs(p[:, 0]), p[:, 1]; on = smooth(40, 110, p[:, 2]) * (1 - smooth(.05, .4, arm)) * (1 - smooth(.05, .4, hk)); fold = 1080 + 40 * (u / 190) ** 2
bulge = 5 * smooth(fold - 4, fold + 34, h) * smooth(1275, 1205, h) * smooth(12, 62, u) * smooth(225, 170, u); under = -6 * g(h - fold + 8, 13) * smooth(16, 50, u) * smooth(225, 185, u); mid_ = -11 * g(u, 13) * smooth(1035, 1065, h) * smooth(1285, 1240, h)
arch = -5 * g(h - (1010 - .55 * u), 11) * smooth(14, 40, u) * smooth(150, 115, u); belly = 4.5 * g(h - 1012, 26) * g(u - 36, 26) - 5 * g(u, 10) * smooth(930, 950, h) * smooth(1062, 1040, h) - 4 * g(h - 972, 9) * smooth(90, 60, u)
fl = smooth(-30, 40, p[:, 2]) * (1 - smooth(.05, .4, arm)) * smooth(92, 125, u) * smooth(250, 215, u); ribs_ = sum(-5.5 * g(h - (y_ - .30 * (u - 100)), 8) + 3 * g(h - (y_ - 17 - .30 * (u - 100)), 9) for y_ in (1062, 1026)) * fl          # ribs on the bare flank
p = p + vn(p) * ((bulge + under + mid_ + arch + belly) * on + ribs_)[:, None]; p = relax(p, .5 * on, 2)
p[:, 2] += 26 * g(p[:, 1] - 1200, 30) * np.exp(-(abs(p[:, 0]) / 120) ** 4) * smooth(120, 160, p[:, 2]) * (1 - smooth(.05, .5, arm)) * (1 - hk)          # the corner between throat and breast is filled (sprite sa2: 25 to 35 mm further out there)
p = relax(p, .85 * smooth(1105, 1165, p[:, 1]) * smooth(1300, 1240, p[:, 1] - .2 * np.maximum(0, p[:, 2] - 200)) * smooth(70, 120, p[:, 2]) * smooth(215, 150, abs(p[:, 0])) * (1 - smooth(.02, .25, arm)) * (1 - smooth(.05, .5, hk)), 170)
p[:, 2] += 27 * np.exp(-(abs(p[:, 1] - 1172) / 62) ** 2.4) * np.exp(-(abs(p[:, 0]) / 135) ** 3) * smooth(100, 150, p[:, 2]) * (1 - smooth(.05, .4, arm)) * (1 - hk)          # full again up to the sprite's line
n = vn(p); p = p + n * (7 * face * g(ax - 47, 11) * g(lip + 3, 20) * smooth(40, 80, z))[:, None]          # jowl beside the tusk
p = skull(p, smooth(95, 125, p[:, 2]) * (arm < .1) * (abs(p[:, 0]) < 135))                                                                 # and the skull stays inside the helmet

# ---------------------------------------------------------------- weights
rest = np.zeros((M, len(J))); ix = {k: i for i, k in enumerate(J)}
tr = np.clip(1 - arm - leg, 0, 1); h = p[:, 1] - .35 * p[:, 2] * smooth(1000, 1150, p[:, 1])
sp = np.stack([np.interp(h, [850, 955, 1070, 1185], np.eye(4)[i]) for i in range(4)], 1)
at = (p - N0) @ axis / np.linalg.norm(N1 - N0); near = smooth(205, 120, np.hypot(p[:, 0], (p - N0 - np.outer((p - N0) @ axis, axis)) @ nf)) * (at > 0) * smooth(1190, 1290, p[:, 1])
up1 = np.maximum(smooth(.18, .62, at) * near, hk); hd1 = np.maximum(smooth(.5, .98, at) * near, smooth(.3, 1, hk))
jw = wold[:, jold.index('Jaw')] * smooth(.8, 1, hk); jw = relax(jw[:, None], .5, 4)[:, 0]
for i, k in enumerate(('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2')): rest[:, ix[k]] += tr * (1 - up1) * sp[:, i]
rest[:, ix['B_Neck']] += tr * (up1 - hd1).clip(0); hd1 = np.minimum(hd1, up1); rest[:, ix['B_Head']] += tr * hd1 * (1 - jw); rest[:, ix['Jaw']] += tr * hd1 * jw
for side, sg in (('R', -1.), ('L', 1.)):
    b = f'B_{side}_'; o = s == sg; R = Rz(sg * SPREAD); piv = B[b + 'UpperArm']; d = (p - piv) @ (R @ A([0, -1., 0])); up, lo, ha = (grp(q, side) for q in ('upperarm', 'lowerarm', ('wrist', 'metacarpal', 'finger')))
    tw = smooth(345, 520, d); hw = smooth(585, 625, d) * (arm > .5) * o
    rest[:, ix[b + 'UpperArm']] += up; rest[:, ix[b + 'Forearm']] += (lo + ha) * (1 - tw) * (1 - hw); rest[:, ix[b + 'ForearmTwist']] += (lo + ha) * tw * (1 - hw)
    hs_ = [i for i, k in enumerate(jold) if k.startswith(b) and ('Hand' in k or 'Finger' in k)]; q = wold[:, hs_]; q = q / np.maximum(q.sum(1, keepdims=True), 1e-9); q[q.sum(1) < .5, 0] = 1
    for i, j_ in enumerate(hs_): rest[:, ix[jold[j_]]] += (lo + ha) * hw * q[:, i]
    th, ca, fo_, to = (grp(q, side) for q in ('upperleg', 'lowerleg', 'foot', 'toe')); pin = smooth(655, 845, p[:, 1])
    toe = wold[:, jold.index(b + 'Toe0')]; rest[:, 0] += th * pin; rest[:, ix[b + 'Thigh']] += th * (1 - pin); rest[:, ix[b + 'Calf']] += ca; rest[:, ix[b + 'Foot']] += (fo_ + to) * (1 - toe); rest[:, ix[b + 'Toe0']] += (fo_ + to) * toe
rest /= rest.sum(1, keepdims=True); hardhand = np.clip(wold[:, [i for i, k in enumerate(jold) if 'Hand' in k or 'Finger' in k]].sum(1), 0, 1); before = rest.copy()
soften = .6 * (1 - hk) * (1 - smooth(.3, .9, hardhand)) * (1 - grp(('foot', 'toe')))
for _ in range(10): rest = rest + (avg @ rest - rest) * soften[:, None]
# the shoulder: a wide, even passage between chest and upper arm (armpit, breast edge, back), no crease of a few centimetres
near_ = np.maximum(*[1 - smooth(120, 235, np.linalg.norm(p - (B[f'B_{q}_UpperArm'] + A([-14 * g_, -20, 0])), axis=1)) for q, g_ in (('R', -1.), ('L', 1.))]) * (1 - hk) * (1 - smooth(.3, .9, hardhand))
for _ in range(60): rest = rest + (avg @ rest - rest) * (.7 * near_)[:, None]
# the throat: neck and chest share it down to the breast, or the head thrown back leaves a step above the chest (Hit, sprite nd1, nd2: one slope)
gorge = smooth(1115, 1185, p[:, 1]) * smooth(1330, 1270, p[:, 1]) * smooth(60, 120, p[:, 2]) * smooth(170, 120, abs(p[:, 0])) * (arm < .1) * (1 - smooth(.6, .95, hk))
for _ in range(70): rest = rest + (avg @ rest - rest) * (.8 * gorge)[:, None]
order = np.argsort(-rest, 1)[:, :4]; w = np.take_along_axis(rest, order, 1); w[w < .015] = 0; w /= w.sum(1, keepdims=True)
def to_neutral(vb, j, w):
    """Bind pose (arms spread) back to the hanging arms that the clip code works in; the exact inverse of the export."""
    out = vb.copy()
    for side, sg in (('R', -1.), ('L', 1.)):
        b = f'B_{side}_'; ids = [i for i, k in enumerate(J) if k.startswith(b) and any(q in k for q in ('Arm', 'Forearm', 'Hand', 'Finger'))]; u = (np.isin(j, ids) * w).sum(1)
        piv = B[b + 'UpperArm']; Q = np.eye(3) + u[:, None, None] * (Rz(sg * SPREAD) - np.eye(3)); k = u > 1e-6; out[k] = piv + np.linalg.solve(Q[k], (out[k] - piv)[:, :, None])[:, :, 0]
    return out
for side, sg in (('R', -1.), ('L', 1.)):                                          # knuckles: heads of the hand bones and the first finger joints
    b = f'B_{side}_'; R = Rz(sg * SPREAD); piv = B[b + 'UpperArm']; at_ = lambda k: piv + R @ (B[b + k] - piv); h_ = at_('Hand'); pn = unit(np.cross(at_('Finger1') - h_, at_('Finger4') - h_)); pn = -pn if pn @ (at_('Finger32') - at_('Finger3')) > 0 else pn; nn = vn(p); mine = (arm > .5) * (s == sg) * (hardhand > .5)
    for i in range(1, 5):
        for k, h, wd in ((f'Finger{i}', 5.5, 12.), (f'Finger{i}1', 3.2, 9.), (f'Finger{i}2', 1.6, 7.)): dd = np.linalg.norm(p - at_(k) - pn * 14, axis=1); p = p + nn * (h * g(dd, wd * 1.5) * np.clip(nn @ pn, 0, 1) * mine)[:, None]
parts[(parts == 'Face') & (hk < .5)] = 'Nape'
np.savez(P / 'work/c/skin.npz', vb=p, v=to_neutral(p, order, w), f=quad, j=order, w=w, parts=parts, arm=arm, leg=leg, hk=hk, col=col)
np.savez(P / 'work/c/stage0.npz', v=p, f=quad, Dv=Dv, Dw=Dw, hm=hm, arm=arm, leg=leg, parts=parts, par=par, wold=wold)
rigout = {k: [q, (v / 1000).tolist()] for k, (q, v) in rig.items()}
(P / 'work/c/rig.json').write_text(json.dumps(rigout))      # cloth.py adds the joints of the skirt
print('bounds', p.min(0).round(), p.max(0).round())
