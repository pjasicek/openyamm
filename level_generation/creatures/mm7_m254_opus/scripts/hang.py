"""What hangs and gives way: collar over raised shoulders, head cloth over the collar, beard, aprons. Called by clips.put() after the body's motion is finished; only these joints are written."""
from motion import *
from nb import Tree
ein = lambda R, v: np.einsum('nij,nj->ni' if np.ndim(v) > 1 else 'nij,j->ni', R, v); N_ = g['n']
def lowpass(x, sig, loop): return gaussian_filter1d(x[:-1], sig, axis=0, mode='wrap')[np.arange(len(x)) % (len(x) - 1)] if loop else gaussian_filter1d(x, sig, axis=0, mode='nearest')
def widen(x, k, loop):
    from scipy.ndimage import maximum_filter1d
    return maximum_filter1d(x[:-1], k, mode='wrap')[np.arange(len(x)) % (len(x) - 1)] if loop else maximum_filter1d(x, k, mode='nearest')
COL = np.flatnonzero(isp('Collar')); _t = FC[np.isin(FC, COL).all(1)]; _c = V[_t].mean(1); _n = np.cross(V[_t[:, 1]] - V[_t[:, 0]], V[_t[:, 2]] - V[_t[:, 0]]); _o = _c - np.c_[_c[:, 0] * .35, _c[:, 1] * .35, np.full(len(_c), 1.10)]; OUT = _t[(_n * _o).sum(1) > .25 * np.linalg.norm(_n, axis=1) * np.linalg.norm(_o, axis=1)]
CU = np.unique(OUT); OT = np.searchsorted(CU, OUT); CAPS = {s: np.flatnonzero(isp('ShoulderCap.' + s, 'UpperArm.' + s)) for s in 'LR'}; CLO = np.flatnonzero(isp('HeadCloth')); SIDE = {s: CU[V[CU][:, 0] * k > .05] for s, k in (('L', 1), ('R', -1))}
def signed(tree, x, tang=.82):                             # signed distance to an open sheet, + outside; points whose nearest place is past its edge do not count (nan)
    c, i, d = tree.near(x, 1.); w = x - c; h = (w * tree.N[i]).sum(1); return np.where(np.abs(h) >= tang * d, h, np.nan)
def pskin(sel, A, t): w = W[sel]; return np.einsum('vj,jab,vb->va', w, A, V[sel], optimize=True) + w @ t
def world(R, p, f): A = R[f] @ BR.transpose(0, 2, 1); return A, p[f] - np.einsum('jab,jb->ja', A, Bp)
FL_ = {}
def flap_cost(s):
    """What the corner of one side is weighed by: collar points that ride on the flap, the shoulder, arm and trunk under them, and the collar's outer sheet of that side."""
    if s not in FL_:
        k = 1 if s == 'L' else -1; i = ix[f'B_{s}_Flap']; top = CU[W[CU][:, i] + W[CU][:, ix[f'B_{s}_Corner']] > .35]; und = [a for a, n in enumerate(PARTS) if n in ('ShoulderCap.' + s, 'UpperArm.' + s, 'Trunk')]; uf = FC[np.isin(part[FC[:, 0]], und) & (V[FC][:, :, 0].mean(1) * k > .05) & (V[FC][:, :, 2].mean(1) > 1.08)]; uv, ut = np.unique(uf, return_inverse=True)
        side = CU[V[CU][:, 0] * k > .04]; ot = OUT[np.isin(OUT, side).all(1)]; u, tt = np.unique(ot, return_inverse=True); cap = CAPS[s][V[CAPS[s]][:, 2] > 1.22]; tk = np.flatnonzero(isp('Trunk')); tk = tk[(V[tk][:, 0] * k > .06) & (V[tk][:, 2] > 1.10)]; FL_[s] = i, k, top, uv, ut.reshape(-1, 3), u, tt.reshape(-1, 3), cap, tk
    return FL_[s]
