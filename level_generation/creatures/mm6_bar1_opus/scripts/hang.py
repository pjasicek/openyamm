"""Step 3: what hangs on the finished body motion. work/clips_body.npz -> work/clips.npz. hang.py [clips].
Shoulder plates tilt out of the way of the raised arm; scabbard and sheath swing a little and keep off legs, arm and floor; the two scale pieces and the hair are chains with gravity, kept off the posed mesh."""
import os, sys
from anim import *
import skel, suit as SU, swordlib as SW
d = dict(np.load(P / 'work/clips_body.npz')); OUT = P / 'work/clips.npz'; ALL = [c for c in ('Standing', 'Walking', 'Jog', 'Sprint', 'Attack', 'Cast', 'Hit', 'Fidget', 'Death') if c + '|R' in d]; only = sys.argv[1:] or ALL; LOOP = ('Standing', 'Walking', 'Jog', 'Sprint')
PEL = ix['B_Pelvis']; HEAD = ix['B_Head']; V = r.V; un = unit; I3 = np.eye(3)
HARD = F[~np.isin(BASE[F[:, 0]], ('FlapF', 'FlapB', 'Hair', 'Locks', 'Pad', 'Eye', 'Scabbard', 'ScabbardGold', 'ScabbardStone', 'Sheath', 'SheathGold', 'SheathStone', 'CircletStones', 'Circlet', 'HipStrap', 'StrapF', 'StrapB', 'Claws')) & ~LIN_[F[:, 0]]]
ARMF = {s: F[np.isin(BASE[F[:, 0]], ('Body', 'Glove')) & ~LIN_[F[:, 0]] & (V[F][:, :, 0].mean(1) * (1 if s == 'L' else -1) > .06) & (V[F][:, :, 2].min(1) > 1.12)] for s in 'LR'}
BB = np.vstack([np.eye(3), [[.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3] * 3]]); HAIRF = F[np.isin(BASE[F[:, 0]], ('Hair', 'Locks'))]
def rel(R, a): return R[:, ix[a]] @ BR[ix[a]].T
def setj(R, p, name, Q, pos=None):
    """joint `name` turned by the world rotation Q from its rest pose"""
    j = ix[name]; R[:, j] = Q @ BR[j]; q = r.par[j]; p[:, j] = p[:, q] + np.einsum('nab,b->na', R[:, q], loc[j]) if pos is None else pos
def filt(x, s, loop, up=False):
    n = len(x); g = (lambda y: gaussian_filter1d(maximum_filter1d(y, 5) if up else y, s, mode='nearest', axis=0)); return g(np.concatenate([x[:-1], x[:-1], x]))[n - 1:2 * n - 1] if loop else g(x)
def clearance(T, X, lim=.05):
    q = X.reshape(-1, 3); dd, i, c, _, nn = T.near(q, lim); so = ((q - c) * nn).sum(1); return np.where(i < 0, lim, np.where(so < 0, -dd, dd)).reshape(X.shape[:-1])
