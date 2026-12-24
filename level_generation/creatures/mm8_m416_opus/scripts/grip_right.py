"""The fist of the right hand on the handle: tries places of the handle in the hand and closes the fingers; wanted is wood on the palm, on the first joints and on the finger pads, thumb over the first two fingers.
Writes the best into scripts/grip.json. grip_right.py [processes]"""
import sys
sys.argv, NP = sys.argv[:1], int(sys.argv[1]) if len(sys.argv) > 1 else 8
from grip import *
from multiprocessing import Pool
from scipy.spatial import cKDTree
h = hand('R'); k = h['k']; m_ = {v: i for i, v in enumerate(k)}; fc = np.array([[m_[x] for x in t] for t in h['f']]); lab = lambda w: np.r_[w, w[fc].mean(1)]; W = r.W[k]
L_ = lambda n: (r.Bp[ix[n]] - h['p']) @ h['R']; kn = np.array([L_(f'B_R_Finger{i}1') for i in range(2, 6)]); e, m = np.array([-1., 0, 0]), np.array([0, 0, 1.]); pk = un((kn[3] - kn[0]) * [0, 1, 0]); GH = .053
A0 = 0
B = {(q, j): lab(W[:, ix[f'B_R_Finger{q}{j}']]) > .5 for q in range(2, 6) for j in (1, 2, 3)}; FQ = {q: lab(h['fw'][k][:, q - 1]) > .45 for q in range(2, 6)}; PALM = lab((h['fw'][k].sum(1) < .25).astype(float)) > .99; TH = lab(h['fw'][k][:, 0]) > .35; TT = lab(W[:, ix['B_R_Finger12']]) > .6
def place(t, fe, ro): t = math.radians(t); ax = un(pk * math.cos(t) - e * math.sin(t)); M = Ro.from_rotvec(e * math.radians(ro)).as_matrix() @ frame(e, ax) @ frame(np.array([0, 0, 1.]), HA).T; return M, HC + HA * GH, kn[0] * [1, 1, 0] - e * fe
pts = lambda X: np.vstack([X, X[fc].mean(1)]); FLESH = lab(np.max([W[:, ix[f'B_R_Finger{q}1']] for q in range(2, 6)], 0)) * lab((h['fw'][k][:, 1:].sum(1) < .97).astype(float)) > 0       # soft roots of the fingers may give 1.5 mm
OLD = np.array([[0.0, .1991, -.9800], [-.1736, -.9651, -.1960], [-.9848, .1702, .0346]])            # the hand's direction of the accepted carry: the wrist must not bend much more than there
def fist(a, fine=False):
    """the wood comes down on the open hand, then each finger closes joint by joint until it touches; it cannot pass through"""
    M, off, at = place(*a); st = 2 if fine else 4; ang = np.zeros((5, 2)); X = pts(pose(h, ang, (0, 0, 0))); ds = lambda Y, d: XT.signed((Y - at - m * d) @ M + off); base = PALM | (np.any([FQ[q] for q in FQ], 0) & FLESH); d = .060; soft = .0015 * (FLESH & ~PALM)
    while d > .004 and (ds(X, d) + soft)[base].min() > .0003: d -= .0005
    D = np.sort(ds(X, d)[PALM]); cost = 1.5e3 * D[:60].mean(); info = {}
    for q in (2, 3, 4, 5):
        sel = FQ[q]; g = lambda: (ds(pts(pose(h, ang)), d) + soft)[sel].min()
        best = (9e9,)
        free = False
        for a1 in range(A0, 97, 4 if fine else 8):               # every stretch of the first joint that the wood allows, then the other two close until they touch
            ang[q - 1] = a1, 0
            if g() < .0001:
                if free: break
                continue
            free = True
            while ang[q - 1, 1] < 112:
                ang[q - 1, 1] += st
                if g() < .0001: ang[q - 1, 1] -= st; break
            D = ds(pts(pose(h, ang)), d); G_ = [np.sort(D[B[q, j]])[:n].mean() for j, n in ((1, 8), (2, 8), (3, 8))]; c = 1e3 * (.8 * G_[0] + G_[1] + 1.4 * G_[2]) + .12 * max(0, 60 - ang[q - 1, 1]) + (.05 * np.abs(ang[q - 1] - ang[q - 2]).sum() if q > 2 else 0)
            if c < best[0]: best = (c, a1, float(ang[q - 1, 1]), [round(1e3 * float(x), 1) for x in G_])
        if best[0] > 1e9: return 9e9, a, d, ang, info
        ang[q - 1] = best[1:3]; cost += best[0]; info[q] = best[1:]
    turn = math.degrees(math.acos(np.clip((np.trace(M @ OLD.T) - 1) / 2, -1, 1))); cost += 4 * max(0, turn - 4)
    return cost + .03 * (np.ptp(ang[1:, 0]) + np.ptp(ang[1:, 1])), a, d, ang, info
