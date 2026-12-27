"""The right fist round the spear's shaft, point out at the thumb: place of the sword in the hand and the bend of every finger, solved on the real meshes -> scripts/grip.json. grip.py [solve]: without it only the picture work/tmp/grip.png"""
import sys, itertools
from anim import *
import gearlib as SW
from geo import *
ih = ix['B_R_Hand']; RH, ph = BR[ih], Bp[ih]; HR_ = [i for i, n in enumerate(NM) if n.startswith('B_R_Hand') or n.startswith('B_R_Finger')]; sel = HV['R']; loc3 = lambda q: (np.asarray(q) - ph) @ RH
kn = np.array([loc3(Bp[ix[f'B_R_Finger{f}1']]) for f in range(1, 6)]); KV, KF, o = [], [], 0
for k, v, f, _ in SW.PARTS:
    if k == 'Grip': KV.append(v); KF.append(tri(f) + o); o += len(v)
KV, KF = np.vstack(KV), np.vstack(KF); KT = Tree(KV, KF); FW = {q: r.W[sel][:, [ix[f'B_R_Finger{q}{j}'] for j in ((1, 2, 3) if q > 1 else (1, 2))]].sum(1) for q in range(1, 6)}; PALM = r.W[sel][:, ih] > .75; ALLF = F[np.isin(F, sel).all(1)]
SPREAD = {}
def pose(ang):
    """hand vertices in hand axes for the bend angles (5,2) or the thumb's own (roll, bend, bend)"""
    R = np.repeat(BR[None], 1, 0).copy(); fingers(R, 'R', np.asarray(ang)[:, :2], SPREAD)
    if len(ang[0]) > 2:
        for j in (1, 2): i = ix[f'B_R_Finger1{j}']; R[0, i] = RH @ Ro.from_euler('xyz', ang[0][2:5], degrees=True).as_matrix() @ RH.T @ R[0, i]
    p = r.fk(R, Bp[:1]); return (r.skin(R, p, sel)[0] - ph) @ RH, R
def sword_in(a):
    """x toward the wrist, z out of the palm, tilt of the grip against the knuckle line, turn about its own axis"""
    x, z, y, tilt, turn_ = a; m = kn[1:].mean(0); ax = un(kn[1] - kn[4]); ax = un(ax - [0, 0, ax[2]]); n = np.array([0, 0, 1.]); w = np.array([1., 0, 0]); w = un(w - ax * (w @ ax)); t_ = math.radians(tilt); pt = ax * math.cos(t_) - w * math.sin(t_); e = un(-w - pt * (-w @ pt)); M = np.stack([e, np.cross(pt, e), pt], 1); return M, m + [x, 0, z] + ax * y      # x of the hand runs to the wrist; the blade leans towards the fingers, the edge looks away from the forearm
sd = lambda X, M, p: KT.signed((X - p) @ M, .06)
_P0, _ = pose(np.zeros((5, 5))); _bk = {s_: i for i, s_ in enumerate(sel)}; HT_ = Tree(_P0, np.vectorize(_bk.get)(ALLF[(r.W[ALLF][:, :, ih] > .6).all(1)]))      # the open hand's own palm and back
def into(X, q):
    """how deep the end of a finger goes into the hand itself"""
    m = r.W[sel][:, ix[f'B_R_Finger{q}3']] > .6; Y = X[m]; d, i, qn, _, nn = HT_.near(Y, .08); s_ = ((Y - qn) * nn).sum(1); return max(0., float(np.where((i >= 0) & (s_ < -.3 * d), d, 0).max()) - .001)
_FP = {}
def FP(q, a1, a2):
    """the hand with only finger q bent; kept, every try asks for the same bends"""
    if (q, a1, a2) not in _FP: a = np.zeros((5, 5)); a[q - 1, :2] = a1, a2; _FP[q, a1, a2] = pose(a)[0]
    return _FP[q, a1, a2]
