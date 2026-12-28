"""Clips of the control rig -> the final skeleton, work/fin_<name>.npz (R, p, s, op): joints with the same axes are copied, twist in the forearms, fingers closed round the bow's grip or hooked on the string, coat skirt and coif as small pendulums that the thighs push. final.py [names]"""
import sys, math
import numpy as np
from pathlib import Path
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d
P = Path(__file__).resolve().parents[1]; G = dict(np.load(P / 'work/final.npz')); NM = [str(x) for x in G['names']]; IX = {n: i for i, n in enumerate(NM)}; PAR, B, BR, SRC = G['parent'], G['pos'], G['R'], G['src']; J = len(NM); V, W, F = G['v'], G['w'], G['f']; CN = [str(x) for x in np.load(P / 'work/rig.npz')['names']]
unit = lambda x: np.asarray(x, float) / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12); LR = np.array([BR[PAR[j]].T @ BR[j] if PAR[j] >= 0 else BR[j] for j in range(J)]); LP = np.array([BR[PAR[j]].T @ (B[j] - B[PAR[j]]) if PAR[j] >= 0 else B[j] for j in range(J)]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
LR[IX['B_L_Finger0']] = LR[IX['B_L_Finger0']] @ Ro.from_rotvec(np.radians([-35.6, -5.6, 47.4])).as_matrix()          # left thumb round the open side of the grip instead of up into the ring (thumbfit.py); this hand never lets go of the bow
roty = lambda d: Ro.from_rotvec(np.radians(np.asarray(d, float)).reshape(-1, 1) * [0, 1, 0]).as_matrix()
FN = lambda s, d, k: IX[f'B_{s}_Finger{d}{k or ""}']
RELAX = {0: (6, 12, 10), 1: (20, 26, 14), 2: (24, 32, 18), 3: (28, 36, 20), 4: (30, 38, 22)}; FIST = {0: (26, 40, 44), 1: (64, 78, 48), 2: (66, 82, 50), 3: (68, 82, 50), 4: (68, 80, 50)}; FLAT = {0: (-4, 4, 4), 1: (0, 8, 4), 2: (2, 8, 4), 3: (2, 9, 5), 4: (1, 10, 6)}
RELAX = {d: tuple(r + .60 * (f - r) for r, f in zip(RELAX[d], FIST[d])) for d in RELAX}          # the hanging hand is a loose fist, as on the sprite
partv = lambda f_: np.unique(F[np.isin(G['part'], [i for i, n in enumerate(map(str, G['parts'])) if f_(n)])]); RAD = {(s, d, k): None for s in 'LR' for d in range(5) for k in range(3)}
def chain(s, d, ang, H):                                   # joint frames of a finger for one hand frame H (rotation, position)
    R, p, out = H[0], H[1], []; par = IX[f'B_{s}_Hand']
    for k in range(3): j = FN(s, d, k); p = p + R @ LP[j]; R = R @ LR[j] @ roty(ang[k])[0]; out.append((R, p))
    return out
def grasp(s, eq, H, order=((1, 88), (2, 112), (3, 85)), deep=.0010, start=None):
    """Closes every finger, joint after joint, until its own mesh meets the convex body eq (in the hand's world)."""
    A = {}
    for d in range(5):
        a = [0., 0., 0.] if d else [-10., 0., 0.]
        for k in range(3):
            vs = []
            for m in range(k, 3): j = FN(s, d, m); vv = V[W[:, j] > .9]; vs.append((m, (vv - B[j]) @ BR[j]))
            hi = (55 if d == 0 else order[k][1]) - (20 if d == 0 and k == 0 else 0); best = a[k]
            for x in np.arange(a[k], hi, 2.):
                a[k] = x; C = chain(s, d, a, H); dmin = min(((q @ C[m][0].T + C[m][1]) @ eq[:, :3].T + eq[:, 3]).max(1).min() for m, q in vs if m == k or (m == k + 1))
                if dmin < -deep: break
                best = x
            a[k] = best
        A[d] = tuple(a)
    return A
HOLD = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]]); GRIPV = V[partv(lambda n: n in ('Bow.Grip',))] - B[IX['Bow']]; TURNS = np.arange(-60, 61, 15.)
def thumb(eq, A):
    """Curls of the left thumb: middle and last part lie on the grip, nothing in it, clear of the closed fingers."""
    from scipy.optimize import minimize; from scipy.spatial import cKDTree
    H = (np.eye(3), np.zeros(3)); own = lambda d, k: (V[W[:, FN('L', d, k)] > .9] - B[FN('L', d, k)]) @ BR[FN('L', d, k)]; put = lambda d, a: [own(d, k) @ c[0].T + c[1] for k, c in enumerate(chain('L', d, a, H))]; kd = cKDTree(np.concatenate([x for d in range(1, 5) for x in put(d, A[d])])); a0 = np.array([13.5, 50.4, 34.7])
    def cost(a): q = put(0, a); sd = [(v @ eq[:, :3].T + eq[:, 3]).max(1).min() for v in q]; return sum(abs(x - .0003) * 1500 for x in sd[1:]) + sum(max(0, -x) * 4000 for x in sd) + sum(max(0, .0008 - kd.query(v)[0].min()) * 2500 for v in q[1:]) + np.abs(a - a0).sum() * .01
    return tuple(min((minimize(cost, a0 + o, method='Nelder-Mead', options=dict(xatol=.1, fatol=1e-3)) for o in ([0, 0, 0], [6, -8, 4], [-6, 8, 0])), key=lambda r: r.fun).x)
