"""Step 3, the skirt (replaces the simulated skirt of cloth.py since 25 December 2026): drape.py [clips]. work/clips_body.npz + the braid and earrings of work/clips.npz -> work/drape_<clip>.npz; merge with merge_drape.py.
No simulation that runs on by itself: the cloth of ALL frames of a clip is solved at once. It wants to go where thighs, shins and hips carry it, keeps its lengths, stays outside the legs and keeps the outer layer
of the wrap in front of the inner one, all measured on the drawn mesh; and it pays for every change of speed, so nothing starts, trembles or turns back unless hip or leg does it.
Needs torch (CPU) in work/tmp/pylib: pip install --target work/tmp/pylib torch --index-url https://download.pytorch.org/whl/cpu"""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'work/tmp/pylib')); ARGV = sys.argv[1:]; sys.argv[1:] = ['none']
import torch
import cloth as CLO
from cloth import *
torch.set_num_threads(int(os.environ.get('T', 4))); DTY = torch.float64; tt = lambda a: torch.as_tensor(np.asarray(a), dtype=DTY); EN = lambda k, v: float(os.environ.get('DR_' + k, v))
r.V = r.V + np.load(P / 'work/shape_fix.npz')['d']; LOOP = ('Standing', 'Walk2', 'Jog', 'Sprint'); LET = 'ABCDEFGHIJKL'
SKI = np.nonzero(BASE == 'Skirt')[0]; back = np.full(len(r.V), -1); back[SKI] = np.arange(len(SKI)); SKB = np.array([[ix[f'B_Skirt{LET[c]}{k + 1}'] for k in range(NP - 1)] for c in range(C)])
_o = np.argsort(-r.W[SKI], 1)[:, :4]; _w = np.take_along_axis(r.W[SKI], _o, 1); _w = _w / _w.sum(1, keepdims=True); BI = np.full(len(NM), -1); BI[PEL] = 0; BI[SKB.ravel()] = 1 + np.arange(C * (NP - 1)); assert (BI[_o][_w > 1e-6] >= 0).all(); BO = torch.as_tensor(np.maximum(BI[_o], 0)); WO = tt(_w); VO = tt(r.V[SKI])
UB = (r.W[SKI][:, SKB.ravel()].reshape(-1, C, NP - 1).sum(2) @ UC) / np.maximum(r.W[SKI][:, SKB.ravel()].sum(1), 1e-9)
_nr = {}                                                         # a row that hangs on the pelvis alone has no column: take it from its neighbour below
FO, FL = back[SKF], back[LINF]; BC = np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1), (1 / 3, 1 / 3, 1 / 3)])
def samples(f, bc):
    i = np.repeat(f, len(bc), 0); b = np.tile(bc, (len(f), 1)); k = np.sort(i * 10000 + np.round(b * 999).astype(int), 1); _, u = np.unique(k, axis=0, return_index=True); return torch.as_tensor(i[u]), tt(b[u])
