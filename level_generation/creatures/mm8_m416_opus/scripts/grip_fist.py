"""Review 4: a closed right fist. The crossbow (its handle) moves in the hand toward the palm and a little toward the wrist, into the crease of the finger roots, where the soft flesh gives a few mm; place along the
handle, attitude in the hand, arm and wrist stay. Then every finger closes round the wood with all joints until its tip meets the wood or the palm, the thumb lies over the middle joints of the first two fingers.
grip_fist.py [write] [sh=mm,...] [press=mm,...] [out=png]"""
import sys, json
ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]
from grip_right import *
opt = dict(x.split('=') for x in ARGS if '=' in x); G0 = json.loads((P / 'work/backup/grip_stopB.json').read_text())['R']; M0, p0 = np.array(G0['R']), np.array(G0['p']); AT0 = p0 + M0 @ (HC + HA * GH); OFF = HC + HA * GH
XO = pts(pose(h, np.zeros((5, 2)))); KX = {q: kn[q - 2] for q in range(2, 6)}
SOFT = PALM & ~TH; ROOT_ = np.zeros(len(XO), bool)
for q in range(2, 6): ROOT_ |= FQ[q] & (np.linalg.norm(XO - KX[q], axis=1) < .034) & (XO[:, 2] > -.002)
_fn = np.cross(XO[fc[:, 1]] - XO[fc[:, 0]], XO[fc[:, 2]] - XO[fc[:, 0]]); _vn = np.zeros((len(k), 3)); [np.add.at(_vn, fc[:, i], _fn) for i in range(3)]; PSIDE = un(np.vstack([_vn, _fn]))[:, 2] > .25      # only the palm side of the finger roots gives way, never the back
BASE_ = SOFT | ROOT_; palmf = fc[(h['fw'][k][fc].sum(2) < .4).all(1)]
COLS = {q: SOFT & (np.abs(XO[:, 1] - KX[q][1]) < .010) & (np.abs(XO[:, 0] - KX[q][0]) < .035) | ROOT_ & FQ[q] for q in range(2, 6)}
def axes(tz, ty):
    """the handle turned in the hand: tz about the palm's normal, ty about the line of the fingers (lays it flat on the palm), degrees"""
    return Ro.from_rotvec([0, 0, math.radians(tz)]).as_matrix() @ Ro.from_rotvec([math.radians(ty), 0, 0]).as_matrix() @ M0
wood = lambda Y, at, M: XT.signed((Y - at) @ M + OFF)
def depth(sh, press, M, X1):
    """the place of the handle: moved sh toward the wrist (negative: toward the finger tips), then down until it is pressed `press` deep into palm and finger roots of the hand X1"""
    if press < 0: return AT0 + np.array([sh, 0, press])          # dz= given: the drop itself
    at = AT0 + np.array([sh, 0, .03]); I = np.nonzero(BASE_)[0]
    for _ in range(100):
        if wood(X1[I], at, M).min() <= -press: break
        at = at - [0, 0, .001]
    return at
class Palm:
    """distance to the open sheet of the palm: negative only just under the skin, far points always count as outside"""
    def __init__(s, X): s.T = Tree(X, palmf); s.K = cKDTree(np.vstack([X[palmf].mean(1), X[np.unique(palmf)]]))
    def signed(s, Y, m=.05): d = s.K.query(Y)[0]; q = s.T.signed(Y, m); return np.where((q < 0) & (d < .010), q, np.where(np.abs(q) < m * .99, np.abs(q), d))
def fist2(a):
    """hook of the fingers: the first joints stand at about A1, the wood lies on palm and finger roots, then the outer joints close round it until wood or palm stops them (never through or under it)"""
    sh, press, tz, ty, A1, tol = a; M = axes(tz, ty); ang = np.zeros((5, 2)); ang[1:, 0] = A1; X1 = pts(pose(h, ang)); at = depth(sh, press, M, X1); info = {}; PT_ = Palm(X1[:len(k)]); D0 = wood(X1, at, M); gaps = [1e3 * max(0, np.sort(D0[COLS[q]])[:6].mean()) for q in range(2, 6)]; tot = 1.0 * sum(gaps); f_ = lambda z: 1e3 * np.sort(np.maximum(z, 0))[:8].mean(); ab = {}
    for q in (3, 4, 2, 5):
        I = np.nonzero(FQ[q])[0]; soft = np.where(ROOT_[I] & PSIDE[I], tol, .0005); b3, b2, b1 = (B[q, j][I] for j in (3, 2, 1)); best = (9e9,)
        def D_(x, y): ang[q - 1] = x, y; Y = pts(pose(h, ang))[I]; return wood(Y, at, M), Y
        for a1 in range(A1 - 15, A1 + 16, 5):
            a2 = 0; D, Y = D_(a1, 0)
            if (D + soft).min() < 0: continue
            while a2 < 115:
                d2, y2 = D_(a1, a2 + 5)
                if (d2 + soft).min() < 0 or PT_.signed(y2[b3], .05).min() < -.0015: break
                a2 += 5; D, Y = d2, y2
            dp = PT_.signed(Y[b3], .05); c = .6 * f_(D[b1]) + .8 * f_(D[b2]) + .6 * f_(D[b3]) + .5 * f_(dp) - .06 * (a1 + a2)
            if q != 3: c += .06 * np.abs(np.array([a1, a2]) - ab[{4: 3, 2: 3, 5: 4}[q]]).sum()
            if c < best[0]: best = (c, a1, a2, round(1e3 * float(D.min()), 1), *(round(float(f_(z)), 1) for z in (D[b1], D[b2], D[b3], dp)))
        if best[0] > 1e9: return 9e9, a, at, ang.copy(), info, gaps, M
        ang[q - 1] = best[1:3]; ab[q] = np.array(best[1:3]); tot += best[0]; info[q] = best[1:]
    return tot + .8 * abs(tz) + .5 * max(0, abs(ty) - 6), a, at, ang.copy(), info, gaps, M