def thumb(res):
    """the thumb lies across the middle joints of the first two fingers, or on the wood beside them"""
    _, a, d, ang, info = res; M, off, at = place(*a[:3]); ang = ang.copy(); X = pose(h, ang); fw = h['fw'][k]; oth = X[fw[:, 1:].sum(1) > .5]; f2 = fc[(fw[fc][:, :, 1:].sum(2) > .5).all(1)]; T = Tree(X, f2); mid = X[(W[:, ix['B_R_Finger22']] > .5) | (W[:, ix['B_R_Finger32']] > .5)]; mid = mid[mid[:, 2] > np.quantile(mid[:, 2], .55)].mean(0); best = (9e9,)
    tip = W[:, ix['B_R_Finger12']] > .6; th = fw[:, 0] > .5
    for t in itertools.product(range(-60, 81, 20), range(-60, 81, 20), range(-60, 81, 20), range(-20, 61, 20), range(-10, 71, 20)):
        ang[0] = t[3:]; Y = pose(h, ang, t[:3]); Z = np.vstack([Y, Y[fc].mean(1)]); D = XT.signed((Z - at - m * d) @ M + off)[TH].min(); s = T.signed(Y[th], .05); g = s.min(); c = 80e3 * max(0, .0001 - D) + 80e3 * max(0, .0002 - g) + 1e3 * (.8 * np.sort(np.abs(T.signed(Y[tip], .05)))[:10].mean() + .35 * np.linalg.norm(Y[tip].mean(0) - mid)) + .02 * np.abs(t[:3]).sum()
        if c < best[0]: best = (c, t, float(D), float(g))
    return best
def main():
    with Pool(NP) as P_:
        A = P_.map(fist, list(itertools.product((-20, -15, -10, -5, 0), (-.006, 0, .006, .012, .018, .024, .030), (-15, -10, -5, 0, 5, 10, 15))), 1); A.sort(key=lambda x: x[0])
        for x in A[:6]: print(round(x[0], 1), 'turned', round(math.degrees(math.acos(np.clip((np.trace(place(*x[1])[0] @ OLD.T) - 1) / 2, -1, 1)))), x[1], round(1e3 * x[2], 1), x[4])
        C = P_.starmap(fist, [((t, fe, ro), True) for t0, f0, r0 in [A[0][1]] for t in (t0 - 2, t0, t0 + 2) for fe in (f0 - .004, f0, f0 + .004) for ro in (r0 - 2, r0, r0 + 2)], 1); C.sort(key=lambda x: x[0]); print('fine', round(C[0][0], 1), C[0][1], C[0][4]); b = C[0]; t = thumb(b); print('thumb', t)
    M, off, at = place(*b[1][:3]); ang = b[3]; ang[0] = t[1][3:]; J['R'] = dict(p=(at + m * b[2] - M @ off).tolist(), R=M.tolist(), curl=ang.tolist(), thumb=[float(x) for x in t[1][:3]]); OUT.write_text(json.dumps(J, indent=1))
if __name__ == '__main__': main()
