"""Step 3: what hangs on the finished body motion. work/clips_body.npz -> work/sim_<clip>.npz; "sim.py merge" -> work/clips.npz. sim.py [clips]
Feather cape, loin cloth before and behind, cords at the hips, cords at the spear. Each net of joints is a sheet with fixed lengths down, a little play across and a stiffness against bending; the collision points are the drawn vertices themselves (same weights as in the game), against the posed body, shield and spear, with the surface moved between the frames, so that a fast leg cannot jump through the cloth."""
import sys, os, math
from anim import *
import skel
from proxy import PV, PLEG, PHIP, pskin
from geo import Mesh, tri
d = dict(np.load(P / 'work/clips_body.npz')); ALL = [c for c in ('Standing', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Cast', 'Hit', 'Fidget', 'Death') if c + '|R' in d]; LOOP = ('Standing', 'Walk2', 'Jog', 'Sprint'); I3 = np.eye(3)
CH = {n: np.asarray(q, float) for n, par, q in skel.chains()}
for n in 'AB': i = [ix[f'B_Tassel{n}{k}'] for k in (1, 2, 3)]; q = Bp[i]; CH[f'B_Tassel{n}'] = np.vstack([q, q[-1] + unit(q[-1] - q[-2]) * .13])
WIDE = float(os.environ.get('WIDE', .82)); SOFT = float(os.environ.get('SOFT', .5)); DRAG = float(os.environ.get('DRAG', 4.))
FL_ = [float(x) for x in os.environ.get('FLAP', '.02,.90,-3,1.2,8,.5,2.2').split(',')]      # Death: the front flap drifts sideways (from s, to s, m/s) onto the thigh that rises under it, its weight and its drag; then the share of the drift that stands for friction, and the full weight
FRIC = float(os.environ.get('FRIC', 15))      # what lies does not slide any more, it only sinks
class Net:
    """names: chains side by side; par: the joint it hangs on; hint: the way out of the body in the parent's rest axes"""
    def __init__(s, names, par, parts, stiff, plumb, drag, hint=None, wide=(.80, 1.04), gap=.005, top=None):
        s.names, s.par, s.stiff, s.plumb, s.drag, s.hint, s.wide, s.gap = names, ix[par], stiff, plumb, drag, hint, wide, gap; s.X0 = np.stack([CH[n] for n in names]); s.C, s.N = s.X0.shape[:2]; s.LV = np.linalg.norm(np.diff(s.X0, axis=1), axis=2); s.LH = np.linalg.norm(np.diff(s.X0, axis=0), axis=2) if s.C > 1 else None; s.J = np.array([[ix[f'{n}{k + 1}'] for k in range(s.N - 1)] for n in names])
        s.v = np.nonzero(np.isin(PT if any('.' in x for x in parts) else BASE, parts) & (r.W[:, s.J.ravel()].sum(1) > .05))[0]; W = r.W[s.v][:, s.J.ravel()].reshape(-1, s.C, s.N - 1); s.W = W; s.w0 = 1 - W.sum((1, 2)); A = np.zeros((len(s.v), s.C, s.N)); A[..., 1:] += W * .65; A[..., :-1] += W * .35; A[..., 0] = 0; s.A = A.reshape(len(s.v), -1); s.F0 = s.frames(s.X0[None])[0]; s.V0 = r.V[s.v]; s.need = np.full(len(s.v), gap); s.behind = None; s.side = 'HipCord' in parts; s.fold = .975 if names[0].startswith('B_Tassel') else .87; s.free = names[0].startswith('B_LoinF'); s.w0 = np.clip((.21 - (.10 + .22 * (s.X0[:, 0, 2].mean() - s.V0[:, 2]) / (s.X0[:, 0, 2] - s.X0[:, 1, 2]).mean())) / .16, 0, 1) if s.free else s.w0;      # sewn on
        s.hangs = 0.; s.heavy = 2.2 if names[0].startswith('B_Loin') else 2. if names[0].startswith('B_Cord') else 1.; s.reach = .035 if 'Cape' in parts else .11      # a feather that dips into the top of the shoulder must not be thrown backwards through the whole shoulder
        s.fin = 14 if 'Cape' in parts else 5; s.calm = .8 if 'Cape' in parts else 1.1
    def frames(s, X):
        dn = unit(X[..., 1:, :] - X[..., :-1, :])
        if s.C == 1: return None if len(X) == 0 else np.stack([dn, dn * 0, dn * 0], -1)
        m = (X[..., 1:, :] + X[..., :-1, :]) / 2; ac = np.stack([m[..., min(c + 1, s.C - 1), :, :] - m[..., max(c - 1, 0), :, :] for c in range(s.C)], -3); ac = unit(ac - dn * (ac * dn).sum(-1, keepdims=True)); return np.stack([dn, ac, np.cross(dn, ac)], -1)
    def turns(s, X, M):
        """world turn of every joint against its rest pose, for X (n,C,N,3), parent turns M (n,3,3)"""
        if s.C > 1: return s.frames(X) @ np.swapaxes(s.F0, -1, -2)[None]
        o = []; prev = M
        for k in range(s.N - 1): a = np.einsum('nab,b->na', prev, unit(s.X0[0, k + 1] - s.X0[0, k])); b = unit(X[:, 0, k + 1] - X[:, 0, k]); c = np.cross(a, b); l = np.linalg.norm(c, axis=1); an = np.arctan2(l, (a * b).sum(1)); prev = Ro.from_rotvec(c / np.maximum(l, 1e-9)[:, None] * an[:, None]).as_matrix() @ prev; o.append(prev)
        G = np.stack(o, 1); n = len(G)
        for k in range(s.N - 1 if n > 2 else 0):               # a single cord: its twist is carried on from frame to frame, never jumps, and ends where the rest pose wants it
            b = unit(X[:, 0, k + 1] - X[:, 0, k]); want = G[-1, k].copy(); Q = [G[0, k]]
            for f in range(1, n): c = np.cross(b[f - 1], b[f]); l = np.linalg.norm(c); Q.append(Ro.from_rotvec(c / max(l, 1e-9) * math.atan2(l, float(b[f - 1] @ b[f]))).as_matrix() @ Q[-1])
            left = float(Ro.from_matrix(want @ Q[-1].T).as_rotvec() @ b[-1]); G[:, k] = Ro.from_rotvec(b * (left * np.linspace(0, 1, n))[:, None]).as_matrix() @ np.array(Q)
        return G[:, None]
    def verts(s, X, M, body):
        """drawn vertices for one frame; body: where the body's own share of the skin puts them"""
        G = s.turns(X[None], M[None])[0]; q = np.einsum('ckab,vckb->vcka', G, s.V0[:, None, None] - s.X0[None, :, :-1]) + X[None, :, :-1]; return (q * s.W[..., None]).sum((1, 2)) + body
    def body(s, R, p):
        """share of the vertices that hangs on body joints, n frames"""
        W = r.W[s.v].copy(); W[:, s.J.ravel()] = 0; T = R @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', T, Bp); return np.einsum('vj,njab,vb->nva', W, T, s.V0) + np.einsum('vj,nja->nva', W, t)
    def solve(s, X, h, M, T, hintT, floor, it=8, col=True, body=None):
        s.acc = np.zeros_like(X)
        for q in range(it):
            for k in range(s.N - 1):                           # against bending: each link wants the angle it was made with against the one above
                if s.stiff[k]:
                    g = (X[:, k] - X[:, k - 1]) if k else None; a0 = s.X0[:, k + 1] - s.X0[:, k]
                    if k == 0: want = X[:, 0] + a0 @ M.T
                    else: b0 = unit(s.X0[:, k] - s.X0[:, k - 1]); b1 = unit(g); w0 = b0 @ M.T; c = np.cross(w0, b1); l = np.linalg.norm(c, axis=1); an = np.arctan2(l, (w0 * b1).sum(1)); want = X[:, k] + np.einsum('cab,cb->ca', Ro.from_rotvec(c / np.maximum(l, 1e-9)[:, None] * an[:, None]).as_matrix(), a0 @ M.T)
                    X[:, k + 1] += (want - X[:, k + 1]) * s.stiff[k] / it * 2
            for k in range(1, s.N - 1 if s.hangs else 0): X[:, k + 1] += (X[:, k] + s.LV[:, k, None] * np.array([0, 0, -1.]) - X[:, k + 1]) * s.hangs * k      # the lower half hangs from the knee instead of sticking out beyond it
            for k in range(s.N - 1): e = X[:, k + 1] - X[:, k]; l = np.maximum(np.linalg.norm(e, axis=1), 1e-9); c = ((l - s.LV[:, k]) / l)[:, None] * e; X[:, k + 1] -= c * (1. if k == 0 else .65); X[:, k] += c * (0 if k == 0 else .35)
            if s.C > 1:
                for c in range(s.C - 1): e = X[c + 1, 1:] - X[c, 1:]; l = np.maximum(np.linalg.norm(e, axis=1), 1e-9); L = s.LH[c, 1:]; t_ = np.clip(l, L * s.wide[0], L * s.wide[1]); q_ = ((l - t_) / l)[:, None] * e * .5; X[c + 1, 1:] -= q_; X[c, 1:] += q_
            for k in range(s.N - 2):                           # no link folds back on the one above by more than some 60 degrees
                e = X[:, k + 2] - X[:, k]; l = np.maximum(np.linalg.norm(e, axis=1), 1e-9); m = s.fold * (s.LV[:, k] + s.LV[:, k + 1]); c = (np.maximum(m - l, 0) / l)[:, None] * e; top = 0 if k == 0 else .3; X[:, k + 2] += c * (1 - top); X[:, k] -= c * top
            if s.C > 1:                                        # the chains stay side by side: none crosses its neighbour
                H = M[:, 0]
                for c in range(s.C - 1): lack = np.maximum(.45 * s.LH[c, 1:] - (X[c + 1, 1:] - X[c, 1:]) @ H, 0)[:, None] * H * .5; X[c + 1, 1:] += lack; X[c, 1:] -= lack
            if col and q in (it // 2, it - 1): Xo = X; X, _ = s.push(X, M, T, hintT, floor, body); s.acc += X - Xo
        for k in range(s.N - 1): e = X[:, k + 1] - X[:, k]; X[:, k + 1] = X[:, k] + e / np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None] * s.LV[:, k, None]
        return X
    def push(s, X, M, T, hintT, floor, body, k=1.1, lim=.03):
        Y = s.verts(X, M, body); dd, i, q, _, nn = T.near(Y, .10); so = ((Y - q) * nn).sum(1); real = np.abs(so) > .5 * dd; so = np.where((i < 0) | ~real, 9, np.where(so < 0, -dd, dd)); mv = np.where((so < s.need)[:, None], nn * (s.need - so)[:, None], 0.)
        if s.hint is not None:                                 # a leg that has come through: the cloth goes out on its own side
            H = M @ s.hint; on = s.hok; t, j, _ = hintT.ray(Y, H, s.reach); hit = np.nan_to_num(t, nan=9.) < s.reach; nh = hintT.fn[np.maximum(j, 0)] @ H; hit &= on & (nh > .15) & (so < 0); mv[hit] = H * (np.nan_to_num(t[hit]) + s.need[hit])[:, None]
        if s.side: mv[:, 2] = np.minimum(mv[:, 2], 0)          # a raised thigh pushes the cords aside, never up into the air
        mv[:, 2] = np.maximum(mv[:, 2], floor - Y[:, 2]); mv[s.w0 > (.6 if s.side else .45)] = 0; a = np.linalg.norm(mv, axis=1); on = a > 0; w = 1000 * float(np.minimum(a, 9)[on].max()) if on.any() else 0.
        if on.any():                                           # the least movement of the joints that frees each point, averaged over the points a joint carries
            mv *= np.minimum(1, lim / np.maximum(a, 1e-9))[:, None]; A = s.A[on]; S_ = np.maximum((A ** 2).sum(1), .12); dx = (((A ** 2 / S_[:, None]).T @ mv[on]) / (A.sum(0) + .15)[:, None]).reshape(X.shape); dx[:, 0] = 0; X = X + dx * k
        if s.behind is not None: q = (X - X[:, :1].mean(0)) @ M; miss = np.maximum(s.behind - q[..., 1], 0); miss[:, 0] = 0; X = X + (miss[..., None] * np.array([0, 1., 0])) @ M.T
        return X, w
def gearmesh(n):
    V_, F_, o = [], [], 0
    for k_, (x, f, _) in Mesh.load(P / f'work/{n}.npz').p.items():
        if not k_.startswith('Strap'): V_.append(x); F_.append(tri(f) + o); o += len(x)
    return np.vstack(V_), np.vstack(F_)
SV, SF = gearmesh('spear'); BV, BF = gearmesh('buckler'); nb = len(r.V); PO = nb + len(SV) + len(BV); fc = lambda *b: F[np.isin(BASE[F[:, 0]], b)]
_j = lambda *k: r.W[:, [i for i, x in enumerate(NM) if x.startswith(k)]].sum(1)
LEGW = _j('B_L_Thigh', 'B_L_Calf', 'B_R_Thigh', 'B_R_Calf'); LEG = np.vstack([F[(BASE[F[:, 0]] == 'Skin') & (LEGW[F].min(1) > .55)], PLEG + PO]); HEADW = _j('B_Head')
SK_ = fc('Skin'); SK_ = SK_[HEADW[SK_].max(1) < .5]; BODY = {'cape': np.vstack([SK_, PHIP + PO, BF + nb + len(SV)]), 'loin': np.vstack([SK_[(r.V[SK_][:, :, 2].max(1) < 1.0) & (np.maximum(ARM['L'], ARM['R'])[SK_].max(1) < .3)], PLEG + PO]), 'cord': SK_[(r.V[SK_][:, :, 2].max(1) < 1.1) & (np.maximum(ARM['L'], ARM['R'])[SK_].max(1) < .3)], 'tas': np.vstack([SK_[LEGW[SK_].min(1) > .3], BF + nb + len(SV), SF + nb])}
TOR = F[(BASE[F[:, 0]] == 'Skin') & (np.maximum(ARM['L'], ARM['R'])[F].max(1) < .3) & (r.V[F].min(1)[:, 2] > .86) & (HEADW[F].max(1) < .1)]
B_, F_ = np.array([0, 1., .0]), np.array([0, -1., 0])
NETS = [('cape', Net(['B_Cape' + c for c in 'ABCDE'], 'B_Spine1', ['Cape', 'CapeUnder'], [.06, .010, .006, .005], .0, 5.5, B_, (.86, 1.06), .004), TOR), ('loin', Net(['B_LoinF' + c for c in 'ABC'], 'B_Pelvis', ['Loin'], [.12, .030, .020, .015], .0, 5., F_, (.82, 1.04), .004), LEG), ('loin', Net(['B_LoinB' + c for c in 'ABC'], 'B_Pelvis', ['Loin'], [.12, .030, .020, .015], .0, 5., B_, (.82, 1.04), .004), LEG)] + [('cord', Net([f'B_Cord{s}'], f'B_{s}_Thigh', ['HipCord', 'HipBead'], [.01, .004], .0, 9., np.array([1. if s == 'L' else -1., 0, 0]), gap=.003), LEG) for s in 'LR'] + [('tas', Net([f'B_Tassel{s}'], 'Spear', [f'Tassel{s}.cord', f'Tassel{s}.feather'], [.0, .30, .40], .0, 6., None, gap=.004), None) for s in 'AB']
def allv(R, p): X = r.skin(R, p); js, jb = ix['Spear'], ix['Buckler']; return np.concatenate([X, np.einsum('nab,vb->nva', R[:, js], SV) + p[:, js][:, None], np.einsum('nab,vb->nva', R[:, jb], BV) + p[:, jb][:, None], pskin(R, p)], 1)
def rel(R, j): return R[:, j] @ BR[j].T
def rest_need(kind, s, hF):
    """no point is asked to stand further off than it was modelled, and a point that lies in or under the body where it is sewn on is never taken for one a leg has come through"""
    T = Tree(np.vstack([r.V, SV + 50, BV + 60, PV]), BODY[kind]); dd, i, q, _, nn = T.near(s.V0, .10); so = ((s.V0 - q) * nn).sum(1); so = np.where(i < 0, 9, np.where(so < 0, -dd, dd)); s.need = np.minimum(s.gap, so - .0005)
    if kind == 'cord': s.need = np.where(s.w0 < .6, s.gap, s.need)      # the cords below their knot have to clear the thigh, however they were modelled
    if s.hint is None: return
    H = Tree(np.vstack([r.V, SV + 50, BV + 60, PV]), hF); s.hok = (s.w0 < .35) & (so > -.001)
    for a in np.radians([-12, 0, 12]): t, j, _ = H.ray(s.V0 - s.hint * .012, rx([a])[0] @ s.hint, .30); s.hok &= ~(np.isfinite(t) & (H.fn[np.maximum(j, 0)] @ s.hint > 0))
    print('   ', s.names[0], 'points', len(s.v), 'that may be pushed through', int(s.hok.sum()))
for k_, s_, h_ in NETS: rest_need(k_, s_, h_)
_c = NETS[0][1]; _y = Tree(r.V, TOR).ray(_c.X0.reshape(-1, 3) * [1, 0, 1] + [0, .6, 0], (0, -1, 0), .7)[0].reshape(_c.C, _c.N); _c.behind = np.where(np.isfinite(_y), .6 - np.nan_to_num(_y) + .002, _c.X0[..., 1] - np.array([.0, .012, .025, .035, .045])) - _c.X0[:, 0].mean(0)[1]      # beside the back: hardly in front of its modelled place
_c.behind = np.minimum(_c.behind, _c.X0[..., 1] - _c.X0[:, 0].mean(0)[1])      # the cape never comes through to the front of the back
def run(name, R, p, loop, v, start, back):
    n = len(R); VA = allv(R, p); rep = []; pn = p.copy()
    for num, (kind, s, hF) in enumerate(NETS):
        keep = (s.stiff, s.fold); soft = name == 'Death' and kind in ('loin', 'cord')
        if soft: s.stiff = [.5 * (kind == 'loin')] + [x * .01 for x in s.stiff[1:]]; s.fold = .74      # lying down the cloth sinks between the legs and on the floor; with the stiffness of the upright clips it stood out like a board
        elif kind == 'loin': s.stiff = [x * SOFT for x in s.stiff]; s.drag = DRAG; s.wide = (WIDE, 1.04)
        s.hangs = float(os.environ.get('HANGS', .008 if name in ('Walk2', 'Standing') else .0025)) if kind == 'loin' and not soft else 0.
        SUB = 12 if name in ('Jog', 'Sprint', 'Attack') else 8; dt = 1 / 30 / SUB; M = rel(R, s.par); hang = np.einsum('nab,cdb->ncda', M, s.X0 - Bp[s.par]) + p[:, None, None, s.par]; BD = s.body(R, p)
        if s.free:                                             # the cloth's upper edge: where a thigh rises it goes forward (behind: back) with it, smoothly
            H = np.einsum('nab,b->na', M, s.hint); up_ = np.zeros((n, s.C))
            for f in range(n): t_, _, _ = Tree(VA[f], hF).ray(hang[f, :, 0] + H[f] * .16, -H[f], .16); up_[f] = np.nan_to_num(.16 - t_, nan=-1.)
            t_, _, _ = Tree(np.vstack([r.V, SV + 50, BV + 60, PV]), hF).ray(s.X0[:, 0] + s.hint * .16, -s.hint, .16); up_ = np.maximum(up_ - np.nan_to_num(.16 - t_, nan=-.020)[None], 0)      # only what the thigh rises above its standing place
            up_ = np.minimum(up_, .004 if soft else .025 if num == 1 else .008); up0 = up_.copy(); up_ = np.maximum(gaussian_filter1d(np.concatenate([up_[:-1]] * 3 + [up_[-1:]]), 1.2, axis=0)[n - 1:2 * n - 1] if loop else gaussian_filter1d(up_, 1.2, axis=0, mode='nearest'), 0) * 1.1; print('   ', name, s.names[0], 'upper edge goes out by mm, most', (1e3 * up_.max(0)).round().tolist(), flush=True); hang = hang + (H[:, None] * up_[..., None])[:, :, None]
        order = ([*range(n - 1)] * (4 if name != 'Standing' else 2) + [n - 1]) if loop else [*range(n)]; X = hang[0].copy() if start is None else start[num].copy(); Vl = np.zeros_like(X); out = np.zeros((n,) + X.shape); FL = (.012 if soft and num == 1 else .004) if kind != 'cape' else .003; TT = {}
        def tree(f0, f1, u):
            k = (f0, f1, round(u * 4)); 
            if k not in TT: x = VA[f0] * (1 - k[2] / 4) + VA[f1] * (k[2] / 4); TT[k] = (Tree(x, BODY[kind]), Tree(x, hF) if hF is not None else None); [TT.pop(next(iter(TT))) for _ in range(len(TT) - 40)]
            return TT[k]
        def step(f0, f1, u, X, Vl, settle=False):
            m = lambda a: a[f0] * (1 - u) + a[f1] * u; h = m(hang); Mu = mix(M[f0:f0 + 1], M[f1], u)[0] if u and f0 != f1 else M[f0]; now = m(np.arange(n) / 30.); fly = float(ss(FL_[0], FL_[0] + .10, now) * (FL_[5] + (1 - FL_[5]) * ss(FL_[1], FL_[1] - .20, now))) if soft and s.free else 0.; s.heavy = FL_[3] + (FL_[6] - FL_[3]) * float(ss(FL_[1] - .20, FL_[1], now)) if soft and s.free else s.heavy; lie = float(ss(FL_[1], FL_[1] + .2, now)); fly *= 1 - lie; s.drag = FL_[4] + (FRIC - FL_[4]) * lie if soft and s.free else s.drag; wind = np.array([FL_[2] * fly, v * (.05 if s.free else .22), 0]); X1 = X + Vl * dt + (np.array([0, 0, -9.8 * s.heavy]) - s.drag * (Vl - wind)) * dt * dt; X1[:, 0] = h[:, 0]; T, hT = tree(f0, f1, u); X1 = s.solve(X1, h, Mu, T, hT, FL, body=m(BD)); V2 = (X1 - s.acc * .8 - X) / dt; sp = np.linalg.norm(V2, axis=2, keepdims=True); vm = 1.6 if settle else 3.0 if kind == 'cord' else 2.4 if kind == 'tas' else 5.; V2 *= np.minimum(1, vm / np.maximum(sp, 1e-9)); V2[..., 2] = np.where((V2[..., 2] > 0) & (kind == 'loin'), V2[..., 2] * .80, V2[..., 2]); V2[..., 1] = np.where((V2[..., 1] < 0) & s.free, V2[..., 1] * .88, V2[..., 1]); return X1, V2 * (.9 if settle else 1.)
        for q in range(120 if start is None else 0): X, Vl = step(0, 0, 0., X, Vl, True)
        for c, f in enumerate(order):
            if c:
                f0 = order[c - 1]; f1 = f if f > f0 else n - 1
                for q in range(SUB): X, Vl = step(f0, f1, (q + 1) / SUB, X, Vl)
            out[f] = X
        if loop: gp = out[-1] - out[0]; w = np.linspace(-.5, .5, n)[:, None, None, None]; out = out - gp[None] * w; gapm = 1e3 * float(np.linalg.norm(gp, axis=-1).max())
        t = np.arange(n) / 30; loc_ = np.einsum('nba,ncdb->ncda', M, out - p[:, None, None, s.par])
        if start is not None:
            l0 = (start[num] - p[0, s.par]) @ M[0]; w_top = np.einsum('nba,ncb->nca', M, hang[:, :, 0] - p[:, None, s.par]); w = np.maximum(1 - ss(0, .10, t), ss(t[-1] - .22, t[-1] - .01, t) if back else 0)[:, None, None, None]; loc_ = loc_ * (1 - w) + l0[None] * w; loc_[:, :, 0] = w_top if s.free else loc_[:, :, 0]
        g_ = lambda x, a: tile(x, a) if loop else gaussian_filter1d(x, a, axis=0, mode='nearest'); keep0, keep1 = loc_[0].copy(), loc_[-1].copy(); loc_ = g_(loc_, s.calm)
        if not loop: loc_[0] = keep0; loc_[-1] = keep1
        wst = np.zeros(n)
        for rd in range(3):                                    # the finished frames once more against the drawn body, a little smoothing between
            for f in range(n):
                Z = loc_[f] @ M[f].T + p[f, s.par]; T, hT = tree(f, f, 0.); fix = start is not None and (f == 0 or (back and f == n - 1))
                for q in range(0 if fix else s.fin):
                    Z, w = s.push(Z, M[f], T, hT, FL, BD[f], 1.1, .02)
                    for k in range(s.N - 1): e = Z[:, k + 1] - Z[:, k]; Z[:, k + 1] = Z[:, k] + e / np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None] * s.LV[:, k, None]
                    if w < 1: break
                wst[f] = s.push(Z, M[f], T, hT, FL, BD[f])[1]; loc_[f] = (Z - p[f, s.par]) @ M[f]
            if rd < 2: a, b = loc_[0].copy(), loc_[-1].copy(); loc_ = g_(loc_, .7); loc_[0], loc_[-1] = (a, b) if not loop else (loc_[0], loc_[-1])
        if loop: loc_[-1] = loc_[0]
        out = np.einsum('nab,ncdb->ncda', M, loc_) + p[:, None, None, s.par]
        if name != 'Standing':                                     # what hangs swings, it never whips: links that turn faster than LIM degrees a frame are evened out over their neighbour frames, the thigh keeps pushing the cloth
            LIM = 27.; big = lambda D: np.degrees(np.arccos(np.clip((D[1:] * D[:-1]).sum(-1), -1, 1))); fold_ = lambda D: np.degrees(np.linalg.norm(np.diff(np.diff(D, axis=2), axis=0), axis=-1)) if D.shape[2] > 1 else np.zeros((len(D) - 1, 1, 1)); first = 0      # fold_: two neighbour links that swing against each other
            for it in range(60):
                D = np.diff(out, axis=2); D = unit(D); a = big(D); first = max(first, float(a.max())) if it == 0 else first
                if a.max() < LIM and fold_(D).max() < 31: break
                m = np.zeros(n); b_ = (a.max((1, 2)) > LIM - 3) | (fold_(D).max((1, 2)) > 29); m[1:][b_] = 1; m[:-1][b_] = 1; ext = 2
                if loop: m = np.clip(np.convolve(np.r_[m[:-1], m[:-1], m], np.ones(2 * ext + 1), 'same')[n - 1:2 * n - 1], 0, 1); m[-1] = m[0]
                else: m = np.clip(np.convolve(m, np.ones(2 * ext + 1), 'same'), 0, 1); m[0] = 0; m[-1] = 0 if back else m[-1]
                Ds = unit(g_(D, 1.1)); D = unit(D + m[:, None, None, None] * (Ds - D))
                for k in range(s.N - 1): out[:, :, k + 1] = out[:, :, k] + D[:, :, k] * s.LV[None, :, k, None]
                if it < 40 and (kind != 'tas' or name == 'Death'):
                    for f in np.flatnonzero(m):
                        Z = out[f]; T, hT = tree(f, f, 0.)
                        for q in range(3 if kind == 'tas' else 8):
                            Z, w = s.push(Z, M[f], T, hT, FL, BD[f], 1., .02)
                            for k in range(s.N - 1): e = Z[:, k + 1] - Z[:, k]; Z[:, k + 1] = Z[:, k] + e / np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None] * s.LV[:, k, None]
                            if w < 1: break
                        out[f] = Z
                    if loop: out[-1] = out[0] + (out[-1, :, :1] - out[0, :, :1])
            print(f'   {name} {s.names[0]:12s} fastest link {first:.0f} -> {big(unit(np.diff(out, axis=2))).max():.0f} deg a frame in {it} rounds', flush=True); loc_ = np.einsum('nba,ncdb->ncda', M, out - p[:, None, None, s.par])
        G = s.turns(out, M)
        if s.C > 1 and name != 'Standing':                         # and none twists faster: the direction across the sheet is evened out over the frames until no joint turns by more than 33 degrees
            fr_ = s.frames(out); stp = lambda G: np.degrees(np.arccos(np.clip((np.einsum('nckab,nckab->nck', G[1:], G[:-1]) - 1) / 2, -1, 1))).max(); a0 = stp(G); turn_ = lambda G: np.swapaxes(G[:, :, :-1], -1, -2) @ G[:, :, 1:]; sg = 0.
            while (stp(G) > 29 or G.shape[2] > 1 and stp(turn_(G)) > 32) and sg < 5.:
                sg += .4; ac = g_(fr_[..., 1], sg); dn = fr_[..., 0]; ac = unit(ac - dn * (ac * dn).sum(-1, keepdims=True)); G = np.stack([dn, ac, np.cross(dn, ac)], -1) @ np.swapaxes(s.F0, -1, -2)[None]
                if start is not None: G[0] = s.turns(out[:1], M[:1])[0]; G[-1] = s.turns(out[-1:], M[-1:])[0] if back else G[-1]
            wl_ = [s.push(out[f], M[f], *tree(f, f, 0.), FL, BD[f])[1] for f in range(n)]; print(f'   {name} {s.names[0]:12s} joints turn at most {a0:.0f} -> {stp(G):.0f} deg a frame; short of clear in the end mm {max(wl_):.0f} @ {int(np.argmax(wl_))}', flush=True)
        for c in range(s.C):
            for k in range(s.N - 1): R[:, s.J[c, k]] = G[:, c, k] @ BR[s.J[c, k]]
        sp = np.linalg.norm(np.diff(loc_[:, :, -1], axis=0), axis=2).max() * 30; print(f'   {name} {s.names[0]:12s} short of clear mm: worst {wst.max():.1f} @ {wst.argmax()}, frames over 6: {int((wst > 6).sum())}; tips fastest against the body {sp:.1f} m/s' + (f'; loop gap {gapm:.0f} mm' if loop else ''), flush=True); rep.append(out); s.stiff, s.fold = keep
    p = r.fk(R, p[:, 0])
    for (_, s, _), o in zip(NETS, rep):
        if s.free:
            for k in range(s.N - 1): p[:, s.J[:, k]] = o[:, :, k]
    return R, p, rep