def gripcurls():
    out = []
    for t in TURNS: Rb = Ro.from_rotvec([0, 0, math.radians(t)]).as_matrix() @ HOLD; q = GRIPV @ Rb.T + [-.078, 0, 0]; eq = ConvexHull(q).equations; A = grasp('L', eq, (np.eye(3), np.zeros(3))); A[0] = thumb(eq, A); out.append(A)
    return np.array([[o[d] for d in range(5)] for o in out])
from solve_hook import HOOK
def hookcurls():
    """Draw fingers: both strings (lines along the thumb direction, 12.4 mm apart along the hand, HOOK in their middle) lie in the crook: before the middle and last part, on the palm side of the first, touching and not cutting."""
    A = {}; st = np.array([[-HOOK[0] - .0062, -HOOK[1]], [-HOOK[0] + .0062, -HOOK[1]]]); need = .0078 + .0066 + .0022; import json; pt = json.load(open(P / 'work/hookpts.json')) if (P / 'work/hookpts.json').exists() else {}          # hookfit.py: the strings slant across the hand, every finger has its own place
    for d in range(1, 4):
        best = (9e9, None); st = np.array(pt[str(d)]) if str(d) in pt else st
        for m in np.arange(-24, 40, 2.):
            for pi in np.arange(40, 112, 4.):
                for di in np.arange(10, 74, 7.):
                    C = chain('R', d, (m, pi, di), (np.eye(3), np.zeros(3))); tip = C[2][1] + C[2][0] @ [-.022, 0, 0]; pts = [C[0][1], C[1][1], C[2][1], tip]; ds = np.zeros((3, 2)); sd = np.zeros((3, 2))
                    for i, (u, v) in enumerate(zip(pts, pts[1:])):
                        u, v = u[:2], v[:2]
                        for k in (0, 1): t = np.clip((st[k] - u) @ (v - u) / ((v - u) @ (v - u)), 0, 1); w = u + t * (v - u); ds[i, k] = np.linalg.norm(st[k] - w); sd[i, k] = (v - u)[0] * (st[k] - u)[1] - (v - u)[1] * (st[k] - u)[0]
                    c = np.maximum(need - ds, 0).sum() * 4000 + (sd[:2] < 0).sum() * 9 + abs(ds[1, 0] - need) * 700 + abs(di - 45) * .012 + abs(m) * .01
                    if c < best[0]: best = (c, (float(m), float(pi), float(di)), (ds * 1000).round(1).tolist())
        A[d] = best[1]; print('hook finger', d, best)
    A[0] = (14, 18, 22); A[4] = (55, 88, 50); return A          # three fingers draw, the little one is folded into the palm out of the strings' way (panel 2, 11)
