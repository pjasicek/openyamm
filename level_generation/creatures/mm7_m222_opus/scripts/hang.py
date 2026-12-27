"""Step 6d: what hangs on her. Each tasset is a stiff plate on a hinge at the belt: it falls like a pendulum, a thigh that comes up lifts it, and it is never nearer to thigh, trunks and leg bands than
a few millimetres on the real mesh. The lower half of the hair swings the same way away from her back. Shoulder plate and scabbard take a share of the neighbouring joints. work/clips.npz -> the
same file. python hang.py [clip,..]"""
import sys
import fast
from motion import *
V, F, W, PT = r_['V'], r_['F'], r_['W'], np.array([str(x) for x in r_['parts']])[r_['part']]; faces = lambda m: F[m[F].all(1)]; own = np.array(N)[W.argmax(1)]
def posed(R, X, m): return np.einsum('vj,jab,vjb->va', W[m], R, V[m][:, None] - H[None], optimize=True) + W[m] @ X
def dense(m):
    """Points of a plate: its vertices, the middles of its edges and faces, as weights on the vertices."""
    f = faces(m); e = fast.edges(f); u = np.unique(f); inv = -np.ones(len(V), int); inv[u] = np.arange(len(u)); n = len(u); A = np.zeros((n + len(e) + len(f), n)); A[:n] = np.eye(n)
    for k in (0, 1): A[np.arange(len(e)) + n, inv[e[:, k]]] = .5
    for k in range(3): A[np.arange(len(f)) + n + len(e), inv[f[:, k]]] = 1 / 3
    return u, A
def in_leg(p, X):
    """Whether points lie well inside a leg or the hips: near the line hip - knee or between the hips."""
    o = np.zeros(len(p), bool)
    for a, b, r0, r1 in ((X[IX['B_L_Thigh']], X[IX['B_L_Calf']], .085, .055), (X[IX['B_R_Thigh']], X[IX['B_R_Calf']], .085, .055), (X[IX['B_L_Thigh']], X[IX['B_R_Thigh']], .09, .09)): d = b - a; u = np.clip((p - a) @ d / (d @ d), 0, 1); o |= np.linalg.norm(p - a - u[:, None] * d, axis=1) < r0 + (r1 - r0) * u
    return o
class Hang:
    """Stiff piece on joint j; turns: b about its own fore-and-aft axis (given), a about the side axis, positive = away from the body (sign: which way round)."""
    # low: what lies round the hinge itself touches the belt by design and is not tested
    def __init__(s, j, sg, m, ob, gap, low): s.j, s.sg, s.gap = IX[j], sg, gap; s.u, s.A = dense(m); s.A = s.A[(s.A @ V[s.u])[:, 2] < low]; s.ob = np.unique(F[ob[F].all(1)]); s.of = faces(ob); inv = -np.ones(len(V), int); inv[s.ob] = np.arange(len(s.ob)); s.of = inv[s.of]; s.d0 = fast.nearest(s.A @ V[s.u], V[s.ob], s.of, .06)[0]; s.need = np.minimum(gap, s.d0 - .0005)
    def pose(s, R, X, a, b): R = R.copy(); R[s.j] = R[PA[s.j]] @ rv(np.array([0, b, 0.])) @ rv(np.array([-s.sg * a, 0, 0.])); return R
    def clear(s, Q, a, b):
        R, X, o = Q; p = s.A @ posed(s.pose(R, X, a, b), X, s.u); d = fast.nearest(p, o, s.of, .06)[0]; q = np.flatnonzero(d < -.008)
        if len(q): d[q[~in_leg(p[q], X)] if s.sg > 0 else q[d[q] < -.024]] = .06      # beside an open edge the sign of the nearest face says nothing: only what lies inside a leg counts
        return float((d - s.need).min())
    def least(s, Q, b, lo=-.6, hi=1.65, step=.08):
        """Smallest angle at which the piece lies on the body: scanned from far out."""
        a = hi
        while a > lo and s.clear(Q, a, b) >= 0: a -= step
        if a <= lo: return lo
        x0, x1 = a, a + step
        for _ in range(7): m = (x0 + x1) / 2; x0, x1 = (m, x1) if s.clear(Q, m, b) < 0 else (x0, m)
        return x1
