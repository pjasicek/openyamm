"""calm.py [clips]: heavy cloth. Takes the hanging parts as sim.py left them (work/frozen/clips.npz), lets them move only as slowly as their weight allows (each point's path against its bone, the quick part taken out), and spreads what the body has to push them aside over the frames before and after, instead of all at once. -> work/calm/<clip>.npz; "calm.py merge" -> work/calm/clips.npz. Meshes and weights are only read."""
import sys, os
from sim import *
from scipy.linalg import solveh_banded
SRC = np.load(P / 'work/frozen/clips.npz'); OUTD = P / 'work/calm'; OUTD.mkdir(exist_ok=True)
PER = dict(Walk2=14, Jog=12, Sprint=10, Attack=15, Cast=16, Hit=13, Fidget=20, Death=13)      # nothing swings faster than once in so many frames
FALL = np.load(P / 'work/calm/fall.npz')      # Death: the loin cloth from sim.py with FLAP=.02,.60,1.5,3,3,.5,3: it falls between the legs at once instead of over the thigh first and off it when he lies already
LOIN = dict(Walk2F=19, Walk2B=19, JogF=16, JogB=14, SprintF=10, SprintB=14); WIND = dict(Jog=16., Sprint=30.); OUTW = dict(Sprint=1.)      # the flaps ride on the thighs once a step round, slower than their own swing
PER |= {k: float(v) for k, v in (x.split(':') for x in os.environ.get('PER', '').split(',') if x)}
def slow(x, per, loop, w=None):
    """least change of speed: |x-t|^2 + lam |x''|^2; a loop runs on, otherwise both ends stand still"""
    n = len(x); lam = (per / 2 / np.pi) ** 4; pad = 2 * n if loop else 14; y = np.concatenate([np.tile(x[:-1], (4,) + (1,) * (x.ndim - 1)), x[-1:]]) if loop else np.concatenate([np.repeat(x[:1], pad, 0), x, np.repeat(x[-1:], pad, 0)]); m = len(y); q = np.ones(m)
    if not loop: q[:pad + 1] = 1e5; q[-pad - 1:] = 1e5
    D = np.zeros((3, m)); D[2] = q
    for i in range(1, m - 1):
        for a, va in ((-1, 1.), (0, -2.), (1, 1.)):
            for b, vb in ((-1, 1.), (0, -2.), (1, 1.)):
                if b >= a: D[2 - (b - a), i + b] += lam * va * vb
    z = solveh_banded(D, (q[:, None] * y.reshape(m, -1))).reshape(y.shape)
    if loop: k = n - 1; z = z[2 * k:3 * k + 1].copy(); z[-1] = z[0]; return z
    return z[pad:pad + n]