def bend(op, hook):                                        # op 0 hooked, .45 relaxed, 1 flat -> (n,5,3)
    h, r, f = (np.array([q[d] for d in range(5)], float) for q in (hook, RELAX, FLAT)); o = np.asarray(op)[:, None, None]; return np.where(o < .45, h + (r - h) * ss(0, .45, o), r + (f - r) * ss(.45, 1, o))
def swing(R, p, n, loop):
    """Eight pendulums of the skirt in the world, pushed by the thighs, with the floor under them; peak and breast piece of the coif lag behind head and chest."""
    sk = [i for i in range(J) if NM[i].startswith('Skirt')]; L = .20; rep = 3 if loop else 1; N = (n - 1) * rep + 1 if loop else n; idx = (np.arange(N) % (n - 1)) if loop else np.arange(n); out = np.zeros((N, len(sk), 3)); sub = 6; dt = 1 / 30 / sub
    pel = IX['B_Pelvis']; r0 = np.array([unit((B[i] - B[pel]) * [1, 1, 0]) for i in sk]); d0 = unit(r0 * .21 + [0, 0, -1.]); TH = [(IX['B_L_Thigh'], IX['B_L_Calf'], .080), (IX['B_R_Thigh'], IX['B_R_Calf'], .088)]
    REST = {}                                              # how far each strip hangs from the thighs' axes at rest: it is never pushed further out than that by a leg at rest
    for a_, b_, rad in TH:
        for h in (.30, .55, .80, 1.): q = B[sk] + d0 * L * h; A_, B_ = B[a_] + (B[a_] - B[b_]) * .1, B[b_]; t = np.clip((q - A_) @ (B_ - A_) / ((B_ - A_) @ (B_ - A_)), 0, 1.05); REST[a_, h] = np.linalg.norm(q - A_ - t[:, None] * (B_ - A_), axis=1)
    lerp = lambda a, f, u: a[idx[f]] * (1 - u) + a[idx[min(f + 1, N - 1)]] * u
    root = lambda f, u: lerp(p[:, sk], f, u); x = root(0, 0) + d0 @ (R[0, pel] @ BR[pel].T).T * L; v = x * 0
    for f in range(-20 if not loop else 0, N):
        for k in range(sub):
            u = k / sub if f >= 0 and f < N - 1 else 0.; g = max(f, 0); o = root(g, u); M = R[idx[g], pel] @ BR[pel].T; tilt = 1 - M[2, 2]; gv = .40 + .45 * float(ss(.25, .9, 1 - M[2, 2])); tgt = unit(d0 @ M.T * (1 - gv) + np.array([0, 0, -1.]) * gv + d0 * [.1, .1, 0]); a = (o + tgt * L - x) * 260 - v * 20; v = v + a * dt; x = x + v * dt
            for rnd in range(2):
                for a_, b_, rad in TH:
                    A_, B_ = lerp(p[:, a_], g, u), lerp(p[:, b_], g, u); A_ = A_ + (A_ - B_) * .1
                    for h in (.30, .55, .80, 1.):
                        q = o + (x - o) * h; t = np.clip((q - A_) @ (B_ - A_) / ((B_ - A_) @ (B_ - A_)), 0, 1.05); c = A_ + t[:, None] * (B_ - A_); w = q - c; dd = np.linalg.norm(w, axis=1); out_ = d0 @ M.T; push = np.maximum(np.minimum(rad + .004, REST[a_, h] * .97) - dd, 0); w = unit(unit(w) + .8 * unit(out_ * [1, 1, .2])); x = x + w * (push / h)[:, None]
                x[:, 2] = np.maximum(x[:, 2], .046 if tilt < .5 else np.where(BACK, LIEB, LIE)); x = o + unit(x - o) * L
        if f >= 0: out[f] = unit(x - root(f, 0))
    if loop: out = out[(n - 1):2 * (n - 1) + 1].copy(); out[-1] = out[0]
    q = gaussian_filter1d(out[:-1], .8, axis=0, mode='wrap') if loop else gaussian_filter1d(out, .8, axis=0, mode='nearest'); out[:len(q)] = q
    if loop: out[-1] = out[0]
    for c, i in enumerate(sk):
        for f in range(n): M = R[f, pel] @ BR[pel].T; a, b = unit(M @ d0[c]), unit(out[f, c]); w = np.cross(a, b); s = np.linalg.norm(w); R[f, i] = Ro.from_rotvec(w / (s + 1e-12) * math.atan2(s, a @ b)).as_matrix() @ M @ BR[i]
    for nm, src, K, D, lim in (('CoifPeak', 'B_Head', 420, 24, 9), ('CoifBib', 'B_Spine2', 380, 26, 6)):       # lagging rotation against the carrier
        S = R[:, IX[src]]; idx2 = idx; w = np.zeros(3); om = np.zeros(3); keep = np.zeros((N, 3)); vel = Ro.from_matrix(np.einsum('nab,ncb->nac', S[1:], S[:-1])).as_rotvec() * 30; vel = gaussian_filter1d(vel, .8, axis=0, mode='wrap' if loop else 'nearest'); acc = np.gradient(vel, 1 / 30, axis=0)
        for f in range(N):
            for k in range(sub): om = om + (-w * K - om * D - acc[idx[f] % len(acc)] * .55) * dt; w = w + om * dt
            keep[f] = w
        keep = keep[(n - 1):2 * (n - 1) + 1].copy() if loop else keep; m = np.linalg.norm(keep, axis=1, keepdims=True); keep = keep * np.minimum(1, math.radians(lim) / (m + 1e-9)); 
        if loop: keep[-1] = keep[0]
        R[:, IX[nm]] = np.einsum('nab,nbc->nac', Ro.from_rotvec(keep).as_matrix(), S @ BR[IX[src]].T @ BR[IX[nm]])