def swing(ag, mg, ac, dt, loop, w2, damp, SUB=8):
    """Pendulum about gravity's angle ag (strength mg) held up by ac."""
    n = len(ag); a, v = max(ag[0], ac[0]), 0.; out = np.zeros(n); h = dt / SUB
    for rnd in range(6 if loop else 1):
        out[0] = a if not (loop and rnd) else out[0]
        for i in range(n - 1):
            for k in range(SUB):
                u = (k + 1) / SUB; g, m, c = ag[i] * (1 - u) + ag[i + 1] * u, mg[i] * (1 - u) + mg[i + 1] * u, ac[i] * (1 - u) + ac[i + 1] * u; v += (-w2 * m * np.sin(a - g) - damp * v) * h; a += v * h
                if a < c: v = max(v, min((c - a) / h, 3.)) if k == 0 else max(v, 0.); a = c
            out[i + 1] = a
        if loop: out[0] = out[-1]
    return out
def soft(x, sig, loop, floor=None):
    from scipy.ndimage import maximum_filter1d
    m = 'wrap' if loop else 'nearest'; y = x[:-1] if loop else x; y = gaussian_filter1d(y, sig, mode=m)
    if floor is not None: f = floor[:-1] if loop else floor; lift = np.maximum(f - y, 0); y = y + np.maximum(gaussian_filter1d(maximum_filter1d(lift, 3, mode=m), 1.0, mode=m), lift)
    return np.r_[y, y[0]] if loop else y
SH = .15                                                   # share of the thigh's sideways turn the plate takes: with more both would lean together over the crotch
LEG = ['trunks', 'thigh', 'wrap', 'bands', 'greave_L', 'greave_R']; HG = {}
PV = PT == 'plate'; PU, PA_ = dense(PV); PU_ = PU; PO = np.isin(PT, ['mail', 'straps', 'hair', 'helmet', 'head', 'under']) & ~np.char.startswith(own, 'B_L_'); PFc = faces(PO & (PT != 'hair')); PD0 = fast.nearest(PA_ @ V[PU], V, PFc, .08)[0]
_x = (PA_ @ V[PU])[:, 0]; OUTER = _x < np.quantile(_x, .4)
def swept():
    """The room her head with helmet needs when it turns up to the look limits: farthest distance from the head's middle in every direction, in the head's own rest axes."""
    from scipy.spatial import cKDTree; m = np.isin(PT, ['helmet', 'head']) & (own == 'B_Head'); hd, nk = IX['B_Head'], IX['B_Neck']; c0 = V[m].mean(0); Q = []
    for y in np.radians([-45, -30, -15, 0, 15, 30, 45]):
        for p in np.radians([-25, 0, 25]): q = rv(np.array([0, 0, y])) @ rv(np.array([p, 0, 0])); hf = rv(Ro.from_matrix(q).as_rotvec() / 2); Q.append((V[m] - H[hd]) @ q.T + H[nk] + hf @ (H[hd] - H[nk]) - c0)
    Q = np.vstack(Q); r = np.linalg.norm(Q, axis=1); T = cKDTree(Q / r[:, None]); g = nrm(np.random.default_rng(1).normal(size=(1500, 3))); return c0 - H[hd], cKDTree(g), np.array([max([r[i] for i in T.query_ball_point(x, .14)], default=0) for x in g])
HF = faces(PT == 'hair'); SW = swept()
def signed(p, o): return fast.nearest(p, o, PFc, .05)[0]
PE = fast.edges(faces(PV)); PFa = faces(PV); SLV = faces(np.isin(PT, ['mail', 'hair']) & ~np.char.startswith(own, 'B_L_')); SLE = fast.edges(SLV)
def cutn(p, o):
    """Real cuts of the plate with sleeve and hair, as gate.py counts them. The hair must have swung already: clips.sh runs this script twice."""
    z = o.copy(); z[PU] = p[:len(PU)]; return int(fast.pierce(z, PE, z, SLV).sum() + fast.pierce(z, SLE, z, PFa).sum())
