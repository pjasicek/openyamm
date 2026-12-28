"""Step 2: the hands. The anatomical hand of the cage is closed round the real shaft (radius .031 m): every finger joint is bent until its segment touches the
wood, the thumb is solved over the fore and middle finger. Bind pose = closed grip. -> work/claude/hands.npz (closed points of both hands), fingers.npz (joints), shaft place in the hand."""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '4')
from geo import *
import skel
from scipy.spatial.transform import Rotation as Ro
from scipy.optimize import minimize
IX = skel.IX; RAD = .0280; GIRTH = [(1.20, 1.24, 1.26), (1.26, 1.32, 1.42), (1.24, 1.32, 1.45), (1.26, 1.38, 1.50), (1.34, 1.48, 1.62)]      # share by which each segment gets thicker: a strong goblin
def solve(show=False):
    d = np.load(P / 'work/claude/base.npz'); V, F, W = d['v'].astype(float), d['f'], d['W'].astype(float); B = skel.rest(); s, k = 'L', 1; n = 'B_L_'; J = {q[2:-2]: d[q] for q in d.files if q.startswith('J_') and q.endswith('_L')}; hid = [IX[m] for m in skel.NAMES if m.startswith((n + 'Hand', n + 'Finger'))]; hand = W[:, hid].sum(1) > 1e-6; w0 = B[IX[n + 'Hand']]
    kn = np.array([J[f'finger{i}-1'][0] for i in range(2, 6)]); fw = un(kn.mean(0) - w0); ac = kn[0] - kn[3]; ac = un(ac - fw * (ac @ fw)); pn = np.cross(ac, fw); pn = un(pn * np.sign(pn @ (J['finger1-3'][1] - w0)))             # fw to the knuckles, ac towards the thumb, pn out of the palm
    H = np.stack([ac, fw, -pn], 1); H = H if np.linalg.det(H) > 0 else None; assert H is not None      # hand axes: X towards the thumb and the hook, Y to the knuckles, Z = back of the left hand
    v = (V - w0) @ H; nn = np.zeros_like(v); ff_ = tri(F); fn = np.cross(v[ff_[:, 1]] - v[ff_[:, 0]], v[ff_[:, 2]] - v[ff_[:, 0]]); [np.add.at(nn, ff_[:, t], fn) for t in range(3)]; v = v + un(nn) * (.0004 * W[:, [IX[m] for m in skel.NAMES if m.startswith(n + 'Finger')]].sum(1))[:, None];      # strong fingers
    q = {m: (x - w0) @ H for m, x in J.items()}; f = tri(F); sel = np.flatnonzero(hand); hf = f[hand[f].all(1)]
    # natural arch: the finger directions keep a slight fan; the wood lies across the palm, a little oblique
    FJ = {(i, j): q[f'finger{i + 1}-{j}'][0] for i in range(5) for j in (1, 2, 3)}; seg = {(i, j): W[:, IX[f'{n}Finger{i}{j}']] for i in range(5) for j in (1, 2, 3)}; tilt = np.radians(6); ax = np.array([math.cos(tilt), -math.sin(tilt), 0]); palm = v[(W[:, IX[n + 'Hand']] > .8)]
    def cyl(p, c): r = p - c; return np.linalg.norm(r - np.outer(r @ ax, ax), axis=1)
    y0 = kn_y = np.mean([FJ[(i, 1)][1] for i in range(1, 5)]) - .013; zz = np.linspace(-.12, -.02, 400); pm = palm[(np.abs(palm[:, 1] - y0) < .035)]; zc = next(z for z in zz[::-1] if cyl(pm, np.array([0, y0, z])).min() > RAD - .0015); c = np.array([0, y0, zc]); print('shaft in the hand: y', y0.round(4), 'z', round(zc, 4))
    def rig(ang):
        """ang[i] = three turns (rotation vectors in hand axes) -> joints and turns"""
        R, p = {}, {}
        for i in range(5):
            Rp = np.eye(3); pp = FJ[(i, 1)]
            for j in (1, 2, 3):
                if j > 1: pp = p[(i, j - 1)] + Rp @ (FJ[(i, j)] - FJ[(i, j - 1)])
                Rp = Rp @ Ro.from_rotvec(ang[i][j - 1]).as_matrix(); R[(i, j)] = Rp; p[(i, j)] = pp
        return R, p
    def pose(R, p, ids): o = v[ids] * np.clip(1 - sum(seg[m][ids] for m in seg), 0, 1)[:, None]; [o.__iadd__(((v[ids] - FJ[m]) @ R[m].T + p[m]) * seg[m][ids][:, None]) for m in seg if seg[m][ids].any()]; return o
    # every finger closes joint by joint until its segment lies on the wood; the fingers run side by side, each as thick as its neighbours leave room
    tl0 = Ro.from_rotvec([0, 0, tilt]).as_matrix(); YA = tl0.T @ np.array([0, 1., 0]); XA = ax; ZA = np.array([0, 0, 1.]); ang = [[np.zeros(3)] * 3 for _ in range(5)]
    for i in range(5):                                                         # thicker fingers: girth about the bones, full from the knuckle to the tip
        for j in (1, 2, 3):
            a0 = FJ[(i, j)]; a1 = FJ[(i, j + 1)] if j < 3 else q[f'finger{i + 1}-3'][1]; u = un(a1 - a0); g_ = GIRTH[i][j - 1] - 1; r_ = v - a0; r_ = r_ - np.outer(r_ @ u, u); v = v + r_ * (g_ * seg[(i, j)] * (1 if (i, j) != (0, 1) else .5))[:, None]
    mid = {i: (FJ[(i, 1)] + FJ[(i, 3)]) / 2 for i in range(1, 5)}; XL = {i: un(np.cross(un(FJ[(i, 3)] - FJ[(i, 2)]), [0, 0, -1.])) for i in range(1, 5)}; W2 = {i: float(np.ptp(np.percentile((v[seg[(i, 2)] > .8] - FJ[(i, 2)]) @ XL[i], (3, 97)))) for i in range(1, 5)}; xm = {2: FJ[(2, 1)] @ XA}; xm[1] = xm[2] + (W2[1] + W2[2]) / 2 * .93; xm[3] = xm[2] - (W2[2] + W2[3]) / 2 * .93; xm[4] = xm[3] - (W2[3] + W2[4]) / 2 * .80; print('width of the fingers mm', {i: round(float(x * 1e3), 1) for i, x in W2.items()})
    for i in range(1, 5):
        L_ = [np.linalg.norm(FJ[(i, 2)] - FJ[(i, 1)]), np.linalg.norm(FJ[(i, 3)] - FJ[(i, 2)])]; x0 = FJ[(i, 1)] @ XA; yaw = math.asin(np.clip((xm[i] - x0) / (.62 * (sum(L_) + 0)), -.3, .3)); fd_ = un(math.cos(yaw) * YA + math.sin(yaw) * XA); hx = un(np.cross(fd_, -ZA)); d_ = [un(FJ[(i, 2)] - FJ[(i, 1)]), un(FJ[(i, 3)] - FJ[(i, 2)]), un(q[f'finger{i + 1}-3'][1] - FJ[(i, 3)])]; fr_ = lambda u: np.stack([hx, un(u - hx * (u @ hx)), np.cross(hx, un(u - hx * (u @ hx)))], 1); P0 = FJ[(i, 1)]; glob = []; deg = []; prev = 0.
        # rest bones may point sideways: each bone is first laid into the plane of the finger, then turned about the axis hx
        for j in (1, 2, 3):
            ids = np.flatnonzero(seg[(i, j)] > .55); loc = v[ids] - FJ[(i, j)]; t_ = loc @ d_[j - 1]; ids_ = t_ > t_.max() * (.45 if j < 3 else .15); d0_ = d_[j - 1]; x0_ = un(hx - d0_ * (hx @ d0_)); base = np.stack([x0_, d0_, np.cross(x0_, d0_)], 1); lo_ = loc[ids_] @ base; best = None
            for th in np.radians(np.arange(np.degrees(prev) + (8 if j > 1 else 20), np.degrees(prev) + (112 if j < 3 else 78), 1.)):
                u = fd_ * math.cos(th) - ZA * math.sin(th); w_ = P0 + lo_ @ np.stack([hx, u, np.cross(hx, u)], 1).T; g_ = cyl(w_, c).min() - RAD
                if g_ < -.0008 and best is not None: break
                best = th
            u = fd_ * math.cos(best) - ZA * math.sin(best); Rw = np.stack([hx, u, np.cross(hx, u)], 1) @ base.T; glob.append(Rw); deg.append(round(np.degrees(best - prev))); prev = best; nx_ = FJ[(i, j + 1)] - FJ[(i, j)] if j < 3 else 0; P0 = P0 + Rw @ nx_ if j < 3 else P0
        Rp = np.eye(3); o_ = []
        for Rw in glob: o_.append(Ro.from_matrix(Rp.T @ Rw).as_rotvec()); Rp = Rw
        ang[i] = o_; print('finger', i, 'yaw', round(math.degrees(yaw)), 'flex', deg, end='; ')
    print()
    # thumb: from the other side round the wood, over the last joint of the first finger
    R, p = rig(ang); fi = [np.flatnonzero(sum(seg[(i, j)] for j in (1, 2, 3)) > .5) for i in range(5)]; near = np.unique(np.concatenate(fi[1:3])); mp = np.full(len(v), -1); mp[near] = np.arange(len(near)); tf = f[(mp[f] >= 0).all(1)]; T = Tree(pose(R, p, near), mp[tf]); T0 = [np.flatnonzero(seg[(0, j)] > .55) for j in (1, 2, 3)]
    t0 = [FJ[(0, 1)], FJ[(0, 2)], FJ[(0, 3)], q['finger1-3'][1]]; TL_ = [np.linalg.norm(t0[k + 1] - t0[k]) for k in range(3)]; D0 = [un(t0[k + 1] - t0[k]) for k in range(3)]; pc = lambda x, a, r: c + x * XA + r * (math.cos(a) * YA + math.sin(a) * ZA); nail = lambda k: 0
    def chain(x):
        """places of the four points from two directions each; roll: the pad of the thumb looks at the wood"""
        P_ = [t0[0]]; Rs = []
        for k in range(3):
            az, el = x[2 * k], x[2 * k + 1]; u = math.cos(el) * (math.cos(az) * YA + math.sin(az) * ZA) + math.sin(el) * XA; m_ = P_[-1] + u * TL_[k] * .5; inw = c + XA * ((m_ - c) @ XA) - m_; inw = un(inw - u * (inw @ u)); b0 = D0[k]; n0 = PADN - b0 * (PADN @ b0); n0 = un(n0); A0 = np.stack([b0, n0, np.cross(b0, n0)], 1); ro = x[6] if k == 0 else 0.; inw = Ro.from_rotvec(u * ro).apply(inw); A1 = np.stack([u, inw, np.cross(u, inw)], 1); Rs.append(A1 @ A0.T); P_.append(P_[-1] + u * TL_[k])
        return P_, Rs
    tip_ids = np.flatnonzero(seg[(0, 3)] > .8); ctr = lambda ids, k: v[ids] - (t0[k] + np.outer((v[ids] - t0[k]) @ D0[k], D0[k])); nz = ctr(tip_ids, 2); PADN = un(np.cross(D0[1], D0[2])); PADN = un(np.cross(PADN, D0[2])); PADN = PADN * np.sign(PADN @ (c - t0[2]))      # the side the thumb bends to
    pw = [ids[::2] for ids in T0]; TG = [pc(xm[1] + .012, math.radians(186), RAD + .010), pc(xm[1] + .008, math.radians(238), RAD + .013), pc(xm[1] - .004, math.radians(276), RAD + .012)]; print('thumb root', [round(float(q_ * 1e3), 1) for q_ in ((t0[0] - c) @ XA, (t0[0] - c) @ YA, (t0[0] - c) @ ZA)], 'lengths', [round(float(l_ * 1e3), 1) for l_ in TL_], 'index', round(float(xm[1] * 1e3), 1))
    def cost(x, full=False):
        P_, Rs = chain(x); o = 0; tot = []
        for k in range(3):
            ids = T0[k] if full else pw[k]; w_ = P_[k] + (v[ids] - FJ[(0, k + 1)]) @ Rs[k].T; gw = cyl(w_, c) - RAD; g_ = np.minimum(gw, np.maximum(T.signed(w_, .05), -.02)); tot.append(g_.min()); pen = np.minimum(g_ - .0003, 0); o += (4e4 if k else 1e4) * (pen ** 2).sum() + (0 if k == 0 else 3e2) * max(np.percentile(g_, 3) - .0010, 0)
        u = [un(P_[k + 1] - P_[k]) for k in range(3)]; b1, b2 = math.acos(np.clip(u[0] @ u[1], -1, 1)), math.acos(np.clip(u[1] @ u[2], -1, 1)); o += sum(1.2e3 * w_ * ((P_[k + 1] - TG[k]) ** 2).sum() for k, w_ in enumerate((1, 1, 2.))) + 3 * max(0, b1 - .9) ** 2 + 3 * max(0, b2 - 1.0) ** 2 + .1 * x[6] ** 2; return (o, tot, P_, Rs, (b1, b2)) if full else o
    x0 = []; pp = t0[0]
    for k in range(3): u = un(TG[k] - pp); x0 += [math.atan2(u @ ZA, u @ YA), math.asin(u @ XA)]; pp = pp + u * TL_[k]
    x0 = np.unwrap(x0[::2]), x0[1::2]; x0 = [x0[0][0], x0[1][0], x0[0][1], x0[1][1], x0[0][2], x0[1][2], 0.]; best = min((minimize(cost, np.array(x0) + dx, method='Powell', options={'maxiter': 6, 'xtol': 2e-3, 'ftol': 1e-3}) for dx in (0, np.array([0, .2, 0, -.2, 0, -.2, .3]))), key=lambda r: r.fun); o_, tot, P_, Rs, an_ = cost(best.x, True); print('thumb', round(float(best.fun), 3), 'gaps mm', (np.array(tot) * 1e3).round(1), 'bends', np.degrees(an_).round())
    ang[0] = [Ro.from_matrix(Rs[0]).as_rotvec(), Ro.from_matrix(Rs[0].T @ Rs[1]).as_rotvec(), Ro.from_matrix(Rs[1].T @ Rs[2]).as_rotvec()]; R, p = rig(ang)
    ids = np.flatnonzero(hand); out = v.copy(); out[ids] = pose(R, p, ids); h = hand & (np.linalg.norm(out - v, axis=1) > 1e-6)
    # the folds of the joints: soften, then push back out of the wood
    E = edges(F); m = np.zeros(len(v)); 
    for (i, j) in seg: m = np.maximum(m, np.clip(4 * seg[(i, j)] * (1 - seg[(i, j)]), 0, 1))
    out2 = smooth(out, E, 6, .5, m * hand); r = cyl(out2, c); inside = hand & (r < RAD + .0003) & (np.abs((out2 - c) @ ax) < .075); u = out2 - c; axp = np.outer(u @ ax, ax); out2[inside] = (c + axp + (u - axp) * ((RAD + .0003) / r)[:, None])[inside]
    # the hand is turned so that the wood lies along X of the rig's hand axes
    tl = Ro.from_rotvec([0, 0, tilt]).as_matrix(); fin = out2 @ tl.T; cc_ = tl @ c; pj = {m_: tl @ x for m_, x in p.items()}; FR = {m_: tl @ R[m_] for m_ in R}
    np.savez(P / 'work/claude/handshape.npz', v=fin, hand=hand, c=cc_, open=v, **{f'p{i}{j}': pj[(i, j)] for i, j in pj}, **{f'R{i}{j}': FR[(i, j)] for i, j in FR}, H=H); print('GRIP', cc_[1].round(4), 'PAD', (-cc_[2]).round(4))
    return fin, hand, hf, cc_
if __name__ == '__main__':
    v, hand, hf, c = solve(); r, fr_ = tube(np.array([c + [-.1, 0, 0], c + [.1, 0, 0]]), RAD, 24); f2 = tri(fr_); X = np.vstack([v, r]); FF = np.vstack([hf, f2 + len(v)]); col = np.vstack([np.tile([.42, .5, .3], (len(hf), 1)), np.tile([.5, .35, .2], (len(f2), 1))]); at = c * [0, 1, 1] + [0, 0, .01]
    sheet([view(X, FF, col, az, el, at, .24, 560) for az, el in ((180, 10), (0, 0), (0, 89), (0, -80), (90, 10), (60, -35), (-90, 5), (150, 30))], 4, P / 'work/tmp/hand.png'); print(P / 'work/tmp/hand.png')