# HULL: the legs' cloth up to and with the front top ring; without it the flap sank into the thigh above the ring at .98 (panel 2, 21)
import json
LIEB = float(__import__('os').environ.get('LIEB', .030)); BACK = np.array([n[5:].startswith('B') for n in NM if n.startswith('Skirt')]); SMO, SMO2, LIE = (float(__import__('os').environ.get(*x)) for x in (('SMO', 2.6), ('SMO2', 2.2), ('LIE', .050))); FALL = json.loads(__import__('os').environ.get('FALL', '[0.022, 10, 16, 0.008]')); ITER = int(__import__('os').environ.get('ITER', 2))
HULL = float(__import__('os').environ.get('HULL', 1.1)); GAP = float(__import__('os').environ.get('GAP', .010)); FINE = int(__import__('os').environ.get('FINE', 1))
OUTER = int(__import__('os').environ.get('OUTER', 1)); TURN = float(__import__('os').environ.get('TURN', .15))
def outer(sv):
    """The points of the coat's outside: of two points closer than 9 mm the one further from the body's axis."""
    q = V[sv]; r = np.hypot(q[:, 0], q[:, 1] - .03); d = np.linalg.norm(q[:, None] - q[None], axis=2); return sv[[not ((d[i] < .009) & (r > r[i] + .0015)).any() for i in range(len(sv))]]