SI, SB = samples(np.concatenate([FO, FL]), BC); FAC = np.concatenate([FO, FL]); IL = torch.as_tensor(np.arange(C)[:, None])
low_ = r.V[SKI][:, 2] < .93; ufo, ufl = UB[FO].mean(1), UB[FL].mean(1); OUTF = np.concatenate([FO[ufo < 1.4], FL[ufl < 1.4]]); INF = FO[(ufo > 5.75) & (r.V[SKI][FO][:, :, 2].max(1) < .93)]; II, IB = samples(INF, BC); OI, OB = samples(FL[ufl < 1.4], BC)
NWS = tt(NW[SKI])                                                # node weights of every cloth vertex, for smooth outward directions
F0t = tt(F0); BPt, BRt = tt(Bp), tt(BR); SKt = tt(SK)
def tnorm(x): return x / torch.clamp(torch.linalg.norm(x, dim=-1, keepdim=True), min=1e-9)
def ttang(x): y = (x[..., 1:, :] + x[..., :-1, :]) / 2; return torch.cat([(y[:, 1:2] - y[:, :1]), y[:, 2:] - y[:, :-2], y[:, -1:] - y[:, -2:-1]], 1)
def frames_t(X): a = tnorm(X[:, :, 1:] - X[:, :, :-1]); q = ttang(X); b = tnorm(q - a * (q * a).sum(-1, keepdim=True)); return torch.stack([a, b, torch.cross(a, b, dim=-1)], -1)
def bones(X, Mp, pp):
    """turn G and place of every cloth bone, as the skeleton makes them: chain by chain with fixed lengths"""
    G = frames_t(X) @ F0t.transpose(-1, -2)[None]; q = [X[:, :, 0]]
    for k in range(NP - 2): q.append(q[-1] + torch.einsum('ncab,cb->nca', G[:, :, k], SKt[:, k + 1] - SKt[:, k]))
    q = torch.stack(q, 2); n = len(X); A = torch.cat([Mp[:, None], G.reshape(n, -1, 3, 3)], 1); o = torch.cat([BPt[PEL][None], SKt[:, :-1].reshape(-1, 3)]); T = torch.cat([pp[:, None], q.reshape(n, -1, 3)], 1) - torch.einsum('njab,jb->nja', A, o); return A, T
def skinned(X, Mp, pp): A, T = bones(X, Mp, pp); return (WO[None, ..., None] * (torch.einsum('nvkab,vb->nvka', A[:, BO], VO) + T[:, BO])).sum(2)
def nodenorm(X):
    a = torch.cat([X[:, :, 1:2] - X[:, :, :1], X[:, :, 2:] - X[:, :, :-2], X[:, :, -1:] - X[:, :, -2:-1]], 2); b = torch.cat([X[:, 1:2] - X[:, :1], X[:, 2:] - X[:, :-2], X[:, -1:] - X[:, -2:-1]], 1); g = torch.cross(tnorm(b), tnorm(a), dim=-1); return tnorm(g)
_s = nodenorm(SKt[None])[0]; NSG = float(torch.sign((_s * (SKt - tt([0, -.024, 0])) * tt([1, 1, 0])).sum(-1).median()))
def outward(X): N = nodenorm(X) * NSG; w = torch.cat([NWS[:, :, :1] + (1 - NWS.sum((1, 2)))[:, None, None] * 0, NWS[:, :, 1:]], 2); return tnorm(torch.einsum('vck,nckb->nvb', w, N) + 1e-6)
import ctypes, subprocess
_so = P / 'work/tmp/rays.so'
if not _so.exists(): subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', str(P / 'scripts/rays.c'), '-o', str(_so), '-lm'], check=True)
_rl = ctypes.CDLL(str(_so)).rays
def ray(o, d, tri, lim, far):
    """the first (or last) hit of the rays o + t d with the triangles: t (-1: none), triangle, u, v"""
    o, d, tri = (np.ascontiguousarray(np.asarray(a), dtype=np.float64) for a in (o, d, tri)); n = len(o); t, k, uv = np.empty(n), np.empty(n, np.int32), np.empty((n, 2)); q = lambda a: a.ctypes.data_as(ctypes.c_void_p); _rl(q(o), q(d), n, q(tri), len(tri), ctypes.c_double(lim), int(far), q(t), q(k), q(uv)); return tt(t), torch.as_tensor(k.astype(np.int64)), tt(uv[:, 0]), tt(uv[:, 1])
# the drawn leg ends just above the knee under the cloth: for the contacts it goes on up the thigh for 5 cm, else the cloth sinks into the open top of the leg behind a bent knee
_co = lambda i: tuple(np.round(r.V[i], 5)); _ec = {}
for _t in LGF:
    for _a, _b in ((0, 1), (1, 2), (2, 0)): _ec.setdefault(tuple(sorted((_co(_t[_a]), _co(_t[_b])))), []).append((_t[_a], _t[_b]))
