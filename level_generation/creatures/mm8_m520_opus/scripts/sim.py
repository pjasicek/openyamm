"""Step 7: what hangs on the finished body motion: hide (8 chains), whisker locks, hair, discs. work/clips_body.npz -> work/tmp/sim_<clip>.npz; "sim.py merge" -> work/clips.npz. sim.py [clips]
Every chain is a damped double pendulum described by two angles a link in its parent's axes: outward (away from the body) and sideways. After the swing every drawn vertex of it is kept outside the outermost surface of the body behind it, frame by frame, by turning the links outwards; the angles are then evened out over time and checked again."""
import sys, os
from anim import *
from anim import _j
import skel
d = dict(np.load(P / os.environ.get('SRC', 'work/clips_body.npz'))); ALL = sorted({k.split('|')[0] for k in d if k.endswith('|R')} - {'Dead'}); LOOP = ('Standing', 'Walking', 'Running', 'Jog', 'Sprint'); TMP = P / 'work/tmp'; G = 9.8 / 1.4
ARMW = np.maximum(ARM['L'], ARM['R']); HD = r.W[:, ix['B_Head']]; LW_ = _j('B_L_Thigh', 'B_R_Thigh', 'B_L_Calf', 'B_R_Calf', 'B_L_Foot', 'B_R_Foot'); fsel = lambda parts, m: F[np.isin(BASE[F[:, 0]], parts) & m[F].all(1)]
LEGF = fsel(('Skin', 'Boot', 'BootCuff', 'Strap', 'Sole'), (ARMW < .3) & (r.V[:, 2] < 1.02)); TORF = fsel(('Skin',), (ARMW < .75) & (HD < .4) & (r.V[:, 2] > 1.)); FACE = fsel(('Skin',), (ARMW < .75) & (r.V[:, 2] > 1.))
class Chain:
    """name, parent, points of the modelled chain, way out of the body, faces it must clear, springs of the links, drag, gap, largest outward angle"""
    def __init__(s, n, par, X, rad, faces, om, drag, gap, big): s.n, s.par, s.X, s.f, s.om, s.drag, s.gap, s.big = n, ix[par], np.asarray(X, float), faces, om, drag, gap, big; s.N = len(X) - 1; s.J = [ix[f'{n}{k + 1}'] for k in range(s.N)]; s.L = np.linalg.norm(np.diff(s.X, axis=0), axis=1); s.e = unit(np.diff(s.X, axis=0)); rad = np.asarray(rad, float); s.rd = unit(rad - s.e * (s.e @ rad)[:, None]); s.tn = np.cross(s.e, s.rd); s.out = unit(rad); _sh = r.W[:, s.J].sum(1); s.v = np.nonzero(_sh > np.where(np.arange(len(r.V)) < _nv, .04, .55))[0]; s.w = r.W[s.v][:, s.J]; s.far = .14 if n.startswith('B_Loin') else .12 if 'Hair' in n else .05; s.lo = -.09 if 'Hair' in n else -.22 if 'Lock' in n else -1.35 if n.startswith('B_LoinB') else -.40; s.dl = s.w.argmax(1); s.jac = np.stack([s.w[:, k] * np.maximum((np.cross(s.tn[k], r.V[s.v] - s.X[k]) @ s.out), 0) + (s.w[:, k + 1:].sum(1) * s.L[k]) for k in range(s.N)], 1); s.lev = s.jac / np.maximum((s.jac ** 2).sum(1), .035 ** 2)[:, None]      # how far a point goes outwards for a radian of each link, and the least turn that lifts it
    def turn(s, k, th, ph): return Ro.from_rotvec(np.outer(ph, s.rd[k])).as_matrix() @ Ro.from_rotvec(np.outer(th, s.tn[k])).as_matrix()