def flap_fit(s, C, A, t, p0, q0, margin=.009):
    """(q, r) in degrees: corner up, and front edge up / rear edge down; the pair at which the corner lies closest on the shoulder without going into it"""
    i, k, top, uv, ut, u, tt, cap, tk = flap_cost(s); below = Tree(pskin(uv, A, t), ut); x = np.vstack([pskin(cap, A, t), pskin(tk, A, t)]); mg = np.r_[np.full(len(cap), margin), np.full(len(tk), .010)]; wg = np.r_[np.full(len(cap), 12.), np.full(len(tk), 50.)] / len(cap); base = np.maximum(signed(Tree(V[u], tt), V[tk]), -.02); mg[len(cap):] = np.minimum(.010, np.where(np.isfinite(base), -base - .001, .010)); memo = {}
    def cost(q, r):
        if (q, r) not in memo:
            A2 = C @ rv(-X * math.radians(r)) @ rv(-Y * k * math.radians(q)); j = ix[f'B_{s}_Corner']; A[i] = A[j] = A2; t[i] = t[j] = p0 - A2 @ Bp[i]; h = signed(Tree(pskin(u, A, t), tt), x); g = np.abs(h) < .09; d = below.near(pskin(top, A, t), 1.)[2]; memo[q, r] = (np.maximum(h[g] + mg[g], 0) * wg[g]).sum() + np.maximum(d - .012, 0).mean() + 3e-6 * (q * q + r * r) + (1 if abs(q) > 60 or abs(r - 9) > 18 else 0)
        return memo[q, r]
    q, r = (round(z) for z in q0)
    for st in (12, 6, 3, 1):
        while True:
            b = min(((q + a * st, r + c * st) for a in (-1, 0, 1) for c in (-1, 0, 1)), key=lambda z: cost(*z))
            if b == (q, r): break
            q, r = b
    return (q, r), cost(q, r)
def flaps(R, root, loop):
    """The corner of the collar lies on the shoulder and goes with it: it turns about both level axes of the chest so far that it rests on cap and arm."""
    n = len(R); p = fk(R, root); out = {}; C = fr(R, ix['B_Spine2'])
    for s in 'LR':
        i = flap_cost(s)[0]
        a = np.zeros((n, 2)); last = (0, 0)
        for f in range(n): A, t = world(R, p, f); last = flap_fit(s, C[f], A, t, p[f, i], last)[0]; a[f] = last
        a = lowpass(a, 1.3, loop);  out[s] = a; R[:, i] = C @ rv(np.outer(np.radians(-a[:, 1]), X)) @ rv(np.outer(np.radians(a[:, 0]), -Y * flap_cost(s)[1])) @ BR[i]; j = ix[f'B_{s}_Corner']; R[:, j] = fr(R, i) @ BR[j]
    return {s: (x.min(0).round().astype(int).tolist(), x.max(0).round().astype(int).tolist()) for s, x in out.items()}
CB0, CB1 = {}, {}; CV, CT_ = {}, {}
for _s in 'LR': _f = FC[np.isin(part[FC[:, 0]], [i for i, n in enumerate(PARTS) if n in ('ShoulderCap.' + _s, 'UpperArm.' + _s)])]; CV[_s], _i = np.unique(_f, return_inverse=True); CT_[_s] = _i.reshape(-1, 3)
def cloth_base():
    A = np.repeat(np.eye(3)[None], NJ, 0); T_ = Tree(V[CU], OT)
    for b in 'BLR': sel = CLO[W[CLO][:, ix[f'B_Cloth_{b}']] > .35]; h = signed(T_, V[sel], .7); h = h[np.abs(h) < .05]; CB0[b] = (h < -.004).sum() / len(sel); CB1[b] = np.maximum(-h - .006, 0).sum() / len(sel) + .0004