def plate(R, X, loop, ends=(), sig=1.2, lw=2e5):
    """The shoulder plate lies on the sleeve: between chest, collar bone and upper arm, turned as little as it takes for the mail, the strap and the hair to stay under it or beside it. Plate turns (n,3,3)."""
    c, u, j = IX['B_R_Clavicle'], IX['B_R_UpperArm'], IX['B_Plate']; n = len(R); G = np.array([(a, b, g) for a in (0, .15, .3, .5, .7) for b in (-28, -18, -8, 2, 12, 22, 32) for g in (-26, -13, 0, 13, 26)], float); B = {}
    def turn(i, q): return slerp(slerp(R[i:i + 1, c], R[i:i + 1, IX['B_Spine2']], [.35]), R[i:i + 1, u], [q[0]])[0] @ rv(np.array([0, np.radians(q[1]), 0])) @ rv(np.array([np.radians(q[2]), 0, 0]))
    def bad(i, q, o): p = X[i, j] + (PA_ @ V[PU] - H[j]) @ turn(i, q).T; d = signed(p, o); hq = (p - X[i, IX['B_Head']]) @ R[i, IX['B_Head']] - SW[0]; hr = np.linalg.norm(hq, axis=1); dh = SW[2][SW[1].query(hq / hr[:, None])[1]] + .003 - hr; da = fast.nearest(p, o, HF, .05)[0]; return 1.2 * cutn(p, o) + (np.maximum(dh, 0) ** 2).sum() * lw + (np.maximum(.005 - da, 0) ** 2).sum() * 2e4 + (np.maximum(np.minimum(PD0 - .001, .004) - d, 0) ** 2).sum() * 1.2e5 + (d.min() < .001) * 4 + ((q[0] - .24) / .4) ** 2 * .6 + (q[1] / 30) ** 2 * .6 + (q[2] / 30) ** 2 * .6 + (np.maximum(d[OUTER].mean() - .011, 0) / .0025) ** 2 + (np.maximum(d.mean() - .012, 0) / .004) ** 2
    O = []; J = np.zeros((n, len(G)))
    for i in range(n): o = np.zeros_like(V); o[PO] = posed(R[i], X[i], PO); O.append(o); J[i] = [bad(i, q, o) for q in G]
    for f in ends: J[f] += (((G - ST['plate']) / [.1, 6., 8.]) ** 2).sum(1) * 40
    st = (((G[:, None] - G[None]) / [.17, 11., 14.]) ** 2).sum(-1) * .5; JJ = np.concatenate([J[:-1]] * 2 + [J]) if loop else J; acc = JJ[0]; bp = []
    for r in JJ[1:]: z = acc[None] + st; k = z.argmin(1); bp.append(k); acc = z.min(1) + r
    k = int(acc.argmin()); p = [k]; [p.append(int(b[p[-1]])) for b in bp[::-1]]; q = G[p[::-1]]; q = gaussian_filter1d(q, sig, axis=0, mode='nearest'); q = q[n - 1:2 * n - 1] if loop else q
    if loop: q -= np.linspace(-.5, .5, n)[:, None] * (q[-1] - q[0])
    return q, turn, O