_rim = [e[0] for e in _ec.values() if len(e) == 1 and min(r.V[e[0][0], 2], r.V[e[0][1], 2]) > .42]; _rv = np.unique(np.array(_rim)); _ri = {int(a): k for k, a in enumerate(_rv)}; _sd = np.where(r.V[_rv, 0] > 0, ix['B_L_Thigh'], ix['B_R_Thigh']); _up = np.stack([(Bp[i] - Bp[r.kids[i]] if hasattr(r, 'kids') else Bp[i] - Bp[ix[NM[i].replace('Thigh', 'Calf')]]) for i in _sd]); _up /= np.linalg.norm(_up, axis=1)[:, None]; EXT0 = r.V[_rv] + EN('EXT', .05) * _up; NV0 = len(r.V)
LGA = np.concatenate([LGF, [(b, a, NV0 + _ri[int(a)]) for a, b in _rim], [(b, NV0 + _ri[int(a)], NV0 + _ri[int(b)]) for a, b in _rim]])
def bodies(R, p): V = r.skin(R, p); return np.concatenate([V, np.einsum('nvab,vb->nva', R[:, _sd] @ BR[_sd].transpose(0, 2, 1)[None], EXT0 - Bp[_sd]) + p[:, _sd]], 1)
GAPL = EN('GAP', .0045); GAPW = EN('GAPW', .0028)
def leg_contacts(V, N, Vb, far=.085):
    """sample, plane point and direction for every cloth sample that lies in a leg or on its wrong side, or too close"""
    F_, S_, Q_, D_ = [], [], [], []
    for f in range(len(V)):
        x = (V[f][SI] * SB[..., None]).sum(1); nn = tnorm((N[f][SI] * SB[..., None]).sum(1)); tri = tt(Vb[f][LGA]); zt = float(x[:, 2].min()) - .06; tri = tri[(tri[:, :, 2].max(1).values > zt)]; m, _, _, _ = ray(x, nn, tri, far, 1); i = torch.nonzero(m >= 0)[:, 0]
        F_.append(torch.full_like(i, f)); S_.append(i); Q_.append(x[i] + nn[i] * (m[i, None] + GAPL)); D_.append(nn[i])
        T = Tree(Vb[f], LGA); q = x.numpy(); d_, i_, qn, _, ng = T.near(q, .03); so = ((q - qn) * ng).sum(1); j = np.nonzero((i_ >= 0) & (d_ < GAPL + .004) & (np.abs(so) > .5 * d_) & (m.numpy() < 0) & ((ng * nn.numpy()).sum(1) > .1))[0]; j = torch.as_tensor(j); F_.append(torch.full_like(j, f)); S_.append(j); Q_.append(tt(qn)[j] + tt(ng)[j] * GAPL); D_.append(tt(ng)[j])
    return tuple(torch.cat(a) for a in (F_, S_, Q_, D_))
OF_ = torch.as_tensor(OUTF)
def wrap_contacts(V, N, far=.06):
    """for every sample of the inner layer: the outer layer straight in front of it (t > 0) or, wrongly, behind it (t < 0)"""
    F_, S_, I_, B_, D_, T_ = [], [], [], [], [], []
    for f in range(len(V)):
        x = (V[f][II] * IB[..., None]).sum(1); nn = tnorm((N[f][II] * IB[..., None]).sum(1)); tri = V[f][OF_]; ma, ia, u, v = ray(x, nn, tri, .03, 0); mb, ib, u2, v2 = ray(x, -nn, tri, far, 1); wrong = mb >= 0; i = torch.nonzero(wrong | ((ma >= 0) & (ma < GAPW + .003)))[:, 0]; w = wrong[i]; k = torch.where(w, ib[i], ia[i]); uu = torch.where(w, u2[i], u[i]); vv = torch.where(w, v2[i], v[i])
        F_.append(torch.full_like(i, f)); S_.append(i); I_.append(OF_[k]); B_.append(torch.stack([1 - uu - vv, uu, vv], 1)); D_.append(nn[i]); T_.append(torch.where(w, -mb[i], ma[i]))
    return tuple(torch.cat(a) for a in (F_, S_, I_, B_, D_, T_))