_nv = len(r.V); _hf = F[BASE[F[:, 0]] == 'Hide']; _q = np.vstack([np.c_[_hf[:, [0, 1]], _hf[:, 1]], np.c_[_hf[:, [1, 2]], _hf[:, 2]], np.c_[_hf[:, [2, 0]], _hf[:, 0]], _hf]); _t = np.array([.5, .25, .25]) * np.ones((len(_q), 1)); _t[-len(_hf):] = 1 / 3      # the hide is coarse: points on its edges and in its triangles must clear the legs too, not only its corners
r.V = np.vstack([r.V, np.einsum('ij,ijk->ik', _t, r.V[_q])]); r.W = np.vstack([r.W, np.einsum('ij,ijk->ik', _t, r.W[_q])])
if hasattr(r, 'I4'): del r.I4
C_ = []
for n, par, X in skel.chains():
    X = np.asarray(X); 
    if n.startswith('B_Loin'): q = X.mean(0) * [1, 1, 0] - [0, -.012, 0]; C_.append(Chain(n, par, X, unit(q), LEGF, 16. if n[6:7] == 'B' else 70., 9., .008, 1.5 if n == 'B_LoinFM' else 1.1 if n[6:7] != 'B' else .85))
    elif n.startswith('B_Disc'): C_.append(Chain(n, par, X, [0, -1, 0], TORF, 14., 8., .004, .80))
    elif n.startswith('B_Lock'): C_.append(Chain(n, par, X, unit(np.array([np.sign(X[0, 0]) * .55, -.85, 0])), TORF, 26., 6., .005, 1.6))
    else: C_.append(Chain(n, par, X, unit(np.array([X[0, 0] * 3, 1., 0])), TORF, 40., 7., -.018, 1.10))
def swing(c, hang, M, loop):
    """angles (n, links, 2) of the free swing"""
    n = len(M); SUB = 10; dt = 1 / 30 / SUB; order = [*range(n - 1)] * 4 + [n - 1] if loop else [*range(n)]; X = np.vstack([hang[0], hang[0] + np.cumsum(c.e * c.L[:, None], 0) @ M[0].T]); V = np.zeros_like(X); out = np.zeros((n, c.N, 3)); K = c.om * np.ones(c.N)
    def step(h, Mu, X, V):
        A = np.zeros_like(X); A[1:, 2] = -G
        for k in range(c.N): want = X[k] + Mu @ c.e[k] * c.L[k]; A[k + 1] += K[k] * (want - X[k + 1])
        V = V + A * dt; V *= math.exp(-c.drag * dt); X1 = X + V * dt; X1[0] = h
        for _ in range(3):
            for k in range(c.N): q = X1[k + 1] - X1[k]; X1[k + 1] = X1[k] + q / np.linalg.norm(q) * c.L[k]
        return X1, np.clip((X1 - X) / dt, -4, 4)
    for _ in range(900): X, V = step(hang[0], M[0], X, V * .97)
    for i, f in enumerate(order):
        if i:
            f0 = order[i - 1]; f1 = f0 + 1 if loop else f; S0, S1 = Ro.from_matrix(M[f0]), Ro.from_matrix(M[f1]); dv = (S1 * S0.inv()).as_rotvec()
            for q in range(SUB): u = (q + 1) / SUB; X, V = step(hang[f0] * (1 - u) + hang[f1] * u, (Ro.from_rotvec(dv * u) * S0).as_matrix(), X, V)
        out[f] = unit(np.diff(X, axis=0)) @ M[f]
    if loop: out[-1] = out[0]
    a = np.zeros((n, c.N, 2))
    for k in range(c.N): v = out[:, k]; a[:, k, 0] = np.arctan2(v @ c.rd[k], v @ c.e[k]);  a[:, k, 0] = np.clip(a[:, k, 0], c.lo, c.big * .8); a[:, k, 1] = np.clip(np.arctan2(-(v @ c.tn[k]), np.hypot(v @ c.e[k], v @ c.rd[k])), -.6, .6)
    return a
