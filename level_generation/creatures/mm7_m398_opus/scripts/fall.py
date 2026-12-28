"""fall.py (panel round 2): what the simulated heap (death_sim.py) leaves open in Death. fly(): skull and helmet leave on their own throws, the skull up out of the collar, the helmet first along the skull's own up axis until its rim is clear
of the crown, then sideways; both come down exactly where the heap has them. thumb(): the sword hand's thumb swings out before the sword passes it. settle(): both arms bear on bone and brass at the end. Numbers in scripts/fall.json."""
import json
from motion import *
from scipy.optimize import least_squares
from scipy.interpolate import PchipInterpolator
C = json.loads((P / 'scripts/fall.json').read_text()); G_ = 9.81; ein = lambda A, b: np.einsum("nij,nj->ni", A, np.broadcast_to(b, (len(A), 3)))
def throw(pa, pb, a, b, f): T = (b - a) / 30; t = (f[:, None] - a) / 30; v = (pb - pa) / T + np.array([0, 0, G_ / 2 * T]); return pa + v * t - np.array([0, 0, G_ / 2]) * t * t
def move(R, p, js, a, Rn, pn, sel):                        # piece js, led by joint a, to the new places
    for j in js:
        M = np.einsum('nji,njk->nik', R[sel, a], R[sel, j]); d = np.einsum('nji,nj->ni', R[sel, a], p[sel, j] - p[sel, a])
        if j != a: R[sel, j] = Rn @ M; p[sel, j] = pn + np.einsum('nij,nj->ni', Rn, d)
    R[sel, a], p[sel, a] = Rn, pn
def turned(R0, R1, u, extra=None):                         # from R0 to R1; extra: whole turns (rotation vector of the way to go, degrees, near the wanted one)
    q = Ro.from_matrix(R1 @ R0.T).as_rotvec(); a = np.linalg.norm(q); ax = q / max(a, 1e-9)
    if extra: a = a - 2 * math.pi if extra < 0 else a + 2 * math.pi * (extra - 1)
    return rv(np.outer(u, ax * a)) @ R0
def fly(R, p):
    H, B, J = ix['B_Head'], ix['B_Helmet'], ix['B_Jaw']; n = len(R); S = C['skull']; a, b = S['from'], S['to']; f = np.arange(a, b + 1.); sel = np.arange(a, b + 1); rel = np.einsum('nji,njk->nik', R[:, H], R[:, B]); off = np.einsum('nji,nj->ni', R[:, H], p[:, B] - p[:, H]); T = (b - a) / 30; hb, pb = R[b, B].copy(), p[b, B].copy()
    u = (f - a) / (b - a); add = PchipInterpolator(S['way'][0], np.array(S['way'][1], float))(f); Rn = turned(R[a, H], R[b, H], u ** S.get('spin', 1.), S.get('turn')); pn = throw(p[a, H], p[b, H], a, b, f) + add; j0 = np.einsum('ij,ik->jk', R[a, H], R[a, J]); move(R, p, [H, J], H, Rn, pn, sel)
    h = C['helmet']; c, e, m = h['from'], h['lift_to'], h['to']; rel[:], off[:] = rel[0], off[0]; w_ = np.arange(c); R[w_, B] = np.einsum('nij,njk->nik', R[w_, H], rel[w_]); p[w_, B] = p[w_, H] + ein(R[w_, H], off[w_]); f = np.arange(c, e + 1); sel = f.astype(int); up = np.array(h['axis'], float); up /= np.linalg.norm(up); L = h['lift'] * ((f - c) / (e - c)) ** h['pow']
    fr_ = fr(R[sel], H); RH = np.einsum('nij,njk->nik', R[sel, H], np.repeat(rel[c][None], len(f), 0)); ph = p[sel, H] + ein(R[sel, H], np.repeat(off[c][None], len(f), 0)) + ein(fr_, up) * L[:, None]; Re, pe, ve = RH[-1], ph[-1], (ph[-1] - ph[-2]) * 30 - np.array([0, 0, G_ / 60])
    f2 = np.arange(e, m + 1.); s2 = f2.astype(int); T = (m - e) / 30; t = (f2 - e) / 30; q = throw(pe, p[m, B], e, m, f2); v0 = (p[m, B] - pe) / T + np.array([0, 0, G_ / 2 * T]); q += np.outer(t * (1 - t / T) ** 2, ve - v0) + PchipInterpolator(h['way'][0], np.array(h['way'][1], float))(f2); u = (f2 - e) / (m - e); Rn = turned(Re, R[m, B], h['start'] * u + (1 - h['start']) * u * u * (2 - u) if h['start'] < 1 else u, h.get('turn')); print('  helmet: speed at the parting', ve.round(2), 'of the throw', v0.round(2)); k = s2 > e
    R[sel, B], p[sel, B] = RH, ph; R[s2[k], B], p[s2[k], B] = Rn[k], q[k]