LVt, LHt = tt(LV), tt(LH); LD1t, LD2t = tt(LD1), tt(LD2)
def target(name, R, p):
    """where hips, thighs and shins carry the cloth"""
    M = R[:, PEL] @ BR[PEL].T; hang = np.einsum('nab,ckb->ncka', M, SK - Bp[PEL]) + p[:, PEL][:, None, None]; by = lambda b: np.einsum('nab,ckb->ncka', R[:, ix[b]] @ BR[ix[b]].T, SK - Bp[ix[b]]) + p[:, ix[b]][:, None, None]
    z, y = SK[..., 2], SK[..., 1]; wl = ss(-.085, .085, SK[..., 0])[None, ..., None]; wc = (ss(.56, .37, z) * EN('CALF', .8))[None, ..., None]; wp = ss(.66, .885, z)[None, ..., None]; fr = (ss(-.01, -.09, y) * ss(.56, .40, z) * EN('PLUMB', .65))[None, ..., None]; q = {}
    for s in 'LR':                                             # in front the cloth hangs plumb from the knee, behind it goes with the shin
        i = ix[f'B_{s}_Thigh']; zk = np.maximum(z, .50); top = np.stack([SK[..., 0], y, zk], -1); pl = np.einsum('nab,ckb->ncka', R[:, i] @ BR[i].T, top - Bp[i]) + p[:, i][:, None, None] + np.stack([0 * z, 0 * z, z - zk], -1)[None]; q[s] = (by(f'B_{s}_Thigh') * (1 - wc) + by(f'B_{s}_Calf') * wc) * (1 - fr) + pl * fr
    return (q['L'] * wl + q['R'] * (1 - wl)) * (1 - wp) + hang * wp, hang
def late(X, loop):
    """the lower the cloth the later it follows: 0 to LAG frames"""
    n = len(X); o = X.copy(); tn = np.arange(n, dtype=float)
    for k in range(1, NP):
        tau = EN('LAG', 1.) * [0, .15, .45, .8, 1.][k]; a = tn - tau
        if loop: a = np.mod(a, n - 1)
        else: a = np.maximum(a, 0)
        i = np.minimum(a.astype(int), n - 2); u = (a - i)[:, None, None]; o[:, :, k] = X[i, :, k] * (1 - u) + X[i + 1, :, k] * u
    return o
