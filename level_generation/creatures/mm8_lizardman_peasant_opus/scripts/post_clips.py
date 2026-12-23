"""post_clips.py: last repairs on the solved clips (work/before_chest/clips.npz, made by clips.py) -> work/clips.npz, work/mesh_clips.npz.
Death: the roll of each upper arm is shared by shoulder, twist joint and elbow (one joint carried 116 degrees and pinched the arm inside its rings); skirt and apron settle against the
real leg, trunk and floor meshes, solved backwards from the corpse, where the apron sinks onto the body. All meshes are baked again from the current rig.npz."""
exec(open(__file__.replace('post_clips.py', 'helpers.py')).read()); g = np.load(P / 'work/rig.npz'); c = dict(np.load(P / 'work/before_chest/clips.npz')); old = np.load(P / 'work/before_chest/mesh_clips.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; F, V, W, pos, par = g['f'], g['v'].astype(float), g['w'].astype(float), g['pos'], g['parent'].astype(int); PT = np.array([str(x) for x in g['parts']])[g['part']]; Z = np.array([0, 0, 1.]); Y = np.array([0, 1., 0])
def rot(a, deg): a = unit(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def retime(name, keys, n):
    """The same motion on another clock: keys = (new second, old second); poses between two frames are blended joint by joint."""
    A, q, t = c[name + '|R'].astype(float), c[name + '|p'].astype(float), c[name + '|t'].astype(float); T = np.arange(n) / 30; k = np.array(keys, float); h = np.diff(k[:, 0]); d = np.diff(k[:, 1]) / h; m = np.r_[d[0], [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d, d[1:])], d[-1]]      # monotone cubic, no jerk at the keys
    i = np.clip(np.searchsorted(k[:, 0], T, 'right') - 1, 0, len(h) - 1); u = np.clip((T - k[i, 0]) / h[i], 0, 1); s = (2 * u ** 3 - 3 * u ** 2 + 1) * k[i, 1] + (u ** 3 - 2 * u ** 2 + u) * h[i] * m[i] + (3 * u ** 2 - 2 * u ** 3) * k[i + 1, 1] + (u ** 3 - u ** 2) * h[i] * m[i + 1]; s = np.clip(s, 0, t[-1]) * 30; j = np.minimum(s.astype(int), len(A) - 2); w = s - j; Q = [[Matrix(x.tolist()).to_quaternion() for x in f_] for f_ in A]
    c[name + '|R'] = np.array([[np.array(Q[a][b].slerp(Q[a + 1][b], float(x)).to_matrix()) for b in range(A.shape[1])] for a, x in zip(j, w)]).astype(c[name + '|R'].dtype); c[name + '|p'] = (q[j] * (1 - w)[:, None, None] + q[j + 1] * w[:, None, None]).astype(c[name + '|p'].dtype); c[name + '|t'] = T.astype(c[name + '|t'].dtype); g_ = c[name + '|p'][:, ix['B_R_Hand']]; v = np.linalg.norm(np.diff(g_, axis=0), axis=1) * 30; print(name, 'retimed', n, 'frames; hand fastest', v.max().round(1), 'm/s at', round((v.argmax() + .5) / 30, 3))
def twist(M, a): q = Matrix(M.tolist()).to_quaternion(); return (math.degrees(2 * math.atan2(np.dot((q.x, q.y, q.z), a), q.w)) + 180) % 360 - 180
def bake(R, p, vs): return sum(W[vs, j][:, None] * ((V[vs] - pos[j]) @ R[j].T + p[j]) for j in range(len(N)) if W[vs, j].any())
# the villagers' native attack is their walk sprite, 14 x 8 / 128 = 0.875 s, and the blow counts at its end: the wind-up takes that long, the strike keeps its speed
retime('Attack', ((0, 0), (.42, .20), (.66, .245), (.80, .35), (43 / 30, 1.0)), 44)
def dodge(name, a0, a1):
    """The fins fold away from the striking arm: the smallest extra turn about the fin's root that frees it, spread over the neighbouring frames, none in the first and last pose."""
    R, p = c[name + '|R'].astype(float), c[name + '|p'].astype(float); hd = ix['B_Head']; fp = PT[F[:, 0]]; n = len(R); G = sorted(((a, b) for a in range(-70, 91, 10) for b in range(-80, 91, 10)), key=lambda x: abs(x[0]) + abs(x[1]))
    for s in 'LR':
        f1, f2 = ix[f'B_{s}_Fin1'], ix[f'B_{s}_Fin2']; k = 1 if s == 'L' else -1; m = np.isin(fp, [f'{x}.{s}' for x in ('Fin', 'FinSpine', 'FinRib')]) & (W[F][:, :, [f1, f2]].sum(2).min(1) > .6); fv, ft = np.unique(F[m], return_inverse=True); ft = ft.reshape(-1, 3); arm = [i for i, q in enumerate(N) if any(x in q for x in ('Arm', 'arm', 'Hand', 'Finger', 'Thumb'))]; ob = np.isin(fp, ['Skin', 'Tunic', 'Scarf']) | np.array([x.split('.')[0].split('_')[0] in ('Rings', 'Ruff', 'Claw', 'Bind') for x in fp]); ob &= V[F][..., 2].min(1) > .7; hand = ob & (W[F][:, :, arm].sum(2).min(1) > .5); D = np.zeros((n, 2)); before = after = 0
        def turned(f, a, b):
            Q = R[f, hd] @ rot(Z, -a * k) @ rot(np.array([1., 0, 0]), b) @ R[f, hd].T; r, q = R[f].copy(), p[f].copy(); r[f1] = Q @ R[f, f1]; r[f2] = Q @ R[f, f2]; q[f2] = p[f, f1] + Q @ (p[f, f2] - p[f, f1]); return r, q
        def hits(f, x):
            r, q = turned(f, *x); X = bake(r, q, fv); t = BVHTree.FromPolygons(X.tolist(), ft.tolist()); return len(t.overlap(TH[f])) * 6 + len(t.overlap(TO[f]))
        TH, TO = {}, {}
        for f in range(a0, a1):
            for d, m_ in ((TH, hand), (TO, ob & ~hand)): u, i = np.unique(F[m_], return_inverse=True); d[f] = BVHTree.FromPolygons(bake(R[f], p[f], u).tolist(), i.reshape(-1, 3).tolist())
            h0 = hits(f, (0, 0)); before += h0 > 0
            if h0: D[f] = min(G, key=lambda x: (min(hits(f, x), 60) + min(hits(f, (.82 * x[0], .82 * x[1])), 60)) * 3 + abs(x[0]) + abs(x[1])); print('   fin', s, 'frame', f, 'hits', h0, 'turn', D[f], 'left', hits(f, D[f]))
        E = D.copy(); w = np.exp(-(np.arange(-4, 5) / 1.8) ** 2)
        for f in range(n):                                 # the neighbours lean the same way, each frame keeps at least its own turn
            q = np.arange(max(0, f - 4), min(n, f + 5)); v = D[q] * w[q - f + 4][:, None]; E[f] = v[np.abs(v).max(1).argmax()]
        E[0] = E[-1] = 0; E[1:-1] = .25 * E[:-2] + .5 * E[1:-1] + .25 * E[2:]
        for f in range(a0, a1):                            # a frame that the smoothing pushed into the arm takes the nearest free angle
            if hits(f, E[f]): E[f] = min(((E[f][0] + a / 2, E[f][1] + b / 2) for a, b in G), key=lambda x: min(hits(f, x), 60) * 3 + abs(x[0] - E[f][0]) + abs(x[1] - E[f][1]))
            after += hits(f, E[f]) > 0
        for f in range(n): R[f], p[f] = turned(f, *E[f])
        print(name, 'fin', s, 'touching frames', before, '->', after, 'turn', np.abs(E).max(0).round(), 'fastest', np.abs(np.diff(E, axis=0)).max(0).round(), [int(hits(f, (0, 0))) for f in range(a0, a1)])
    c[name + '|R'], c[name + '|p'] = R.astype(c[name + '|R'].dtype), p.astype(c[name + '|p'].dtype)
dodge('Attack', 3, 41)
R, p = c['Death|R'].astype(float), c['Death|p'].astype(float); n = len(R)
for s in 'LR':
    cl, ua, ut = (ix[f'B_{s}_{x}'] for x in ('Clavicle', 'UpperArm', 'UpperArmTwist')); a = unit(pos[ix[f'B_{s}_Forearm']] - pos[ua]); tot = []
    for f in range(n):
        t1 = twist(R[f, cl].T @ R[f, ut], a); t2 = twist(R[f, ut].T @ R[f, ua], a); t = t1 + t2; tot.append(t); w = float(ss(20, 60, abs(t))); swing = R[f, ua] @ rot(a, -t); R[f, ut] = R[f, ut] if w == 0 else swing @ rot(a, t * (1 / 3 * w + (t1 / t if abs(t) > 1 else .2) * (1 - w))); R[f, ua] = swing @ rot(a, t * (1 - w / 3))
    print(s, 'roll of the upper arm', round(tot[0]), '->', round(tot[-1]))
SK = [q for q in N if q.startswith('Skirt')]; AP = ['Apron1', 'Apron2', 'Apron3']; J = SK + AP; AXI = {q: np.cross(-Z, unit((pos[ix[q]] - [0, .035, 0]) * [1, 1, 0])) for q in SK}; AXI.update({q: np.cross(-Z, -Y) for q in AP})
ang0 = np.array([[twist(R[f, par[ix[q]]].T @ R[f, ix[q]], unit(AXI[q])) for q in J] for f in range(n)]); err = max(np.abs(R[f, ix[q]] - R[f, par[ix[q]]] @ rot(AXI[q], ang0[f, k])).max() for f in range(n) for k, q in enumerate(J)); print('hinge fit', err.round(4), 'corpse', dict(zip(J, ang0[-1].round())))
def put(R, p, a):
    for q, x in zip(J, a): j, k = ix[q], par[ix[q]]; R[j] = R[k] @ rot(AXI[q], x); p[j] = p[k] + R[k] @ (pos[j] - pos[k])
CL = np.flatnonzero(np.isin(PT, ['Skirt', 'Apron'])); isA = PT[CL] == 'Apron'; back = np.full(len(V), -1); back[CL] = np.arange(len(CL)); FC = back[F[np.isin(PT[F[:, 0]], ['Skirt', 'Apron'])]]; FA = FC[isA[FC[:, 0]]]; FS = FC[~isA[FC[:, 0]]]
low = [i for i, q in enumerate(N) if any(x in q for x in ('Thigh', 'Calf', 'Foot', 'Toe'))]; fb = F[np.isin(PT[F[:, 0]], ['Skin'])]; fb = fb[(V[fb][..., 2].max(1) < .97) | (W[fb][:, :, low].sum(2).min(1) > .3)]; fv = np.unique(fb); bk = np.full(len(V), -1); bk[fv] = np.arange(len(fv)); fb = bk[fb]; hip = V[fv, 2] > .84; vis = np.arange(len(fb)); legs = fb[(~hip[fb]).all(1)]; print('cloth', len(CL), 'leg faces', len(fb), 'below the hidden seat', len(legs))
def frame(f):
    B = bake(R[f], p[f], fv); tr = BVHTree.FromPolygons(B.tolist(), fb.tolist()); lt = BVHTree.FromPolygons(B.tolist(), legs.tolist()); pe = R[f, ix['B_Pelvis']]
    def cost(a, nxt, wo, parts=False):
        r, q = R[f].copy(), p[f].copy(); put(r, q, a); X = bake(r, q, CL); pen = 0.; mx = 0.
        for i, x in enumerate(X):
            if V[CL[i], 2] > .90: continue
            h = tr.find_nearest(Vector(x), .06)
            if h[0] is not None: d = .005 - (Vector(x) - h[0]).dot(h[1]); d = max(0., d); pen += d; mx = max(mx, d)
        xt = BVHTree.FromPolygons(X.tolist(), FC.tolist()); cut = len(xt.overlap(lt)); at, st = BVHTree.FromPolygons(X.tolist(), FA.tolist()), BVHTree.FromPolygons(X.tolist(), FS.tolist()); rub = len([1 for i, _ in at.overlap(st) if V[CL[FA[i]], 2].max() < .93]); fl = np.maximum(0, .002 - X[:, 2]); hang = X[isA, 2].mean() + .5 * X[~isA, 2].mean()
        if parts: return cut, rub, round(mx * 1000), round(fl.max() * 1000)
        return 60 * mx + 1.2 * pen + .4 * cut * (cut > 0) + .3 * (cut > 0) + .10 * rub + 80 * fl.max() + 2.0 * fl.sum() + (14 * hang if wo == 0 else 0) + .012 * np.abs(a - nxt).sum() * (nxt is not None) + wo * np.abs(a - ang0[f]).sum() + .0004 * np.abs(a).sum()
    return cost
LIM = np.array([[-20, 100]] * len(SK) + [[-10, 100], [-95, 60], [-95, 60]], float); A = ang0.copy(); nxt = ang0[-1]; F0 = 12
for f in range(n - 1, F0, -1):
    cost = frame(f); wo = 0 if f == n - 1 else float(.02 * (1 - ss(F0, 24, f))) + 1e-9; best = None
    for start in ([ang0[f], np.r_[ang0[f][:len(SK)], 40, -30, -40], np.r_[ang0[f][:len(SK)], 60, -60, -30]] if f == n - 1 else [nxt, ang0[f]]):
        a = np.clip(start, LIM[:, 0], LIM[:, 1]); b = cost(a, nxt if f < n - 1 else a, wo)
        for st in ((24, 12, 6, 3, 1.5) if f == n - 1 else (10, 5, 2.5)):
            for _ in range(3):
                got = False
                for k in range(len(J)):
                    for e in (-1, 1):
                        t = a.copy(); t[k] = np.clip(t[k] + e * st, *LIM[k])
                        if J[k] == 'Apron1': t2 = t.copy(); t2[k + 1] = np.clip(t2[k + 1] - e * st, *LIM[k + 1]); tries = (t, t2)
                        elif J[k] == 'Apron2': t2 = t.copy(); t2[k + 1] = np.clip(t2[k + 1] - e * st, *LIM[k + 1]); tries = (t, t2)
                        else: tries = (t,)
                        for z in tries:
                            v = cost(z, nxt if f < n - 1 else z, wo)
                            if v < b - 1e-6: a, b, got = z, v, True
                if not got: break
        if best is None or b < best[0]: best = (b, a)
    A[f] = nxt = best[1]; print('death', f, 'cut before', cost(ang0[f], 0, 0, True), 'after', cost(A[f], 0, 0, True), dict(zip(J, A[f].round())), flush=True)
w = np.array([.25, .5, .25]); S = A.copy(); S[F0 - 2:n - 1] = sum(w[k] * A[np.clip(np.arange(F0 - 2, n - 1) + k - 1, 0, n - 1)] for k in range(3))
for f in range(n):
    if f > F0 - 3:
        cost = frame(f); use = S[f] if cost(S[f], S[f], 1e-9) <= cost(A[f], A[f], 1e-9) + .15 else A[f]; S[f] = use; put(R[f], p[f], use); print('final', f, 'cuts, apron on skirt, mm in the leg, mm under the floor', cost(use, 0, 0, True), 'turn', np.abs(S[f] - S[f - 1]).max().round())
for q in SK + AP + ['B_L_UpperArm', 'B_L_UpperArmTwist', 'B_R_UpperArm', 'B_R_UpperArmTwist']: assert np.isfinite(R[:, ix[q]]).all()
c['Death|R'], c['Death|p'] = R.astype(c['Death|R'].dtype), p.astype(c['Death|p'].dtype); c['Dead|R'] = np.repeat(c['Death|R'][-1:], 2, 0); c['Dead|p'] = np.repeat(c['Death|p'][-1:], 2, 0); np.savez_compressed(P / 'work/clips.npz', **c); M = {'f': F, 'col': old['col'], 'pal': old['pal']}; al = np.arange(len(V))
for k in old.files:
    if k not in M: M[k] = np.array([bake(r, q, al) for r, q in zip(c[k + '|R'].astype(float), c[k + '|p'].astype(float))], 'f4')
    if k in ('Standing', 'Run'): u = ~np.isin(PT, ['Skin']); print('bake check', k, 'mm', np.abs(M[k][:, u] - old[k][:, u]).max() * 1000)
np.savez(P / 'work/mesh_clips.npz', **M)