def clear_skirt(R, p, loop, top=1.075):
    """The strips are turned, as little as possible, until the real cloth lies outside the real breeches: hull of each leg's posed cloth, frame by frame, then smoothed and solved once more."""
    from scipy.optimize import least_squares
    n = len(R); sk = np.array([i for i in range(J) if NM[i].startswith('Skirt')]); pel = IX['B_Pelvis']; sv = partv(lambda q: q == 'Coat.skirt'); sv = sv[V[sv][:, 2] < top]; sv = outer(sv) if n == 43 and OUTER else sv; f_ = F[np.isin(F, sv).all(1)]; e = np.unique(np.sort(np.concatenate([f_[:, [0, 1]], f_[:, [1, 2]], f_[:, [2, 0]]]), 1), axis=0); e = e[np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1) > .02]
    legs = [partv(lambda q, s=s: q == f'Breeches.{s}') for s in 'LR']; legs = [q[V[q][:, 2] < HULL] for q in legs]; Ws = W[sv]; w = Ws[:, sk]; ow = 1 - w.sum(1); inv = {a: i for i, a in enumerate(sv)}; e = np.array([[inv[a], inv[b]] for a, b in e]); tr_ = np.array([[inv[a] for a in q] for q in f_]); th = np.zeros((n, 8, 2)); ax = np.zeros((n, 8, 2, 3))
    off = np.array([(V[sv] - B[j]) @ BR[j] for j in sk]); A0 = np.einsum('nab,cb->nac', R[:, pel], BR[pel]); base = np.einsum('nab,vb->nva', A0, V[sv] - B[pel]) + p[:, pel][:, None]; bv = [skin(R, p, np.ones(n), q) for q in legs]
    for f in range(n):
        for c, j in enumerate(sk): d = -(R[f, j] @ BR[j].T)[:, 2]; r = R[f, pel] @ BR[pel].T @ unit((B[j] - B[pel]) * [1, 1, 0]); a1 = unit(np.cross(d, r)); ax[f, c] = a1, np.cross(d, a1)
    def run(f, x0, reg):
        gap = GAP if FALL is None or loop or n != 43 else float(np.interp(f, [0, FALL[1], FALL[2]], [FALL[0], FALL[0], FALL[3]])); eq = [ConvexHull(q[f]).equations for q in bv]; R_ = R[f, sk]; P_ = p[f, sk]
        def res(x):
            x = x.reshape(8, 2); M = Ro.from_rotvec((x[..., None] * ax[f]).sum(1)).as_matrix() @ R_; v = np.einsum('jab,jvb->jva', M, off) + P_[:, None]; v = np.einsum('vj,jva->va', w, v) + ow[:, None] * base[f]; v = np.concatenate([v, (v[e[:, 0]] + v[e[:, 1]]) / 2, v[tr_].mean(1)] + ([(v[e[:, 0]] * 3 + v[e[:, 1]]) / 4, (v[e[:, 0]] + v[e[:, 1]] * 3) / 4] + [v[tr_] .transpose(0, 2, 1) @ np.array(k_) for k_ in ((.6, .2, .2), (.2, .6, .2), (.2, .2, .6))] if FINE else [])); pen = np.concatenate([np.maximum(gap - (v @ q[:, :3].T + q[:, 3]).max(1), 0) for q in eq]); return np.concatenate([pen / .003, (x - reg).ravel() / (TURN if n == 43 else .35), (np.diff(x, axis=0) / .45).ravel()])
        return least_squares(res, x0, method='trf', max_nfev=14).x
    for f in range(n): th[f] = run(f, th[max(f - 1, 0)].ravel(), np.zeros((8, 2))).reshape(8, 2)
    for _ in range(2 if loop else ITER):
        q = gaussian_filter1d(th[:-1], 1.1, axis=0, mode='wrap') if loop else gaussian_filter1d(th, SMO if n == 43 else 1.1, axis=0, mode='nearest'); q = np.concatenate([q, q[:1]]) if loop else q
        if _ < (1 if loop else ITER - 1): th = np.array([run(f, q[f].ravel(), q[f]).reshape(8, 2) for f in range(n)])
    th = gaussian_filter1d(th[:-1], .6, axis=0, mode='wrap') if loop else gaussian_filter1d(th, SMO2 if n == 43 else .6, axis=0, mode='nearest'); th = np.concatenate([th, th[:1]]) if loop else th; R[:, sk] = Ro.from_rotvec((th[..., None] * ax).sum(2).reshape(-1, 3)).as_matrix().reshape(n, 8, 3, 3) @ R[:, sk]
    v = skin(R, p, np.ones(n), sv); d = [[max(0, -((v[f] @ q[:, :3].T + q[:, 3]).max(1)).min()) for q in (ConvexHull(b[f]).equations for b in bv)] for f in range(n)]; print(f'   skirt turned up to {np.degrees(np.abs(th).max()):.0f} deg, left in the breeches {np.max(d) * 1000:.0f} mm at frame {np.max(d, 1).argmax()}')