def _bad(a): i, Q = a; return [OVER(i, q) for q in Q]
def plate_over(R, X):
    """The shoulder plate in the attack: beside an arm that goes straight up there is no room for it as it lies. It hangs on its strap, so it may turn freely in the chest's axes (rotation vector,
    degrees) and the arm may push it up to 3 cm along (centimetres). Best smooth path over a grid by real cuts with head, hair and sleeve, then every frame improved a little at a time; first and
    last frame: the standing pose. Turns (n,3,3), places (n,3), path, points."""
    global OVER; from multiprocessing import get_context
    n = len(R); c, j = IX['B_Spine2'], IX['B_Plate']; loc = lambda q: Ro.from_rotvec(np.radians(q[:3])).as_matrix(); q0 = np.r_[np.degrees(Ro.from_matrix(ST['chest_plate']).as_rotvec()), 0, 0, 0]
    G = np.vstack([q0, np.array([(a, b, g, *s_) for a in (-52, -38, -24, -10, 4, 18, 32) for b in (4, 18, 32, 46, 60) for g in (-20, -6, 8, 22, 36, 50, 64) for s_ in ((0, 0, 0), (-1.5, 0, 1.5), (-1.5, -2, 1), (-1.5, 2, 1))], float)]); U = np.array([11., 11, 11, 1, 1, 1])
    hd = np.isin(PT, ['head', 'helmet', 'under', 'comb']); ob = [(fast.edges(f), f, w) for f, w in ((faces(hd), 3.), (HF, 1.), (faces(np.isin(PT, ['mail', 'collar']) & ~np.char.startswith(own, 'B_L_')), .8))]; pv = V[PU] - H[j]; O = [np.einsum('vj,jab,vjb->va', W, R[i], V[:, None] - H[None], optimize=True) + W @ X[i] for i in range(n)]
    hh = hd | (PT == 'hair'); HH = faces(hh); EH_ = fast.edges(HH); hk = [IX['B_Head']] + KIDS[IX['B_Head']]; TU = []      # the same frames with the head turned as the game turns it (look.py): hers must not need the plate's place
    for i in range(n):
        TU.append([])
        for yaw, w in ((-45, .15), (-22.5, .5), (22.5, .5), (45, .15)):
            r1, x1 = R[i].copy(), X[i].copy(); g = Ro.from_euler('z', yaw, degrees=True).as_matrix(); g2 = Ro.from_euler('z', yaw / 2, degrees=True).as_matrix(); a, h_ = IX['B_Neck'], IX['B_Head']; h0 = x1[h_].copy(); r1[a] = g2 @ r1[a]; x1[h_] = x1[a] + g2 @ (h0 - x1[a])
            for b in hk: x1[b] = x1[h_] + g @ (x1[b] - h0) if b != h_ else x1[h_]; r1[b] = g @ r1[b]
            TU[i].append((O[i].copy(), w)); TU[i][-1][0][hh] = np.einsum('vj,jab,vjb->va', W[hh], r1, V[hh][:, None] - H[None], optimize=True) + W[hh] @ x1
    def bad(i, q):
        M = R[i, c] @ loc(q); z = O[i].copy(); z[PU] = X[i, j] + R[i, c] @ (q[3:] / 100) + pv @ M.T; k = sum(w * (fast.pierce(z, PE, z, f).sum() + fast.pierce(z, e, z, PFa).sum()) for e, f, w in ob)
        for z2, w in TU[i]: z2[PU] = z[PU]; k += w * (fast.pierce(z2, PE, z2, HH).sum() + fast.pierce(z2, EH_, z2, PFa).sum())
        d = signed(PA_ @ z[PU], O[i])
        return k + (np.maximum(.0015 - d, 0) ** 2).sum() * 6e4 + (np.maximum(d.mean() - .014, 0) / .006) ** 2 + (((q - q0)[:3] / 45) ** 2).sum() * .5 + ((q[3:] / 1.8) ** 2).sum() * .5 + max(np.linalg.norm(q[3:]) - 3, 0) * 20
    OVER = bad
    with get_context('fork').Pool(10) as pool: J = np.array(pool.map(_bad, [(i, G) for i in range(n)], chunksize=1))
    J[[0, -1]] += 1e4 * (np.arange(len(G)) > 0); st = (((G[:, None] - G[None]) / U) ** 2).sum(-1) * .7; acc = J[0]; bp = []
    for a in J[1:]: z = acc[None] + st; k = z.argmin(1); bp.append(k); acc = z.min(1) + a
    k = int(acc.argmin()); p = [k]; [p.append(int(b[p[-1]])) for b in bp[::-1]]; q = gaussian_filter1d(G[p[::-1]], .9, axis=0, mode='nearest'); q[[0, -1]] = q0; rng = np.random.default_rng(3); near = lambda i, x: sum((((x - q[a]) / U) ** 2).sum() * .7 for a in (i - 1, i + 1)) + (((x - (q[i - 1] + q[i + 1]) / 2) / U * 2.7) ** 2).sum()
    for sg in (.7, .5, .35, .25, .15, .1, .07):
        for i in range(1, n - 1):
            b = bad(i, q[i]) + near(i, q[i])
            for _ in range(24):
                x = q[i] + rng.normal(size=6) * sg * U * (rng.random(6) < .6); v = bad(i, x) + near(i, x)
                if v < b: q[i], b = x, v
    print('plate cost a frame', [round(float(bad(i, q[i])), 1) for i in range(n)]); return np.array([R[i, c] @ loc(q[i]) for i in range(n)]), np.einsum('nab,nb->na', R[:, c], q[:, 3:] / 100), q, O