# --- arms at rest
def chain(s): u, w = ix[f'B_{s}_UpperArm'], ix[f'B_{s}_Forearm']; h = ix[f'B_{s}_Hand']; return u, w, h, [[ix[f'B_{s}_Finger{i}{k}'] for k in ('', 1, 2)] for i in range(5)]
def bent(R, p, s, x):
    """One frame of one arm: x = rise (mm), three turns of the upper arm, three of the forearm, two of the hand, closing of fingers and thumb (degrees)."""
    u, w, h, K = chain(s); R, p = R.copy(), p.copy(); D = np.radians(x[1:]); kids = lambda j: [j] + KIDS_(j); mid = (p[u] + p[w]) / 2
    def turn_(j, c, M):
        for i in kids(j): R[i] = M @ R[i]; p[i] = c + M @ (p[i] - c)
    turn_(u, mid, rv(D[:3])); turn_(w, p[w].copy(), rv(D[3:6])); turn_(h, p[h].copy(), rv(R[h] @ np.array([0, D[6], D[7]])))
    for f in range(5):
        for j in K[f]: turn_(j, p[j].copy(), rv(R[j][:, 1] * D[8 if f else 9]))
    for i in kids(u): p[i, 2] += x[0] / 1000
    return R, p
def KIDS_(j, m={}):
    if j not in m: o = [i for i in range(NJ) if par[i] == j]; m[j] = o + [k for i in o for k in KIDS_(i)]
    return m[j]
PN_ = np.array(PARTS)[part]
def settle(R, p, s, thrust=()):
    c = C['arms'][s]; u, w, h, K = chain(s); js = [u] + KIDS_(u); fg = np.char.startswith(PN_, 'Finger.') & np.char.endswith(PN_, '.' + s); G = {'upper': PN_ == f'Bone.humerus.{s}', 'cuff': np.isin(PN_, [f'Rim.cuff.{s}', f'Cuff.plate.{s}', f'Bone.ulna.{s}', f'Bone.radius.{s}']), 'palm': PN_ == f'Hand.plate.{s}'}; tip = [np.isin(PN_, [x for x in PARTS if x.startswith('Finger.') and x.endswith('.' + s)]) & np.isin(W.argmax(1), k) for k in K]; sets_ = [G['upper'], G['cuff'], G['palm']] + tip; sets_ = [np.flatnonzero(m) for m in sets_]; far = V[sets_[0]] @ unit(Bp[w] - Bp[u]); ends = [sets_[0][far < far.min() + .03], sets_[0][far > far.max() - .03]]; sets_ += ends; al = np.concatenate(sets_); cut = np.cumsum([0] + [len(x) for x in sets_]); jw = np.array(js); Wa = W[np.ix_(al, jw)]; Wa = Wa / Wa.sum(1, keepdims=True)
    def low(R, p): z = sum(Wa[:, i] * ((V[al] - Bp[j]) @ (R[j] @ BR[j].T)[2] + p[j, 2]) for i, j in enumerate(jw)) * 1000; return np.array([z[a:b].min() for a, b in zip(cut, cut[1:])])
    goal = np.array(c['goal'], float); wt = np.array([1, 1.2, .8, .5, .5, .5, .5, .5, .8, .8]) * 1.; n = len(R); a, b = c['frames']; X = np.zeros((n, 11)); reg = np.array([.004, .05, .05, .02, .05, .05, .02, .05, .05, .05, .05]); prev = np.zeros(11)
    def cost(x, i, amt, prev, tie, base): z = low(*bent(R[i], p[i], s, x)); g_ = base + (goal - base) * amt; d = z - g_; return np.r_[np.where(d < 0, 3 * d, d) * wt, 6 * np.minimum(z - .4, 0) * amt, x * reg * 3, (x - prev) * tie]
    for i in range(n - 1, a - 1, -1):
        base = low(R[i], p[i]); amt = float(ss(a, b, i)); r = min((least_squares(cost, x0, args=(i, amt, prev, .15 if i < n - 1 else 0, base), diff_step=1e-3, max_nfev=25) for x0 in ([prev] if i < n - 1 else [np.zeros(11), np.r_[-20., np.zeros(10)], np.r_[-20., np.zeros(8), -25, -15]])), key=lambda r: r.cost); X[i] = prev = r.x
    X = gaussian_filter1d(X, 1.0, axis=0, mode='nearest'); X[-1] = X[-2]; print('  arm', s, 'before', low(R[-1], p[-1]).round(1), 'turns', X[-1].round(1))
    for i in range(max(a - 4, 0), n): R[i], p[i] = bent(R[i], p[i], s, X[i])
    print('  arm', s, 'now   ', low(R[-1], p[-1]).round(1))