def thumb2(b):
    _, a, at, ang, _, _, M = b; ang = ang.copy(); X = pose(h, ang); fw = h['fw'][k]; T = Tree(X, fc[(fw[fc][:, :, 1:].sum(2) > .5).all(1)]); mid = X[(W[:, ix['B_R_Finger22']] > .5) | (W[:, ix['B_R_Finger32']] > .5)]; tip = W[:, ix['B_R_Finger12']] > .6; th = fw[:, 0] > .5; back = np.quantile(mid, .8, axis=0); mc = mid[T.signed(mid + 0, .05) > -1].mean(0); best = (9e9,)
    out = mid[np.argsort(-(mid - X[SOFT[:len(X)]].mean(0)) @ np.array([0, 0, 1.]))[:25]].mean(0)
    f3 = X[W[:, ix['B_R_Finger32']] > .5]; f2 = X[W[:, ix['B_R_Finger22']] > .5]; top = lambda Z: Z[np.argsort(-Z[:, 2])[:6]].mean(0); goal = .35 * top(f2) + .65 * top(f3) + [0, 0, .006]; ip = W[:, ix['B_R_Finger12']] > .3
    def score(t):
        ang[0] = t[3:]; Y = pose(h, ang, t[:3]); s = T.signed(Y[th], .06); g = s.min(); D = wood(np.vstack([Y, Y[fc].mean(1)])[TH], at, M).min(); tp = Y[tip]; e_ = tp[np.argsort((tp - Y[ip].mean(0)) @ (tp.mean(0) - Y[ip].mean(0)))[-6:]].mean(0)
        return 40e3 * max(0, -D) + 40e3 * max(0, -.0004 - g) + 1e3 * (.8 * np.sort(np.abs(T.signed(tp, .06)))[:12].mean() + .6 * np.linalg.norm(e_ - goal)) + .02 * np.abs(t[:3]).sum() + .05 * max(0, abs(t[2]) - 45), t, float(D), float(g)
    C = sorted((score(t) for t in itertools.product(range(-45, 46, 15), range(-45, 46, 15), range(-45, 46, 15), range(-20, 61, 20), range(-10, 71, 20))), key=lambda x: x[0]); res = []
    for best in C[:4]:                                                       # finer round the best few
        for st in (10, 5, 2.5):
            go = True
            while go:
                go = False
                for i in range(5):
                    for q in (-st, st):
                        t = list(best[1]); t[i] += q
                        if max(map(abs, t[:3])) > 50 or not (-25 <= t[3] <= 60 and -15 <= t[4] <= 75): continue
                        n_ = score(tuple(t))
                        if n_[0] < best[0] - 1e-6: best, go = n_, True
        res.append(best)
    best = min(res, key=lambda x: x[0])
    return best
if __name__ == '__main__':
    L = lambda n, d: [float(x) for x in opt.get(n, d).split(',')]; S = [(a / 1e3, b / 1e3 * (-1 if 'dz' in opt else 1), c, d, int(e_), (.0125 if 'dz' in opt else max(.003, b / 1e3))) for a in L('sh', '-30,-24,-18,-12,-6,0') for b in L('dz' if 'dz' in opt else 'press', '1,3') for c in L('tz', '-8,0,8') for d in L('ty', '-6,0,6') for e_ in L('a1', '0,20,40,60')]; print('bone lengths mm', {q: [round(1e3 * float(np.linalg.norm(r.Bp[ix[f'B_R_Finger{q}{j + 1}']] - r.Bp[ix[f'B_R_Finger{q}{j}']]))) for j in (1, 2)] for q in range(2, 6)})
    with Pool(12) as Q:
        R_ = Q.map(fist2, S, 1); R_.sort(key=lambda x: x[0]); [print('sh', round(1e3 * x[1][0]), 'press', round(1e3 * x[1][1]), 'tz ty', x[1][2:5], 'cost', round(x[0], 1), 'moved', (1e3 * (x[2] - AT0)).round(1).tolist(), 'palm gaps', np.round(x[5], 1).tolist(), {q: x[4][q] for q in sorted(x[4])}) for x in R_[:12]]
        n = int(opt.get('top', 3)); Th = Q.map(thumb2, R_[:n], 1); print('thumbs', Th); cells = []
        for b, t in zip(R_[:n], Th):
            ang = b[3]; ang[0] = t[1][3:]; J['R'] = dict(p=(b[2] - b[6] @ OFF).tolist(), R=b[6].tolist(), curl=ang.tolist(), thumb=[float(x) for x in t[1][:3]]); v = (pose(h, ang, t[1][:3]) - np.array(J['R']['p'])) @ b[6]; A = np.r_[np.repeat([[.80, .60, .50]], len(fc), 0), np.repeat([[.30, .30, .34]], len(cf), 0)]; V_, F_ = np.vstack([v, cv]), np.vstack([fc, cf + len(v)])
            for az, el in ((0, 0), (90, 0), (180, 0), (-90, 0), (150, -30)): cells.append(view(V_, F_, A, az, el, np.array([0, .03, 0]), .2, 460, wh=1))
            if 'write' in ARGS: OUT.write_text(json.dumps(J, indent=1)); break
        sheet(cells, 5, P / opt.get('out', 'work/tmp/fist.png'))