def ends(name, R, p, k=7):
    """Skirt and the fingers of the free hand start (and in Attack, Hit end) exactly as in the stand; the difference fades over k frames."""
    if name not in ('Attack', 'Hit', 'Death', 'Fidget'): return
    S = np.load(P / 'work/fin_Standing.npz')['R'][0]; n = len(R); js = [j for j in range(J) if NM[j].startswith(('Skirt', 'B_R_Finger'))]; loc = {j: Ro.from_matrix(np.einsum('nba,nbc->nac', R[:, PAR[j]], R[:, j])) for j in js}
    for j in js:                                            # parents come before children
        q = PAR[j]; T = Ro.from_matrix(S[q].T @ S[j]); w = (loc[j][0].inv() * T).as_rotvec() * (1 - ss(0, k, np.arange(n)))[:, None]
        if name != 'Death': w = w + (loc[j][n - 1].inv() * T).as_rotvec() * ss(n - 1 - (4 if name == 'Attack' else k), n - 1, np.arange(n))[:, None]
        R[:, j] = np.einsum('nab,nbc->nac', R[:, q], (loc[j] * Ro.from_rotvec(w)).as_matrix()); p[:, j] = p[:, q] + np.einsum('nab,b->na', R[:, q], LP[j])
def convert(name):
    c = np.load(P / f'work/clip_{name}.npz'); n = len(c['R']); loop = name in ('Standing', 'Walk', 'Run', 'Dead'); R, p = np.zeros((n, J, 3, 3)), np.zeros((n, J, 3)); op = c['op'] if 'op' in c else np.full(n, .45)
    for j in range(J):
        if SRC[j] >= 0: R[:, j], p[:, j] = c['R'][:, SRC[j]], c['p'][:, SRC[j]]
    for s in 'LR':
        fa, hd, t = IX[f'B_{s}_Forearm'], IX[f'B_{s}_Hand'], IX[f'B_{s}_ForeTwist']; q = np.einsum('nba,nbc->nac', R[:, fa], R[:, hd]); q = np.einsum('nab,bc->nac', q, (BR[fa].T @ BR[hd]).T); r = Ro.from_matrix(q).as_quat(); a = 2 * np.arctan2(r[:, 0] * np.sign(r[:, 3] + 1e-12), np.abs(r[:, 3])); a = np.unwrap(a); A_ = R[:, fa].copy(); k1, k2 = (.33, .70) if s == 'R' else (0, .92); R[:, t] = R[:, fa] @ Ro.from_rotvec(a[:, None] * k2 * [1, 0, 0]).as_matrix() @ LR[t]; p[:, t] = p[:, fa] + np.einsum('nab,b->na', R[:, fa], LP[t]); R[:, fa] = A_ @ Ro.from_rotvec(a[:, None] * k1 * [1, 0, 0]).as_matrix(); TW[name, s] = np.degrees(np.abs(a).max())
    a = np.zeros((n, 2, 5, 3)); q = np.einsum('nba,nbc->nac', R[:, IX['B_L_Hand']], R[:, IX['Bow']]) @ HOLD.T; tn = np.degrees(np.arctan2(q[:, 1, 0], q[:, 0, 0])); a[:, 0] = np.array([[np.interp(tn, TURNS, GC[:, d, k]) for k in range(3)] for d in range(5)]).transpose(2, 0, 1); a[:, 1] = bend(op, HK); fi = np.array([FIST[d] for d in range(5)], float); k_ = np.arange(n); u = {'Attack': 1 - ss(0, 7, k_) + ss(n - 9, n - 1, k_), 'Hit': 1 - ss(0, 4, k_) + ss(n - 9, n - 1, k_), 'Death': 1 - ss(0, 5, k_), 'Dead': np.zeros(n)}.get(name, np.ones(n)); a[:, 1] += np.asarray(u)[:, None, None] * (fi - a[:, 1]); w_ = np.exp(-((k_ - 13.5) / 1.2) ** 2 / 2) * (name == 'Attack'); a[:, 1, 1, 0] -= 6 * w_; a[:, 1, 1, 1] -= 12 * w_; b_ = gaussian_filter1d(a, .7, axis=0, mode='nearest')
    if name == 'Attack': b_[23:27] = a[23:27]; b_[27:] = gaussian_filter1d(a[27:], .7, axis=0, mode='nearest')               # the index gives way as it hooks on; the hook is held to the last frame with the arrow, then opens at once
    a = b_
    for si, s in enumerate('LR'):
        for d in range(5):
            for k in range(3): j = FN(s, d, k); q = PAR[j]; R[:, j] = np.einsum('nab,bc,ncd->nad', R[:, q], LR[j], roty(a[:, si, d, k])); p[:, j] = p[:, q] + np.einsum('nab,b->na', R[:, q], LP[j])
    for j in range(J):
        if SRC[j] < 0 and 'Finger' not in NM[j] and 'Twist' not in NM[j]: R[:, j] = R[:, PAR[j]] @ LR[j]; p[:, j] = p[:, PAR[j]] + np.einsum('nab,b->na', R[:, PAR[j]], LP[j])
    if name != 'Dead': swing(R, p, n, loop); clear_skirt(R, p, loop, float(__import__('os').environ.get('TOP', 1.075)) if name == 'Death' else 1.075)
    ends(name, R, p)
    v = skin(R, p, c['s']); z = v[..., 2]; body = W[:, :int(G['nbody'])].sum(1) > .5; low = z[:, body].min(1); print(f'{name}: {n} frames, bow turned in the hand {tn.min():.0f}..{tn.max():.0f}, forearm twist L {TW[name, "L"]:.0f} R {TW[name, "R"]:.0f} deg, lowest body point {low.min() * 1000:.0f} mm at frame {low.argmin()}, highest lowest {low.max() * 1000:.0f} mm at {low.argmax()}'); np.savez(OUT / f'fin_{name}.npz', R=R, p=p, s=c['s']); return v
