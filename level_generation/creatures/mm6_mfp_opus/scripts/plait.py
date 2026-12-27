"""Step 3, the braid (replaces the simulated one of cloth.py since 25 December 2026): plait.py [out.npz] [clips]. Same idea as drape.py: all frames at once, on the finished body and skirt of work/clips.npz.
It leaves the head as it is plaited, hangs from there, follows with a lag, lies on the back and never goes into it; every change of speed costs, so it does not whip. Writes the bones back into the clips file."""
import sys; A_ = sys.argv[1:]; OUTN = A_.pop(0) if A_ and A_[0].endswith('.npz') else 'clips.npz'; sys.argv[1:] = []
from drape import *
Q0 = next(np.asarray(c[2], float) for c in CH if c[0] == 'B_Braid'); L0 = np.linalg.norm(np.diff(Q0, axis=0), axis=1); RAD = np.array([.016, .021, .022, .021, .018, .008]); NB = len(Q0); HD = ix['B_Head']; SA3 = np.array([.34, .67, 1.])
def nodes(R, p):
    i = [ix[f'B_Braid{k + 1}'] for k in range(NB - 1)]; q = p[:, i]; return np.concatenate([q, q[:, -1:] + np.einsum('nab,b->na', R[:, i[-1]] @ BR[i[-1]].T, Q0[-1] - Q0[-2])[:, None]], 1)