def ev(a, s, loop): return gaussian_filter1d(np.concatenate([a[:-1], a[:-1], a]), s, axis=0)[len(a) - 1:2 * len(a) - 1] if loop else gaussian_filter1d(a, s, axis=0, mode='nearest')
def run(name, R, p, loop, start, back):
    for c in C_:
        if 'Hair' in c.n: c.big = .42 if loop or name == 'Fidget' else 1.35      # in the gaits the tips may rest in the shoulders; hair pinned outwards looks wind-blown
        if 'Disc' in c.n: c.big = .30 if name == 'Hit' else .80                # the discs stir on the chest, they do not fly
    for c in C_:
        if 'LoinB' in c.n: c.om, c.lo = (16., -1.35) if name in ('Attack', 'Death') else (60., -.40)      # soft where he kneels or falls, stiffer in the gaits: it would flap
        if c.n in ('B_LoinBL', 'B_LoinBR'): c.big = .30 if name == 'Attack' else .85      # the corners stay with the tongue
    n = len(R); t = np.arange(n) / 30; root = p[:, 0].copy(); boulder = p[:, JBO].copy(); rep = {}; trees = {}; REL = {}; REST = r.V
    for c in C_:
        M = R[:, c.par] @ BR[c.par].T; REL[c.n] = M; hang = np.einsum('nab,b->na', M, c.X[0] - Bp[c.par]) + p[:, c.par]; c.a = swing(c, hang, M, loop); c.a = ev(c.a, .9, loop)
        if name == 'Attack' and 'LoinB' in c.n:                # he drops faster than cloth falls: the heavy hide goes down with him, on to the calf, instead of standing up behind him
            for k in range(c.N): v = unit(np.array([0, 0, -1.]) * (.9, 1.6, 2.2, 2.2)[min(k, 3)] + M @ c.e[k]); v = np.einsum('nab,na->nb', M, v); q_ = np.stack([np.clip(np.arctan2(v @ c.rd[k], v @ c.e[k]), c.lo, c.big), np.clip(np.arctan2(-(v @ c.tn[k]), np.hypot(v @ c.e[k], v @ c.rd[k])), -.6, .6)], 1); c.a[:, k] += (q_ - c.a[:, k]) * (.8 * (1 - ss(.45, .70, t)))[:, None]
        c.free = c.a.copy()
    def pose():
        for c in C_:
            for k in range(c.N): R[:, c.J[k]] = REL[c.n] @ c.turn(k, c.a[:, k, 0], c.a[:, k, 1]) @ BR[c.J[k]]
        q = r.fk(R, root); q[:, JBO] = boulder; return q
    def edge():
        if start is not None:
            for c in C_: w = np.maximum(1 - ss(0, (.45 if name == 'Fidget' else .22) if 'Hair' in c.n else .18 if 'Lock' in c.n else .12, t), ss(t[-1] - .20, t[-1] - .01, t) if back else 0)[:, None, None]; c.a = c.a * (1 - w) + start[c.n] * w
    if name == 'Death':
        for c in C_: c.big = 1.6
    edge(); p = pose(); vs = sorted({int(i) for c in C_ for i in c.v}); at = {v: i for i, v in enumerate(vs)}; vs = np.array(vs)
    base = {id(f): Tree(REST, f) for f in (LEGF, TORF)}
    for c in C_:                                               # never asked to stand further off than modelled
        o = c.out; tt, i_, _ = base[id(c.f)].ray(REST[c.v] + o * .35, -o, .35 + .05); c.need = np.minimum(c.gap, np.where(i_ >= 0, tt - .35, 9)) * 1. if 0 else np.where(i_ >= 0, np.minimum(c.gap, .0 + (REST[c.v] + o * .35 - o * np.nan_to_num(tt)[:, None] - REST[c.v]) @ o * -1), c.gap); c.need = np.where(c.need < -.020, -9., c.need); c.id = np.array([at[int(v)] for v in c.v], int)
    X_ = r.skin(R, p)
    for f in range(n): trees[f] = {id(LEGF): Tree(X_[f], LEGF), id(TORF): Tree(X_[f], TORF)}
    GR = {id(f): [c for c in C_ if c.f is f] for f in (LEGF, TORF)}
    def clear(q, it):
        """turns the links outwards until all is outside; the floor turns them back"""
        act = [f for f in range(n) if not (start is not None and (f == 0 or back and f == n - 1))]; worst, wn = 0., ''
        for _ in range(it):
            Y = r.skin(R[act], q[act], vs); worst = 0.; wn = ''; nxt = []
            ML = {c.n: np.stack([(R[act][:, j_] @ BR[j_].T) @ c.out for j_ in c.J], 1)[:, c.dl] for c in C_}
            for a, f in enumerate(act):
                hot = False
                for g, cs in GR.items():
                    y = np.concatenate([Y[a, c.id] for c in cs]); m = np.concatenate([ML[c.n][a] for c in cs]); fa = np.concatenate([np.full(len(c.v), c.far) for c in cs]); tt, i_, _ = trees[f][g].ray(y + m * fa[:, None], -m, .18); k0 = 0
                    for c in cs:
                        sl = slice(k0, k0 + len(c.v)); k0 += len(c.v); pen = np.where(i_[sl] >= 0, c.far - np.nan_to_num(tt[sl], posinf=9.) + c.need, 0); pen = np.where(pen > 0, pen, 0) * (c.jac.max(1) > .035); fl = np.maximum(.003 - y[sl, 2], 0) * (c.w.sum(1) > .3)
                        if pen.max() < 1e-3 and fl.max() < 2e-3: continue
                        hot = True
                        if pen.max() > worst: worst, wn = float(pen.max()), f'{c.n} @{f}'
                        up = -np.sign((REL[c.n][f] @ c.out)[2])
                        for k in range(c.N): c.a[f, k, 0] = np.clip(c.a[f, k, 0] + min(.35, float((pen * c.lev[:, k]).max())) - (min(.2, float((fl * c.lev[:, k]).max())) * up if fl.max() > pen.max() else 0), -1.2 if fl.max() > pen.max() else c.lo, c.big)
                if hot: nxt.append(f)
            for c in C_:
                for k in range(c.N - 1, 0, -1): c.a[:, k - 1, 0] = np.maximum(c.a[:, k - 1, 0], c.a[:, k, 0] - .30)      # never folded upwards: the upper link follows
            q = pose(); act = nxt
            if not act: break
        return q, worst, wn
    for rd, s_ in enumerate((1.4, 1.0, .7, 0)):
        p, w, wn = clear(p, 14 if rd < 3 else 8)
        if s_:
            for c in C_:
                m = c.a[:, :, 0]; c.a[:, :, 0] = np.maximum(m, ev(m, 1.2, loop)) if rd < 2 else m; c.a = ev(c.a, s_, loop)
                if loop: c.a[-1] = c.a[0]
            edge(); p = pose()
    for c in C_:                                               # hair may sink a little into the shoulders, but it never twitches
        if 'Loin' not in c.n or loop: c.a = ev(c.a, 1.3 if 'Hair' in c.n else .8, loop)
    edge(); p = pose()
    if loop:
        for c in C_: c.a[-1] = c.a[0]
        p = pose()
    j = {c.n[2:]: (round(float(np.degrees(np.abs(np.diff(c.a[:, :, 0], axis=0)).max())), 1) if n > 1 else 0, round(float(np.degrees(c.a[:, :, 0].min()))), round(float(np.degrees(c.a[:, :, 0].max())))) for c in C_}; Y = r.skin(R, p, vs); print(name, n, 'frames; worst short of clear mm', round(1e3 * w, 1), wn, '; chains (fastest deg a frame, outward min, max):', j, '; lowest mm', round(1e3 * float(Y[..., 2].min()), 1), flush=True); return R, p, {c.n: c.a[0].copy() for c in C_}
