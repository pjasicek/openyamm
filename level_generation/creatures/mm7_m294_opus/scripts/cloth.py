"""Step 1j: cape, hair and the point of the tunic on the finished body motion: particles on the chains (fixed lengths, neighbours held together, wind of the ground speed, body and floor), then joint rotations. work/clips_body.npz -> work/clips.npz. cloth.py [clips]"""
import sys, os
from anim import *
import skel
d = dict(np.load(P / 'work/clips_body.npz')); OUT = P / 'work/clips.npz'; ALL = sorted({k.split('|')[0] for k in d}); only = sys.argv[1:] or ALL; SUB, IT = 8, 10; DT = 1 / 30 / SUB
CH = [(n, par, np.asarray(q)) for n, par, q in skel.chains()]; NP = max(len(q) for *_, q in CH); C = len(CH); B0 = np.stack([np.r_[q, np.repeat(q[-1:], NP - len(q), 0)] for *_, q in CH]); on = np.array([[k < len(q) for k in range(NP)] for *_, q in CH]); par = np.array([ix[p] for _, p, _ in CH]); fam = np.array([n[2:6] for n, *_ in CH]); cape, hair, flap = (np.nonzero(fam == f)[0] for f in ('Cape', 'Hair', 'Flap'))
L0 = np.linalg.norm(np.diff(B0, axis=1), axis=2); off = np.einsum('cba,ckb->cka', BR[par], B0 - Bp[par][:, None]); JI = [[ix[f'{n}{i + 1}'] for i in range(len(q) - 1)] for n, _, q in CH]
KEEP = np.zeros((C, NP)); KEEP[cape] = [0, .30, .050, .020, .010, .006, .004]; KEEP[hair, :5] = [0, .10, .03, .016, .012]; KEEP[flap, :3] = [0, .30, .22]          # pull towards the modelled hang, per step
DRAG = np.where(fam == 'Cape', 4.0, np.where(fam == 'Hair', 4.0, 5.0)); DRAG[cape] = [5.4, 4.2, 4.0, 3.8, 3.2]; GRAV = 9.8; GF = np.where(fam == 'Hair', .38, 1.)[:, None, None]          # the hair is heavier than the ragged cloth: less of a gust
pa = np.r_[cape[:-1], hair[:-1]]; pb = pa + 1; PL = np.linalg.norm(B0[pa] - B0[pb], axis=2); lo_, hi_ = (np.r_[np.full((len(cape) - 1, 1), a), np.full((len(hair) - 1, 1), b)] for a, b in ((.72, .7), (1.10, 1.3)))
HD0 = (B0[hair] - Bp[ix['B_Spine1']])[..., 1]          # how far behind the spine the hair lies on the clothes
TA = [0, .25, .5, .75, 1.]; TB = [0, .34, .67]                   # test points on the sheet between two chains, on every length
def rod(axis, a): return Ro.from_rotvec(axis * a).as_matrix()
def lap(R, p):
    """the point of the tunic hangs on the pelvis but lies on the thighs: directions of its chain between the two"""
    c = flap[0]; q = [np.einsum('nab,kb->nka', R[:, j] @ BR[j].T, B0[c] - Bp[j]) + p[:, j][:, None] for j in (ix['B_Pelvis'], ix['B_L_Thigh'], ix['B_R_Thigh'])]; m = q[0] * .30 + (q[1] + q[2]) * .35; out = q[0].copy()
    for k in range(NP - 1): e = m[:, k + 1] - m[:, k]; l = np.linalg.norm(e, axis=1)[:, None]; out[:, k + 1] = out[:, k] + np.where(l > 1e-6, e / np.maximum(l, 1e-9), 0) * L0[c, k]
    return out