def cloths(R, root, loop, top=21):
    cloth_base()
    """The three sides of the head cloth swing outwards by the least angle that keeps their hems off the collar."""
    n = len(R); p = fk(R, root); H = fr(R, ix['B_Head']); w = W[CLO]; res, keep = {}, {}
    for b, ax in (('B', X), ('L', -Y), ('R', Y)):          # + swings the hem away from the neck
        i = ix[f'B_Cloth_{b}']; sel = CLO[w[:, i] > .35]; a = np.zeros(n); HB = H if b == 'B' else H @ rv(np.outer(np.radians(.45 * keep['B'][2]), X))      # the sides swing back with the back piece
        for f in range(n):
            A, t = world(R, p, f); T_ = Tree(pskin(CU, A, t), OT); best = 38 if b == 'B' else top
            if b != 'B':                                   # between collar and arm: where both leave no room, the least of both evils, also inwards
                tc = Tree(pskin(CV[b], A, t), CT_[b]); cost = []
                for q in np.arange(-9, top + 1, 3.):
                    A2 = HB[f] @ rv(ax * math.radians(q)); A[i] = A2; t[i] = p[f, i] - A2 @ Bp[i]; y = pskin(sel, A, t); h = signed(T_, y, .7); h = h[np.abs(h) < .05]; m_, j_, d_ = tc.near(y, 1.); g_ = ((y - m_) * tc.N[j_]).sum(1); g_ = g_[d_ < .06]
                    cost.append((max((h < -.004).sum() / len(sel) - .05 - CB0[b], 0) * .05 + max(np.maximum(-h - .006, 0).sum() / len(sel) - CB1[b], 0) * 9 + 4 * np.maximum(-g_ - .002, 0).sum() / len(sel) + 2e-5 * abs(q), q))
                a[f] = min(cost)[1]; continue
            for q in np.arange(0, (38 if b == 'B' else top) + 1, 3.):
                A2 = HB[f] @ rv(ax * math.radians(q)); A[i] = A2; t[i] = p[f, i] - A2 @ Bp[i]; h = signed(T_, pskin(sel, A, t), .7)
                h = h[np.abs(h) < .05]
                ok = (h < -.004).sum() <= (.05 + CB0[b]) * len(sel)
                if ok and b != 'B': y = pskin(sel, A, t); tc = Tree(pskin(CV[b], A, t), CT_[b]); m_, j_, d_ = tc.near(y, 1.); ok = not np.any((((y - m_) * tc.N[j_]).sum(1) < -.004) & (d_ < .06))
                if ok: best = q; break
            a[f] = best
        a = lowpass(widen(a, 5, loop), 1.7, loop) if b == 'B' else lowpass(a, 1.15, loop); keep[b] = (i, ax, a, HB)
    m_ = (keep['L'][2] + keep['R'][2]) / 2                   # both sides move alike
    for b, (i, ax, a, HB) in keep.items(): a = a if b == 'B' else m_ * .7 + a * .3; R[:, i] = HB @ rv(np.outer(np.radians(a), ax)) @ BR[i]; res[b] = (int(a.min()), int(a.max()))
    return res
def beard(R, root, loop, lying=False):
    """A stiff plait: it stands with the chin, and hangs down by a third when the head tips; the end lags a little."""
    n = len(R); h = ix['B_Head']; H = fr(R, h); d0 = unit(Bp[ix['B_Beard1']] - Bp[ix['B_Beard']]); d = ein(H, d0); dn = np.tile([0, 0, -1.], (n, 1)); C = fr(R, ix['B_Spine2']); front = ein(C, -Y)
    for nm, k, sg in (('B_Beard', .22, 1.2), ('B_Beard1', .34, 2.0)):
        w = d * (1 - k) + dn * k; w = unit(w); w = unit(lowpass(w, sg, loop)); s_ = (w * front).sum(1); w = unit(w + front * np.maximum(.10 - s_, 0)[:, None] * 1.3); Q = np.array([minrot(a, b) for a, b in zip(d, w)]); R[:, ix[nm]] = Q @ H @ BR[ix[nm]]
def beard_clear(R, root, loop, top=70):
    """The plait lies on the collar, never in it: it tips forward about the chin by the least angle that keeps it out."""
    n = len(R); p = fk(R, root); sel = np.flatnonzero(isp('Beard')); sel = sel[np.linalg.norm(V[sel] - Bp[ix['B_Beard']], axis=1) > .040]; ax = ein(fr(R, ix['B_Spine2']), X); js = [ix['B_Beard'], ix['B_Beard1']]; a = np.zeros(n)
    for f in range(n):
        A, t = world(R, p, f); T_ = Tree(pskin(CU, A, t), OT); best = top; A0 = [A[j].copy() for j in js]
        for q in np.arange(0, top + 1, 4.):
            M = rv(-ax[f] * math.radians(q)); o = p[f, js[0]]
            for j, a0 in zip(js, A0): A[j] = M @ a0; t[j] = o + M @ (p[f, j] - o) - A[j] @ Bp[j]
            h = signed(T_, pskin(sel, A, t), .7); h = h[np.abs(h) < .10]
            if not np.any(h < .004): best = q; break
        a[f] = best
    a = lowpass(widen(a, 5, loop), 1.5, loop); M = rv(-ax * np.radians(a)[:, None])
    for j in js: R[:, j] = M @ R[:, j]
    return int(a.min()), int(a.max())