if __name__ == '__main__':
    if sys.argv[1:] == ['merge']:
        CL = {}
        for c in ALL: q = np.load(TMP / f'sim_{c}.npz'); CL.update({k: q[k] for k in q.files if '|' in k})
        for k in ('R', 'p'): CL['Dead|' + k] = np.repeat(CL['Death|' + k][-1:], 2, 0)
        CL['Dead|s'] = np.array([0, 1 / 30]); CL['Dead|vis'] = np.zeros(2); np.savez(P / 'work/clips.npz', **CL); print('MERGED', sorted({k.split('|')[0] for k in CL})); sys.exit()
    for c in sys.argv[1:] or ALL:
        loop = c in LOOP; st = None
        if not loop: q = np.load(TMP / 'sim_Standing.npz'); st = {k[2:]: q[k] for k in q.files if k.startswith('X_')}
        R, p, a = run(c, d[c + '|R'].copy(), d[c + '|p'].copy(), loop, st, c != 'Death'); np.savez(TMP / f'sim_{c}.npz', **{c + '|R': R, c + '|p': p, **{f'{c}|{k}': d[f'{c}|{k}'] for k in ('s', 'v', 'vis') if f'{c}|{k}' in d}, **({f'X_{k}': v for k, v in a.items()} if c == 'Standing' else {})})