LEGS = [('Thigh', 'Calf', .098, .080), ('Calf', 'Foot', .082, .062)]; MARG = .030
def run(name, R, p, loop, v=0., gust=None, limp=None, start=None, tail=0):
    n = len(R); limp = np.zeros(n) if limp is None else limp; gust = np.zeros((n, 3)) if gust is None else gust; Rp = R[:, par]; an = np.einsum('ncab,cb->nca', Rp, off[:, 0]) + p[:, par]; ridge = np.einsum('ncab,ckb->ncka', Rp, off) + p[:, par][:, :, None]
    f_ = np.einsum('nab,b->na', R[:, 0] @ BR[0].T, np.array([0, -1., 0])); S0 = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; back = S0 @ np.array([0, 1., 0]); lie_ = np.clip((.75 - S0[:, 2, 2]) / .5, 0, 1); yaw = np.arctan2(f_[:, 0], -f_[:, 1]) * (1 - lie_); O = rz(yaw); hang = np.einsum('nab,ckb->ncka', O, B0 - B0[:, :1]) + an[:, :, None]; kv = np.where(fam == 'Cape', .62, np.where(fam == 'Hair', .45, .35)); G = hang * kv[None, :, None, None] + ridge * (1 - kv)[None, :, None, None]; G[:, flap[0]] = lap(R, p)
    bh = back * [1, 1, 0]; bh = np.where(np.linalg.norm(bh, axis=1)[:, None] > .3, unit(bh + 1e-9), back); bk = unit(bh * .8 + back * .2)
    SB = S0.transpose(0, 2, 1)
    order = ([*range(n - 1)] * 4 + [n - 1]) if loop else [*range(n)]; x = (G[0] if start is None else start).copy(); xo = x.copy(); out = np.zeros((n, C, NP, 3)); w = on.astype(float); w[:, 0] = 0
    def step(f0, f1, u, x, xo):
        m = lambda A: A[f0] * (1 - u) + A[f1] * u
        g, pj, b_, lk, sb = m(G), m(p), m(bk), float(m(limp)), m(SB); vel = (x - xo) / DT; wind = np.array([0, v, 0.]) + m(gust) * GF; acc = np.array([0, 0, -GRAV]) - DRAG[:, None, None] * (vel - wind); xn = x + vel * DT + acc * DT * DT; sp = np.linalg.norm(xn - x, axis=2, keepdims=True); xn = x + (xn - x) * np.minimum(1, .045 / np.maximum(sp, 1e-9)); xn += (g - xn) * (KEEP * (1 - lk) * .5)[..., None]; xn[:, 0] = g[:, 0]
        caps = [(pj[ix[f'B_{q}_{a}']], pj[ix[f'B_{q}_{b}']], ra, rb) for q in 'LR' for a, b, ra, rb in LEGS] + [(pj[ix[f'B_{q}_Foot']] + [0, 0, -.06], pj[ix[f'B_{q}_Foot']] + (pj[ix[f'B_{q}_Foot']] - pj[ix[f'B_{q}_Toe0']]) * .5 + [0, 0, -.02], .055, .050) for q in 'LR'] + [(pj[0] + [0, 0, -.05], pj[ix['B_Spine1']], .130, .115)]; free = 1 - lk
        for it in range(IT):
            for k in range(NP - 1):
                e = xn[:, k + 1] - xn[:, k]; l = np.maximum(np.linalg.norm(e, axis=1), 1e-9); q = e * ((l - L0[:, k]) / l)[:, None] * on[:, k + 1][:, None]; a = .25 if k else 0; xn[:, k + 1] -= q * (1 - a); xn[:, k] += q * a
            for k in range(NP - 2):                            # stiff in bending: no fold sharper than about 50 degrees from one piece to the next
                e = xn[:, k + 2] - xn[:, k]; l = np.maximum(np.linalg.norm(e, axis=1), 1e-9); q = e * (np.maximum((.93 if k else .905) * (L0[:, k] + L0[:, k + 1]) - l, 0) / l)[:, None] * (on[:, k + 2] * free)[:, None]; xn[:, k + 2] += q * .7; xn[:, k + 1] -= q * .3 * (k > 0)
            e = xn[pb, 1:] - xn[pa, 1:]; l = np.maximum(np.linalg.norm(e, axis=2), 1e-9); t_ = np.clip(l, lo_ * PL[:, 1:], hi_ * PL[:, 1:]); q = e * ((l - t_) / l)[..., None] * .5; np.add.at(xn, (pa, slice(1, None)), q); np.add.at(xn, (pb, slice(1, None)), -q)
            if free > .01:
                X = xn[cape]
                for a_ in TA:
                    row = X[:-1] * (1 - a_) + X[1:] * a_
                    for b in TB:
                        q = row[:, :-1] * (1 - b) + row[:, 1:] * b; add = np.zeros_like(q)
                        for A, B, ra, rb in caps:
                            ab = B - A; h = np.clip((q - A) @ ab / (ab @ ab), 0, 1); e = q - A - h[..., None] * ab; rr = ra + (rb - ra) * h + MARG; eu = e @ b_; pe = (e * e).sum(-1) - eu * eu; pen = np.where((pe < rr * rr) & (eu > -.35), np.sqrt(np.maximum(rr * rr - pe, 0)) - eu, 0); add = np.maximum(add, np.clip(pen, 0, .05)[..., None])
                        add = add * b_ * free
                        for i_, wa in ((0, 1 - a_), (1, a_)): xn[cape[0] + i_:cape[-1] + i_, 1:] += add * wa * (b * .9 + .1) ; xn[cape[0] + i_:cape[-1] + i_, 1:-1] += add[:, 1:] * wa * (1 - b)
                hx = xn[hair, 1:]; cx = np.stack([np.interp(hx[..., 2], xn[cape[2], ::-1, 2], xn[cape[2], ::-1, c]) for c in range(3)], -1); gap = ((hx - cx) @ b_); need = np.maximum(.012 - gap, 0) * (hx[..., 2] < g[hair, 0, 2:3] - .05); xn[hair, 1:] += (np.minimum(need, .03) * free * on[hair, 1:])[..., None] * b_
                A, B = pj[0] + b_ * -.01, pj[ix['B_Neck']]; hx = xn[hair, 1:]; ab = B - A; h = np.clip((hx - A) @ ab / (ab @ ab), 0, 1); e = hx - A - h[..., None] * ab; eu = e @ b_; pe = (e * e).sum(-1) - eu * eu; rr = .125; pen = np.where((pe < rr * rr) & (eu > -.3), np.sqrt(np.maximum(rr * rr - pe, 0)) - eu, 0); xn[hair, 1:] += (np.clip(pen, 0, .04) * free * on[hair, 1:])[..., None] * b_
                hd = np.einsum('ab,ckb->cka', sb, xn[hair] - pj[ix['B_Spine1']])[..., 1]; need = np.clip(HD0 - np.array([0, .004, .006, .014, .030, 0, 0]) - hd, 0, .04) * free * on[hair]; need[:, 0] = 0; xn[hair] += need[..., None] * sb[1]
            xn[..., 2] = np.maximum(xn[..., 2], np.where(fam == 'Hair', .012 + .018 * lk, .040 - .012 * lk)[:, None]); xn[:, 0] = g[:, 0]
        fl = xn[..., 2] < .026; x2 = x.copy(); x2[fl, :2] = x2[fl, :2] * .4 + xn[fl, :2] * .6; return xn, x2
    if start is None:
        for _ in range(90 * SUB): x, xo = step(0, 0, 0, x, xo)
    for c, f in enumerate(order):
        if c:
            f0 = order[c - 1]
            for q in range(SUB): x, xo = step(f0, f if f > f0 else n - 1, (q + 1) / SUB, x, xo)
        out[f] = x
    if loop:                                                   # the cycle closes: what is left of the gap is spread over it
        out[0] = out[-1] if False else out[0]; gp = out[-1] - out[0]; print('  ', name, 'cloth loop gap mm', round(1000 * float((np.linalg.norm(gp, axis=2) * on).max()), 1)); out -= np.linspace(0, 1, n)[:, None, None, None] * gp[None]
    return out