def plait(name, R, p, S0):
    loop = name in LOOP; old = nodes(R, p); n0 = len(R)
    if loop: R, p, old = R[:-1], p[:-1], old[:-1]
    n = len(R); M = R[:, HD] @ BR[HD].T; rigid = np.einsum('nab,kb->nka', M, Q0 - Bp[HD]) + p[:, HD][:, None]; Xs = r.skin(R, p); trees = [Tree(Xs[f], B0F) for f in range(n)]; tn = np.arange(n) / 30; md = 'wrap' if loop else 'nearest'; dead = name == 'Death'
    h0 = tt(rigid[:, :1]); d0 = tt(unit(rigid[:, 1] - rigid[:, 0])); g0 = gaussian_filter1d(old - p[:, HD][:, None], 3. if dead else 5., axis=0, mode=md) + p[:, HD][:, None]
    if not dead:                                               # upright it hangs plumb; when she bends forward it stays lying along the back instead of falling through her to the front
        C_ = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; f_ = -C_[:, :, 1]; lean = gaussian_filter1d(ss(.05, .35, -f_[:, 2]), 2., mode=md); sg = np.diff(S0 if S0 is not None else Q0, axis=0); yaw = np.unwrap(np.arctan2(C_[:, 1, 1], C_[:, 0, 1]) - np.pi / 2); yaw = gaussian_filter1d(yaw, 1., mode=md); hang = np.einsum('nab,kb->nka', Ro.from_rotvec(np.outer(yaw, [0, 0, 1])).as_matrix(), sg); back = np.einsum('nab,kb->nka', C_, sg); q = unit(hang * (1 - lean)[:, None, None] + back * lean[:, None, None]) * L0[None, :, None]; g0 = np.concatenate([rigid[:, :1], rigid[:, :1] + np.cumsum(q, 1)], 1); lie = lean
    else: w_ = ss(33, 42, np.arange(n))[:, None, None]; g0 = g0 * (1 - w_) + old[-1:] * w_; lie = np.zeros(n)      # it is down with the head and rests on the floor at the end
    Y = tt(g0[:, 1:]).clone().requires_grad_(True); Lt = tt(L0); G = tt(g0); down = tt([0, 0, -1.]); pin = np.zeros(n) if loop or S0 is None else np.maximum(1 - ss(0, .08, tn), 0 if dead else ss(tn[-1] - .08, tn[-1], tn)); pin = tt(pin)[:, None, None]; S_ = tt(S0) if S0 is not None else None
    d2 = (lambda a: torch.roll(a, -1, 0) - 2 * a + torch.roll(a, 1, 0)) if loop else (lambda a: a[2:] - 2 * a[1:-1] + a[:-2]); d1 = (lambda a: torch.roll(a, -1, 0) - a) if loop else (lambda a: a[1:] - a[:-1]); hs = np.linalg.norm(np.diff(np.concatenate([p, p[:1]]) if loop else p, axis=0)[:, [HD, ix['B_Spine1']]], axis=2).max(1) * 1000; WS = tt(1 + 30 * np.exp(-(gaussian_filter1d(hs, 1., mode=md) / 5.) ** 2) * (0 if dead else 1) + (60. * (np.arange(len(hs)) >= 43) if dead else 0))[:, None, None]; H = []; mm = 1000.; a3 = tt(SA3)[:, None, None]
    lay = tt(1 + 9 * ss(18, 38, np.arange(n)) if dead else np.ones(n))[:, None, None]         # in the fall it goes where the accepted simulation let it land, on the floor
    def pos(): return torch.cat([h0, Y], 1)
    def en(ct, kc):
        X = pos(); e = {}; q = X[:, 1:] - X[:, :-1]; l = torch.linalg.norm(q, dim=-1); e['len'] = 20 * ((l - Lt) * mm).pow(2).sum(); u = q / l[..., None]; e['root'] = .25 * ((u[:, 0] - d0) * L0[0] * mm).pow(2).sum(); e['bend'] = .06 * ((u[:, 1:] - u[:, :-1]) * mm * .08).pow(2).sum(); e['hang'] = EN('BG', .02) * (((X - G)[:, 1:] * mm).pow(2) * lay).sum(); e['acc'] = EN('BA', .25) * (d2(X) * mm).pow(2).sum(); rel = X - h0; e['own'] = EN('BV', .02) * (WS * (d1(rel) * mm).pow(2)).sum()
        if S_ is not None: e['pin'] = 4 * (pin * (X - S_[None]) * mm).pow(2).sum()
        y = X[None, :, :-1] * (1 - a3[..., None]) + X[None, :, 1:] * a3[..., None]
        if len(ct[0]): e['body'] = kc * (torch.relu(((ct[3] - y[ct[0], ct[1], ct[2]]) * ct[4]).sum(-1)) * mm).pow(2).sum()
        e['floor'] = 4 * (torch.relu(.012 - y[..., 2]) * mm).pow(2).sum(); return e
    rr = RAD[None, :-1] * (1 - SA3[:, None]) + RAD[None, 1:] * SA3[:, None]
    _y = (Q0[None, :-1] * (1 - SA3[:, None, None]) + Q0[None, 1:] * SA3[:, None, None]).reshape(-1, 3); _d, _i, _q, _, _n = Tree(r.V, B0F).near(_y, .12); REST = np.where((((_y - _q) * _n).sum(1) < 0) & (_i >= 0), -_d, np.where(_i < 0, 1., _d))      # never closer to the body than as modelled
    for it in range(40):
        with torch.no_grad(): X = pos().numpy()
        I = [[], [], [], [], []]; worst = 0
        for f in range(n):
            y = (X[f, None, :-1] * (1 - SA3[:, None, None]) + X[f, None, 1:] * SA3[:, None, None]).reshape(-1, 3); d_, i_, qn, _, nn = trees[f].near(y, .12); so = ((y - qn) * nn).sum(1); ins = (so < 0) & (np.abs(so) > .3 * d_); g = np.where(ins[:, None], nn, (y - qn) / np.maximum(d_, 1e-6)[:, None]); need = np.minimum(rr.ravel() + .003, REST); dist = np.where(ins, -d_, d_); j = np.nonzero((i_ >= 0) & (dist < need + .012) & ((np.arange(len(y)) % (NB - 1) > 0) | (np.arange(len(y)) // (NB - 1) == 2)))[0]; worst = max(worst, float((need - dist)[j].max()) if len(j) else 0); I[0].append(j // (NB - 1)); I[1].append(0 * j + f); I[2].append(j % (NB - 1)); I[3].append(qn[j] + g[j] * need[j][:, None]); I[4].append(g[j])
        H.append([np.concatenate(a) for a in I]); del H[:-3]; ct = [torch.as_tensor(np.concatenate([h[k] for h in H])) for k in range(5)]; ct[3], ct[4] = ct[3].to(DTY), ct[4].to(DTY); kc = .3 + 5 * ss(0, .8, it / 39); opt = torch.optim.LBFGS([Y], lr=1, max_iter=25, history_size=12, line_search_fn='strong_wolfe')
        def clo(): opt.zero_grad(); L = sum(en(ct, kc).values()); L.backward(); return L
        opt.step(clo)
    with torch.no_grad(): e = en(ct, kc); X = pos().numpy()
    print('  ', name, {k: round(float(v)) for k, v in e.items()}, 'short of clear mm', round(1000 * worst, 1), 'speed mm', (1000 * np.linalg.norm(np.diff(X - X[:, :1], axis=0), axis=2).max(1)).round().astype(int).tolist(), flush=True)
    return np.concatenate([X, X[:1]]) if loop else X
def bind(R, X):
    M = R[:, HD] @ BR[HD].T; prev = M.copy(); s0 = np.diff(Q0, axis=0)
    for k in range(NB - 1):                                    # each link turns the shortest way from the one above
        i = ix[f'B_Braid{k + 1}']; a = np.einsum('nab,b->na', prev, unit(s0[k])); b = unit(X[:, k + 1] - X[:, k]); c_ = np.cross(a, b); s_ = np.linalg.norm(c_, axis=1); ang = np.arctan2(s_, (a * b).sum(1)); prev = Ro.from_rotvec(c_ / np.maximum(s_, 1e-9)[:, None] * ang[:, None]).as_matrix() @ prev; R[:, i] = prev @ BR[i]
    return R
if __name__ == '__main__':
    F_ = P / 'work' / OUTN; d = dict(np.load(F_)); S0 = nodes(d['Standing|R'][:1], d['Standing|p'][:1])[0]
    for c in A_ or ['Walk2', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death']:
        X = plait(c, d[c + '|R'], d[c + '|p'], S0); d[c + '|R'] = bind(d[c + '|R'].copy(), X); d[c + '|p'] = r.fk(d[c + '|R'], d[c + '|p'][:, 0])
        if c == 'Death': d['Dead|R'], d['Dead|p'] = (np.repeat(d['Death|' + k][-1:], 2, 0) for k in 'Rp')
    np.savez(F_, **d)