# ---- shoulder plates
PAD0 = {}; UP0 = {}
def pads(R, p, loop, one=False):
    X = r.skin(R, p); rep = []
    for s, k in (('L', 1), ('R', -1)):
        C = mix(rel(R, f'B_{s}_Clavicle'), rel(R, 'B_Spine1'), .35); j = ix[f'B_Pad_{s}']; piv = .5 * (p[:, ix['B_Spine1']] + np.einsum('nab,b->na', rel(R, 'B_Spine1'), Bp[j] - Bp[ix['B_Spine1']])) + .5 * (p[:, r.par[j]] + np.einsum('nab,b->na', R[:, r.par[j]], loc[j])); m = PT == 'Pad.' + s; ii = np.flatnonzero(m); f_ = F[m[F[:, 0]]]; S0 = np.einsum('bk,fkc->fbc', BB, V[f_] - Bp[j]).reshape(-1, 3); need = np.minimum(clearance(Tree(V, ARMF[s]), S0 + Bp[j], .06) - .001, .003); G = np.radians(np.arange(0, 73, 3.)); a = np.zeros(len(R)); dep = np.zeros(len(R))
        a = np.zeros((len(R), 2)); GH = [(g, h) for g in np.radians(np.arange(0, 73, 4.)) for h in np.radians([0, 5, -5, 10, -10, 16, -16])]
        for f in range(len(R)):
            T = Tree(X[f], ARMF[s]); best = (9e9,)
            for g, h in GH:
                if .0011 * g + .0011 * abs(h) >= best[0]: continue
                Y = S0 @ (C[f] @ rx([h])[0] @ ry([-k * g])[0]).T + piv[f]; out = -float(np.minimum(clearance(T, Y, .06) - need, 0).min()); v = out + .0011 * g + .0011 * abs(h)
                if v < best[0]: best = (v, (g, h), out)
            a[f], dep[f] = best[1], best[2]
        a = np.stack([filt(a[:, 0], 1.3, loop, True), filt(a[:, 1], 1.6, loop)], 1); tt_ = np.arange(len(a)) / 30; q_ = np.array(PAD0.setdefault(s, a[0])); w_ = np.zeros(len(a)) if loop else np.maximum(1 - ss(0, .10, tt_), ss(tt_[-1] - .10, tt_[-1], tt_) if one else 0); a = a * (1 - w_)[:, None] + q_ * w_[:, None]
        up_ = filt(np.minimum(dep, .028), 1.3, loop, True); u0 = float(UP0.setdefault(s, up_[0])); up_ = up_ * (1 - w_) + u0 * w_; piv = piv + C[:, :, 2] * up_[:, None]
        setj(R, p, f'B_Pad_{s}', C @ np.concatenate([rx([h]) @ ry([-k * g]) for g, h in a]), piv); rep.append((s, 'tilt deg out, forward', np.degrees(a).min(0).round().tolist(), np.degrees(a).max(0).round().tolist(), 'short mm', round(1e3 * float(dep.max()), 1)))
    return rep
# ---- sheaths
def sheaths(R, p, loop, X, hold0=None, floor=True):
    rep = []
    for nm, pts in (('B_Scabbard1', ('Scabbard', 'ScabbardGold', 'ScabbardStone')), ('B_Sheath1', ('Sheath', 'SheathGold', 'SheathStone'))):
        j = ix[nm]; m = np.isin(BASE, pts); f_ = F[m[F[:, 0]]]; S0 = np.einsum('bk,fkc->fbc', BB, V[f_] - Bp[j]).reshape(-1, 3); S0 = S0[np.linalg.norm(S0, axis=1) > .075]; C = rel(R, 'B_Pelvis'); top = p[:, PEL] + np.einsum('nab,b->na', R[:, PEL], loc[j]); n = len(R); yaw = np.arctan2(C[:, 1, 0], C[:, 0, 0]); Cw = mix(C, rz(yaw), .55); sg = 1 if 'Scab' in nm else -1; ang = np.zeros((n, 2)); dep = np.zeros(n); prev = np.zeros(2); L0 = un(S0[np.linalg.norm(S0, axis=1).argmax()])
        rnd = [f for _ in range(2) for f in range(n)] if loop else list(range(n))
        for f in rnd:
            T = Tree(X[f], HARD); 
            def cost(a):
                Y = S0 @ (rx([a[0]])[0] @ ry([a[1]])[0] @ Cw[f]).T + top[f]; c = np.minimum(clearance(T, Y, .03), Y[:, 2] + .002 if floor else 9); q = max(0., .006 - float(c.min())); return 4e4 * q * q * 10 + .30 * (a @ a) + 1.2 * ((a - prev) ** 2).sum(), q
            best = (9e9,)
            c0 = prev; w = np.radians(28)
            cand = [np.array([x, y]) for x in np.radians([-15, 0, 15, 35, 55, 75, 95]) for y in np.radians([-45, -20, 0, 20, 45])] + [prev, np.zeros(2)]
            for a in cand:
                v_ = cost(a)
                if v_[0] < best[0]: best = (v_[0], a, v_[1])
            for w in np.radians([9, 4, 2, 1]):
                for _ in range(2):
                    for da in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                        a = best[1] + w * np.array(da); v_ = cost(a)
                        if v_[0] < best[0]: best = (v_[0], a, v_[1])
            prev = best[1]; ang[f] = prev; dep[f] = best[2]
        if hold0 is not None: w = np.maximum(1 - ss(0, .15, np.arange(n) / 30), ss((n - 1) / 30 - .15, (n - 1) / 30, np.arange(n) / 30) if hold0[1] else 0)[:, None]; ang = ang * (1 - w) + hold0[0][nm] * w
        ang = filt(ang, 1.2, loop)
        for rd in range(4):
            left = 0.
            for f in range(n):
                T = Tree(X[f], HARD)
                def q_(a): Y = S0 @ (rx([a[0]])[0] @ ry([a[1]])[0] @ Cw[f]).T + top[f]; return max(0., .004 - float(np.minimum(clearance(T, Y, .03), Y[:, 2] + .002).min()))
                c0 = q_(ang[f]); left = max(left, c0)
                if c0 < .001: continue
                b_ = (4e5 * c0 * c0, ang[f])
                for w in np.radians([12, 6, 3, 1.5]):
                    for da in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                        a = b_[1] + w * np.array(da); v = 4e5 * q_(a) ** 2 + 2. * ((a - ang[f]) ** 2).sum()
                        if v < b_[0]: b_ = (v, a)
                ang[f] = b_[1]
            if left < .001 or rd == 3: break
            ang = filt(ang, .6, loop)
        if not loop: ang = np.stack([filt(ang[:, 0], 1.3, loop, True) if np.ptp(ang[:, 0]) > .2 else filt(ang[:, 0], .8, loop), filt(ang[:, 1], 1.2, loop)], 1)
        dep[:] = left; setj(R, p, nm, np.concatenate([rx([a[0]]) @ ry([a[1]]) for a in ang]) @ Cw, top); rep.append((nm, 'swing deg', np.degrees(ang).min(0).round().tolist(), np.degrees(ang).max(0).round().tolist(), 'short mm', round(1e3 * max(0, dep.max() - .006 + .006), 1))); HOLD[nm] = ang[0].copy()
    return rep
