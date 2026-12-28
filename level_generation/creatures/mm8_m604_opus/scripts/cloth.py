"""Step 8: mantle and loin cloth on the finished body motion. work/clips_body.npz -> work/clips.npz. cloth.py [clips]
Every chain of joints is a heavy strip: a damped pendulum of fixed length that lags a little behind the joint it hangs on; then, frame by frame, it is turned away from the body until the drawn vertices are clear, and every such push is given early and slowly (spread over the frames before and after), so nothing whips. Loops run on without a seam; one-shots begin and end in the standing cloth."""
import sys, os
from anim import *
import skel
d = dict(np.load(P / 'work/clips_body.npz')); ALL = [c for c in ('Standing', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death') if c + '|R' in d]; LOOP = ('Standing', 'Walk2', 'Jog', 'Sprint'); SPEED = {}
CH = {n: (par, np.asarray(q, float)) for n, par, q in skel.chains()}; HAIR = [n for n in CH if 'Hair' in n]; am = np.maximum(ARM['L'], ARM['R'])
LEGW = r.W[:, [i for i, x in enumerate(NM) if x[4:] in ('Thigh', 'Calf', 'KneeGuard')]].sum(1); fc = lambda *b: F[np.isin(BASE[F[:, 0]], b)]
BODY = {'Mantle': np.vstack([fc('Skin')[r.V[fc('Skin')].min(1)[:, 2] > 1.15], fc('Armlet')]), 'Loin': np.vstack([fc('Skin')[(r.V[fc('Skin')].max(1)[:, 2] < 1.35) & (am[fc('Skin')].max(1) < .3)], fc('Belt')])}
tile = lambda x, g: g(np.concatenate([x[:-1], x[:-1], x]))[len(x) - 1:2 * len(x) - 1]
class Net:
    def __init__(s, key, names, kind, out, stiff, w, ze, lag):
        s.key, s.names, s.kind, s.stiff, s.w, s.ze, s.lag = key, names, kind, stiff, w, ze, lag; s.par = [ix[CH[n][0]] for n in names]; s.X0 = np.stack([CH[n][1] for n in names]); s.C, s.N = s.X0.shape[:2]; s.J = np.array([[ix[f'{n}{k + 1}'] for k in range(s.N - 1)] for n in names]); s.L = np.linalg.norm(np.diff(s.X0, axis=1), axis=2); s.out = np.array([out(x) for x in s.X0])      # the way out of the body at rest
        s.v = np.nonzero((BASE == key) & (r.W[:, s.J.ravel()].sum(1) > .10))[0]; T = Tree(r.V, BODY[kind]); q = T.signed(r.V[s.v], .2); s.need = np.minimum(.006, q - .0005); s.need = np.maximum(s.need, -.004); s.A = np.stack([r.W[s.v][:, s.J[:, k]] for k in range(s.N - 1)], 2)
G_ = np.array([0, 0, -1.])
side = lambda x: unit(unit(np.array([x[1][0], x[1][1], .0]) + 1e-9) + [0, 0, .55])
MANT = [n for n in CH if 'Mantle' in n]
NETS = [Net('Mantle', MANT, 'Mantle', side, (.93, .72), 20., .95, .55), Net('LoinF', ['B_LoinFA', 'B_LoinFB'], 'Loin', lambda x: np.array([0, -1., 0]), (.45, .12, .06, .04), 9., .95, 1.), Net('LoinB', ['B_LoinBA', 'B_LoinBB'], 'Loin', lambda x: np.array([0, 1., 0]), (.45, .12, .06, .04), 9., .95, 1.)]
def swing(a, b):
    """least turn that takes direction a to b"""
    c = np.cross(a, b); l = np.linalg.norm(c, axis=-1, keepdims=True); an = np.arctan2(l, (a * b).sum(-1, keepdims=True)); return Ro.from_rotvec((c / np.maximum(l, 1e-9) * an).reshape(-1, 3)).as_matrix().reshape(a.shape + (3,))
SHARE = {'B_MantleB': ('L', .22), 'B_MantleC': ('L', 1.), 'B_MantleD': ('L', .10), 'B_MantleF': ('R', .10), 'B_MantleG': ('R', 1.), 'B_MantleH': ('R', .22)}
def ride(s, R, p, M, loop, name):
    """the mantle over the shoulder lies on the upper arm: its strips turn with the arm's swing against the chest, by a share; an arm that only hangs leaves them alone"""
    o = [M.copy(), M.copy()]; s.slack = np.zeros((len(R), s.C))      # slack: how far a neighbour strip goes limp when its arm leaves the side
    if s.kind != 'Mantle': return [M] * (s.N - 1)
    for c, nm in enumerate(s.names):
        if nm not in SHARE: continue
        q, k = SHARE[nm]; a, b = ix[f'B_{q}_UpperArm'], ix[f'B_{q}_Forearm']; r0 = unit(Bp[b] - Bp[a]); d_ = np.einsum('nba,nb->na', M[:, c], unit(p[:, b] - p[:, a])); w = ss(.05, .5, np.maximum(d_[:, 2] + .70, 0) + np.maximum(np.abs(d_[:, 1]) - .35, 0)); x = np.cross(r0[None], d_); l = np.linalg.norm(x, axis=1); an = np.arctan2(l, d_ @ r0); x = x / np.maximum(l, 1e-6)[:, None]
        s.slack[:, c] = (0 if k > .5 else 1) * w
        if k > .5:                                              # the strip on top lies along the arm
            tg = unit(p[:, b] - p[:, a]); up = np.maximum(tg[:, 2] - .05, 0)[:, None]; tg = unit(tg + up * (np.array([0, 0, -1.25]) + M[:, c] @ np.array([.30 if q == 'L' else -.30, .55, 0])))      # an arm raised over the shoulder leaves the mantle hanging behind it, away from head and jaw
            for i, z in enumerate((.80, .95)): e = M[:, c] @ unit(s.X0[c, i + 1] - s.X0[c, i]); z = (z * w)[:, None]; e2 = unit(e * (1 - z) + unit(tg + [0, 0, (.02, -.12)[i]]) * z); f_ = lambda y: gaussian_filter1d(y, 1.5 if name == 'Attack' else .8, axis=0, mode='nearest'); e2 = unit(tile(e2, f_) if loop else f_(e2)); o[i][:, c] = swing(e, e2) @ M[:, c]
            continue
        fw = ss(.10, .75, -d_[:, 1]) * w if nm in ('B_MantleB', 'B_MantleH') else 0 * w      # an arm that comes forward lifts the front of the mantle too: that strip lies over its inner side
        s.slack[:, c] *= 1 - fw
        for i, z in enumerate((.85, 1.) if k > .5 else (1., 1.)):
            rv = x * (np.radians(95) * np.tanh(an * k * z * w / np.radians(95)))[:, None]; rv = tile(rv, lambda y: gaussian_filter1d(y, 1., axis=0)) if loop else gaussian_filter1d(rv, 1., axis=0, mode='nearest'); o[i][:, c] = M[:, c] @ Ro.from_rotvec(rv).as_matrix()
        if nm in ('B_MantleB', 'B_MantleH'):
            tg = unit(p[:, b] - p[:, a]); inn = M[:, c] @ np.array([-1. if q == 'L' else 1., 0, 0])
            for i, z in enumerate((.75, .85)): e = o[i][:, c] @ unit(s.X0[c, i + 1] - s.X0[c, i]); z = (z * fw)[:, None]; e2 = unit(e * (1 - z) + unit(tg + .45 * inn + [0, 0, (.05, -.12)[i]]) * z); f_ = lambda y: gaussian_filter1d(y, 1.5 if name == 'Attack' else .8, axis=0, mode='nearest'); e2 = unit(tile(e2, f_) if loop else f_(e2)); o[i][:, c] = swing(e, e2) @ o[i][:, c]
    return o
def hang(s, R, p, loop, name, v):
    """directions of all links, world (n,C,K,3), by the pendulum"""
    n = len(R); SUB = 8; dt = 1 / 30 / SUB; wd = np.array([0, 1., 0]) * v; rep = 4 if loop else 1; M = np.stack([R[:, j] @ BR[j].T for j in s.par], 1); A0 = np.stack([p[:, j] + np.einsum('nab,b->na', M[:, c], s.X0[c, 0] - Bp[j]) for c, j in enumerate(s.par)], 1); X = np.zeros((n, s.C, s.N, 3)); X[:, :, 0] = A0; MK = ride(s, R, p, M, loop, name)
    seq = np.r_[np.tile(np.arange(n - 1), rep), n - 1] if loop else np.arange(n); fine = np.linspace(0, len(seq) - 1, (len(seq) - 1) * SUB + 1); k0 = np.minimum(fine.astype(int), len(seq) - 2); u = (fine - k0)[:, None, None]
    lying = ss(.45, .85, np.abs(R[seq][:, 0] @ BR[0].T @ np.array([0, 0, 1.]))[:, 2]) if name == 'Death' else np.ones(len(seq)); lying_f = lying if not loop else 1.; lying = lying[k0]
    a = A0[seq]; a = a[k0] * (1 - u) + a[k0 + 1] * u
    for k in range(s.N - 1):
        rest = np.stack([MK[k][:, c] @ (s.X0[c, k + 1] - s.X0[c, k]) / s.L[c, k] for c in range(s.C)], 1); st = s.stiff[k]; 
        if name == 'Death' and s.kind == 'Loin': st = max(st, .10)
        if s.kind == 'Mantle': st = np.array([[.90] if q in ('B_MantleC', 'B_MantleG') else [st] for q in s.names])[None] * (1 - np.array([.55, .75])[k] * s.slack[:, :, None]) * (1 if name != 'Death' else 1 - np.array([.70, .92])[k] * (1 - lying_f)[:, None, None])
        dr = unit(rest * st + G_ * (1 - st) + (wd * (.012 if s.kind == 'Loin' else .004))); g = dr[seq]; g = g[k0] * (1 - u) + g[k0 + 1] * u; tg = a + g * s.L[None, :, k, None]; x = tg[0].copy(); va = np.gradient(a, dt, axis=0); vel = va[0] * 0; o = np.zeros_like(a); L_ = s.L[:, k, None]; man = s.kind == 'Mantle'; w = s.w * np.sqrt(.16 / L_) if man else s.w * (1.25 if k == 0 else 1.) + 0 * L_; lam = 1 - .09 * L_ * w if man else s.lag * .85
        for i in range(len(fine)): acc = w * w * (tg[i] - x) - 2 * s.ze * w * (vel - va[i] * lam); vel = vel + acc * dt; x = x + vel * dt; e = x - a[i]; x = a[i] + e / np.linalg.norm(e, axis=1, keepdims=True) * s.L[:, k, None]; o[i] = x
        q = o[::SUB]; q = q[-n:] if loop else q; X[:, :, k + 1] = X[:, :, k] + unit(q - a[::SUB][-n:]) * s.L[None, :, k, None]; a = o if k < s.N - 2 else a
    D = unit(np.diff(X, axis=2))
    if s.kind == 'Mantle':                                      # what lies on the arm goes with it, only what hangs lags
        for c, nm in enumerate(s.names):
            if nm in ('B_MantleC', 'B_MantleG'):
                for k in range(s.N - 1): e = np.einsum('nab,b->na', MK[k][:, c], unit(s.X0[c, k + 1] - s.X0[c, k])); ly = (1 - lying_f)[:, None] if name == 'Death' else 0.; D[:, c, k] = unit(D[:, c, k] * ((.15, .30)[k] + .8 * ly) + e * (.85, .70)[k] * (1 - .9 * ly))
    if loop: D = unit(D - (D[-1:] - D[:1]) * np.linspace(-.5, .5, n)[:, None, None, None])
    return D, MK[-1]
def by_width(d0, w0, d1, w1):
    """turn of a link of a flat strip: along d1, its width as near to w1 as it can be. A strip that folds back on itself folds about its width; the shortest swing has no answer there and flipped the link by 180 degrees"""
    a = unit(w0 - d0 * (w0 @ d0)); b = unit(w1 - d1 * (w1 * d1).sum(-1, keepdims=True)); return np.stack([d1, b, np.cross(d1, b)], -1) @ np.stack([d0, a, np.cross(d0, a)], -1).T
TWIST = math.radians(18)
def steady(Q, D, loop):
    """the twist of a link about itself follows its aim by at most TWIST a frame: it is carried along with the motion where the aim jumps"""
    n = len(Q); C = swing(np.roll(D, 1, 0), D) @ np.roll(Q, 1, 0)      # the frame before, carried here; angle of the aim against it, about the link
    E = np.einsum('nba,nbc->nac', C, Q); u = np.einsum('nba,nb->na', C, D); an = np.arctan2(np.stack([E[:, 2, 1] - E[:, 1, 2], E[:, 0, 2] - E[:, 2, 0], E[:, 1, 0] - E[:, 0, 1]], -1)[:, None] @ u[..., None], (np.trace(E, axis1=1, axis2=2) - 1)[:, None, None]).ravel()
    if np.abs(an[0 if loop else 1:]).max() <= TWIST: return Q
    off = 0.; o = np.zeros(n)                                       # off: how far behind its aim the link still is
    for f in (list(range(n)) * 2 if loop else range(1, n)): off = (off - an[f] + math.pi) % (2 * math.pi) - math.pi; off -= np.clip(off, -TWIST, TWIST); o[f] = off
    return Ro.from_rotvec(D * o[:, None]).as_matrix() @ Q
def pose(s, D, M, R, p):
    n = len(R)
    for c in range(s.C):
        rest = np.stack([s.X0[c, k + 1] - s.X0[c, k] for k in range(s.N - 1)]); rest /= np.linalg.norm(rest, axis=1)[:, None]; prev = M[:, c]
        w0 = unit(s.X0[1, 0] - s.X0[0, 0]) if s.key == 'LoinF' else None
        for k in range(s.N - 1):
            if w0 is None: prev = steady(swing(np.einsum('nab,b->na', prev, rest[k]), D[:, c, k]) @ prev, D[:, c, k], getattr(s, 'loop', False))
            else: prev = steady(by_width(rest[k], w0, D[:, c, k], np.einsum('nab,b->na', prev, w0)), D[:, c, k], getattr(s, 'loop', False))
            R[:, s.J[c, k]] = prev @ BR[s.J[c, k]]
    for c in range(s.C):
        for k in range(s.N - 1): j = s.J[c, k]; q = r.par[j]; p[:, j] = p[:, q] + np.einsum('nab,b->na', R[:, q], loc[j])
    return R, p
DROP = dict(Death=.004, Jog=.004, Sprint=.004)      # clips whose front strip really falls on the body, with its distance from it
def drop(s, X, R, p, M, loop, name, D0, gap, v):
    """the strip as a small piece of cloth: two rows of points with length, width and shear, gravity, and the moving body as the thing it falls on. -> directions of its links (n,C,K,3)"""
    n = len(R); SUB = 12; dt = 1 / 30 / SUB; f_ = BODY[s.kind]; A0 = np.stack([p[:, j] + np.einsum('nab,b->na', M[:, c], s.X0[c, 0] - Bp[j]) for c, j in enumerate(s.par)], 1); K = s.N; seq = np.r_[np.tile(np.arange(n - 1), 3), n - 1] if loop else np.arange(n); x = np.zeros((2, K, 3)); x[:, 0] = A0[0]
    for k in range(K - 1): x[:, k + 1] = x[:, k] + D0[0, :, k] * s.L[:, k, None]
    r0 = [(a, b) for k in range(1, K) for a, b in (((0, k), (1, k)), ((0, k - 1), (1, k)), ((1, k - 1), (0, k)))]; l0 = [np.linalg.norm(s.X0[a] - s.X0[b]) for a, b in r0]; vel = np.zeros_like(x); O = np.zeros((len(seq), 2, K, 3)); O[0] = x
    q_ = np.array([(c, k, u, w) for k in range(K - 1) for u in (.33, .67, 1.) for c, w in ((0, 0.), (0, .5), (1, 0.))]); ci, ki, u_, w_ = q_[:, 0].astype(int), q_[:, 1].astype(int), q_[:, 2], q_[:, 3]; wd = np.array([0, 1., 0]) * v
    B = [(ci, ki, (1 - u_) * (1 - w_)), (ci, ki + 1, u_ * (1 - w_)), (1 - ci, ki, (1 - u_) * w_), (1 - ci, ki + 1, u_ * w_)]; bb = sum(b[2] ** 2 for b in B)
    for i in range(1, len(seq)):
        a, b = seq[i - 1], seq[i]; a = 0 if loop and a == n - 1 else a
        for h in range(1, SUB + 1):
            t = h / SUB; T = Tree(X[a] * (1 - t) + X[b] * t, f_); hv = (X[b] - X[a]) * 30; x0 = x.copy(); vel += (G_ * (9.81 if name != 'Sprint' else 24.) + (wd - vel) * (2.2 if name != 'Sprint' else 6.)) * dt; x = x + vel * dt; an = A0[a] * (1 - t) + A0[b] * t; Mt = mix(M[a], M[b], np.full(2, t)); d1 = np.einsum('cab,cb->ca', Mt, unit(s.X0[:, 1] - s.X0[:, 0])); fr = np.zeros_like(x)
            for it in range(6):
                x[:, 0] = an; e = x[:, 1] - an; e = unit(e) ; x[:, 1] = an + unit(e + .06 * d1) * s.L[:, 0, None]
                for k in range(1, K - 1):
                    e = x[:, k + 1] - x[:, k]; l = np.linalg.norm(e, axis=1, keepdims=True); g = e / l * (l - s.L[:, k, None]); w = 0. if k == 0 else .5; x[:, k] += g * w; x[:, k + 1] -= g * (1 - w)
                for (a_, b_), l_ in zip(r0, l0):
                    e = x[b_] - x[a_]; l = np.linalg.norm(e); g = e / l * (l - l_) * (.35 if a_[1] == b_[1] else .2); wa = 0. if a_[1] == 0 else .5; x[a_] += g * wa; x[b_] -= g * (1 - wa)
                for k in range(1, K - 1): m = (x[:, k - 1] + x[:, k + 1]) / 2 - x[:, k]; x[:, k] += m * .04
                Y = sum(x[c_, k_] * z[:, None] for c_, k_, z in B); dd, j, q, _, nn = T.near(Y, .12); so = ((Y - q) * nn).sum(1); so = np.where(so < 0, -dd, dd); ps = np.where(j >= 0, np.maximum(gap - so, 0), 0) ; away = np.where((so < 0)[:, None] | (dd < 1e-5)[:, None], nn, unit(Y - q)); mv = away * ps[:, None]
                if name == 'Death': mv[:, 2] += np.maximum(.006 - Y[:, 2] - mv[:, 2], 0)
                num, den = np.zeros_like(x), np.zeros(x.shape[:2])
                for c_, k_, z in B: np.add.at(num, (c_, k_), mv * (z / bb)[:, None]); np.add.at(den, (c_, k_), z * (np.abs(mv).sum(1) > 1e-7))
                x += num / np.maximum(den, 1.)[..., None] * (den > 0)[..., None]; np.add.at(fr, (B[1][0], B[1][1]), (np.abs(mv).sum(1) > 1e-7)[:, None] * 1.)
            x[:, 0] = an; vel = (x - x0) / dt; sp = np.linalg.norm(vel, axis=-1, keepdims=True); vel *= np.minimum(1, 5. / np.maximum(sp, 1e-6)); vel *= np.where(fr > 0, .90, 1.)
        O[i] = x
    O = O[-n:] if loop else O; D = unit(np.diff(O, axis=2)); D = unit(D - (D[-1:] - D[:1]) * np.linspace(-.5, .5, n)[:, None, None, None]) if loop else D; g = lambda y: gaussian_filter1d(y, .6, axis=0, mode='nearest'); return unit(tile(D, g) if loop else g(D))
def spread(x, k, loop):
    f = lambda y: gaussian_filter1d(maximum_filter1d(y, 2 * k + 1, axis=0, mode='nearest'), k * .75, axis=0, mode='nearest'); return tile(x, f) if loop else f(x)
def turn_out(D, H, a):
    """every link of a strip raised by the angle a (n,C,K) towards the way out H (n,C,3)"""
    H = H[:, :, None]; ax = np.cross(D, H); l = np.linalg.norm(ax, axis=-1, keepdims=True); room = np.arctan2(l[..., 0], (D * H).sum(-1)); a = np.minimum(a, np.maximum(room - .05, 0)); return (Ro.from_rotvec((ax / np.maximum(l, 1e-6) * a[..., None]).reshape(-1, 3)).as_matrix().reshape(D.shape + (3,)) @ D[..., None])[..., 0]
HARD = {'Mantle': np.vstack([BODY['Mantle'], fc('Head')]), 'Loin': np.vstack([BODY['Loin'], fc('AnkleRing')])}
def clear(s, D, M, R, p, X, name, loop, keep, rounds=4, its=10):
    """last pass: drawn points that are still inside the body carry their joints out by the shortest way, in any direction; what a frame needs is given to its neighbours in part, so nothing jumps"""
    n = len(R); T = [Tree(X[f], HARD[s.kind]) for f in range(n)]; T0 = Tree(r.V, HARD[s.kind]); need = np.clip(T0.signed(r.V[s.v], .2) - .0005, -.004, .004); wA = s.A * (s.A > .12); base = D.copy(); tot = np.zeros_like(D); g = lambda y, k: gaussian_filter1d(y, k, axis=0, mode='nearest')
    for q in range(rounds):
        for it in range(its):
            R, p = pose(s, D, M, R, p); num = np.zeros((n, s.C, s.N - 1, 3)); deep = np.zeros(n)
            for f in range(n):
                Y = r.skin(R[f:f + 1], p[f:f + 1], s.v)[0]; dd, i, qn, _, nn = T[f].near(Y, .07); so = ((Y - qn) * nn).sum(1); so = np.where(i < 0, 9, np.where(so < 0, -dd, dd)); a = np.maximum(need - so, 0); mv = np.where((so < 0)[:, None], unit(qn - Y + 1e-9), nn) * a[:, None]
                if name == 'Death': mv[:, 2] += np.maximum(.003 - Y[:, 2] - mv[:, 2], 0)
                deep[f] = a.max(); on = np.abs(mv).sum(1) > 1e-6
                if on.any(): w = wA[on]; m = mv[on]; big = np.linalg.norm(m, axis=1)[:, None, None]; num[f] = np.einsum('vck,va->cka', w * big, m) / np.maximum((w * big).sum(0), 1e-5)[..., None] * np.minimum(1, (w.max(0) / .35))[..., None]
            if deep.max() < .002: break
            nd = np.cumsum(D * s.L[None, :, :, None], axis=2) + num * 1.1; prev = np.concatenate([np.zeros_like(nd[:, :, :1]), nd[:, :, :-1]], 2); D = unit(nd - prev)
        tot = D - base; sm = tile(tot, lambda y: g(y, .9)) if loop else g(tot, .9); D = unit(base + .35 * tot + .65 * sm)
        if keep is not None: D = unit(D * (1 - keep ** 2) + base * keep ** 2)
        if deep.max() < .002: break
    return D
CALM = dict(Jog=24, Sprint=26, Attack=26, Hit=26, Death=30)
def calm_links(s, D, M, name, loop, fixed, more=1.):
    """no link turns faster than CALM degrees a frame against the joint its strip hangs on: where it does, the frames before and after take over a part"""
    lim = CALM.get(name, 0) * more
    if not lim: return D
    L_ = np.einsum('ncba,nckb->ncka', M, D); a0 = 0
    for it in range(400):
        an = np.degrees(np.arccos(np.clip((L_[1:] * L_[:-1]).sum(-1), -1, 1))); a0 = a0 or an.max()
        if an.max() <= lim: break
        w = np.zeros(L_.shape[:3]); hot = np.clip((an - lim * .9) / lim, 0, 1); w[1:] = np.maximum(w[1:], hot); w[:-1] = np.maximum(w[:-1], hot); w = gaussian_filter1d(w, .8, axis=0, mode='wrap' if loop else 'nearest'); w = np.clip(w * 1.5, 0, .6)[..., None]; w = w * (1 - fixed) if fixed is not None else w
        if loop: q = L_[:-1]; av = (np.roll(q, 1, 0) + np.roll(q, -1, 0)) / 2; q = unit(q * (1 - w[:-1]) + av * w[:-1] + 1e-9); L_ = np.concatenate([q, q[:1]])
        else: av = L_.copy(); av[1:-1] = (L_[2:] + L_[:-2]) / 2; L_ = unit(L_ * (1 - w) + av * w + 1e-9)
    print(f'    {name} {s.key}: fastest link against its parent {a0:.0f} -> {an.max():.0f} deg a frame'); return np.einsum('ncab,nckb->ncka', M, L_)
def way_out(s, H, M, p, name, loop):
    """a thigh raised to the level lifts the front strip upwards too, not only forwards"""
    if s.key != 'LoinF' or name == 'Death': return H
    e = np.max([(unit(p[:, ix[f'B_{q}_Calf']] - p[:, ix[f'B_{q}_Thigh']])[:, None] * H).sum(-1) for q in 'LR'], 0); g = lambda y: gaussian_filter1d(y, 1., axis=0, mode='nearest'); e = tile(e, g) if loop else g(e); up = np.einsum('ncab,b->nca', M, np.array([0, 0, 1.])); return unit(H + up * .9 * ss(.55, .90, e)[..., None])
def hair(R, p, name, loop, keep):
    """the free ends of the locks: heavy threads from the point where they leave the skull. They fall towards the ground, lag a little, never go into head or neck and never rise more than LIFT away from them"""
    n = len(R); H = ix['B_Head']; T = Tree(r.V, fc('Head')); LIFT = 38.; st = {}; SUB = 6; dt = 1 / 30 / SUB; Q = np.einsum('nab,cb->nac', R[:, H], BR[H]); seq = np.r_[np.tile(np.arange(n - 1), 3), n - 1] if loop else np.arange(n)
    for nm in HAIR:
        a, b = CH[nm][1]; j = ix[nm + '1']; e0 = unit(b - a); o0 = np.array([0, 1., 0]) if nm.endswith('HairB') else np.array([1. if nm.endswith('L') else -1., .15, 0]); o0 = unit(o0 - e0 * (o0 @ e0)); s0 = np.cross(e0, o0); v = r.V[r.W[:, j] > .3]; inn = 0
        for g in range(2, 46, 2):                               # how far it can fall against head and neck
            c = Ro.from_rotvec(-np.cross(e0, o0) * math.radians(g)).apply(v - a) + a; dd, _, qn, _, nn = T.near(c, .1); so = np.where(((c - qn) * nn).sum(1) < 0, -dd, dd)
            if np.median(np.sort(so)[:max(3, len(so) // 6)]) < .002: break
            inn = g
        def lim(d):                                              # d in head space: angle outwards, angle sideways
            ou = math.degrees(math.atan2(d @ o0, max(d @ e0, .05))); sw = math.degrees(math.atan2(d @ s0, max(d @ e0, .05))); ou, sw = math.radians(min(max(ou, -inn), LIFT)), math.radians(14 * math.tanh(sw / 14)); return unit(e0 + o0 * math.tan(ou) + s0 * math.tan(sw))
        A = p[:, H] + np.einsum('nab,b->na', Q, a - Bp[H]); L = .09; w = math.sqrt(9.81 / L) * 1.25; d0 = Q[0] @ (np.load(P / 'work/tmp/cloth_Standing.npz')[nm] if not loop else lim(Q[0].T @ (G_ + 0))); x = A[0] + d0 * L; vel = np.zeros(3); out = []
        va = np.gradient(A[seq], 1 / 30, axis=0)
        for i, f in enumerate(seq):
            if i:
                g = seq[i - 1]
                for h in range(1, SUB + 1): t = h / SUB; aa = A[g] * (1 - t) + A[f] * t if not (loop and g == n - 1) else A[f]; tg = aa + unit(G_ * .75 + (Q[f] @ e0) * .25) * L; vel += (w * w * (tg - x) - 1.5 * w * (vel - va[i] * .8)) * dt; x = x + vel * dt; d_ = lim(Q[f].T @ unit(x - aa)); x = aa + Q[f] @ d_ * L
            else: d_ = lim(Q[f].T @ unit(x - A[f]))
            out.append(d_)
        D = np.array(out[-n:]); f_ = lambda y: gaussian_filter1d(y, .8, axis=0, mode='nearest'); D = unit(tile(D, f_) if loop else f_(D))
        if loop: D = unit(D - (D[-1:] - D[:1]) * np.linspace(-.5, .5, n)[:, None])
        else: k = keep[:, None]; D = unit(D * (1 - k) + np.load(P / 'work/tmp/cloth_Standing.npz')[nm][None] * k)
        if name == 'Death':
            for it in range(60):
                W_ = A + np.einsum('nab,nb->na', Q, D) * .125; lo_ = np.maximum(.006 - W_[:, 2], 0); lo_ = gaussian_filter1d(lo_, .7, mode='nearest') if it < 40 else lo_
                if lo_.max() < .001: break
                D = unit(D + np.einsum('nba,b->na', Q, np.array([0, 0, 1.])) * (lo_ / .125)[:, None])
        st[nm] = D[0]; R[:, j] = Q @ swing(np.broadcast_to(e0, D.shape), D) @ BR[j]; p[:, j] = A; an = np.degrees(np.arctan2(D @ o0, D @ e0)); print(f'{name} {nm}: may fall in {inn} deg; stands off {an.min():.0f} to {an.max():.0f} deg, fastest {np.degrees(np.arccos(np.clip((D[1:] * D[:-1]).sum(1), -1, 1))).max():.0f} deg a frame')
    return st
def ground(s, D, M, R, p):
    """nothing lies under the floor: links that carry points below it are raised, by themselves and against no other rule"""
    for it in range(40):
        R, p = pose(s, D, M, R, p); z = r.skin(R, p, s.v)[..., 2]; lk = np.maximum(.003 - z, 0)
        if lk.max() < .002: break
        up = np.zeros(D.shape[:3])
        for c in range(s.C):
            for k in range(s.N - 1): w = s.A[:, c, k:].sum(1); up[:, c, k] = (lk * np.minimum(w / .5, 1)).max(1)
        up = gaussian_filter1d(maximum_filter1d(up, 3, axis=0, mode='nearest'), .7, axis=0, mode='nearest') if it < 25 else up; D = unit(D + np.array([0, 0, 1.]) * (np.minimum(up, .03) / s.L[None] * .8)[..., None])
    print(f'    {s.key}: under the floor {1e3 * lk.max():.0f} mm after {it} rounds'); return D
def run(name):
    R, p = d[name + '|R'].copy(), d[name + '|p'].copy(); n = len(R); loop = name in LOOP; t = np.arange(n) / 30; X = r.skin(R, p); v = float(d[name + '|v'][0]) if name + '|v' in d else 0.; log = []
    for s in NETS:
        s.loop = loop
        D, M = hang(s, R, p, loop, name, v); H = way_out(s, np.einsum('ncab,cb->nca', M, s.out), M, p, name, loop); T = [Tree(X[f], BODY[s.kind]) for f in range(n)]; push = np.zeros((n, s.C, s.N - 1)); keep = None; D0 = None
        if not loop:
            q = np.load(P / 'work/tmp/cloth_Standing.npz')[s.key]; w = np.maximum(1 - ss(0, .16, t), ss(t[-1] - .22, t[-1] - .02, t) if name != 'Death' else 0); keep = w[:, None, None, None]; D = unit(D * (1 - keep) + q[None] * keep)
        real = s.key == 'LoinF' and name in DROP
        if real:
            D = drop(s, X, R, p, M, loop, name, D, DROP[name], v)
            if keep is not None: D = unit(D * (1 - keep) + np.load(P / 'work/tmp/cloth_Standing.npz')[s.key][None] * keep)
        low_ = ss(.55, .85, -H[:, :, 2])[:, :, None] if name == 'Death' else 0.; base = D; k_ = dict(Jog=2 if s.kind == 'Mantle' else 1, Sprint=2 if s.kind == 'Mantle' else 1).get(name, 3); best = (9e9,); wh = ''
        for it in range(1 if real and name == 'Death' else 16):
            D = turn_out(base, H, push); R, p = pose(s, D, M, R, p); bad = np.zeros((n, s.C, s.N - 1)); wst = 0.
            at_ = (0,); tot = 0.
            for f in range(n):
                Y = r.skin(R[f:f + 1], p[f:f + 1], s.v)[0]; dd, i, qn, _, nn = T[f].near(Y, .12); so = ((Y - qn) * nn).sum(1); so = np.where(i < 0, 9, np.where(so < 0, -dd, dd)); a = np.maximum(s.need - so, 0)
                if name == 'Death': a = np.maximum(a, np.maximum(.004 - Y[:, 2], 0))
                if s.kind == 'Loin':                          # a thigh that has come right through
                    h = H[f, 0]; tt, j, _ = T[f].ray(Y, h, .16); hit = np.isfinite(tt) & ((T[f].fn[np.maximum(j, 0)] @ h) > .15); a = np.where(hit, np.maximum(a, np.nan_to_num(tt) + s.need), a)
                at_ = max(at_, (round(1e3 * float(a.max()), 1), f, s.names[int(s.A[a.argmax()].sum(1).argmax())], r.V[s.v[a.argmax()]].round(2).tolist())) if a.max() > 0 else at_; tot += float(a.sum()); wst = max(wst, a.max()); dep_ = np.linalg.norm(Y[:, None] - np.stack([p[f, s.J[:, k]] for k in range(s.N - 1)], 1)[None].mean(1), axis=2) if 0 else None
                for k in range(s.N - 1):
                    arm_ = np.linalg.norm(Y[:, None] - p[f, s.J[:, k]][None], axis=2); q = np.where(s.A[:, :, k:].sum(2) > .15, a[:, None] / np.maximum(arm_, .05), 0) * (1.0 if k == 0 else .55 if s.kind == 'Mantle' else .5); bad[f, :, k] = q.max(0)
            if tot < best[0]: best = (tot, push.copy(), it, wst); wh = at_
            if wst < .0015: break
            if s.kind == 'Mantle': bad = np.maximum(bad, .45 * np.maximum(np.roll(bad, 1, 1), np.roll(bad, -1, 1)))
            else: bad = np.maximum(bad, .6 * bad[:, ::-1])
            bad = np.minimum(bad, .35) * (1 - low_); lim = (np.array([1.55, 1.45, 1.2, .9]) if s.key == 'LoinF' else np.array([1.2] + [.9] * (s.N - 2))) if s.kind == 'Loin' else np.array([[.10, .35] if q in ('B_MantleC', 'B_MantleG') else [.7, .6] for q in s.names])[None] * (1 - .45 * s.slack[:, :, None]); push = np.minimum(push + spread(bad, k_, loop) * .8, lim)
        push = best[1]; g = lambda x: gaussian_filter1d(x, 1., axis=0, mode='nearest'); push = tile(push, g) if loop else g(push)
        if keep is not None and name != 'Death': push = push * (1 - keep[..., 0])
        D = turn_out(base, H, push)
        if name == 'Death' and s.key == 'LoinB':               # once on the floor it stays where it fell
            q = ss(.70, .80, t)[:, None, None, None]; D = unit(D * (1 - q) + D[22:23] * q)
        if name == 'Death' and s.key == 'LoinF' and not real:               # thrown up against the thighs it slides down between them with the falling legs, it does not whip over the belly
            f0, f1 = 17, 35; Mp = M[:, 0]; lc = np.einsum('nba,nckb->ncka', Mp, D); u = ss(f0, f1, np.arange(n))[:, None, None, None]; mid = unit(lc[f0:f0 + 1] * (1 - u) + lc[-1:] * u); w_ = (np.arange(n) >= f0)[:, None, None, None]; D = np.where(w_, np.einsum('nab,nckb->ncka', Mp, mid), D)
        if name == 'Death':
            fl = np.full((n, s.C, s.N - 1), .006)              # height each link must keep: the drawn cloth hangs below its joints
            for it in range(10):
                R, p = pose(s, D, M, R, p)
                root = np.stack([p[:, j] + np.einsum('nab,b->na', R[:, j] @ BR[j].T, s.X0[c, 0] - Bp[j]) for c, j in enumerate(s.par)], 1); z = root[..., 2].copy()
                for k in range(s.N - 1):
                    L = s.L[None, :, k]; dz = np.maximum(D[:, :, k, 2], (fl[:, :, k] - z) / L); dz = np.clip(dz, -1, .999); h_ = D[:, :, k, :2]; q = np.linalg.norm(h_, axis=-1, keepdims=True); h_ = np.where(q > .05, h_ / np.maximum(q, 1e-6), unit(H[..., :2] + 1e-6)); D[:, :, k] = np.concatenate([h_ * np.sqrt(1 - dz ** 2)[..., None], dz[..., None]], -1); z = z + dz * L
                R, p = pose(s, D, M, R, p); lk = np.maximum(.002 - r.skin(R, p, s.v)[..., 2], 0)
                for c in range(s.C):
                    for k in range(s.N - 1): fl[:, c, k] += gaussian_filter1d((lk * (s.A[:, c, k:].sum(1) > .25)).max(1), .7, mode='nearest') * 1.1
            for q_ in range(3):                                 # no strip turns faster than it can fall
                D[1:-1] = unit(gaussian_filter1d(D, 1.1, axis=0, mode='nearest'))[1:-1]; R, p = pose(s, D, M, R, p); z = np.stack([p[:, j] + np.einsum('nab,b->na', R[:, j] @ BR[j].T, s.X0[c, 0] - Bp[j]) for c, j in enumerate(s.par)], 1)[..., 2]
                for k in range(s.N - 1): L = s.L[None, :, k]; dz = np.clip(np.maximum(D[:, :, k, 2], (fl[:, :, k] - z) / L), -1, .999); h_ = D[:, :, k, :2]; h_ = h_ / np.maximum(np.linalg.norm(h_, axis=-1, keepdims=True), 1e-6); D[:, :, k] = np.concatenate([h_ * np.sqrt(1 - dz ** 2)[..., None], dz[..., None]], -1); z = z + dz * L
            R, p = pose(s, D, M, R, p); lk = np.maximum(.002 - r.skin(R, p, s.v)[..., 2], 0); w_ = np.unravel_index(lk.argmax(), lk.shape); print('    deepest', r.V[s.v[w_[1]]].round(2).tolist(), 'weights', [(NM[i], round(float(r.W[s.v[w_[1]], i]), 2)) for i in np.argsort(-r.W[s.v[w_[1]]])[:4]])
            print('    under the floor at the end mm', round(1e3 * float(lk[-1].max()), 1), 'worst', round(1e3 * float(lk.max()), 1), '@', int(lk.max(1).argmax()))
        if not os.environ.get('NOCLEAR') and name != 'Standing': D = clear(s, D, M, R, p, X, name, loop, keep)
        for q_ in range(int(os.environ.get('CC', 2)) if not (real and name == 'Death') else 0):      # the strip that falls on the lying body keeps the path of its fall
            D = calm_links(s, D, M, name, loop, keep)
            if name != 'Standing': D = clear(s, D, M, R, p, X, name, loop, keep, rounds=2)
        D = calm_links(s, D, M, name, loop, keep, 1.35); D = ground(s, D, M, R, p) if name == 'Death' else D; R, p = pose(s, D, M, R, p)
        if name == 'Standing': log.append((s.key, D[0]))
        tipv = np.linalg.norm(np.diff(np.einsum('ncba,ncb->nca', M, D[:, :, -1]), axis=0), axis=-1).max() * 30; tn = np.degrees(np.arccos(np.clip((D[1:] * D[:-1]).sum(-1), -1, 1))).max(); print(f'{name} {s.key}: short of clear {1e3 * best[3]:.1f} mm in round {best[2]} {wh}, turned out at most {np.degrees(push.max((0, 1))).round().tolist()} deg, fastest link {tn:.1f} deg a frame', flush=True)
    if name == 'Death':                                         # the cloth he falls on is pressed flat: joints that still hold points under the floor are lifted, first the collar, then the roots of the strips
        for js_ in [('B_NapeCloth',)] + [(f'B_Mantle{x}1', f'B_Mantle{x}2') for x in 'EFDCG'] * 2:
            js_ = [ix[x] for x in js_]; w_ = r.W[:, js_].sum(1); q = np.flatnonzero(w_ > .35); p0_ = p[:, js_[0], 2].copy()
            for it in range(24):
                z = r.skin(R, p, q)[..., 2]; lk = (np.maximum(.003 - z, 0) / w_[q]).max(1); lk = gaussian_filter1d(maximum_filter1d(lk, 3, mode='nearest'), .8, mode='nearest') if it < 3 else lk
                if lk.max() < .0005: break
                for x in js_: p[:, x, 2] += lk
            print(f'    {NM[js_[0]]} pressed by {1e3 * (p[:, js_[0], 2] - p0_).max():.0f} mm')
    kp = np.maximum(1 - ss(0, .16, t), ss(t[-1] - .22, t[-1] - .02, t) if name != 'Death' else 0); log = dict(log) | hair(R, p, name, loop, kp)
    if name == 'Standing': np.savez(P / 'work/tmp/cloth_Standing.npz', **log)
    np.savez(P / f'work/tmp/cloth_{name}_clip.npz', **{name + '|R': R, name + '|p': p, name + '|s': d[name + '|s']})
if __name__ == '__main__':
    if sys.argv[1:] != ['merge']:
        for c in sys.argv[1:] or ALL: run(c)
    if len(sys.argv) < 2 or sys.argv[1] == 'merge':
        o = {}; [o.update(np.load(P / f'work/tmp/cloth_{c}_clip.npz')) for c in ALL]
        if 'Death|R' in o: o |= {'Dead|' + k: np.repeat(o['Death|' + k][-1:], 2, 0) for k in 'Rp'}; o['Dead|s'] = np.array([0, 1.])
        np.savez(P / 'work/clips.npz', **o); print('MERGED', ALL)
