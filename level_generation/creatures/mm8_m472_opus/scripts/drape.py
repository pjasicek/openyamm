"""Death, last step on the finished clip (work/clips.npz, called by clips.py or by hand: drape.py [out.npz]): the fallen robe is laid over legs and shoes and down to the floor.
Per frame a Gauss-Newton solve over the turns of the skirt's 30 bones on the real mesh: cloth points stay outside shoes, legs and floor, edges keep their length, and as he comes
to the ground (.75 to 1.35 s) the front hem sinks as one edge over the ankles. Then smoothed in time and solved once more near that. The back hair and the cords' ends the same way."""
import sys, multiprocessing
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Ro
import fast
from pose import Fig
P = Path(__file__).resolve().parents[1]
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
G = Fig(); par = [int(x) for x in G.g['parent']]; base = np.array([x.split('.')[0] for x in G.vp.astype(str)]); fb = base[G.F[:, 0]]
class Chains:
    """the bones that may turn, the cloth they carry (parts), and points spread over its faces"""
    def __init__(s, pre, parts, step=.022, zmax=9.):
        s.J = [i for i, n in enumerate(G.N) if n.startswith(pre)]; s.v = np.flatnonzero(np.isin(base, parts)); back = np.full(len(G.V), -1); back[s.v] = np.arange(len(s.v)); s.F = back[G.F[np.isin(fb, parts)]]; V = G.V[s.v]; s.V = V; W = G.W[s.v]; s.W = W; e = fast.edges(s.F); l = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1); s.e, s.l = e[l > .004], l[l > .004]
        idx, bc, fc = [], [], []
        for k, f in enumerate(s.F):
            if V[f][:, 2].min() > zmax: continue
            n = max(1, int(np.ceil(max(np.linalg.norm(V[f[i]] - V[f[i - 1]]) for i in range(3)) / step)))
            for a in range(n + 1):
                for b in range(n + 1 - a): idx.append(f); bc.append((a / n, b / n, (n - a - b) / n)); fc.append(k)
        idx, bc, fc = np.array(idx), np.array(bc), np.array(fc); q = np.unique((V[idx] * bc[..., None]).sum(1).round(5), axis=0, return_index=True)[1]; s.pi, s.pb, s.pf = idx[q], bc[q], fc[q]
        s.und = {j: [i for i in range(len(G.N)) if G.under(i, j) and i in s.J] for j in s.J}
    def skin(s, R, p):
        X = np.zeros_like(s.V)
        for j in np.flatnonzero(s.W.any(0)): k = np.flatnonzero(s.W[:, j]); X[k] += s.W[k, j][:, None] * ((s.V[k] - G.p0[j]) @ (R[j] @ G.B[j].T).T + p[j])
        return X
    def pose(s, R, p, w):
        """each bone turned by its own vector w in the world; what hangs on it keeps its own turn and moves along"""
        R, p = R.copy(), p.copy(); R0, p0 = R.copy(), p.copy()
        for k, j in enumerate(s.J):
            a = par[j]
            if a in s.J: p[j] = p[a] + R[a] @ (R0[a].T @ (p0[j] - p0[a]))
            R[j] = Ro.from_rotvec(w[k]).as_matrix() @ R0[j]
        return R, p
    def jac(s, R, p, X):
        """dX/dw of every vertex: (n, 3, 3 bones), w in the world at the present pose"""
        D = np.zeros((len(X), 3, 3 * len(s.J))); one = [np.array([[0, 0, 0], [0, 0, -1], [0, 1, 0.]]), np.array([[0, 0, 1], [0, 0, 0], [-1, 0, 0.]]), np.array([[0, -1, 0], [1, 0, 0], [0, 0, 0.]])]
        for k, j in enumerate(s.J):
            kids = [i for i in s.J if i != j and par[i] == j]
            m = np.flatnonzero(s.W[:, j]); A = s.W[m, j][:, None] * ((s.V[m] - G.p0[j]) @ (R[j] @ G.B[j].T).T)
            for x in range(3): D[m, :, 3 * k + x] += A @ one[x].T
            for c in kids:                                 # the joint below and all that follows it is carried along
                d = p[c] - p[j]
                for i in s.und[c]: m = np.flatnonzero(s.W[:, i]); D[m, :, 3 * k:3 * k + 3] += s.W[m, i][:, None, None] * np.stack([o @ d for o in one], -1)[None]
        return D