def spread(d, per, loop):
    """a push that comes suddenly, given before and after as well: never less than asked for where it is asked"""
    k = int(round(per / 4)); n = len(d); y = np.concatenate([d[:-1]] * 3) if loop else np.pad(d, ((3 * k, 3 * k),) + ((0, 0),) * (d.ndim - 1)); a = np.linalg.norm(y, axis=-1); e = gaussian_filter1d(maximum_filter1d(a, 2 * (k // 2) + 1, axis=0), k * .55, axis=0); u_ = gaussian_filter1d(y, k * .6, axis=0); u_ = u_ / np.maximum(np.linalg.norm(u_, axis=-1, keepdims=True), 1e-9); z = u_ * e[..., None]
    if loop: z = z[n - 1:2 * (n - 1)]; return np.concatenate([z, z[:1]])
    return z[3 * k:3 * k + n]
WF = dict(Jog=0., Sprint=.2); WB = dict(Walk2=.85, Jog=.7, Sprint=.6)      # least width of the flap against its pattern, front (else .4) and back
def outward(s, L, d, name):
    """a leg beside the cloth sends it out in front or behind, it does not squeeze the strips together"""
    ac = s.frames(L)[..., 1]; ac = np.concatenate([ac[..., :1, :], ac], -2); q = (d * ac).sum(-1); w = OUTW.get(name, .5)
    if name != 'Walk2': e = q - q.mean(-2, keepdims=True); return d - e[..., None] * ac + s.hint * np.abs(e)[..., None] * w      # in the runs the heel comes up behind: the whole flap may give way to one side
    return s.hint * (np.maximum((d * s.hint).sum(-1), 0) + np.abs(q) * w)[..., None]
def chain(s, X):
    """links back to their lengths, from the top down"""
    X = X.copy()
    for q in range(10 if s.C == 3 else 0):                     # the loin cloth keeps its width: strips side by side, neither bunched nor pulled apart
        for c in range(2):
            e = X[..., c + 1, 1:, :] - X[..., c, 1:, :]; l = np.maximum(np.linalg.norm(e, axis=-1), 1e-9); g = l - np.clip(l, s.LH[c, 1:] * s.least, s.LH[c, 1:] * 1.04); h = e / l[..., None] * (g * .5)[..., None]; X[..., c + 1, 1:, :] -= h; X[..., c, 1:, :] += h
        for k in range(s.N - 1): e = X[..., k + 1, :] - X[..., k, :]; X[..., k + 1, :] = X[..., k, :] + e / np.maximum(np.linalg.norm(e, axis=-1), 1e-9)[..., None] * s.LV[:, k, None]
    for k in range(s.N - 1): e = X[..., k + 1, :] - X[..., k, :]; X[..., k + 1, :] = X[..., k, :] + e / np.maximum(np.linalg.norm(e, axis=-1), 1e-9)[..., None] * s.LV[:, k, None]
    return X
def paths(s, R, p):
    n = len(R); X = np.zeros((n, s.C, s.N, 3))
    for c in range(s.C):
        for k in range(s.N - 1): X[:, c, k] = p[:, s.J[c, k]]
        j = s.J[c, -1]; X[:, c, -1] = p[:, j] + np.einsum('nab,b->na', R[:, j] @ BR[j].T, s.X0[c, -1] - s.X0[c, -2])
    return X
def lying(l, t, end):
    """Death: he is down at .80 s, his legs at 1.0; the cloth goes straight to where it comes to rest instead of drifting on until 1.1"""
    a, b = [float(x) for x in os.environ.get('LIE', '.70,1.0').split(',')]; w = ss(a, b, t)[:, None, None, None]; return l * (1 - w) + end[None] * w
def run_(name):
    R, p = SRC[name + '|R'].copy(), SRC[name + '|p'].copy(); n = len(R); t = np.arange(n) / 30; loop = name in ('Walk2', 'Jog', 'Sprint', 'Standing'); per = PER[name]; VA = allv(R, p); fixed = [] if loop else [0, n - 1]
    if name == 'Death': import dying; R, p = dying.arm(R, p); VA = allv(R, p)
    trees = {}
    def tree(kind, hF, f):
        if (kind, f) not in trees: trees[kind, f] = (Tree(VA[f], BODY[kind]), Tree(VA[f], hF) if hF is not None else None)
        return trees[kind, f]
    for kind, s, hF in NETS:
        if kind == 'loin': s.wide = (WIDE, 1.04); s.least = WF.get(name, .4) if s.hint[1] < 0 else WB.get(name, .85)
        M = rel(R, s.par); BD = s.body(R, p); FL = (.012 if name == 'Death' and s.free else .004) if kind != 'cape' else .003; X = paths(s, *((FALL['Death|R'], FALL['Death|p']) if name == 'Death' and kind == 'loin' else (R, p))); A = np.repeat(I3[None], n, 0) if kind == 'tas' else M; O = X[:, :, :1] if kind in ('cord', 'tas') else p[:, None, None, s.par]; L0 = np.einsum('nba,ncdb->ncda', A, X - O); q = float(os.environ.get('Q', 0)) or LOIN.get(name + s.names[0][6:7], per) if kind == 'loin' else per * dict(cape=1., cord=1.6, tas=.8)[kind]; world = lambda L: np.einsum('nab,ncdb->ncda', A, L) + O      # cords against the thigh, tassels against the ground, each from where it is tied
        ends = np.minimum(ss(0, 3, np.arange(n)), ss(0, 3, n - 1 - np.arange(n)))[:, None, None, None] if fixed else 1.
        E0 = np.einsum('nba,ncdb->ncda', A, paths(s, R, p) - O) if kind not in ('cord', 'tas') else L0
        short = lambda X: np.array([s.push(X[f], M[f], *tree(kind, hF, f), FL, BD[f])[1] for f in range(n)]); w0 = short(X); L = L0.copy()
        if name == 'Death' and kind == 'loin': L = lying(L, t, E0[-1])
        if name in ('Jog', 'Sprint') and kind == 'loin' and s.hint[1] > 0: a_ = WIND[name]; L = L[:, :, :1] + (L - L[:, :, :1]) @ rx([np.radians(a_)])[0].T      # the wind of the run lifts it
        T0 = L.copy(); L = slow(L, q, loop); top = slow(T0[:, :, 0], q if name == 'Sprint' else 6, loop) if s.free else L0[:, :, 0]; L[:, :, 0] = top      # sewn on: the edge keeps up with the hips and the thigh that lifts it
        L = chain(s, L); C_ = np.zeros_like(L); best = None
        for it in range(int(os.environ.get('ITS', 26))):       # aside where the body needs the room, early and slowly
            X = world(L); d = np.zeros_like(X); w = np.zeros(n)
            for f in range(n):
                if f in fixed: continue
                Z = X[f].copy(); T, hT = tree(kind, hF, f)
                for r_ in range(6):
                    Z, w1 = s.push(Z, M[f], T, hT, FL, BD[f], 1.1, .03); Z = chain(s, Z[None])[0]; w[f] = max(w[f], w1) if r_ == 0 else w[f]
                    if w1 < 1: break
                d[f] = (Z - X[f]) @ A[f]
            sp = np.linalg.norm(np.diff(L[:, :, -1], axis=0), axis=-1).max() * 1000; sc = float(np.maximum(w - np.maximum(w0, 3), 0).sum()) + .4 * sp; best = min(best, (sc, it, L.copy(), w.copy(), sp), key=lambda x: x[0]) if best else (sc, it, L.copy(), w.copy(), sp)
            if 'HIST' in os.environ: print('     ', it, f'tips {sp:.0f} short {w.max():.0f} @ {w.argmax()} sum {np.maximum(w - 3, 0).sum():.0f}')
            if np.maximum(w - np.maximum(w0, 3), 0).max() < .5: break
            if kind == 'loin' and loop and s.hint[1] > 0: d = outward(s, L, d, name)
            C_ = C_ + spread(d, q, loop) * .8 * ends; Z = T0 + C_; Z[:, :, 0] = T0[:, :, 0]; L = slow(Z, q, loop); L[:, :, 0] = top; L = chain(s, L)
            if fixed: L[0], L[-1] = E0[0], E0[-1]
        sc, it, L, w, sp = best; X = world(L)
        if s.C > 1:                                            # the twist of the sheet calmed the same way
            Q = s.frames(L); dn = Q[..., 0]; stp = lambda G: float(np.degrees(np.arccos(np.clip((np.einsum('nckab,nckab->nck', G[1:], G[:-1]) - 1) / 2, -1, 1))).max())
            for lean in (0., .2, .4, .7, 1., 1.5, 2.5):        # where the sheet is folded its own direction across says little: it leans on the one it was made with
                ac = slow(Q[..., 1] + lean * s.F0[None, ..., 1], q, loop); ac = unit(ac - dn * (ac * dn).sum(-1, keepdims=True)); G_ = np.stack([dn, ac, np.cross(dn, ac)], -1) @ np.swapaxes(s.F0, -1, -2)[None]
                if stp(G_) < 24: break
            G = A[:, None, None] @ G_; print(f'     {s.names[0]} turns at most {stp(G_):.0f} degrees a frame against the body, lean {lean}')
        else: G = s.turns(X, M)
        sp0 = np.linalg.norm(np.diff(L0[:, :, -1], axis=0), axis=-1).max() * 1000; W_ = lambda L: np.linalg.norm(L[:, -1, 1:] - L[:, 0, 1:], axis=-1) / np.linalg.norm(s.X0[-1, 1:] - s.X0[0, 1:], axis=-1); print(f'     {s.names[0]} width against the pattern, least and mean, by height: before {W_(L0).min(0).round(2).tolist()} {W_(L0).mean(0).round(2).tolist()} now {W_(L).min(0).round(2).tolist()} {W_(L).mean(0).round(2).tolist()}') if kind == 'loin' else 0; print(f'{name} {s.names[0]:12s} round {it:2d}: tips fastest {sp0:.0f} -> {sp:.0f} mm a frame, short of clear mm: before {w0.max():.0f} @ {w0.argmax()}, now {w.max():.0f} @ {w.argmax()}; frames over 6: {(w0 > 6).sum()} -> {(w > 6).sum()}', flush=True)
        for c in range(s.C):
            for k in range(s.N - 1):
                j = s.J[c, k]; R[:, j] = G[:, c, k] @ BR[j]
                if fixed: R[0, j], R[-1, j] = SRC[name + '|R'][0, j], SRC[name + '|R'][-1, j]
        s.done = X
    p = r.fk(R, p[:, 0])
    for _, s, _ in NETS:
        if s.free:
            for k in range(s.N - 1): p[:, s.J[:, k]] = s.done[:, :, k]
    if fixed: assert np.abs(p[-1] - SRC[name + '|p'][-1]).max() < 2e-3, np.abs(p[-1] - SRC[name + '|p'][-1]).max()
    np.savez(OUTD / f"{name}{os.environ.get('SUF', '')}.npz", **{name + '|R': R, name + '|p': p})
if __name__ == '__main__':
    if sys.argv[1:] == ['merge']:
        o = {k: SRC[k] for k in SRC.files}; [o.update(np.load(OUTD / f'{c}.npz')) for c in PER]
        for k in ('R', 'p', 'KR', 'Kp'): o['Dead|' + k] = np.repeat(o['Death|' + k][-1:], 2, 0) if k in 'Rp' else SRC['Dead|' + k]
        np.savez(OUTD / 'clips.npz', **o); print('MERGED')
    else: [run_(c) for c in sys.argv[1:]]