HOLD = {}
# ---- the scale pieces
DAMP_ = .955                                                  # air drag of the scale pieces per sub-step
CALM_ = 1.3                                                    # low-pass of the scale pieces in frames; the fast blows get more, else they swing back and forth after the hit
def flap_nodes(fr):
    US, TS = (skel.FU, skel.FT) if fr else (skel.BU, skel.BT_); return np.stack([SU.flap(fr, np.full(4, u), np.array(TS), 0., False) for u in US]), US, TS
LOWF = HARD[(V[HARD][:, :, 2].max(1) < 1.12) & (V[HARD][:, :, 2].min(1) > .30) & (np.maximum(ARM['L'], ARM['R'])[HARD].max(1) < .3)]
class Flap:
    def __init__(s, fr):
        s.fr = fr; s.X0, s.US, s.TS = flap_nodes(fr); s.nm = 'B_FlapF' if fr else 'B_FlapB'; C, N = s.X0.shape[:2]; us = np.linspace(-1, 1, 7 if fr else 9); ts = np.linspace(.10, 1, 10); s.S0 = SU.flap(fr, us[None], ts[:, None], -.0028, False).reshape(-1, 3)      # test points on the inner face
        U, T_ = np.meshgrid(us, ts); U, T_ = U.ravel(), T_.ravel(); e_ = np.flatnonzero(np.abs(U) > .999); b_ = np.flatnonzero(T_ > .999); s.S0 = np.vstack([s.S0, s.S0[e_] + np.stack([np.sign(U[e_]) * .012, 0 * e_, 0 * e_ - .005], 1), s.S0[b_] - [0, 0, .013]]); U, T_ = np.r_[U, U[e_], U[b_]], np.r_[T_, T_[e_], T_[b_]]      # and on the round scales past its edge
        a = np.zeros((len(U), C, N))
        i = np.clip(np.searchsorted(s.US, U) - 1, 0, C - 2); fu = (U - np.array(s.US)[i]) / (np.array(s.US)[i + 1] - np.array(s.US)[i]); k = np.clip(np.searchsorted(s.TS, T_) - 1, 0, N - 2); ft = (T_ - np.array(s.TS)[k]) / (np.array(s.TS)[k + 1] - np.array(s.TS)[k]); q = np.arange(len(U))
        for di, wu in ((0, 1 - fu), (1, fu)):
            for dk, wt in ((0, 1 - ft), (1, ft)): a[q, i + di, k + dk] += wu * wt
        s.A = a.reshape(len(U), -1); s.O = s.S0 - s.A @ s.X0.reshape(-1, 3); s.fw = a[:, :, 1:].sum((1, 2)); a_ = a.copy(); a_[:, :, 0] = 0; s.Af = a_.reshape(len(U), -1); s.Lv = np.linalg.norm(np.diff(s.X0, axis=1), axis=2); s.Lh = np.linalg.norm(np.diff(s.X0, axis=0), axis=2); s.C, s.N = C, N
    def run(s, R, p, trees, loop, start=None, back=None):
        n = len(R); C_ = rel(R, 'B_Pelvis'); rest = np.einsum('nab,cdb->ncda', C_, s.X0 - Bp[PEL]) + p[:, None, None, PEL]; Cw = mix(C_, rz(np.arctan2(C_[:, 1, 0], C_[:, 0, 0])), .88); rest[:, :, 1:] = rest[:, :, :1] + np.einsum('nab,cdb->ncda', Cw, s.X0[:, 1:] - s.X0[:, :1]); X = rest[0].copy() if start is None else start[0].copy(); Vl = np.zeros_like(X); SUB = 12; dt = 1 / 30 / SUB; memo = {}
        TG = s.legs(R, p, Cw) if s.fr else None
        def mid(f, g, q):
            q = (q + 1) // 2; k = (f, q)
            if n > 60: return trees[f if q > 3 else g]
            if k not in memo: memo[k] = Tree(trees[g].v * (1 - q / 6) + trees[f].v * (q / 6), LOWF)
            return memo[k]
        fr = list(range(n)) if not loop else [f % (n - 1) for f in range(3 * (n - 1) + 1)]; out = np.zeros((n,) + X.shape); sh = 0; stiff = .012
        for h, f in enumerate(fr):
            g = fr[h - 1] if h else f
            for q in range(SUB if h else 60):
                w = (q + 1) / SUB if h else 1.; ro = rest[g] * (1 - w) + rest[f] * w if (not loop or f != 0 or h == 0) else rest[n - 2] * (1 - w) + rest[n - 1] * w; T = mid(f, g, q + 1) if h else trees[f]; X1 = X + Vl * dt * DAMP_ + np.array([0, 0, -9.8]) * dt * dt; Xp = X.copy(); X1[:, 0] = ro[:, 0]
                X1[:, 1:] += (ro[:, 1:] - X1[:, 1:]) * stiff * np.array([1., .5, .25])[None, :, None]
                push = np.zeros_like(X1)
                for it in range(5): push += s.settle(X1, T, C_[f], Cw[f], TG[f] if s.fr else None)
                Vl = (X1 - Xp - push * .8) / dt; sp = np.linalg.norm(Vl, axis=2, keepdims=True); Vl *= np.minimum(1, 5. / np.maximum(sp, 1e-6)); X = X1
            if h >= len(fr) - n: out[h - (len(fr) - n)] = X
        if loop: w = (np.arange(n) / (n - 1))[:, None, None, None]; gap = out[-1] - out[0]; out = out - gap * (w - .5) * 1.; print('     loop gap mm', round(1e3 * np.abs(gap).max(), 1))
        t = np.arange(n) / 30
        if start is not None: w = (1 - ss(0, .10, t))[:, None, None, None]; out = out * (1 - w) + (np.einsum('nab,cdb->ncda', C_, start[1])  + p[:, None, None, PEL]) * w
        if back is not None: w = ss(t[-1] - .16, t[-1], t)[:, None, None, None]; out = out * (1 - w) + (np.einsum('nab,cdb->ncda', C_, back) + p[:, None, None, PEL]) * w
        lc = np.einsum('nba,ncdb->ncda', C_, out - p[:, None, None, PEL]); lc = filt(lc, CALM_, loop); lc[:, :, 0] = (s.X0 - Bp[PEL])[:, 0]
        for rd in range(2):
            for f in range(n):
                Z = np.einsum('ab,cdb->cda', C_[f], lc[f]) + p[f, PEL]
                for it in range(32): s.settle(Z, trees[f], C_[f], Cw[f], TG[f] if s.fr else None)
                lc[f] = np.einsum('ba,cdb->cda', C_[f], Z - p[f, PEL])
            lc = filt(lc, .8 if CALM_ < 2 else 1.6, loop) if rd == 0 else filt(lc, .5 if CALM_ < 2 else 1., loop)
        if start is not None: lc[0] = start[1]
        if back is not None: lc[-1] = back
        out = np.einsum('nab,ncdb->ncda', C_, lc) + p[:, None, None, PEL]; s.pose(R, p, out, C_); return out
    def legs(s, R, p, Cw):
        """where the middle between the legs lies beside the middle of the piece, per joint row, against the standing model: the front piece stays between the legs"""
        def mid_(P_, w0, ax, zz): q = []; [q.append(np.stack([np.interp(-z, -np.array([P_[ix[f'B_{k}_Foot']][2], P_[ix[f'B_{k}_Calf']][2], P_[ix[f'B_{k}_Thigh']][2]])[::-1], np.array([(P_[ix[f'B_{k}_{n}']] - w0) @ ax for n in ('Foot', 'Calf', 'Thigh')])[::-1]) for z in zz])) for k in 'LR']; return (q[0] + q[1]) / 2
        w0 = s.X0[:, 0].mean(0); zz = s.X0[:, :, 2].mean(0); a = mid_(Bp, w0, np.array([1., 0, 0]), zz); o = []
        for f in range(len(R)): w1 = Bp[PEL] * 0 + p[f, PEL] + rel(R[f:f + 1], 'B_Pelvis')[0] @ (w0 - Bp[PEL]); o.append(np.clip(mid_(p[f], w1, Cw[f][:, 0], w1[2] + (zz - w0[2])) - a, -.12, .12) * .9)
        return np.array(o)
    def settle(s, X1, T, Cf, Cg, tg=None):
        """lengths, width, straightness, skin and floor, in place; gives back what skin and floor pushed"""
        for k in range(s.N - 1):
            e = X1[:, k + 1] - X1[:, k]; l = np.linalg.norm(e, axis=1); c = ((l - s.Lv[:, k]) / l)[:, None] * e; X1[:, k + 1] -= c * (1. if k == 0 else .6); X1[:, k] += c * (0 if k == 0 else .4)
            if k: a_ = un(X1[:, k] - X1[:, k - 1]); b_ = un(X1[:, k + 1] - X1[:, k]); c0 = (un(s.X0[:, k] - s.X0[:, k - 1]) * un(s.X0[:, k + 1] - s.X0[:, k])).sum(1); X1[:, k + 1] += .20 * ss(c0 - .06, c0 - .30, (a_ * b_).sum(1))[:, None] * (X1[:, k] + un(X1[:, k] - X1[:, k - 1]) * s.Lv[:, k, None] - X1[:, k + 1])
        for c in range(s.C - 1): e = X1[c + 1, 1:] - X1[c, 1:]; l = np.linalg.norm(e, axis=1); L = s.Lh[c, 1:]; t_ = np.clip(l, L * (.55 + .38 * float(ss(.45, .92, Cf[2, 2]))), L * 1.02); q_ = ((l - t_) / np.maximum(l, 1e-6))[:, None] * e * .5; X1[c + 1, 1:] -= q_; X1[c, 1:] += q_
        for k in range(1, s.N):                                # the outer chains hang beside the middle ones, not before or behind
            m_ = X1[:, k].mean(0); a_ = un(X1[-1, k] - X1[0, k] + .5 * s.Lh[:, k].sum() * Cg[:, 0]); w_ = (s.X0[:, k] - s.X0[:, k].mean(0)); X1[:, k] += .15 * (m_ + w_[:, :1] * a_ + w_[:, 1:2] * Cg[:, 1] - X1[:, k])
        w0 = X1[:, 0].mean(0); r0_ = s.X0 - s.X0[:, 0].mean(0)
        for k in range(1, s.N): lat = (X1[:, k] - w0) @ Cg[:, 0] - r0_[:, k, 0] - (0 if tg is None else tg[k]); m_ = lat.mean(); lim = (.42 if tg is None else .12) * abs(r0_[:, k, 2].mean()); X1[:, k] -= (m_ - lim * math.tanh(m_ / lim)) * Cg[:, 0]      # it swings sideways a little, never off its place
        Y = s.A @ X1.reshape(-1, 3) + s.O @ Cf.T; dd, i_, cp, _, nn = T.near(Y, .07); so = ((Y - cp) * nn).sum(1); so = np.where(i_ < 0, 9, np.where(so < 0, -dd, dd)); la = np.maximum(.0070 - so, 0); mv = np.where(la[:, None] > 0, nn * la[:, None], 0); mv[:, 2] += np.maximum(.004 - (Y[:, 2] + mv[:, 2]), 0); on = (np.linalg.norm(mv, axis=1) > 0) & (s.fw > .45); dx = np.zeros_like(X1); mv *= np.minimum(1, .004 / np.maximum(np.linalg.norm(mv, axis=1), 1e-9))[:, None]
        if on.any(): A = s.Af[on]; W = (A ** 2).sum(1)[:, None]; dx = A.T @ (mv[on] / np.maximum(W, .25)); ct = np.maximum(A.sum(0), 1.)[:, None]; dx = (dx / ct).reshape(X1.shape); dx[:, 0] = 0; X1 += dx * 1.8
        return dx * 1.8
    def pose(s, R, p, X, C_):
        n = len(R); N0 = s.frames(s.X0[None])[0]; NX = s.frames(X)
        for c in range(s.C):
            for k in range(s.N - 1): j = f'{s.nm}{"ABC"[c]}{k + 1}'; Q = NX[:, c, k] @ N0[c, k].T; setj(R, p, j, Q, X[:, c, k])
    def frames(s, X):
        """down, across and out at every bone"""
        dn = un(X[:, :, 1:] - X[:, :, :-1]); m = (X[:, :, 1:] + X[:, :, :-1]) / 2; ac = np.stack([m[:, min(c + 1, s.C - 1)] - m[:, max(c - 1, 0)] for c in range(s.C)], 1); ac = un(ac - dn * (ac * dn).sum(-1, keepdims=True)); return np.stack([dn, ac, np.cross(dn, ac)], -1)