def leg_caps(p):
    j = G.ix; return [(p[j[f'B_{o}_Calf']], p[j[f'B_{o}_Foot']], .052) for o in 'LR']
def capsule(Y, a, b, r): t = np.clip((Y - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); q = Y - a - t[:, None] * (b - a); d = np.linalg.norm(q, axis=1); return d - r, q / np.maximum(d, 1e-6)[:, None]
def solve(C, R, p, w0, want, mesh, caps, sink, target, keep=.15, floor=.004, gap=.011, its=14, stretch=(.35, 1.12), out=None, ring=0, ring_w=.07, roof=None, near=.12):
    """w0 start, want the turns to stay near (weight keep), sink (vertex weights, height it goes to)"""
    w = w0.copy(); n3 = 3 * len(C.J); mv, mf = mesh[:2]; op = mesh[2] if len(mesh) > 2 else np.zeros(len(mf), bool)
    for it in range(its):
        R1, p1 = C.pose(R, p, w); X = C.skin(R1, p1); D = C.jac(R1, p1, X); Y = (X[C.pi] * C.pb[..., None]).sum(1); rows, rhs = [], []
        def push(i, n, e, k):
            if len(i): rows.append(k * np.einsum('na,nab->nb', n, (D[C.pi[i]] * C.pb[i][..., None, None]).sum(1))); rhs.append(k * e)
        fn = np.cross(X[C.F[:, 1]] - X[C.F[:, 0]], X[C.F[:, 2]] - X[C.F[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; N = fn[C.pf]
        if len(mf):
            d, h = fast.nearest(Y, mv, mf, near); i = np.flatnonzero((h >= 0) & (d < gap) & ~op[np.maximum(h, 0)]); mn = np.cross(mv[mf[:, 1]] - mv[mf[:, 0]], mv[mf[:, 2]] - mv[mf[:, 0]]); mn /= np.linalg.norm(mn, axis=1)[:, None] + 1e-12
            if len(i): n = np.where((d[i] < -.010)[:, None], N[i] if out is None else out[None], mn[h[i]]); push(i, n, (gap - d[i]) * .8, 3.)
        for a, b, r in caps:
            d, n = capsule(Y, a, b, r); i = np.flatnonzero(d < 0)
            if len(i): n = np.where((d[i] < -.03)[:, None], N[i], n[i]); push(i, n, -d[i], 2.)
        fl = np.broadcast_to(np.asarray(floor, float), len(C.V)); fl = (fl[C.pi] * C.pb).sum(1); i = np.flatnonzero(Y[:, 2] < fl); push(i, np.tile([0, 0, 1.], (len(i), 1)), (fl - Y[:, 2])[i], 4.)
        if roof is not None: rf = (roof[C.pi] * C.pb).sum(1); i = np.flatnonzero(Y[:, 2] > rf); push(i, np.tile([0, 0, -1.], (len(i), 1)), np.minimum(Y[i, 2] - rf[i], .05), 1.2)
        E = X[C.e[:, 1]] - X[C.e[:, 0]]; l = np.linalg.norm(E, axis=1); t = np.clip(l, stretch[0] * C.l, stretch[1] * C.l); i = np.flatnonzero(np.abs(l - t) > 1e-5); u = E[i] / l[i][:, None]; rows.append(.9 * np.einsum('na,nab->nb', u, D[C.e[i, 1]] - D[C.e[i, 0]])); rhs.append(.9 * (t - l)[i])
        if sink is not None:
            i = np.flatnonzero(sink > 0); rows.append(sink[i][:, None] * D[i, 2]); rhs.append(sink[i] * np.clip(target[i] - X[i, 2], -.05, .05))
        if ring:                                           # neighbours turn alike: no chain is wrung out of the sheet
            k = len(C.J) // ring; S_ = np.zeros((n3, n3)); wr = np.zeros((len(C.J), 3))
            for c in range(k):
                for b in range(ring):
                    me, lo, hi = c * ring + b, ((c - 1) % k) * ring + b, ((c + 1) % k) * ring + b; wr[me] = w[me] - .5 * (w[lo] + w[hi])
                    for x in range(3): S_[3 * me + x, 3 * me + x] = 1; S_[3 * me + x, 3 * lo + x] -= .5; S_[3 * me + x, 3 * hi + x] -= .5
            rows.append(ring_w * S_); rhs.append(-ring_w * wr.ravel())
        kv = np.broadcast_to(np.asarray(keep, float), n3); rows.append(np.diag(kv)); rhs.append(kv * (want - w).ravel()); rows.append(np.eye(n3) * .10); rhs.append(np.zeros(n3)); A, b = np.vstack(rows), np.concatenate(rhs); q = np.linalg.solve(A.T @ A, A.T @ b).reshape(-1, 3); m = np.abs(q).max(); q *= min(1, .18 / max(m, 1e-9)); w = np.array([(Ro.from_rotvec(a) * Ro.from_rotvec(b)).as_rotvec() for a, b in zip(q, w)])
        if m < .002: break
    return w
def through(X, p):
    """mm the shoes stand out through the robe (the measure of gate.py)"""
    SH = np.flatnonzero(base == 'Shoe'); SK = G.F[fb == 'Skirt']; L = np.char.endswith(G.vp[SH].astype(str), 'L'); Y = X[SH]; k = len(Y); Q = Y * 0
    for s in 'LR': m = L == (s == 'L'); a, z = p[G.ix[f'B_{s}_Calf']], p[G.ix[f'B_{s}_Foot']]; t = np.clip((Y[m] - a) @ (z - a) / ((z - a) @ (z - a)), 0, 1); Q[m] = a + t[:, None] * (z - a)
    f = fast.pierce(np.vstack([Y, Q]), np.c_[np.arange(k), np.arange(k) + k], X, SK); return round(float(np.abs(fast.nearest(Y[f], X, SK, .25)[0]).max() * 1000)) if f.any() else 0
def frames(clip): return G.c[clip + '|R'], G.c[clip + '|p']
def _one(a): return a[0], TASK(*a)
def every(jobs):
    with multiprocessing.get_context('fork').Pool(8) as pool: return dict(pool.imap_unordered(_one, jobs))
FEET, CALM = (44., 44.), 40
def feet():
    """the ankles go slack on the ground: each foot rolls outwards about its shank, so the hem can lie low over it"""
    Rm, pm = frames('Death'); t = np.arange(len(Rm)) / 30; w = ss(.80, 1.25, t)
    for o, a, sg in zip('LR', FEET, (1, -1)):
        j, k = G.ix[f'B_{o}_Foot'], G.ix[f'B_{o}_Toe0']
        for f in range(len(Rm)):
            q = (Ro.from_rotvec([0, 0, np.radians(12) * sg * w[f]]) * Ro.from_rotvec([0, np.radians(a) * sg * w[f], 0])).as_matrix(); pm[f, k] = pm[f, j] + q @ (pm[f, k] - pm[f, j]); Rm[f, j], Rm[f, k] = q @ Rm[f, j], q @ Rm[f, k]
        X = G.mesh('Death', len(Rm) - 1); m = G.vp.astype(str) == 'Shoe.' + o; print('foot', o, 'lowest and highest mm at the end', (X[m][:, 2].min() * 1000).round(), (X[m][:, 2].max() * 1000).round(), 'toe', pm[-1, k].round(3).tolist())
TWIST = .5
SIDES = (2, 4, 2, 1, 1, 1, 1, 2, 4, 2)                      # the side and back chains stay near what the falling cloth did
def robe():
    global TASK
    Rm, pm = frames('Death'); n = len(Rm); t = np.arange(n) / 30; C = Chains('Skirt', ('Skirt',)); V = C.V; an = np.degrees(np.arctan2(V[:, 0], -(V[:, 1] + .037))); A = np.abs(an); front = np.clip((118 - A) / 25, 0, 1); hem = ss(.55, .10, V[:, 2]); FS = G.F[fb == 'Shoe']; fall = ss(.92, 1.32, t)
    sk = .9 * front * hem * np.where(A < 30, 1.5, 1) + .25 * (A > 128) * ss(.75, .3, V[:, 2]); goal = np.where(A < 118, .034, .007); low = .004 + .020 * np.clip((117 - A) / 5, 0, 1); top = np.where((A > 121) & (V[:, 2] < .70), .013, 9.); X_ = [G.mesh('Death', f) for f in range(n)]
    def task(f, w0, want, keep, its, gap=.011): return solve(C, Rm[f], pm[f], w0, want, (X_[f], FS), leg_caps(pm[f]), sk * fall[f] if fall[f] > 0 else None, goal, keep=keep * KV, its=its, ring=3, gap=gap, roof=top + 9 * (1 - fall[f]), floor=.004 + (low - .004) * fall[f])
    TASK = task; k0 = [G.N[j] for j in C.J]; KV = np.repeat([SIDES[int(x[5])] for x in k0], 3)
    def score(w): R1, p1 = C.pose(Rm[-1], pm[-1], w); X = C.skin(R1, p1); Z = X_[-1].copy(); Z[C.v] = X; m = (A < 100) & (V[:, 2] < .06); return float(X[m, 2].mean() * 1000 + 3 * through(Z, p1)), float(X[(A < 14) & (V[:, 2] < .06), 2].max() * 1000)
    st = []                                                # the last frame from several starts: how far the middle of the front is let down first
    for a in (0, .3, .6):
        for b in (0, .3):
            for c in (0, .25):
                w = np.zeros((len(C.J), 3))
                for i, sd in ((4, 1.), (5, 1.), (3, .4), (6, .4)): w[k0.index(f'Skirt{i}_3'), 0] = a * sd; w[k0.index(f'Skirt{i}_2'), 0] = b * sd
                for i, sg in ((1, 1), (2, 1), (3, .5), (6, -.5), (7, -1), (8, -1)): w[k0.index(f'Skirt{i}_2'), 2] = c * sg
                st.append(w)
    TASK = lambda i, w: task(n - 1, w, w * 0, .03, 80); r = every(list(enumerate(st))); q = {i: score(w) for i, w in r.items()}; best = min(q, key=lambda i: q[i][0]); print('last frame: mean front hem mm (+3 x shoe), middle:', [tuple(round(x) for x in q[i]) for i in sorted(q)], 'taken', best); end = r[best]
    Re, pe = C.pose(Rm[-1], pm[-1], end); pel = G.ix['B_Pelvis']; mix = ss(1.0, 1.36, t); TASK = task
    for ps in range(2):                                    # the resting shape, carried by the pelvis, is what the falling cloth goes over into; second time the calmer shape found at 1.33 s
        w = np.zeros((n, len(C.J), 3))
        for f in range(n):
            for k, j in enumerate(C.J): T = Rm[f, pel] @ (Rm[-1, pel].T @ Re[j]); w[f, k] = Ro.from_matrix(T @ Rm[f, j].T).as_rotvec() * mix[f]
        for sg, k, its in ((0, .25, 25), (1.6, .5, 14), (1.0, .8, 12)):
            s_ = gaussian_filter1d(w, sg, axis=0, mode='nearest') if sg else w.copy(); s_[:3] = 0; r = every([(f, s_[f], s_[f], k, its) for f in range(3, n)]); w = s_.copy(); [w.__setitem__(f, r[f]) for f in r]
        if ps == 0:
            q, _ = C.pose(Rm[CALM], pm[CALM], w[CALM]); a = np.array([Ro.from_matrix(Rm[-1, pel] @ Rm[CALM, pel].T @ q[j] @ Rm[-1, j].T).as_rotvec() for j in C.J]); a = every([(n - 1, a, a, .25, 60)])[n - 1]; Re, pe = C.pose(Rm[-1], pm[-1], a); print('calm shape: largest turn', round(float(np.degrees(np.abs(a).max()))), 'score', score(a))
    s_ = gaussian_filter1d(w, .7, axis=0, mode='nearest'); s_[:2] = 0
    def meas(f): R1, p1 = C.pose(Rm[f], pm[f], s_[f]); Z = X_[f].copy(); Z[C.v] = C.skin(R1, p1); return through(Z, p1)
    for k, gp in ((.6, .011), (.35, .014), (.2, .017), (.1, .020)):                                # where a shoe still stands out after the smoothing, that frame alone gives way
        o = [f for f in range(3, n) if meas(f) > 2]
        if o: r = every([(f, s_[f], s_[f], k, 25, gp) for f in o]); [s_.__setitem__(f, r[f]) for f in o]
    for f in range(n): Rm[f], pm[f] = C.pose(Rm[f], pm[f], s_[f])
    print('robe: largest turn', round(float(np.degrees(np.abs(s_).max()))), 'deg; shoe through the robe mm', [through(G.mesh('Death', f), pm[f]) for f in range(n)])
def elbow(s='L', f0=50):
    """the last two frames bend the elbow no further than frame f0: the sleeve over it stays within its stretch"""
    Rm, pm = frames('Death'); u, e = G.ix[f'B_{s}_UpperArm'], G.ix[f'B_{s}_Forearm']; k = [i for i in range(len(G.N)) if G.under(i, e)]
    for f in range(f0 + 1, len(Rm)): q = Rm[f, u] @ Rm[f0, u].T @ Rm[f0, e] @ Rm[f, e].T; o = pm[f, e].copy(); pm[f, k] = o + (pm[f, k] - o) @ q.T; Rm[f, k] = q @ Rm[f, k]
def border(f): u = np.unique(G.V.round(5), axis=0, return_inverse=True)[1].ravel()[f]; e = np.sort(np.concatenate([u[:, [0, 1]], u[:, [1, 2]], u[:, [2, 0]]]), 1); q, c = np.unique(e, axis=0, return_counts=True); return np.isin(u, np.unique(q[c == 1])).any(1)
def strings(pre, parts, mesh, gap, t0, low=.004, keep=.12):
    """hair or cord: its own turns only as far as needed to lie clear of the parts of `mesh` and the floor; smoothed, and frames that then fail give way once more"""
    global TASK
    Rm, pm = frames('Death'); n = len(Rm); C = Chains(pre, parts, .015); MF = G.F[np.isin(fb, mesh)]; o_ = border(MF) & (G.V[MF][:, :, 2].min(1) > .9); X_ = [G.mesh('Death', f) for f in range(n)]; own = C.W[:, C.J].sum(1)[C.pi].min(1) > .5; C.pi, C.pb, C.pf = C.pi[own], C.pb[own], C.pf[own]; z = np.zeros((len(C.J), 3))
    out = lambda f: -(Rm[f, G.ix['B_Spine']] @ G.B[G.ix['B_Spine']].T)[:, 1] * -1
    TASK = lambda f, w0, want, k, its: solve(C, Rm[f], pm[f], w0, want, (X_[f], MF, o_), [], None, None, keep=k, its=its, gap=gap, floor=low, stretch=(.2, 1.3), out=out(f) if pre == 'Hair' else None, near=.12 if pre == 'Hair' else .03)
    def deep(f, w): R1, p1 = C.pose(Rm[f], pm[f], w); X = C.skin(R1, p1); Y = (X[C.pi] * C.pb[..., None]).sum(1); d, h = fast.nearest(Y, X_[f], MF, .06 if pre == 'Hair' else .03); ok = (h >= 0) & ~o_[np.maximum(h, 0)]; return float(max(0, -(d[ok].min() if ok.any() else 0))) * 1000
    r = every([(f, z, z, keep, 30) for f in range(t0, n)]); w = np.zeros((n, len(C.J), 3)); [w.__setitem__(f, r[f]) for f in r]
    s_ = gaussian_filter1d(w, 1.3, axis=0, mode='nearest'); s_[:max(0, t0 - 3)] = 0
    for k in (.6, .3): o = [f for f in range(t0, n) if deep(f, s_[f]) > 2]; r = every([(f, s_[f], s_[f], k, 20) for f in o]) if o else {}; [s_.__setitem__(f, r[f]) for f in r]
    print(pre, 'before mm', [round(deep(f, z)) for f in range(t0, n, 3)], 'after', [round(deep(f, s_[f])) for f in range(t0, n, 3)], 'largest turn', round(float(np.degrees(np.abs(s_).max()))))
    for f in range(n): Rm[f], pm[f] = C.pose(Rm[f], pm[f], s_[f])
def lining(f):
    """share of the lining's points that stand outside the cloth"""
    X = G.mesh('Death', f); d, h = fast.nearest(X[base == 'SkirtIn'], X, G.F[fb == 'Skirt'], .05); return round(float(((d > .001) & (h >= 0)).mean() * 100), 1)
if __name__ == '__main__':
    feet(); elbow(); robe(); strings('Cord', ('CordL', 'CordR', 'SkullL', 'SkullR'), ('Skirt',), .004, 28); strings('Hair', ('Hair',), ('Cuirass', 'RimArm', 'RimNeck'), .008, 18, .010); print('lining outside the cloth, per cent', [lining(f) for f in (0, 10, 20, 28, 32, 36, 40, 46, 52)]); c = G.c; n = len(c['Death|R']); c['Dead|R'], c['Dead|p'] = np.repeat(c['Death|R'][-1:], len(c['Dead|R']), 0), np.repeat(c['Death|p'][-1:], len(c['Dead|p']), 0); o = P / 'work' / (sys.argv[1] if len(sys.argv) > 1 else 'clips.npz'); np.savez_compressed(o, **{k: v for k, v in c.items() if not k.startswith('Rest')}); print('wrote', o)