# --- the thumb at the release
def thumb(R, p, GRIP0, OPEN0, base0):
    K = [ix['B_R_Finger0'], ix['B_R_Finger01'], ix['B_R_Finger02']]; H, S = ix['B_R_Hand'], ix['Sword']; b = np.array([(i, j, 3 - i - j) for i in range(4) for j in range(4 - i)]) / 3; T = [(np.einsum('kb,tbc->tkc', b, V[FC[(W[:, j] > .5)[FC].all(1)]]).reshape(-1, 3) - Bp[j]) @ BR[j] for j in K]; c = C['thumb']; a, e = c['frames']; m = e - a - 1; x0 = np.r_[base0, np.radians(GRIP0[1:])]; x1 = np.r_[c['open'], np.radians(OPEN0[1:])]
    Rh = np.einsum('nji,njk->nik', R[:, H], R[:, S]); ph = np.einsum('nji,nj->ni', R[:, H], p[:, S] - p[:, H])
    def pose(x):
        A, o, r, q = np.eye(3), np.zeros(3), [], []
        for i, j in enumerate(K): o = o + A @ loc[j]; A = A @ BR[par[j]].T @ (rv(x[:3]) if i == 0 else np.eye(3)) @ BR[j] @ rv(np.array([0, x[2 + i] if i else 0., 0])); r.append(A); q.append(o)
        return r, q
    def sd(y):                                              # metres outside grip, guard and ring
        g_ = np.maximum((np.hypot(y[:, 0] / .0145, y[:, 2] / .0126) - 1) * .0126, np.abs(y[:, 1] + .03) - .078); k = np.abs(y - [0, .056, 0]) - [.129, .013, .013]; k = np.linalg.norm(np.maximum(k, 0), axis=1) + np.minimum(k.max(1), 0); bl = np.abs(y - [0, .345, 0]) - [.0295, .29, .0047]; bl = np.linalg.norm(np.maximum(bl, 0), axis=1) + np.minimum(bl.max(1), 0); return np.minimum(np.minimum(g_, k), bl)
    def clear(x, fr__):
        r, q = pose(x); i = int(fr__); w = fr__ - i; Rs = Rh[i] if w == 0 else slerpR(Rh[i:i + 1], Rh[i + 1:i + 2], [w])[0]; ps = ph[i] * (1 - w) + ph[min(i + 1, len(ph) - 1)] * w; return np.array([sd((t @ A.T + o - ps) @ Rs).min() for t, A, o in zip(T, r, q)])
    def cost(z):
        x = np.vstack([x0[None], z.reshape(m, 5), x1[None]]); o = []
        for i in range(1, m + 1):
            for y, t in ((x[i], a + i), ((x[i] + x[i + 1]) / 2, a + i + .5)): need = c['gap'] / 1000 * min(1, (t - a) / 2); o.append(np.minimum(clear(y, t) - need, 0) * 4000)
        d2 = np.diff(x, 2, axis=0); return np.r_[np.concatenate(o), d2.ravel() * 2.5, (np.diff(x, axis=0)).ravel() * 1.0, np.minimum(np.degrees(x[1:-1, 3:]) + 15, 0).ravel() * .1, np.maximum(np.degrees(x[1:-1, 3:]) - 60, 0).ravel() * .1]
    tip = lambda x: (lambda r, q: q[2] + r[2] @ T[2][np.linalg.norm(T[2], axis=1).argmax()])(*pose(x)); best = None      # half way the thumb stands straight out of the hand, on its own side of the grip, below the guard
    for at in c['via']:
        v = min((least_squares(lambda y: np.r_[(tip(y) - np.array(at) / 1000) * 100, y[3:] * .6, (y[:3] - x0[:3]) * .25], x0 + np.r_[k, 0, 0], diff_step=1e-3) for k in ([0, 0, 0], [.5, 0, 0], [0, .5, 0], [0, 0, .5], [0, -.5, 0], [0, 0, -.5])), key=lambda r: r.cost); t_ = np.arange(a, e + 1.); X0 = PchipInterpolator([a, 5, 9, e], [x0, v.x, v.x, x1])(t_); r = least_squares(cost, X0[1:-1].ravel(), diff_step=1e-3, max_nfev=25); print('  thumb by', at, 'reached', (tip(v.x) * 1000).round(), 'cost', round(r.cost, 2)); best = r if best is None or r.cost < best.cost else best
    r = best; x = np.vstack([x0[None], r.x.reshape(m, 5), x1[None]])
    print('  thumb cost', round(r.cost, 2), 'clear of the sword mm', [round(clear(x[i], a + i).min() * 1000, 1) for i in range(len(x))]); print(np.degrees(x).round().astype(int).tolist())
    for i in range(a, C['thumb']['hold'] + 1):
        r_, q = pose(x[min(i - a, len(x) - 1)])
        for A, o, j in zip(r_, q, K): R[i, j] = R[i, H] @ A; p[i, j] = p[i, H] + R[i, H] @ o