def laid(R, p, X, w):
    """she falls on her back: cape and hair follow the back down and spread over the floor towards the feet instead of piling up. w: share per frame"""
    S0 = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; dn = S0 @ np.array([0, 0, -1.]); dn[:, 2] = 0; h0 = unit(dn + S0 @ np.array([0, -1e-3, 0]) * [1, 1, 0]); out = X.copy(); n = len(R)
    TURN = {**dict(zip(cape, np.radians([-16, -8, 0, 8, 16]))), **dict(zip(hair, np.radians([-36, -33, -30])))}      # the hair goes to one side, out from under the shoulder
    for c in range(C):
        if fam[c] == 'Flap': q = lap(R, p); out[:, c] = X[:, c] * (1 - w[:, None, None]) + q * w[:, None, None]; continue      # the point stays on the lap
        zf = .016 if fam[c] == 'Cape' else .022; h = np.einsum('ab,nb->na', rz(np.array([TURN[c]]))[0], h0); cur = X[:, c, 0].copy()
        for k in range(NP - 1):
            if not on[c, k + 1]: out[:, c, k + 1] = out[:, c, k]; continue
            L = L0[c, k]; rest = (B0[c, k + 1] - B0[c, k]) / L; body = S0 @ rest; sim = unit(X[:, c, k + 1] - X[:, c, k]); flat = ss(.30, .08, cur[:, 2])[:, None] * (1 if fam[c] == 'Cape' else 1); tgt = unit(body * (1 - flat) + h * flat); e = unit(sim * (1 - w[:, None]) + tgt * w[:, None]); z = cur[:, 2] + L * e[:, 2]; lo = np.maximum(zf, cur[:, 2] - L * .96) * w + np.minimum(z, zf) * (1 - w); ez = np.clip(np.maximum(z, lo) - cur[:, 2], -L, L) / L
            if fam[c] == 'Cape':                                # what would lie inside thighs or hips goes under them
                nx = cur + L * np.c_[e[:, :2], ez]; low_ = np.full(n, 9.)
                for s_ in 'LR':
                    for A, B, ra, rb in ((p[:, ix[f'B_{s_}_Thigh']], p[:, ix[f'B_{s_}_Calf']], .10, .075), (p[:, ix[f'B_{s_}_Calf']], p[:, ix[f'B_{s_}_Foot']], .070, .055)): ab = (B - A); u_ = np.clip(((nx - A) * [1, 1, 0] * ab).sum(1) / np.maximum((ab * ab * [1, 1, 0]).sum(1), 1e-6), 0, 1); c_ = A + ab * u_[:, None]; ra_ = ra + (rb - ra) * u_; hd_ = np.linalg.norm((nx - c_)[:, :2], axis=1); low_ = np.where(hd_ < ra_ + .03, np.minimum(low_, c_[:, 2] - ra_ - .012), low_)
                zt = np.maximum(np.minimum(nx[:, 2], low_), zf); ez = np.clip(ez + (zt - nx[:, 2]) / L * w, -1, 1)
            eh = unit(e * [1, 1, 0] + h * 1e-3); e = eh * np.sqrt(np.maximum(1 - ez ** 2, 0))[:, None]; e[:, 2] = ez; cur = cur + L * e; out[:, c, k + 1] = cur
    return out