def pieces():
    if not HG:
        for s in 'LR': HG[s] = Hang(f'B_Tasset_{s}', 1, (PT == f'tasset_{s}'), np.isin(PT, LEG), .006, .92)
        HG['H'] = Hang('B_Hair', -1, (PT == 'hair') & (V[:, 2] < 1.43), np.isin(PT, ['mail', 'collar', 'straps', 'scabbard', 'rings', 'plate']), .002, 1.34)
    return HG
def one(k):
    o = dict(np.load(P / 'work/clips.npz')); t, R, X = o[k + '|t'], o[k + '|R'].copy(), o[k + '|p'].copy(); n = len(t); loop = k in ('walk', 'run', 'sprint'); dt = t[1] - t[0]; pv = IX['B_Pelvis']; ps = pieces()
    u, c = IX['B_R_UpperArm'], IX['B_R_Clavicle']; R[:, IX['B_Scabbard']] = slerp(R[:, IX['B_Spine1']], R[:, IX['B_Spine2']], np.full(n, .55)); X = fk(R, X[:, 0]); info = []
    if k == 'stand': pq, turn, O = plate(R[:1], X[:1], False); pq = np.repeat(pq, n, 0); R0 = turn(0, pq[0]); R[:, IX['B_Plate']] = R[:, c] @ (R[0, c].T @ R0); ST['plate'] = pq[0]; ST['chest_plate'] = R[0, IX['B_Spine2']].T @ R[0, IX['B_Plate']]
    else:
        shift = 0
        if k == 'attack': R[:, IX['B_Plate']], shift, pq, O = plate_over(R, X)
        else: pq, turn, O = plate(R, X, loop, () if loop or k == 'dead' else (0,) if k == 'death' else (0, n - 1), .7 if k in ('hit', 'death') else 1.2, 6e3 if k == 'death' else 2e5)
        if not loop and k not in ('dead', 'attack'): m_ = 2; w = 1 - ss(0, m_, np.arange(n)); w = w if k == 'death' else np.maximum(w, ss(n - 1 - m_, n - 1, np.arange(n))); pq = pq * (1 - w)[:, None] + ST['plate'] * w[:, None]
        if k != 'attack': R[:, IX['B_Plate']] = [turn(i, pq[i]) for i in range(n)]
    X = fk(R, X[:, 0])
    if k == 'attack': X[:, IX['B_Plate']] += shift
    dd = np.array([signed(PA_ @ posed(R[i], X[i], PU_), O[min(i, len(O) - 1)]).min() for i in range(0, n, 1 if k != 'stand' else 30)]); info.append(f'plate: turned {pq.min(0).round(2).tolist()} .. {pq.max(0).round(2).tolist()}, deepest mail {1000 * dd.min():.1f} mm at {int(dd.argmin())}')
    for s in 'LRH':
        h = ps[s]; par = R[:, PA[h.j]]; g = -par[:, 2]            # gravity in the parent's axes
        ag = np.arctan2(-h.sg * g[:, 1], -g[:, 2]); mg = np.hypot(g[:, 1], g[:, 2]); ag = np.unwrap(ag)
        if s == 'H': b = -.6 * np.arctan2(g[:, 0], np.maximum(-g[:, 2], .3)); b = np.clip(soft(b, 2., loop), -.35 if k != 'death' else -.12, .35 if k != 'death' else .12); b = b if k != 'death' else b + (-.42 - b) * ss(24, 36, np.arange(n)); lo = -.25      # lying on her side the lock falls beside the scabbard's mouth, not over it
        else:
            d = np.einsum('nji,nj->ni', par, X[:, IX[f'B_{s}_Calf']] - X[:, IX[f'B_{s}_Thigh']]); d0 = H[IX[f'B_{s}_Calf']] - H[IX[f'B_{s}_Thigh']]; side_ = lambda d: np.arcsin(np.clip(d[..., 0] / np.linalg.norm(d, axis=-1), -1, 1)); b = -SH * (side_(d) - side_(d0)); b = np.clip(soft(b, 1.5, loop), -.55, .55); lo = -.5
        ob = [(R[i], X[i], posed(R[i], X[i], h.ob)) for i in range(n)]; st = range(n) if k not in ('stand', 'dead') else [0]; ac = np.array([h.least(ob[i], b[i], lo, .75 if s == 'H' else 1.65) for i in st]); ac = np.repeat(ac, n) if len(ac) < n else ac
        a = swing(ag, mg, ac, dt, loop, 85. if s != 'H' else 55., 9. if s != 'H' else 9.); a = np.minimum(a, .5 if k != 'death' else .42) if s == 'H' else a; a = soft(a, 1.0, loop, ac)
        if k == 'stand': a[:] = a.mean()
        elif not loop and k != 'dead' and s + 'a' in ST: w = 1 - ss(0, 6, np.arange(n)); w = w if k == 'death' else np.maximum(w, ss(n - 7, n - 1, np.arange(n))); a = a * (1 - w) + ST[s + 'a'] * w; b = b * (1 - w) + ST[s + 'b'] * w; a = np.maximum(a, np.where(w > .999, a, ac))
        else: pass
        R[:, h.j] = par @ rv(np.stack([0 * b, b, 0 * b], 1)) @ rv(np.stack([-h.sg * a, 0 * a, 0 * a], 1)); cl = [h.clear(ob[i], a[i], b[i]) for i in range(n)]; info.append(f'{s}: {np.degrees(a.min()):.0f}..{np.degrees(a.max()):.0f} deg, rests at {np.degrees(ac.min()):.0f}..{np.degrees(ac.max()):.0f}, clearance worst {1000 * min(cl):.1f} mm at {int(np.argmin(cl))}')
        if k == 'stand': ST[s + 'a'], ST[s + 'b'] = a[0], b[0]
    X = fk(R, X[:, 0])
    if k == 'attack': X[:, IX['B_Plate']] += shift
    return k, R, X, info, dict(ST)
ST = {}
def init(d): ST.update(d)
if __name__ == '__main__':
    from multiprocessing import Pool
    o = dict(np.load(P / 'work/clips.npz')); want = [k for k in (sys.argv[1].split(',') if len(sys.argv) > 1 else [k[:-2] for k in o if k.endswith('|t')]) if k != 'dead']; st = one('stand'); ST.update(st[4]); rest_ = [k for k in want if k != 'stand']; o['stand|R'], o['stand|p'] = st[1], st[2]; print('stand', *st[3], sep='\n   ')
    more = [k for k in rest_ if k != 'attack']; keep = lambda r: (o.update({r[0] + '|R': r[1], r[0] + '|p': r[2]}), print(r[0], *r[3], sep='\n   ', flush=True))
    if more:
        with Pool(min(6, len(more)), init, (dict(ST),)) as pool: [keep(r) for r in pool.imap(one, more, chunksize=1)]
    if 'attack' in rest_: keep(one('attack'))               # by itself: its plate uses all the cores
    if 'death' in want: o['dead|t'], o['dead|R'], o['dead|p'] = np.array([0, 1.]), np.repeat(o['death|R'][-1:], 2, 0), np.repeat(o['death|p'][-1:], 2, 0)
    save('clips', o)