def close(M, p):
    """every finger closes until the wood stops it"""
    ang = np.zeros((5, 5)); tot = 0; info = {}
    for q in (2, 3, 4, 5):
        best = (9e9,); prev = ang[q - 2, 0] if q > 2 else 0
        for a1 in range(20, 96, 5):
            for a2 in range(20, 101, 6):
                ang[q - 1, :2] = a1, a2; m = FW[q] > .6; X = FP(q, a1, a2); d = sd(X[m], M, p); pen = max(0, -.0026 - d.min()); c = 60 * pen + 30 * into(X, q) + np.sort(np.maximum(d, 0))[: int(m.sum() * .70)].mean() + 4e-5 * abs(a2 - a1 * .9) + (6e-5 * abs(a1 - prev) if prev else 0)
                if c < best[0]: best = (c, a1, a2, d.min())
        ang[q - 1, :2] = best[1:3]; tot += best[0]; info[q] = (best[1], best[2], round(1e3 * best[3], 1), round(1e3 * best[0], 1))
    return tot, ang, info
if __name__ == '__main__' and 'solve' in sys.argv:
    X0, _ = pose(np.zeros((5, 5))); best = (9e9,)
    for x, z in itertools.product((.004,), (.019,)):
        for tilt in (20,):      # the blade leans towards the fingers, so that the point leads when the arm is stretched
            M, p = sword_in((x, z, .012, tilt, 0)); d = sd(X0[PALM], M, p); d = np.where(d < -.055, .06, d)      # -60 mm means: nothing near
            if d.min() < -.0075 or d.min() > .003: continue
            t, ang, info = close(M, p); t += .3 * max(0, d.min()) + .25 * max(0, -.004 - d.min()) + .35 * np.sort(np.maximum(d, 0))[: int(len(d) * .30)].mean()
            if t < best[0]: best = (t, M, p, ang, (x, z, tilt), info, d.min()); print(round(t * 1e3, 2), best[4], info, 'palm', round(1e3 * d.min(), 1), flush=True)
    _, M, p, ang, a, info, _ = best; tb = (9e9,); X, _ = pose(ang)                       # the thumb lies over the first two fingers
    fc = ALLF[(r.W[ALLF][:, :, [ix[f'B_R_Finger{q}{j}'] for q in (2, 3) for j in (1, 2, 3)]].sum(2) > .5).all(1)]; back = {s_: i for i, s_ in enumerate(sel)}; fl = np.vectorize(back.get)(fc); T2 = Tree(X, fl); th = FW[1] > .6; mid = X[(r.W[sel][:, ix['B_R_Finger23']] > .5)].mean(0)
    tipw = np.argsort(-r.W[sel][th][:, ix['B_R_Finger12']])[:12]; q_ = X[np.isin(np.arange(len(X)), np.flatnonzero(r.W[sel][:, [ix['B_R_Finger22'], ix['B_R_Finger32'], ix['B_R_Finger23'], ix['B_R_Finger33']]].max(1) > .5))]; q_ = q_[np.argsort(-q_[:, 2])[:14]]; goal = q_.mean(0) + [0, .003, .009]; print('thumb goal', goal.round(3))
    def cost(b):
        ang[0] = b; X, _ = pose(ang); Y = X[th]; d1, d2 = sd(Y, M, p), T2.signed(Y, .06); return 40 * (max(0, -.0015 - d1.min()) + max(0, -.0015 - d2.min())) + np.linalg.norm(Y[tipw].mean(0) - goal) + 4e-5 * np.abs(b[2:]).sum() + 1e-3 * max(0, -b[1]) + 1e-3 * max(0, b[1] - 55) + 1e-3 * np.maximum(np.abs(b[2:]) - 65, 0).sum() + 1e-4 * max(0, abs(b[0]) - 40)
    from scipy.optimize import differential_evolution
    i1, i2 = ix['B_R_Finger11'], ix['B_R_Finger12']; X0 = loc3(r.V[sel][th]); W3 = r.W[sel][th]; w1, w2 = W3[:, i1], W3[:, i2]; w0 = 1 - w1 - w2; A1, A2 = RH.T @ BR[i1], RH.T @ BR[i2]; q1, q2 = loc3(Bp[i1]), loc3(Bp[i2]); ry1 = lambda a: Ro.from_euler('y', a, degrees=True).as_matrix()
    def thumb(b): E = Ro.from_euler('xyz', b[2:5], degrees=True).as_matrix(); R1 = E @ A1 @ ry1(b[0]) @ A1.T; R2 = R1 @ A2 @ ry1(b[1]) @ A2.T; a1 = (X0 - q1) @ R1.T + q1; a2 = (X0 - q2) @ R2.T + (q2 - q1) @ R1.T + q1; return X0 * w0[:, None] + a1 * w1[:, None] + a2 * w2[:, None]
    palmT = Tree(X, np.vectorize(back.get)(ALLF[(r.W[ALLF][:, :, ih] > .6).all(1)]))
    def cost(b): Y = thumb(b); d1, d2 = sd(Y, M, p), T2.signed(Y, .06); far = w2 > .5; return 25 * (max(0, -.002 - d1.min()) + max(0, -.002 - d2.min())) + 1.0 * np.linalg.norm(Y[tipw].mean(0) - goal) + .5 * np.sort(np.minimum(d1, d2)[far].clip(0))[: int(far.sum() * .5)].mean() + 5e-5 * np.abs(b[2:]).sum()
    z = differential_evolution(cost, [(-20, 60), (0, 85), (-70, 70), (-70, 70), (-70, 70)], maxiter=160, popsize=16, seed=3, tol=1e-6, workers=1); tb = (z.fun, tuple(z.x))
    ang[0] = tb[1]; print('thumb', tb); (P / 'scripts/grip.json').write_text(json.dumps(dict(M=M.tolist(), p=p.tolist(), ang=ang.tolist(), found=a)))