FL_ = {True: Flap(True), False: Flap(False)}
# ---- hair
HK = [f'B_Hair{k}' for k in skel.HA]; HX0 = np.stack([q for n_, _, q in skel.chains() if 'Hair' in n_])
def hair(R, p, trees, loop, start=None, back=None):
    n = len(R); H = rel(R, 'B_Head'); S1 = rel(R, 'B_Spine1'); rest = np.einsum('nab,cdb->ncda', H, HX0 - Bp[HEAD]) + p[:, None, None, HEAD]; X = rest[0].copy() if start is None else start.copy(); Vl = np.zeros_like(X); SUB = 8; dt = 1 / 30 / SUB; fr = list(range(n)) if not loop else [f % (n - 1) for f in range(3 * (n - 1) + 1)]; out = np.zeros((n,) + X.shape); Lv = np.linalg.norm(np.diff(HX0, axis=1), axis=2); M_ = np.array([.004, .010, .010])
    for h, f in enumerate(fr):
        g = fr[h - 1] if h else f
        for q in range(SUB if h else 40):
            w = (q + 1) / SUB if h else 1.; ro = rest[g] * (1 - w) + rest[f] * w; T = trees[f if (w > .5 or h == 0) else g]; X1 = X + Vl * dt * .93 + (np.array([0, 0, -9.8]) + 9.8 * H[f][:, 2]) * dt * dt; Xp = X.copy(); X1[:, 0] = ro[:, 0]; X1[:, 1:] += (ro[:, 1:] - X1[:, 1:]) * np.array([.16, .10])[None, :, None]
            for it in range(4):
                for k in range(2): e = X1[:, k + 1] - X1[:, k]; l = np.linalg.norm(e, axis=1); c = ((l - Lv[:, k]) / l)[:, None] * e; X1[:, k + 1] -= c * (1. if k == 0 else .6); X1[:, k] += c * (0 if k == 0 else .4)
                Y = X1[:, 1:].reshape(-1, 3); dd, i_, cp, _, nn = T.near(Y, .05); so = ((Y - cp) * nn).sum(1); so = np.where(i_ < 0, 9, np.where(so < 0, -dd, dd)); la = np.maximum(HGAP - so, 0); mv = nn * la[:, None]; mv[:, 2] += np.maximum(.012 - (Y[:, 2] + mv[:, 2]), 0); X1[:, 1:] += np.where(np.linalg.norm(mv, axis=1)[:, None] > 0, mv, 0).reshape(X1[:, 1:].shape); a_ = un(X1[:, 1] - X1[:, 0]); r_ = np.einsum('ab,cb->ca', H[f], un(HX0[:, 1] - HX0[:, 0])); b_ = np.einsum('ab,cb->ca', H[f], un(HX0[:, 2] - HX0[:, 1])); X1[:, 2] += .35 * (X1[:, 1] + un(b_ + a_ - r_) * Lv[:, 1, None] - X1[:, 2])
            Vl = (X1 - Xp) / dt; sp = np.linalg.norm(Vl, axis=2, keepdims=True); Vl *= np.minimum(1, 5. / np.maximum(sp, 1e-6)); X = X1
        if h >= len(fr) - n: out[h - (len(fr) - n)] = X
    if loop: w = (np.arange(n) / (n - 1))[:, None, None, None]; out = out - (out[-1] - out[0]) * (w - .5)
    lc = filt(np.einsum('nba,ncdb->ncda', H, out - p[:, None, None, HEAD]), 6. if n > 88 else 2.2 if n > 60 else 1.3, loop); out = np.einsum('nab,ncdb->ncda', H, lc) + p[:, None, None, HEAD]
    t = np.arange(n) / 30; loc_ = lambda q: np.einsum('nab,cdb->ncda', H, q) + p[:, None, None, HEAD]
    if start is not None: w = (1 - ss(0, .10, t))[:, None, None, None]; out = out * (1 - w) + loc_(HREF[0]) * w
    if back is not None: w = ss(t[-1] - .16, t[-1], t)[:, None, None, None]; out = out * (1 - w) + loc_(HREF[0]) * w
    out[:, :, 0] = rest[:, :, 0]
    for c, nm in enumerate(HK):
        for k in range(2):
            d0 = un(np.einsum('nab,b->na', H, HX0[c, k + 1] - HX0[c, k])); d1 = un(out[:, c, k + 1] - out[:, c, k]); ax = np.cross(d0, d1); s_ = np.linalg.norm(ax, axis=1); an = np.arctan2(s_, (d0 * d1).sum(1)); Q = Ro.from_rotvec(ax / np.maximum(s_, 1e-9)[:, None] * an[:, None]).as_matrix() @ H; setj(R, p, f'{nm}{k + 1}', Q, out[:, c, k])
    return out