def solve(name, R, p, START, T=None, floor=None, rounds=None, dS=None):
    loop = name in LOOP; T_, hang = target(name, R, p); T = late(T_, loop) if T is None else T; n = len(R)
    if dS is not None: T = T + dS
    if loop: R, p, T, hang = R[:-1], p[:-1], T[:-1], hang[:-1]
    m = len(R); Vb = bodies(R, p); Mp, pp = tt(R[:, PEL] @ BR[PEL].T), tt(p[:, PEL]); Tt, h0 = tt(T), tt(hang[:, :, 0]); Tt[:, :, 0] = h0; tn = np.arange(m) / 30
    pin = np.zeros(m) if loop or START is None else (np.maximum(1 - ss(0, .07, tn), 0 if name == 'Death' else ss(tn[-1] - .07, tn[-1], tn))); pin = tt(pin)[:, None, None, None]; S0 = tt(START) if START is not None else None
    D = torch.zeros((m, C, NP - 1, 3), dtype=DTY, requires_grad=True); WT = tt([.10, .06, .05, .05]) * EN('WT', 2. if name == 'Death' else 1.); diff2 = (lambda a: torch.roll(a, -1, 0) - 2 * a + torch.roll(a, 1, 0)) if loop else (lambda a: a[2:] - 2 * a[1:-1] + a[:-2]); diff1 = (lambda a: torch.roll(a, -1, 0) - a) if loop else (lambda a: a[1:] - a[:-1])
    bs = np.linalg.norm(np.diff(np.concatenate([p, p[:1]]) if loop else p, axis=0)[:, [ix[f'B_{s}_{x}'] for s in 'LR' for x in ('Thigh', 'Calf', 'Foot')]], axis=2).max(1) * 1000; WS = tt(1 + EN('STILL', 14.) * np.exp(-(gaussian_filter1d(bs, 1., mode='wrap' if loop else 'nearest') / 6.) ** 2) + (200. * (np.arange(len(bs)) >= 40) if name == 'Death' else 0))[:, None, None, None]      # while hips and legs are still, moving by itself costs far more
    def pos(): return torch.cat([h0[:, :, None], Tt[:, :, 1:] + D], 2)
    def energy(ct, wr, kc):
        X = pos(); e = {}; mm = 1000.; q = X[:, :, 1:] - X[:, :, :-1]; e['len'] = 12 * ((torch.linalg.norm(q, dim=-1) - LVt[None]) * mm).pow(2).sum(); l = torch.linalg.norm(X[:, 1:] - X[:, :-1], dim=-1)[:, :, 1:] / LHt[None, :, 1:]; e['wide'] = (torch.relu(l - EN('WIDE', 1.05)) * 160).pow(2).sum() * 4 + (torch.relu(.86 - l) * 160).pow(2).sum() * 1.
        d1 = torch.linalg.norm(X[:, 1:, 1:] - X[:, :-1, :-1], dim=-1) / LD1t; d2 = torch.linalg.norm(X[:, :-1, 1:] - X[:, 1:, :-1], dim=-1) / LD2t; e['shear'] = ((torch.relu(d1 - 1.06) * 160).pow(2) + (torch.relu(d2 - 1.06) * 160).pow(2) + (torch.relu(.85 - d1) * 160).pow(2) + (torch.relu(.85 - d2) * 160).pow(2)).sum()
        Do = D * mm; Dz = torch.cat([torch.zeros_like(Do[:, :, :1]), Do], 2); e['pull'] = (Do.pow(2) * WT[None, None, :, None]).sum() * .2; e['even'] = EN('WE', .04) * ((Dz[:, 2:] - 2 * Dz[:, 1:-1] + Dz[:, :-2]).pow(2).sum() + (Dz[:, :, 2:] - 2 * Dz[:, :, 1:-1] + Dz[:, :, :-2]).pow(2).sum() * .5)
        e['pair'] = EN('WP', .04) * ((Dz[:, 0] * .787 + 0 * Dz[:, 1] + .213 * Dz[:, 0] - (.213 * Dz[:, 9] + .787 * Dz[:, 10])).pow(2).sum() + (Dz[:, 2] - Dz[:, 11]).pow(2).sum()); V = skinned(X, Mp, pp); e['jerk'] = EN('WA', .05 if name == 'Sprint' else .10) * (diff2(V) * mm).pow(2).sum(); e['own'] = EN('WV', .10) * (WS * (diff1(D) * mm).pow(2)).sum(); e['grav'] = EN('WG', .0) * mm * V[..., 2].sum()
        if S0 is not None: e['pin'] = 3 * (pin * (X - S0[None]) * mm).pow(2).sum()
        if ct is not None and len(ct[0]): x = (V[ct[0][:, None], SI[ct[1]]] * SB[ct[1]][..., None]).sum(1); e['leg'] = kc * (torch.relu(((ct[2] - x) * ct[3]).sum(-1)) * mm).pow(2).sum()
        if wr is not None and len(wr[0]): x = (V[wr[0][:, None], II[wr[1]]] * IB[wr[1]][..., None]).sum(1); y = (V[wr[0][:, None], wr[2]] * wr[3][..., None]).sum(1); e['wrap'] = kc * (torch.relu(GAPW - ((y - x) * wr[4]).sum(-1)) * mm).pow(2).sum()
        if floor is not None: e['floor'] = 2 * (torch.relu(floor - V[..., 2]) * mm).pow(2).sum()
        return e
    K = rounds or int(EN('RND', 60 if name == 'Death' else 40)); HC, HW = [], []
    for it in range(K):
        with torch.no_grad(): X = pos(); V = skinned(X, Mp, pp); N = outward(X)
        t_ = time.time(); ct = leg_contacts(V, N, Vb, EN('RAYD', .045) if name == 'Death' else .085); wr = wrap_contacts(V, N, EN('RAYW', .025) if name == 'Death' and it > K * EN('RAYS', .45) else .06); HC.append(ct); HW.append(wr); del HC[:-3], HW[:-3]; now = wr[5]; ct = tuple(torch.cat(q) for q in zip(*HC)); wr = tuple(torch.cat(q) for q in zip(*HW)); TM[0] += time.time() - t_; kc = .3 + EN('KC', {'Sprint': 40., 'Death': 20.}.get(name, 20.)) * ss(0, .8, it / max(K - 1, 1)) ; opt = torch.optim.LBFGS([D], lr=1, max_iter=18 if it < K - 1 else 40, history_size=12, line_search_fn='strong_wolfe')
        def clo(): opt.zero_grad(); L = sum(energy(ct, wr, kc).values()); L.backward(); return L
        t_ = time.time(); opt.step(clo); TM[1] += time.time() - t_
        if it % 8 == 0 or it == K - 1:
            with torch.no_grad(): e = energy(ct, wr, kc); print(f'   {name} {it}', {k: round(float(v)) for k, v in e.items()}, 'in leg mm', round(1000 * float((((ct[2] - (V[ct[0][:, None], SI[ct[1]]] * SB[ct[1]][..., None]).sum(1)) * ct[3]).sum(-1)).max()) if len(ct[0]) else 0, 1), 'layers', round(1000 * float(now.min()), 1) if len(now) else '-', int((now < 0).sum()), 'seconds', round(TM[0]), round(TM[1]), flush=True)
    with torch.no_grad(): X = pos().numpy()
    return np.concatenate([X, X[:1]]) if loop else X