def tile(x, a): n = len(x); return gaussian_filter1d(np.concatenate([x[:-1], x[:-1], x]), a, axis=0)[n - 1:2 * n - 1]
OUT = P / 'work/clips.npz'; TMP = P / 'work/tmp'
if __name__ == '__main__':
    if sys.argv[1:] == ['merge']:
        CL = {}
        for c in ALL: q = np.load(TMP / f'sim_{c}.npz'); CL.update({k: q[k] for k in q.files if not k.startswith('X_')})
        for k in ('R', 'p', 'KR', 'Kp'): CL['Dead|' + k] = np.repeat(CL['Death|' + k][-1:], 2, 0)
        CL['Dead|s'] = np.array([0, 1.]); np.savez(OUT, **CL); print('MERGED', sorted({k.split('|')[0] for k in CL})); sys.exit()
    for c in sys.argv[1:] or ALL:
        loop = c in LOOP; st = None
        if not loop: q = np.load(TMP / 'sim_Standing.npz'); st = [q[f'X_{i}'] for i in range(len(NETS))]
        R, p = d[c + '|R'].copy(), d[c + '|p'].copy(); v = float(d[c + '|v'][0]) if c + '|v' in d else 0.; R, p, rep = run(c, R, p, loop, v, st, c != 'Death'); o = {c + '|R': R, c + '|p': p, **{f'{c}|{k}': d[f'{c}|{k}'] for k in ('KR', 'Kp', 'v', 's') if f'{c}|{k}' in d}}
        if c == 'Standing': o |= {f'X_{i}': x[0] for i, x in enumerate(rep)}
        np.savez(TMP / f"sim_{c}{os.environ.get('SUF', '')}.npz", **o)