HGAP = np.minimum(clearance(Tree(V, np.vstack([HARD, F[np.isin(BASE[F[:, 0]], ('Pad',))]])), HX0[:, 1:].reshape(-1, 3), .05), .012); print('hair joints from the skin at rest mm', (1e3 * HGAP).round().tolist()); HV_ = np.flatnonzero(np.isin(BASE, ('Hair', 'Locks'))); KJ = [ix[k + '2'] for k in HK]; HW = r.W[HV_][:, KJ]; KEEP_ = F[np.isin(BASE[F[:, 0]], ('Body', 'Cuirass', 'Choker')) & ~LIN_[F[:, 0]]]; GAP0 = np.minimum(Tree(V, KEEP_).signed(V[HV_], .06), .004); PADT = F[np.isin(BASE[F[:, 0]], ('Pad',)) & ~LIN_[F[:, 0]]]; GAP1 = np.where(Tree(V, PADT).near(V[HV_], .02)[1] < 0, .003, np.minimum(Tree(V, PADT).signed(V[HV_], .02), .003))
def tips(R, p, loop, one):
    """the hair ends share the chest's movement, so the chains alone do not keep them out of it: the lower joints are moved until every end keeps its gap"""
    n = len(R); D = np.zeros((n, len(KJ), 3)); tt = np.arange(n) / 30; w_ = np.zeros(n) if not one else np.maximum(1 - ss(0, .10, tt), ss(tt[-1] - .10, tt[-1], tt))
    for rd in range(4):
        bad = 0.
        for f in ([*range(n), *range(n)] if loop and rd == 0 else range(n)):
            if rd == 0: D[f] = D[f - 1] * .93 if f or loop else D[f]
            for it in range(14):
                q = p[f:f + 1].copy(); q[0, KJ] += D[f]; X = r.skin(R[f:f + 1], q)[0]; Y = X[HV_]; mv = np.zeros_like(Y); T = Tree(X, KEEP_)
                dd, i, c, _, nn = T.near(Y, .06); nn = un(nn); so = np.where(i < 0, 9, np.where(((Y - c) * nn).sum(1) < 0, -dd, dd)); la = np.maximum(GAP0 - so, 0); mv += nn * la[:, None]
                dd, i, c, _, nn = Tree(X, PADT).near(Y, .02); nn = un(nn); so = np.where(i < 0, 9, np.where(((Y - c) * nn).sum(1) < 0, -dd, dd)); lb = np.maximum(GAP1 - so, 0); mv += nn * lb[:, None]
                l = np.linalg.norm(mv, axis=1)
                if it == 0: bad = max(bad, l.max())
                if l.max() < .0008: break
                for c_ in range(len(KJ)):
                    g = l * HW[:, c_]
                    if g.max() > 1e-6: k = g > .5 * g.max(); D[f, c_] += (mv[k] * HW[k, c_, None]).sum(0) / (HW[k, c_] ** 2).sum() * .5
            L = np.linalg.norm(D[f], axis=1); D[f] *= np.minimum(1, .075 / np.maximum(L, 1e-9))[:, None]
        D = filt(D, 8. if n > 88 else 2.5 if n > 60 else (1.5, 1.3, 1.2, 1.)[rd], loop)
    if HREF2[0] is None: HREF2[0] = np.einsum('ab,cb->ca', rel(R, 'B_Head')[0].T, D[0])
    elif one is not None and not loop: r0 = np.einsum('nab,cb->nca', rel(R, 'B_Head'), HREF2[0]); w0 = (1 - ss(0, .10, tt)) if not one else w_; D = D * (1 - w0)[:, None, None] + r0 * w0[:, None, None]
    p[:, KJ] += D; print('     hair ends moved mm, at most', (1e3 * np.linalg.norm(D, axis=2).max(0)).round().tolist(), 'before the last round short', round(1e3 * float(bad), 1))