import time; TM = [0., 0.]
if __name__ == '__main__':
    d = dict(np.load(P / 'work/clips_body.npz')); old = np.load(P / 'work/clips.npz'); SF = P / 'work/drape_start.npz'; names = [c for c in (ARGV or ['Standing', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death'])]; o = {}
    if 'Standing' in names or not SF.exists():
        R, p = d['Standing|R'][:1], d['Standing|p'][:1]; X0 = np.load(P / 'work/cloth_start.npz')['X'][None]; X = solve('Start', R, p, None, T=X0.copy()); np.savez(SF, X=X[0], T=late(target('Start', R, p)[0].repeat(2, 0), False)[0]); print('start moved mm', round(1000 * float(np.abs(X - X0).max()), 1))
    S = np.load(SF); START = S['X']; dS = (START - S['T'])[None]
    if 'Standing' in names:                                    # every other clip starts and ends in the first frame of Standing
        X = solve('Standing', d['Standing|R'], d['Standing|p'], START, dS=dS); np.savez(P / 'work/drape_Standing.npz', X=X); START = X[0]; names.remove('Standing'); np.savez(SF, X=START, T=S['T']); dS = (START - S['T'])[None]
    for c in names:
        R, p = d[c + '|R'], d[c + '|p']
        if c == 'Death':                                       # she falls and lies: the cloth wants to go where the accepted simulation had it (work/death_cloth.npz), smoothed over time
            X = np.load(P / 'work/death_cloth.npz')['X']; pr = p[:, PEL][:, None, None]; tn = np.arange(len(X), dtype=float); sg = EN('DS', 2.2); Y = gaussian_filter1d(X - pr, sg, axis=0, mode='nearest') + pr; w = ss(0, 6, tn)[:, None, None, None]; T_ = target(c, R, p)[0] + dS; X = solve(c, R, p, START, T=T_ * (1 - w) + Y * w, floor=.004); np.savez(P / f"work/drape_{c}{os.environ.get('DR_TAG', '')}.npz", X=X); continue
        X = solve(c, R, p, START, dS=dS); np.savez(P / f"work/drape_{c}{os.environ.get('DR_TAG', '')}.npz", X=X)