def turn(U): return np.degrees(np.linalg.norm(Ro.from_matrix(U[:-1].transpose(0, 2, 1) @ U[1:]).as_rotvec(), axis=1))
def capped(U, most=33.):
    """rotations over time, none further than `most` degrees from the one before"""
    out = U.copy()
    for i in range(1, len(U)): v = Ro.from_matrix(out[i - 1].T @ U[i]).as_rotvec(); a = np.degrees(np.linalg.norm(v)); out[i] = out[i - 1] @ Ro.from_rotvec(v * min(1, most / max(a, 1e-6))).as_matrix()
    return out
def swing(a, b):
    """the smallest turn that takes direction a to b, (n,3) -> (n,3,3)"""
    v = np.cross(a, b); c = (a * b).sum(1); k = 1 / np.maximum(1 + c, .02); K = np.zeros((len(a), 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 2] = -v[:, 2], v[:, 1], -v[:, 0]; K = K - K.transpose(0, 2, 1); q, _, w = np.linalg.svd(np.eye(3) + K + np.einsum('nab,nbc->nac', K, K) * k[:, None, None]); return q @ w
def to_joints(R, root, X, lk=None):
    """particles -> joint rotations. Every joint keeps the frame of the one above it and only swings to the new direction, so nothing can spin; then a small twist, at most 25 degrees, towards its neighbours"""
    for c in range(C):
        s_ = np.nonzero(fam == fam[c])[0]; i0, i1 = max(c - 1, s_[0]), min(c + 1, s_[-1]); up = par[c]
        for i, j in enumerate(JI[c]):
            Q = R[:, up] @ BR[up].T @ BR[j]; e = -unit(X[:, c, i + 1] - X[:, c, i]); Q = swing(Q[:, :, 0], e) @ Q
            if i1 > i0:
                a_ = lambda A: A[..., i1, i, :] - A[..., i0, i, :]; b_ = BR[j].T @ a_(B0); b_[0] = 0; ref = Q @ unit(b_); now = a_(X); now = unit(now - e * (now * e).sum(1)[:, None]); g = np.arctan2((np.cross(ref, now) * e).sum(1), (ref * now).sum(1)); g = np.where(np.abs(g) < 1.6, g, 0); g = np.radians(25) * np.tanh(g * .7 / np.radians(25)); Q = Ro.from_rotvec(e * g[:, None]).as_matrix() @ Q
            if lk is not None and fam[c] != 'Flap':                                     # on the floor the sheet lies flat, its outside down
                nr = Q @ BR[j].T @ np.array([0, 1., 0]); nr = unit(nr - e * (nr * e).sum(1)[:, None]); to = np.array([0, 0, -1.]) - e * -e[:, 2:3]; ok = np.linalg.norm(to, axis=1); to = unit(to + 1e-9); g = np.arctan2((np.cross(nr, to) * e).sum(1), (nr * to).sum(1)); g = np.arctan2(gaussian_filter1d(np.sin(g) * ok, 1.5, mode='nearest'), gaussian_filter1d(np.cos(g) * ok, 1.5, mode='nearest') + 1e-9); Q = Ro.from_rotvec(e * (g * lk * ss(.15, .5, ok))[:, None]).as_matrix() @ Q
            R[:, j] = Q; up = j
    return R
VC = np.nonzero(np.isin(BASE, ('Cape', 'Hair', 'Locks')))[0]; OWN = [r.g['w'][VC][:, q].sum(1) > .12 for q in JI]; TIP_X = 1.1; TIP = {j: .5 + .3 * k / (len(q) - 1) for q in JI for k, j in enumerate(q)}          # the ends whip most, they are smoothed most
R, p = d['Standing|R'], d['Standing|p']; SF = P / 'work/cloth_stand.npy'
if 'Standing' in only: Xs = run('Standing', R, p, True); np.save(SF, Xs)
Xs = np.load(SF); d['Standing|R'] = to_joints(R.copy(), p[:, 0], Xs); d['Standing|p'] = r.fk(d['Standing|R'], p[:, 0]); S0 = Xs[0]; print('Standing: cape ends y', Xs[0][cape, -1, 1].round(3))
for c in [x for x in ALL if x not in ('Standing', 'Dead') and x in only]:
    R, p = d[c + '|R'], d[c + '|p']; n = len(R); t = np.arange(n) / 30; v = float(d[c + '|v'][0]) if c + '|v' in d else 0.; loop = c in ('Walking', 'Jog'); kw = {}
    if c == 'Hit': kw = dict(gust=keys(t, [(0, [0, 0, 0]), (.07, [0, 24, 26]), (.23, [0, 22, 26]), (.40, [0, 8, 8]), (.62, [0, 0, 0])], 1.))
    if c == 'Cast': kw = dict(gust=keys(t, [(0, [0, 0, 0]), (.35, [0, 1, 1.5]), (.62, [0, 3, 3]), (.70, [0, 7, 3.5]), (.84, [0, 5, 2.]), (1.0, [0, 0, 0]), (1.35, [0, 0, 0])], 1.))
    if c == 'Death': kw = dict(limp=ss(.42, .70, t), gust=keys(t, [(0, [0, 0, 0]), (.35, [0, 1, 1]), (.55, [0, 2.0, 2.0]), (.75, [0, 0, 0]), (1.4, [0, 0, 0])], 1.))
    X = run(c, R, p, loop, v * (1. if c == 'Jog' else 2.8), start=None if loop else S0, **kw); X = np.concatenate([gaussian_filter1d(np.concatenate([X[:-1]] * 3), 1.5 if c == 'Jog' else TIP_X, axis=0)[n - 1:2 * n - 2], X[:0]]) if loop else gaussian_filter1d(X, TIP_X, axis=0, mode='nearest'); X = np.concatenate([X, X[:1]]) if loop else X; X[:, :, 0] = np.einsum('ncab,cb->nca', R[:, par], off[:, 0]) + p[:, par]      # smoothed as points: that keeps them over the floor
    if not loop and c != 'Death':                                # back into the hang of Standing, as points, so that the floor still counts
        w = np.maximum(ss(t[-1] - (.34 if c == 'Hit' else .6), t[-1], t), 0)[:, None, None, None]; X = X * (1 - w) + (S0 - S0[:, :1] + X[:, :, :1]) * w
    if c == 'Death': X = laid(R, p, X, ss(.36, .66, t))
    def sm(R):
        for j in sum(JI, []): R[:, j] = smoothR(np.concatenate([R[:-1, j]] * 2 + [R[:, j]]), TIP[j])[n - 1:2 * n - 1] if loop else np.concatenate([R[:1, j], smoothR(R[:, j], TIP[j])[1:-1], R[-1:, j]])
        for ch_ in JI:                                          # no joint of a chain turns faster than about 30 degrees a frame
            up_ = [r.par[ch_[0]]] + list(ch_[:-1]); RAW = R.copy()
            for q_, j in enumerate(ch_):                        # a hard cap: followed forwards and backwards in time, the mean of both, capped once more
                U = R[:, up_[q_]].transpose(0, 2, 1) @ RAW[:, j]
                if turn(U).max() >= 33: U = capped(mix(capped(U), capped(U[::-1])[::-1], np.full(n, .5)))
                R[:, j] = R[:, up_[q_]] @ U
        if not loop and c != 'Death':
            w = np.maximum(ss(t[-1] - .10, t[-1], t), 0)
            for j in sum(JI, []): R[:, j] = mix(R[:, j], d['Standing|R'][0, j], w)
        return R
    CAPE_ = np.array([x == 'Cape' for x in fam])
    Rb = R.copy(); R = sm(to_joints(Rb.copy(), p[:, 0], X, kw.get('limp')))
    for it_ in range(30):                                          # what the width of the strips still puts under the floor is lifted chain by chain
        Y = r.skin(R, r.fk(R, p[:, 0]), VC)[..., 2]; lift = np.stack([np.where(own_, Y, 9).min(1) for own_ in OWN], 1); de = np.maximum(.004 - lift, 0)
        if de.max() < .002: break
        de = gaussian_filter1d(np.where(CAPE_, maximum_filter1d(de, 5 if c == 'Death' else 3, axis=0), maximum_filter1d(de, 3, axis=0) * (it_ < 14)), .8, axis=0, mode='nearest'); X[..., 1:, 2] += (de[:, :, None] * 1.35 * ss(.30, .10, X[..., 1:, 2])); R = sm(to_joints(Rb.copy(), p[:, 0], X, kw.get('limp')))
    if np.nanmax(de) > .002: print('  ', c, 'cloth still under the floor mm', round(1000 * de.max(), 1))
    if c != 'Death': R[-1] = R[0] if loop else d['Standing|R'][0]
    if not loop: R[0] = d['Standing|R'][0]
    d[c + '|R'], d[c + '|p'] = R, r.fk(R, p[:, 0]); print(c, 'cape end height mm', (X[:, cape, -1, 2].max(1) * 1000).round().astype(int)[::3].tolist(), flush=True)
    if c == 'Death': d['Dead|R'], d['Dead|p'] = np.repeat(R[-1:], 31, 0), np.repeat(d[c + '|p'][-1:], 31, 0)
if 'CLIP_OUT' in os.environ: np.savez(P / f"work/{os.environ['CLIP_OUT']}.npz", **{k: x for k, x in d.items() if k.split('|')[0] in only or (k.startswith('Dead') and 'Death' in only)}); sys.exit()
old = dict(np.load(OUT)) if OUT.exists() and sys.argv[1:] else {}; old.update({k: x for k, x in d.items() if k.split('|')[0] in only or k.startswith(('Standing', 'Dead')) or k not in old}); np.savez(OUT, **old); print('CLOTH', only)