def skin(R, p, s, mask=None):
    v, w = (V, W) if mask is None else (V[mask], W[mask]); A = np.einsum('njab,jcb->njac', R, BR); q = np.zeros((len(R), len(v), 3)); T = p - np.einsum('njab,jb->nja', A, B)
    for j in range(J):
        m = np.nonzero(w[:, j] > 0)[0]
        if len(m): q[:, m] += w[m, j][None, :, None] * (np.einsum('nab,vb->nva', A[:, j], v[m]) + T[:, j][:, None])
    a = w[:, IX['Arrow']] == 1; o = p[:, IX['Arrow']][:, None]; q[:, a] = o + np.asarray(s)[:, None, None] * (q[:, a] - o); return q
TW = {}; OUT = Path(__import__('os').environ.get('OUT', P / 'work'))
if __name__ == '__main__':
    GC = gripcurls(); print('grip curls (first, middle, last joint) for thumb..little at turn 0:', GC[4].astype(int).tolist()); HK = hookcurls(); O = {}
    for k in sys.argv[1:] or ('Standing', 'Walk', 'Run', 'Attack', 'Hit', 'Death', 'Dead', 'Fidget'):
        if k == 'Dead' and (P / 'work/fin_Death.npz').exists(): d = np.load(P / 'work/fin_Death.npz'); np.savez(P / 'work/fin_Dead.npz', **{x: np.repeat(d[x][-1:], 31, 0) for x in ('R', 'p', 's')}); continue
        convert(k)