HREF2 = [None]; HREF = [None]; FREF = {}
def solve(c):
    R, p = d[c + '|R'].copy(), d[c + '|p'].copy(); loop = c in LOOP; one = c in ('Attack', 'Cast', 'Hit', 'Fidget'); X = r.skin(R, p); rep = pads(R, p, loop, one); X = r.skin(R, p); st = c == 'Standing'; rep += sheaths(R, p, loop, X, None if loop else (H_ST, one)); print(c, rep, flush=True)
    SH_ = F[np.isin(BASE[F[:, 0]], ('Scabbard', 'Sheath', 'ScabbardGold'))]; X = r.skin(R, p); T1 = [Tree(x, HARD) for x in X]
    for fr in (True, False): o = FL_[fr].run(R, p, T1, loop, None if loop or not FREF else (FREF[fr][1], FREF[fr][0]), FREF[fr][0] if one else None); FREF.setdefault(fr, (np.einsum('ab,cdb->cda', rel(R, 'B_Pelvis')[0].T, o[0] - p[0, PEL]), o[0]))
    PADF = F[np.isin(BASE[F[:, 0]], ('Pad',))]; TORS = np.vstack([HARD, PADF]); T2 = [Tree(x, TORS) for x in X]; o = hair(R, p, T2, loop, None if loop or HREF[0] is None else np.einsum('ab,cdb->cda', rel(R, 'B_Head')[0], HREF[0]) + p[0, HEAD], one or None)
    if HREF[0] is None: HREF[0] = np.einsum('ab,cdb->cda', rel(R, 'B_Head')[0].T, o[0] - p[0, HEAD])
    tips(R, p, loop, one)
    CL[c + '|R'], CL[c + '|p'], CL[c + '|KR'], CL[c + '|Kp'] = R, p, d[c + '|KR'], d[c + '|Kp']
    if c + '|v' in d: CL[c + '|v'] = d[c + '|v']
