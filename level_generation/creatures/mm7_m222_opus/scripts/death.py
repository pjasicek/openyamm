"""Step 6c2: the death. She doubles up, her knees give way and she comes down backwards on her right side, legs together and bent; the scimitar slips out of her hand as she lands and lies flat in
front of her. After the impact the body settles into a resting pose in which hips, shoulder, head, both legs, elbow and hands touch the floor on the real vertices (nothing sinks in, nothing hovers).
python death.py -> clips 'death' and 'dead' in work/clips.npz, the sword's own path in '<clip>|S' (from the standing pose on)."""
from scipy.optimize import brentq
import fast
from solve import *
from film import SV, sword_frame
PT = np.array([str(x) for x in r_['parts']])[r_['part']]; V, F, W = r_['V'], r_['F'], r_['W']; own = np.array(N)[W.argmax(1)]; GAP = .001; REL, OPEN = 20, 6      # frame in which the hand opens, frames it takes
HARD = ~np.isin(PT, ['hair', 'tasset_L', 'tasset_R'])
def lowest(R, X, m): return float((np.einsum('vj,jb,vjb->v', W[m], R[:, 2], V[m][:, None] - H[None], optimize=True) + W[m] @ X[:, 2]).min())
def local(R): L = R.copy(); [L.__setitem__((slice(None), j), np.einsum('nji,njk->nik', R[:, PA[j]], R[:, j])) for j in range(1, len(N))]; return L
def world(L): R = L.copy(); [R.__setitem__((slice(None), j), R[:, PA[j]] @ L[:, j]) for j in range(1, len(N))]; return R
def mix(LA, LB, js, w): [LA.__setitem__((slice(None), j), slerp(LA[:, j], LB[:, j], w)) for j in js]
ARM = {s: [IX[f'B_{s}_{k}'] for k in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Hand')] for s in 'LR'}; on = lambda *k: np.isin(own, k) & HARD
def ride(R):
    """Shoulder plate and scabbard as hang.py will set them, so that they are on the floor here too."""
    R[IX['B_Plate']] = slerp(slerp(R[None, IX['B_R_Clavicle']], R[None, IX['B_Spine2']], [.35]), R[None, IX['B_R_UpperArm']], [.22])[0]; R[IX['B_Scabbard']] = slerp(R[None, IX['B_Spine1']], R[None, IX['B_Spine2']], [.55])[0]
def rest(R, root):
    """One pose, laid down piece by piece until everything touches."""
    R, root = R.copy(), root.copy(); pos = lambda: fk(R[None], root[None])[0]; o = {}; legs_ = np.isin(PT, ['wrap', 'bands', 'greave_L', 'greave_R', 'shoe_L', 'shoe_R'])
    def turn(j, ax, a): q = rv(np.asarray(ax) * a); R[[j] + KIDS[j]] = q @ R[[j] + KIDS[j]]; ride(R)
    def touch(n, tip, m, lim=1.0, at=GAP, other=None):
        """Turns joint n until its part m lies on the floor, or on `other` if that comes first."""
        j = I(n); p = pos(); d = nrm(p[I(tip)] - p[j]); ax = nrm(np.cross(d, [0, 0, 1.])); keep = R.copy()
        def f(a): R[:] = keep; turn(j, ax, a); return lowest(R, pos(), m) - at
        a = np.linspace(-lim, lim, 101); y = np.array([f(x) for x in a]); k = np.flatnonzero(np.sign(y[:-1]) != np.sign(y[1:]))
        if not len(k): b = a[np.abs(y).argmin()]; f(b); return f'{np.degrees(b):.0f} (open {1000 * np.abs(y).min():.0f} mm)'
        k = k[np.abs(a[k]).argmin()]; x = brentq(f, a[k], a[k + 1], xtol=1e-5); f(x); return round(float(np.degrees(x)), 1)
    ride(R); hips, chest = on('B_Pelvis') & np.isin(PT, ['trunks', 'belt']), on('B_Spine1', 'B_Spine2', 'B_R_Clavicle', 'B_Plate', 'B_Scabbard')
    def tilt(a): q = rv(np.array([0, a, 0])); Q = q @ R; X_ = fk(Q[None], root[None])[0]; return lowest(Q, X_, hips) - lowest(Q, X_, chest)
    g = np.linspace(-.5, .5, 41); y = np.array([tilt(x) for x in g]); k = np.flatnonzero(np.sign(y[:-1]) != np.sign(y[1:])); a = brentq(tilt, g[k[np.abs(g[k]).argmin()]], g[k[np.abs(g[k]).argmin()] + 1]) if len(k) else 0.; R[:] = rv(np.array([0, a, 0])) @ R; o['tilt'] = round(np.degrees(a), 1); root[2] -= min(lowest(R, pos(), hips), lowest(R, pos(), chest)) - GAP
    o['neck'] = touch('Neck', 'Head', on('B_Head'))
    for s in 'RL': o[s + ' thigh'] = touch(f'{s}_Thigh', f'{s}_Calf', on(f'B_{s}_Thigh')) if s == 'R' else ''; o[s + ' leg'] = touch(f'{s}_Thigh' if s == 'L' else f'{s}_Calf', f'{s}_Foot', on(f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe0'))
    o['R arm'] = touch('R_UpperArm', 'R_Forearm', on('B_R_UpperArm', 'B_R_UpperArmTwist', 'B_R_Forearm')), touch('R_Forearm', 'R_Hand', on('B_R_ForearmTwist', 'B_R_Forearm', 'B_R_Hand') | np.char.startswith(own, 'B_R_Finger'))
    # the upper arm lies over her side, forearm and hand hang down in front of the belly: the place with the least contact on the real meshes, as low as it goes
    p = pos(); q = SD['L']; fr = nrm((R[I('Spine1')] @ [0, -1., 0]) * [1, 1, 0]); dn = nrm((R[I('Spine1')] @ [0, 0, -1.]) * [1, 1, 0]); S_ = p[I('L_UpperArm')]; Rc = R[None, I('L_Clavicle')].copy(); am = np.isin(PT, ['glove', 'cuffs', 'arm_L', 'rag', 'mail']) & np.char.startswith(own, 'B_L_') & ~np.isin(own, ['B_L_Clavicle', 'B_L_UpperArm']); tm = ~np.char.startswith(own, 'B_L_') & HARD | on('B_L_Thigh') | np.char.startswith(PT.astype(str), 'tasset'); of = F[tm[F].all(1)]; at = lambda R_, X_, m: np.einsum('vj,jab,vjb->va', W[m], R_, V[m][:, None] - H[None], optimize=True) + W[m] @ X_; full_ = np.zeros_like(V); full_[tm] = at(R, p, tm); best = None; rng = np.random.default_rng(5); lo_, hi_ = np.array([.10, .02, .05, -np.pi, -1.6]), np.array([.34, .34, .30, np.pi, 1.6])
    def pose(x): Q = R[None].copy(); W_ = np.r_[(p[I('Spine2')] + fr * x[0] + dn * x[1])[:2], x[2]]; psi = np.array([x[3]]); Rf = arm('L', S_[None], Rc, W_[None], np.eye(3)[None], psi)[1]; k_ = put('L', S_[None], Rc, W_[None], Rf @ rv(x[4] * q['f'][None]), psi, Q); fingers('L', Q, FIST * .4); return Q[0], k_
    def cost_(x): Q, k_ = pose(x); xa = fk(Q[None], root[None])[0]; up_ = np.degrees(np.arccos(np.clip(nrm(xa[I('L_Forearm')] - xa[I('L_UpperArm')]) @ -Q[I('Spine2')][:, 2], -1, 1))); a_ = at(Q, fk(Q[None], root[None])[0], am); d = fast.nearest(a_, full_, of, .05)[0]; return (np.maximum(.003 - np.where(d < -.045, .05, d), 0) ** 2).sum() * 4e4 + (np.maximum(.002 - a_[:, 2], 0) ** 2).sum() * 4e4 + 12 * a_[np.isin(own[am], ['B_L_Hand'])][:, 2].mean() + 3e3 * max(k_['short'][0], 0) ** 2 + (max(up_ - 45, 0) / 12) ** 2 + (max(abs(k_['tu'][0]) - .9, 0) ** 2 + max(abs(k_['tw'][0]) - .8, 0) ** 2) * 20
    for n_ in range(900):
        x = lo_ + (hi_ - lo_) * rng.random(5) if n_ < 350 or best is None else np.clip(best[1] + rng.normal(size=5) * (hi_ - lo_) * .08 * .997 ** (n_ - 350), lo_, hi_); c_ = cost_(x); best = (c_, x) if best is None or c_ < best[0] else best
    R[:], k_ = pose(best[1]); o['L arm'] = f'cost {best[0]:.2f} at {best[1].round(2).tolist()}, turned at the shoulder {np.degrees(k_["tu"][0]):.0f}, forearm {np.degrees(k_["tw"][0]):.0f}'
    print('at rest (degrees turned):', o); return R, root
def death():
    t, R, root = clip('death'); n = len(t); f = np.arange(n); _, R0, r0 = clip('stand'); X = fk(R, root); D_ = R.copy()
    for s in 'LR':                                         # donor arms with straight wrists, elbows a little softer
        q = SD[s]; Rf = D_[:, I(f'{s}_Forearm')]
        for k, w in (('ForearmTwist', .25), ('Hand', .5)): D_[:, I(f'{s}_{k}')] = Rf @ rv(np.repeat((w * q['f'] * (1 if s == 'R' else -1))[None], n, 0))
    G, D, E = rest_path(t, X); e = ss(2, 14, f)[:, None]; G = G + e * np.array([-.01, -.10, .10]); D = nrm(D + e * np.array([-.30, -.55, .10])); E = nrm(E - D * (E * D).sum(1, keepdims=True)); hold('R', G, D, R, X, sign=-1, pin=pin(), edge=(E, np.ones(n))); left('death', t, R, X, np.repeat(W0[None], n, 0)); REP.pop(); L, LD = local(R), local(D_); mix(L, LD, ARM['L'], ss(1, 10, f)); R = world(L); fingers('R', R, 1 - .85 * ss(REL - 1, REL + OPEN, f)); fingers('L', R, FIST * (1 - .6 * ss(16, 30, f))); [ride(R[i]) for i in range(n)]
    Rl, Ll = local(R[-1:]), LD[-1:]; mix(Rl, Ll, ARM['R'], np.ones(1)); Re = world(Rl); fingers('R', Re, np.array([.15])); Rr, rr = rest(Re[0], root[-1]); w = ss(*SEAT, f); up_j = [j for j in range(1, len(N)) if j not in LEGS]; L, Lr = local(R), local(Rr[None]); mix(L, np.repeat(Lr, n, 0), LEGS, w); mix(L, np.repeat(Lr, n, 0), up_j, ss(*UPPER, f)); L[:, 0] = slerp(L[:, 0], np.repeat(Rr[None, 0], n, 0), w); root = root * (1 - w[:, None]) + rr * w[:, None]; R = world(L); [ride(R[i]) for i in range(n)]
    for _ in range(3):                                     # seat, legs and trunk carry her down, not the right arm
        lo = np.array([lowest(R[i], fk(R[i:i + 1], root[i:i + 1])[0], BODY) for i in range(n)]); root[:, 2] -= gaussian_filter1d(np.where(f > 12, lo - GAP, 0), 1.0, mode='nearest')
    # the right arm is not under her when she lands: from the carried pose its hand goes out in front of her and down onto the floor
    X = fk(R, root); ch = R[:, I('Spine2')]; q = SD['R']; Sh = X[:, I('R_UpperArm')]; Xe = fk(Rr[None], rr[None])[0]; loc = lambda M, v: np.einsum('nji,nj->ni', M, v); wa = loc(ch, X[:, I('R_Hand')] - Sh); wb = Rr[I('Spine2')].T @ (Xe[I('R_Hand')] - Xe[I('R_UpperArm')]); f0, f1 = SWING; u = ss(f0, f1, f); wa = np.where((f > f0)[:, None], wa[f0], wa); dW = wa * (1 - u)[:, None] + wb * u[:, None] + (4 * u * (1 - u))[:, None] * np.array(BULGE); Wt = Sh + np.einsum('nij,nj->ni', ch, dW); kz = Xe[I('R_Hand')][2]; Wt[:, 2] = np.where(f > f0, kz + .02 * np.logaddexp(0, (Wt[:, 2] - kz) / .02), Wt[:, 2])      # the hand meets the floor, it does not hold her up
    pa = swivel('R', Sh, X[:, I('R_Forearm')], X[:, I('R_Hand')]); k_ = f0; ha = np.einsum('nji,njk->nik', ch, R[:, I('R_Hand')]); ha = np.where((f > f0)[:, None, None], ha[f0], ha); hb = Rr[I('Spine2')].T @ Rr[I('R_Hand')]; Rh = ch @ slerp(ha, np.repeat(hb[None], n, 0), u); pe = swivel('R', Xe[None, I('R_UpperArm')], Xe[None, I('R_Forearm')], Xe[None, I('R_Hand')])[0]; pe = pa[f0] + (pe - pa[f0] + np.pi) % (2 * np.pi) - np.pi; psi = np.where(f <= f0, pa, pa[f0] * (1 - u) + pe * u); g = f > f0; Q = R[g].copy(); fr = local(R)[:, [j for j in KIDS[I('R_Hand')]]]; o_ = put('R', Sh[g], R[g][:, I('R_Clavicle')], Wt[g], Rh[g], psi[g], Q)
    for i_, j in enumerate(KIDS[I('R_Hand')]): Q[:, j] = Q[:, PA[j]] @ fr[g][:, i_]
    v = ss(f1 - 2, f1 + 5, f)[g]; La, Lb = local(Q), local(R[g]); mix(La, Lb, ARM['R'], v); R[g] = world(La); print('right arm short mm', round(1000 * float(o_['short'].max()), 1), 'forearm twist', np.degrees(np.abs(o_['tw'])).max().round(0), 'sideways', np.degrees(np.abs(o_['dev'])).max().round(0)); [ride(R[i]) for i in range(n)]
    for _ in range(3):                                     # she is never in the air: feet, then the seat, then the side carry her
        lo = np.array([lowest(R[i], fk(R[i:i + 1], root[i:i + 1])[0], HARD) for i in range(n)]); root[:, 2] -= gaussian_filter1d(np.maximum(lo - GAP, 0), 1.2, mode='nearest')
    for _ in range(3): X = fk(R, root); lo = np.array([lowest(R[i], X[i], HARD) for i in range(n)]); up = np.maximum(GAP - lo, 0); up[-5:] = 0; up = np.maximum(gaussian_filter1d(up, 1.0), up); root[:, 2] += up
    down = np.where(f < 15, np.array([lowest(R[i], fk(R[i:i + 1], root[i:i + 1])[0], HARD) for i in range(n)]) - GAP, 0); root[:, 2] -= np.maximum(down, 0) * (1 - ss(11, 15, f)); X = fk(R, root); print('lowest mm', (1000 * np.array([lowest(R[i], X[i], HARD) for i in range(0, n, 3)])).round(0).astype(int).tolist())
    # the sword: with the hand, then falling freely, turning until it lies flat on blade and basket
    c_ = {'d|R': R, 'd|p': X}; S = np.zeros((n, 3, 4))
    for i in range(REL + 1): g, M = sword_frame(c_, 'd', i); S[i, :, :3], S[i, :, 3] = M, g
    v0 = (S[REL, :, 3] - S[REL - 2, :, 3]) / (2 * (t[1] - t[0])); M0 = S[REL, :, :3]; z = nrm(M0[:, 2] * [1, 1, 0] + LIE[0]); up_ = 1 if M0[2, 1] >= 0 else -1; y = np.array([0, 0, 1.]) * up_; base = np.stack([np.cross(y, z), y, z], -1); far = SV[:, 2] > .35
    def lean(a): M = rv(base[:, 0] * a) @ base; q = SV @ M.T; return q[far, 2].min() - q[~far, 2].min()
    g_a = np.linspace(-.3, .3, 61); ya = np.array([lean(a) for a in g_a]); k = np.flatnonzero(np.sign(ya[:-1]) != np.sign(ya[1:])); a = brentq(lean, g_a[k[0]], g_a[k[0] + 1]) if len(k) else 0.; M1 = rv(base[:, 0] * a) @ base; g1 = np.array([S[REL, 0, 3] + LIE[1][0], S[REL, 1, 3] + LIE[1][1], 0]); DUR = .30
    for i in range(REL + 1, n):
        s = t[i] - t[REL]; u = min(s / DUR, 1); e = u * u * (3 - 2 * u); M = slerp(M0[None], M1[None], [e])[0]; g = S[REL, :, 3] * (1 - e) + g1 * e; g[2] = S[REL, 2, 3] + min(v0[2], .3) * s - 4.9 * s * s; lo = (SV @ M.T)[:, 2].min(); g[2] = max(g[2], .001 - lo); S[i, :, :3], S[i, :, 3] = M, g
    print('sword turned to lie', np.degrees(a).round(1), 'at', S[-1, :, 3].round(2)); OUT.update({'death|t': t, 'death|R': R, 'death|p': X, 'death|S': S, 'dead|t': np.array([0, 1.0]), 'dead|R': np.repeat(R[-1:], 2, 0), 'dead|p': np.repeat(X[-1:], 2, 0), 'dead|S': np.repeat(S[-1:], 2, 0)})
SEAT, UPPER = (17, 32), (22, 40)                          # frames in which hips and legs, then trunk and head, go over into the resting pose
LEGS = [j for j in range(len(N)) if any(k in N[j] for k in ('Thigh', 'Calf', 'Foot', 'Toe'))]; BODY = HARD & ~np.char.startswith(own, 'B_R_Fore') & ~np.char.startswith(own, 'B_R_Hand') & ~np.char.startswith(own, 'B_R_Finger') & ~np.char.startswith(own, 'B_R_UpperArm')
SWING, BULGE = (9, 38), (-.10, -.30, .12)                   # frames in which the right hand travels, and how far out in front of the chest it swings
LIE = (np.array([.0, -.0, 0]), (-.04, -.45))                # pull on the direction in which it comes to lie, way from the hand
if __name__ == '__main__': OUT.update(dict(np.load(P / 'work/clips.npz'))); [OUT.pop(k + '|G', None) for k in ('death', 'dead')]; death(); save('clips', OUT)