G_ = 9.81; W3 = np.array([-1., 0, 1])[:, None]
LEGT = FC[np.isin(part[FC[:, 0]], [i for i, n_ in enumerate(PARTS) if n_.split('.')[0] in ('Thigh', 'Leg', 'Knee', 'LegHem', 'Pelvis')])]; LEGV, _i = np.unique(LEGT, return_inverse=True); LEGT = _i.reshape(-1, 3)
def surface(tri, q):
    """How far out (2nd coordinate) the triangles lie over the places q (1st and 3rd coordinate); -9 where there is none."""
    a, b, c = (tri[:, j][:, [0, 2]] for j in range(3)); d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); d = np.where(np.abs(d) < 1e-9, 1e-9, d); y = q[:, None, [0, 2]]
    u = ((b[:, 1] - c[:, 1]) * (y[..., 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y[..., 1] - c[:, 1])) / d; w = ((c[:, 1] - a[:, 1]) * (y[..., 0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y[..., 1] - c[:, 1])) / d; return np.where((u >= -.002) & (w >= -.002) & (u + w <= 1.004), u * tri[:, 0, 1] + w * tri[:, 1, 1] + (1 - u - w) * tri[:, 2, 1], -9.).max(1)
def links(R, js, q0, x, PV):
    for i, j in enumerate(js): d0 = ein(PV, unit(q0[i + 1] - q0[i])); d1 = unit(x[:, i + 1] - x[:, i]); R[:, j] = np.array([minrot(u_, w_) for u_, w_ in zip(d0, d1)]) @ PV @ BR[j]
def off_legs(R, root, loop, a, sg, ch, rec, PV, margin=.005, rounds=5, on=1.):
    """The panel as it is drawn, not only its chains, stays outside the legs: what is still inside moves the chain points outwards."""
    sel = np.flatnonzero(isp('ApronFront' if a == 'F' else 'ApronBack')); n = len(R); zs = ch['L'][1][:, 2]; hat = np.stack([np.interp(V[sel][:, 2], zs[::-1], np.eye(5)[k][::-1]) for k in range(5)], 1); sd = {'L': ss(-.05, .02, V[sel][:, 0]), 'R': ss(.05, -.02, V[sel][:, 0])}; F = PV * np.array([1., sg, 1])[None, None]; worst = []
    for it in range(rounds):
        p = fk(R, root); X_ = skin(R, p, np.r_[sel, LEGV]); need = {s: np.zeros((n, 5)) for s in 'LR'}; w_ = 0
        for f in range(n):
            y = X_[f] @ F[f]; c, l = y[:len(sel)], y[len(sel):]; o = surface(l[LEGT], c); d = np.where(o > -5, o + margin - c[:, 1], 0); d = np.where(d < .13, np.maximum(d, 0), 0) * np.broadcast_to(on, n)[f]; w_ = max(w_, d.max())
            for s in 'LR': need[s][f] = (d[:, None] * (hat > .15) * (sd[s] > .3)[:, None]).max(0)
        worst.append(round(1000 * w_))
        o_ = np.einsum('nki,ni->nk', rec['L'] - rec['R'], PV @ [0, sg, 0.]); hi = o_ + need['L'] - need['R']; need['R'] = need['R'] + np.maximum(hi - 1.1 * LOOSE[a], 0) * (need['L'] > 0); need['L'] = need['L'] + np.maximum(-hi - 1.1 * LOOSE[a], 0) * (need['R'] > 0)      # the other half goes along
        if w_ < margin * .6: break
        for s in 'LR':
            q = lowpass(np.stack([widen(z, 3, loop) for z in need[s].T], 1), .7, loop); q[:, 0] = 0; js, q0, L = ch[s]; x = rec[s] + (PV @ [0, sg, 0.])[:, None] * q[..., None] * .8
            for _ in range(6):                             # the links keep their length
                for i in range(4): d = x[:, i + 1] - x[:, i]; x[:, i + 1] = x[:, i] + unit(d) * L[i]
            rec[s] = x; links(R, js, q0, x, PV)
    print('apron', a, 'off the legs, mm inside per round', worst)
AIR = dict(Walk2=(.05, 0.), Running=(.16, .17), Sprint=(.24, .27))      # front, rear: the air a walker or runner meets, as a share of the cloth's weight, backwards
LIE, LAY = None, .008                                       # frame at which a falling body lands on its back; height at which the rear panel then lies
LOOSE = dict(F=.075, B=.05)                                # how far one half of a panel may stand out before the other half goes along
def aprons(R, root, loop, floor=.020, cycles=3, sub=6, name='', thick=.022, damp=.972, legs_on=1.):
    """Four-link chains of heavy cloth: they hang, the thighs push them, the floor carries them. The two halves of a panel are kept close to one plane."""
    n = len(R); m = n - 1 if loop else n; p = fk(R, root); PV = fr(R, 0); dt = 1 / 30 / sub; seq = list(range(m)) * cycles if loop else [0] * 20 + list(range(n)); keep_ = {}
    leg = {s: [p[:, ix[f'B_{s}_{x}']] for x in ('Thigh', 'Calf', 'Foot')] for s in 'LR'}
    for a, sg in (('F', -1), ('B', 1)):
        half = .032 if a == 'F' else .055; ch = {}
        for s in 'LR':
            js = [ix[f'B_Apron{a}{s}{i}'] for i in range(4)]; end = Bp[js[3]] + (Bp[js[3]] - Bp[js[2]]) * [1, 1, 1.] ; end[2] = .552 if a == 'F' else .598; q0 = np.array([Bp[j] for j in js] + [end]); L = np.linalg.norm(np.diff(q0, axis=0), axis=1); ch[s] = (js, q0, L)
        def at(f0, f1, u, x): return x[f0] * (1 - u) + x[f1] * u
        st = {s: (lambda q: [root[seq[0]] + (q - Bp[0]) @ PV[seq[0]].T] * 2)(ch[s][1]) for s in 'LR'}; rec = {s: np.zeros((n, 5, 3)) for s in 'LR'}; fold = .86 if LIE is None else .955
        last = {}
        for c_, f in enumerate(seq):
            f0 = seq[c_ - 1] if c_ else f
            for k in range(sub):
                u = (k + 1) / sub; r0 = at(f0, f, u, root); Pk = PV[f0] * (1 - u) + PV[f] * u; Pk = np.stack([unit(Pk[:, 0]), unit(Pk[:, 1]), unit(Pk[:, 2])], 1); out_ = Pk @ [0, sg, 0.]; cap = []
                for t in 'LR':
                    h, kn, an = (at(f0, f, u, x) for x in leg[t]); cap += [(h, kn, .106, .088), (kn, an, .070, .052)] if a == 'F' else [(h, kn, .108, .080), (kn, an, .070, .056)]
                CA, CB, CR0, CR1 = (np.array(z_) for z_ in zip(*cap))
                for s in 'LR':
                    js, q0, L = ch[s]; x, xo = st[s]; an_ = r0 + (q0 - Bp[0]) @ Pk.T; va = an_ - last.get(s, an_); last[s] = an_; v = va + (x - xo - va) * (damp if a == 'F' else .955 if name in ('Running', 'Sprint') else .925); v = np.clip(v, -.05, .05); xo = x.copy(); x = x + v + np.array([0, AIR.get(name, (0., 0.))[a == 'B'] * G_ * dt * dt, -G_ * dt * dt]); hang_ = an_ if False else None
                    for it in range(8):
                        x[0] = an_[0]; x[1] = x[1] + .20 * ((an_[1] + 0 * x[1]) - x[1]) if it == 0 else x[1]      # the belt holds the top stiffly
                        for i in range(4):
                            d = x[i + 1] - x[i]; l = np.linalg.norm(d); e = d * (1 - L[i] / max(l, 1e-9)); x[i + 1] -= e * (1. if i == 0 else .62); x[i] += 0 if i == 0 else e * .38
                        for i in range(3):                  # stiff cloth: a link does not fold more than about 35 degrees against the one before
                            d0, d1 = unit(x[i + 1] - x[i]), unit(x[i + 2] - x[i + 1]); c = d0 @ d1
                            if c < fold: x[i + 2] += (x[i + 1] + unit(d1 + d0 * (fold - c) * 1.5) * L[i + 1] - x[i + 2]) * (.5 if LIE is None else .9)
                        lat = Pk[:, 0]                      # the panel's own width: its inner and outer edge touch the legs, not only the chain
                        y = x[1:, None, None] + W3[None, :, None] * lat * half; ab = CB - CA; q_ = np.clip(((y - CA) * ab).sum(-1) / (ab * ab).sum(-1), 0, 1); dd = y - CA - ab * q_[..., None]; rr = CR0 + (CR1 - CR0) * q_ + (thick if a == 'F' else .016); al = dd @ out_; pe = dd - al[..., None] * out_; h2 = rr * rr - (pe * pe).sum(-1); sq = np.sqrt(np.maximum(h2, 0)); push = np.where((h2 > 0) & (al < sq) & (al > -.16), sq - al, 0).max((1, 2)); x[1:] += out_ * push[:, None] * .8
                        if a == 'B':                        # and the seat of the brief, which moves with the pelvis
                            q_ = (x - r0) @ Pk; k_ = np.interp(q_[:, 2] + Bp[0, 2], (.62, .69, .90), (0., .170, .170)) - Bp[0, 1] - q_[:, 1]; k_[0] = 0; x += out_ * np.maximum(k_, 0)[:, None]
                        for i in range(1, 5):
                            z0 = floor + .004 * (a == 'F')
                            if x[i, 2] < z0: x[i, 2] = z0; xo[i, :2] += (x[i, :2] - xo[i, :2]) * .6
                    st[s] = [x, xo]
                l_, r_ = st['L'][0], st['R'][0]             # one panel: both halves share their way outwards
                for i in range(1, 5):                      # a panel does not wander off sideways
                    for q_, k_ in ((l_, 1), (r_, -1)): dv = (q_[i] - r0) @ Pk[:, 0] + Bp[0, 0] - k_ * ch['L'][1][i, 0]; q_[i] -= Pk[:, 0] * np.sign(dv) * max(abs(dv) - .006 * i, 0) * .7
                for i in range(1, 5): dl = (l_[i] - r_[i]) @ out_; e_ = dl * .04; l_[i] -= out_ * e_; r_[i] += out_ * e_; ex = np.sign(dl) * max(abs(dl) - LOOSE[a], 0); (r_ if ex > 0 else l_)[i] += out_ * abs(ex); lt = Pk[:, 0]; w_ = ((l_[i] - r_[i]) @ lt - 2 * ch['L'][1][i, 0]) * .45; l_[i] -= lt * w_; r_[i] += lt * w_
            if not loop and c_ < 20: continue
            for s in 'LR': rec[s][f] = st[s][0]
        for s in 'LR':
            js, q0, L = ch[s]; x = rec[s]
            if loop: x[-1] = x[0]
            rel = np.einsum('nji,nkj->nki', PV, x - root[:, None]); rel = lowpass(rel, 1.25 if loop and n < 30 else 1.0, loop); x = np.einsum('nij,nkj->nki', PV, rel) + root[:, None]
            rec[s] = x; links(R, js, q0, x, PV)
        off_legs(R, root, loop, a, sg, ch, rec, PV, on=legs_on if LIE is None or a == 'F' else legs_on * (1 - ss(-4, 0, np.arange(n) - LIE)))
        if LIE is not None and a == 'B':                   # the rear panel of the fallen: it comes to lie flat on the floor under the hips, towards the feet, square to the belt
            w = ss(-3, 5, np.arange(n) - LIE)[:, None]; go = PV @ [0, 0, -1.] * [1, 1, 0]; go = unit(go)
            for s in 'LR':
                js, q0, L = ch[s]; x = rec[s].copy(); x[:, 0] = root + ein(PV, q0[0] - Bp[0]); d_ = [unit(rec[s][:, i + 1] - rec[s][:, i]) for i in range(4)]
                for i in range(4): dz = np.clip((LAY - x[:, i, 2]) / L[i], -.8, .8); flat = go * np.sqrt(1 - dz ** 2)[:, None] + np.outer(dz, Z); dd = unit(d_[i] * (1 - w) + flat * w); low = np.clip((LAY - x[:, i, 2]) / L[i], -.99, .99); dz2 = np.maximum(dd[:, 2], np.where(np.arange(n) >= LIE - 8, low, -1)); dd = np.c_[unit(dd[:, :2]) * np.sqrt(np.maximum(1 - dz2 ** 2, 0))[:, None], dz2]; x[:, i + 1] = x[:, i] + dd * L[i]
                rec[s] = x; links(R, js, q0, x, PV)
        keep_[a] = rec
    return keep_
def back_lobe(R, root, loop, top=16.):
    """The lobe of the collar behind follows the back: when the chest bends over the waist it sinks towards the back instead of standing off like a plate."""
    C = fr(R, ix['B_Spine2']); lean = np.degrees(np.arctan2(-ein(C, Z)[:, 1], ein(C, Z)[:, 2])); want = top * ss(12, 44, lean); n = len(R); p = fk(R, root); i = ix['B_Collar_B']; a = np.zeros(n)
    sel = np.flatnonzero(isp('Trunk')); sel = sel[(V[sel][:, 1] > .04) & (V[sel][:, 2] > 1.12)]; h = signed(Tree(V[CU], OT), V[sel]); h = h[np.abs(h) < .06]; lim = -.0025
    for f in range(n):
        A, t = world(R, p, f); x = pskin(sel, A, t)
        for q in np.arange(want[f], -13., -2.):            # as far down as the back lets it
            A2 = C[f] @ rv(X * math.radians(-q)); A[i] = A2; t[i] = p[f, i] - A2 @ Bp[i]; h = signed(Tree(pskin(CU, A, t), OT), x); h = h[np.abs(h) < .06]; a[f] = q
            if not np.any(h > lim): break
    a = lowpass(-widen(-a, 5, loop), 1.2, loop); R[:, i] = C @ rv(np.outer(np.radians(-a), X)) @ BR[i]; return int(a.min()), int(a.max())
def settle(R, loop, k=16):
    """A clip that ends in the pose it began with also ends with its cloth as it began: the last frames swing home."""
    b = [ix[x] for x in ('B_Pelvis', 'B_Spine2', 'B_Head', 'B_L_Thigh', 'B_R_Thigh')]; n = len(R)
    if loop or np.abs(R[-1][b] - R[0][b]).max() > .1: return
    w = ss(n - 1 - k, n - 1, np.arange(n))
    for names, par in (([x for x in ix if 'Apron' in x], 'B_Pelvis'), (['B_Beard', 'B_Beard1', 'B_Cloth_B', 'B_Cloth_L', 'B_Cloth_R'], 'B_Head')):
        F = R[:, ix[par]]
        for x in names:
            j = ix[x]; l = np.einsum('nji,njk->nik', F, R[:, j]); d = Ro.from_matrix(l[0][None] @ l.transpose(0, 2, 1)).as_rotvec(); R[:, j] = np.einsum('nij,njk->nik', F, Ro.from_rotvec(d * w[:, None]).as_matrix() @ l)
NOCORNER = "nocorner" in " ".join(__import__("sys").argv); POS = {}                                                   # places of the leaf joints that are shifted against their parents
def corners(R, root, name):
    import collar_fit
    p = fk(R, root); POS.clear()
    for j, (Q, q) in collar_fit.fit(R, p, CU, OT, even=name == 'Attack', tell=name, go=name == 'Attack').items(): R[:, j] = Q @ BR[j]; POS[j] = q
    if name == 'Attack':                                   # the head cloth lies over the raised collar as one cloth
        import veil_fit
        for j, q in POS.items(): p[:, j] = q
        for j, (Q, q) in veil_fit.fit(R, p, CU, OT, name, win=(6, 14, 38, 48)).items(): R[:, j] = Q @ BR[j]; POS[j] = q
def dress(R, root, loop, name=''): halves(R); lobe = 0; R.__setitem__((slice(None), ix['B_Collar_B']), fr(R, ix['B_Spine2']) @ BR[ix['B_Collar_B']]); more = flaps(R, root, loop); a = [int(np.degrees(np.linalg.norm(Ro.from_matrix(np.einsum('nij,nkj->nik', fr(R, ix[f'B_{s}_Flap']), fr(R, ix['B_Spine2']))).as_rotvec(), axis=1)).max()) for s in 'LR']; b = cloths(R, root, loop); beard(R, root, loop); c = beard_clear(R, root, loop); aprons(R, root, loop, name=name); settle(R, loop); corners(R, root, name) if not NOCORNER else None; return dict(lobe=lobe, more=more, flap=a, cloth=b, beard=c)