CL = {}; TMP = P / 'work/tmp'; REF = TMP / 'hang_ref.npz'
if only == ['merge']:
    for c in ALL: q = np.load(TMP / f'hang_{c}.npz'); CL.update({k: q[k] for k in q.files})
    for k in ('R', 'p', 'KR', 'Kp'): CL['Dead|' + k] = np.repeat(CL['Death|' + k][-1:], 2, 0)
    np.savez(OUT, **CL); print('HANG', sorted({k.split('|')[0] for k in CL})); sys.exit()
for c in only:
    CL.clear()
    if c != 'Standing': q = np.load(REF); HREF[0] = q['h']; HREF2[0] = q['h2']; PAD0.update(L=q['padL'], R=q['padR']); UP0.update(L=q['upL'], R=q['upR']); H_ST = {k: q[k] for k in ('B_Scabbard1', 'B_Sheath1')}; FREF.update({True: (q['f0'], q['f1']), False: (q['b0'], q['b1'])})
    DAMP_ = float(os.environ.get('DAMP', .90 if c == 'Attack' else .955)); CALM_ = 2.2 if c in ('Attack', 'Cast') else 1.3; solve(c); np.savez(TMP / f'hang_{c}{os.environ.get("HTMP", "")}.npz', **CL)
    if c == 'Standing': np.savez(REF, h=HREF[0], h2=HREF2[0], padL=PAD0['L'], padR=PAD0['R'], upL=UP0['L'], upR=UP0['R'], f0=FREF[True][0], f1=FREF[True][1], b0=FREF[False][0], b1=FREF[False][1], **HOLD)