g = json.loads((P / 'scripts/grip.json').read_text()) if (P / 'scripts/grip.json').exists() else None
if g: SPREAD.update({int(k): q for k, q in g.get('spread', {}).items()})      # ring and little finger set by hand: closed over the hollow at the heel of the hand
if g: GM, Gp = np.array(g['M']), np.array(g['p']); _, _F = pose(np.array(g['ang'])); FIST = {i: _F[0, r.par[i]].T @ _F[0, i] for i in HR_ if i != ih}      # every finger joint of the closed fist against the one above it
def fist(R, w):
    """closes the right hand round the sword by the share w (n)"""
    for i in FIST: R[:, i] = R[:, r.par[i]] @ mix(R[:, r.par[i]].transpose(0, 2, 1) @ R[:, i], FIST[i], w)
    return R
def hold(R, w=1.):
    """fist closed and the spear lying in it (rotations only: skel.py puts the spear's joint at the place the fist holds it)"""
    R = fist(R, np.full(len(R), float(w)) if np.isscalar(w) else w); j = ix['Spear']; R[:, j] = R[:, ih] @ GM
    for c in 'AB':
        for k in (1, 2, 3): i = ix[f'B_Tassel{c}{k}']; R[:, i] = BR[i]
    return R
def in_hand(R, p): return R[:, ih] @ GM, p[:, ih] + R[:, ih] @ Gp
if __name__ == '__main__':
    X, _ = pose(np.array(g['ang'])); m = Mesh(); inv = {s_: i for i, s_ in enumerate(sel)}; m.add('Hand', X, np.vectorize(inv.get)(ALLF), (.66, .42, .30)); [m.add('S' + k, v @ np.array(g['M']).T + g['p'], tri(f), c) for k, v, f, c in SW.PARTS]; v, f, c = m.tris(); from rast import sheet, view
    sheet([view(v, f, c, az, el, at=(0.05 * -1, 0, .02), size=.34, res=520) for az, el in ((0, 0), (90, 0), (180, 0), (0, 90), (0, -90), (45, 35))], 6, P / 'work/tmp/grip.png')
