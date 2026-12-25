# the death, run from clips_set.py: arms thrown up and down on her knees (donor), then backwards and over onto her side (solved: every joint eases into the lying pose, the body rolls over its floor contact without slipping)
TK, TF, TE = .66, 1.20, 1.50                                   # on her knees; on the floor; end
D_, clip = don('death'); R, root, t = D_.get(clip, [(0, 0), (.24, .40), (.54, .90), (TK, 1.06), (.80, 1.12), (TE, 1.14)]); n = len(t); R = np.stack([smoothR(R[:, j_], 1.) for j_ in range(len(NM))], 1); R = calm(R, T0, keys(t, [(0, .8), (.3, .15), (TE, .1)]))
# her toes stay on their places while the knees give way and come down in front of them; the donor hangs on tiptoe here. The hips follow one even curve
hp = keys(t, [(0, [0, 0, 0]), (.10, [0, 0, -.004]), (.20, [0, -.02, -.035]), (.30, [0, -.09, -.115]), (.40, [0, -.23, -.245]), (.50, [0, -.405, -.395]), (.58, [0, -.505, -.475]), (.64, [0, -.525, -.490]), (TE, [0, -.525, -.490])], 1.1); hp -= hp[0]; rp = r0s + hp; rp[:, 0] += (root - root[0])[:, 0] * .5
heel = np.radians(keys(t, [(0, 0), (.22, 0), (.34, 22), (.46, 62), (.56, 82), (TE, 84)], 1.)); LF = {}
for s in 'LR': v_ = Bp[ix[f'B_{s}_Foot']] - Bp[ix[f'B_{s}_Toe0']]; v_ = FOOT[s][1]['Foot'] @ BR[ix[f'B_{s}_Foot']].T @ v_; LF[s] = (np.einsum('nab,b->na', rx(heel), v_) - v_, -heel)
kn0 = {s: FOOT[s][2] for s in 'LR'}; FOOT['L'][2] = FOOT['R'][2] = -.06; Rp = plant(R.copy(), rp, LF); FOOT['L'][2], FOOT['R'][2] = kn0['L'], kn0['R']      # the knees stay together inside the skirt
wp = np.ones(n)                                                 # the toes keep their places until she lies: both knees come down on the line of the shins
for s in 'LR':
    Rp[:, ix[f'B_{s}_Toe0']] = rx(heel * .30) @ FOOT[s][1]['Toe0']
    for x in ('Thigh', 'Calf', 'Foot', 'Toe0'): j_ = ix[f'B_{s}_{x}']; R[:, j_] = mix(R[:, j_], Rp[:, j_], wp)
L_, c2 = don('lying'); RL, _, _ = L_.get(c2, [(0, 2.0), (.1, 9.)]) if 0 else L_.get(c2); E = RL[-1].copy()
def local(R): return np.stack([R[..., j_, :, :] if r.par[j_] < 0 else np.swapaxes(R[..., r.par[j_], :, :], -1, -2) @ R[..., j_, :, :] for j_ in range(len(NM))], -3)
def world(L):
    o = L.copy()
    for j_ in range(len(NM)):
        if r.par[j_] >= 0: o[..., j_, :, :] = o[..., r.par[j_], :, :] @ L[..., j_, :, :]
    return o
LB = local(BR); LE = LB.copy(); PE = BR[0]                     # the lying pose, built from the rest pose: body axis back and to her left, chest up and a little to her right
def frame(up, chest): up, chest = unit(np.array(up, float)), np.array(chest, float); chest = unit(chest - up * (up @ chest)); return np.stack([np.cross(up, -chest) * -1, -chest, up], 1)      # columns: her left, her back, up along the spine
Q0 = frame([.95, .30, .05], [.30, -.94, .16]); Q0[:, 0] = np.cross(Q0[:, 1], Q0[:, 2]); WE = Q0 @ BR
def bend(names, M):
    for x in names: WE[ix[x]] = M @ WE[ix[x]]
ax = lambda k: Q0[:, k]; turnQ = lambda a, d: Ro.from_rotvec(np.asarray(a) * math.radians(d)).as_matrix(); below = lambda b: [NM[j_] for j_ in kin(b)]
ROLL = -1; bend(below('B_Spine'), turnQ(ax(2), 13 * ROLL)); bend(below('B_Spine1'), turnQ(ax(2), 17 * ROLL)); bend(below('B_Neck'), turnQ(ax(2), 6)); bend(below('B_Head'), turnQ(ax(2), 10))
for s, th, kn in (('L', -20, 82), ('R', -30, 88)): bend(below(f'B_{s}_Thigh'), turnQ(ax(0), th)); bend(below(f'B_{s}_Calf'), turnQ(WE[ix[f'B_{s}_Thigh']] @ BR[ix[f'B_{s}_Thigh']].T @ np.array([1., 0, 0]), kn)); bend(below(f'B_{s}_Foot'), turnQ(WE[ix[f'B_{s}_Calf']] @ BR[ix[f'B_{s}_Calf']].T @ np.array([1., 0, 0]), 28))
EE = WE[None].copy(); e0 = np.zeros((1, 3)); pe = r.fk(EE, e0)[0]; sh = pe[ix['B_L_UpperArm']]; u_, l_, c_ = ax(2), ax(0), -ax(1)
hz = lambda Q: r.skin(Q, r.fk(Q, e0))[0][:, 2]; under = TRUNK | (BASE == 'Leg'); z0 = hz(EE)[TRUNK].min()
fl = lambda v: v * [1, 1, 0]
EE = arm(EE, e0, 'L', sh * [1, 1, 0] + [0, 0, z0 + .034] + unit(np.array([.80, -.60, 0])) * .47, np.array([[0, 0, -.3]]) + fl(u_) * .8); shr = pe[ix['B_R_UpperArm']]; EE = arm(EE, e0, 'R', pe[ix['B_Pelvis']] * [1, 1, 0] + c_ * .150 + u_ * .20 + l_ * .05 + [0, 0, pe[0, 2]], -l_ * 1. + np.array([0, 0, .3]))
EE = hand(EE, 'L', [.1, -.2, 1.], 4, 0); EE = hand(EE, 'R', c_ + np.array([0, 0, .5]), 10, 0)
for s in 'LR': EE = fingers(EE, s, SOFT + 6)
ROOM = .014                                                    # the skirt lies between her legs and the floor
def settle(EE, own, tch, piv, axis, far, up=0.):
    best = (9e9, 0)
    k = kin(piv)
    for q in np.arange(-far, far + 1, 1.5): Q = EE.copy(); Q[:, k] = turnQ(axis, q) @ Q[:, k]; z = hz(Q); best = min(best, (abs(z[tch].min() - z0 - .001 - up) + 10 * max(z0 - z[own].min(), 0) + 5e-5 * abs(q), q))
    EE = EE.copy(); EE[:, k] = turnQ(axis, best[1]) @ EE[:, k]; return EE, best
KNEE = {s: (BASE == 'Leg') & (np.linalg.norm(r.V - r.Bp[ix[f'B_{s}_Calf']], axis=1) < .09) for s in 'LR'}; SHOE = {s: (BASE == 'Sandal') & np.char.endswith(PT, '.' + s) for s in 'LR'}
for it in range(2):
    p_ = r.fk(EE, e0)[0]; z0 = hz(EE)[TRUNK].min()
    for b, tipn, far in (('B_Neck', 'B_Head', 34), ('B_L_Thigh', 'B_L_Calf', 60), ('B_L_Calf', 'B_L_Foot', 60), ('B_R_Thigh', 'B_R_Calf', 60), ('B_R_Calf', 'B_R_Foot', 60), ('B_L_UpperArm', 'B_L_Forearm', 60), ('B_L_Forearm', 'B_L_Hand', 70)):
        d = p_[ix[tipn]] - p_[ix[b]]; d[2] = 0; a_ = np.cross(unit(d), [0, 0, 1.]); own = (r.W[:, [j_ for j_ in kin(b) if not (b == 'B_L_UpperArm' and ('Hand' in NM[j_] or 'Finger' in NM[j_]))]].sum(1) > .6) & ~np.isin(BASE, ('Braid', 'BraidRings', 'Earrings'))
        if b == 'B_R_Thigh': EE = EE.copy(); k_ = kin(b); EE[:, k_] = turnQ(a_, down) @ EE[:, k_]; continue      # it lies on the other one and comes down with it
        if b == 'B_L_Thigh': own = KNEE['L']                                           # the knee rests, not only the foot
        if b == 'B_L_UpperArm': own = r.W[:, ix['B_L_Forearm']] > .5                  # the elbow, not the shoulder, which lies already
        if b == 'B_L_Forearm': own = r.W[:, kin('B_L_Hand')].sum(1) > .5
        EE, bb = settle(EE, own, own, b, a_, far, ROOM if b == 'B_L_Thigh' else 0.); p_ = r.fk(EE, e0)[0]
        if b == 'B_L_Thigh': down = bb[1]
        if it: print('     lying', b, 'turned', bb[1], 'deg, off the floor mm', round(1000 * (hz(EE)[own].min() - z0)))
EE = twists(EE)                                                 # she lies so that her left shin is where it was when she knelt: she topples over that knee and nothing turns on the floor
_z = np.zeros((n, 3)); pk_ = r.fk(R, _z)[int(round(TK * 30))]; pl_ = r.fk(EE, e0)[0]; _a = lambda q: math.atan2(*(q[ix['B_L_Calf']] - q[ix['B_L_Foot']])[[1, 0]]); YAW = _a(pk_) - _a(pl_); EE = Ro.from_rotvec([0, 0, YAW]).as_matrix() @ EE; print('   lying pose turned by', round(math.degrees(YAW)), 'degrees'); LE = local(EE)[0]
# from the knees into it
kf = int(round(TK * 30)); Lk = local(R); u0 = ss(TK - .06, TF, t) ; delay = lambda b: .10 if any(x in b for x in ('Forearm', 'Hand', 'Finger')) else .05 if any(x in b for x in ('UpperArm', 'Head', 'Neck')) else 0; Lm = Lk.copy()
for j_ in range(len(NM)): d_ = delay(NM[j_]); x_ = np.clip((t - (TK - .10) - d_) / (TF - TK + .10), 0, 1); w_ = (.35 * x_ + .65 * x_ ** 2) ; w_ = gaussian_filter1d(np.minimum(w_, 1), 1., mode='nearest'); w_[-1] = 1; Lm[:, j_] = mix(Lk[:, j_], LE[j_], w_)
R = world(Lm); R, root, w0 = ends(R, root, t, .22, .1, out=False)
def raised(R, b, dz, l):
    """the bone and all below it turn in the vertical plane it lies in until its far end stands dz higher"""
    d = p_[:, ix[{'Thigh': 'B_%s_Calf', 'Calf': 'B_%s_Foot'}[b.split('_')[2]] % b[2]]] - p_[:, ix[b]]; ln = np.linalg.norm(d, axis=1); h_ = np.maximum(np.linalg.norm(d[:, :2], axis=1), 1e-4); e0_ = np.arctan2(d[:, 2], h_); e1 = np.arcsin(np.clip((d[:, 2] + dz) / ln, -.998, .998)); ax_ = unit(np.stack([d[:, 1], -d[:, 0], 0 * h_], 1)); q = np.clip(e1 - e0_, -.5, .5) * l; M = Ro.from_rotvec(ax_ * q[:, None]).as_matrix(); k = kin(b); R = R.copy(); R[:, k] = M[:, None] @ R[:, k]; return R
x_ = np.clip((t - TK + .10) / (TF - TK + .10), 0, 1); wl = np.minimum(gaussian_filter1d(.35 * x_ + .65 * x_ ** 2, 1., mode='nearest'), 1); wl[-1] = 1; Rk = R.copy(); G_ = world(Lk)
for s in 'LR':
    for x in ('Thigh', 'Calf'): j_ = ix[f'B_{s}_{x}']; k = kin(NM[j_]); M = mix(G_[:, j_], EE[0, j_], wl) @ np.swapaxes(R[:, j_], 1, 2); m_ = ss(TK - .1, TK, t); M = Ro.from_rotvec(Ro.from_matrix(M).as_rotvec() * m_[:, None]).as_matrix(); R[:, k] = M[:, None] @ R[:, k]
# she stays on her left knee and shin while she topples; the right one lies beside it, then on it
low_ = lambda R, m: r.skin(R, p_, np.nonzero(m)[0])[..., 2].min(1); ze = hz(EE); offK = ze[KNEE['R']].min() - ze[KNEE['L']].min(); offS = ze[SHOE['R']].min() - ze[KNEE['L']].min(); uK, uS = ss(.54, .66, t), ss(.54, .66, t)
for it in range(8):
    p_ = r.fk(R, root); z_ = low_(R, KNEE['L']); R = raised(R, 'B_L_Calf', gaussian_filter1d(z_ - ROOM - low_(R, SHOE['L']), .6, mode='nearest'), uS)
    p_ = r.fk(R, root); R = raised(R, 'B_R_Thigh', gaussian_filter1d(z_ + offK * wl ** 1.5 - low_(R, KNEE['R']), .6, mode='nearest'), uK); p_ = r.fk(R, root); R = raised(R, 'B_R_Calf', gaussian_filter1d(z_ - ROOM * (1 - wl) + offS * wl + .040 * np.sin(math.pi * np.clip(wl, 0, 1) ** .45) * ss(.56, .64, t) - low_(R, SHOE['R']), .6, mode='nearest'), uK)
pa_ = r.fk(R, root); a_ = np.unwrap(np.arctan2(*(pa_[:, ix['B_L_Calf']] - pa_[:, ix['B_L_Foot']]).T[[1, 0]])); k0_ = 17; da_ = np.where(np.arange(n) >= k0_, a_[k0_] - a_, 0); da_ = gaussian_filter1d(da_, .8, mode='nearest'); R = Ro.from_rotvec(np.outer(da_, [0, 0, 1.])).as_matrix()[:, None] @ R; R[0] = R0s; print('   body turned to keep the left shin in its line, degrees at most', round(float(np.degrees(np.abs(da_)).max()), 1))
sel = np.nonzero(np.isin(BASE, ('Leg', 'Arm', 'Head', 'Hair', 'Blouse', 'Belly', 'Waistband', 'Sash', 'Sandal')))[0]
room = np.where((BASE == 'Leg') & (r.V[:, 2] > .30), ROOM, 0)[sel]
KW = float(os.environ.get('DE_KW', 1.)); SHW = 30.                                                      # when the hip lands under the cloth the shoes keep their place
def floor_root(R):
    """the lowest point on the floor and no slip over the contact"""
    z = np.zeros((len(R), 3)); X = r.skin(R, r.fk(R, z), sel); X[..., 2] -= room * uR[:, None]; o = np.zeros((len(R), 3)); o[:, 2] = .001 - X[..., 2].min(1); w = np.exp(-(X[..., 2] - X[..., 2].min(1)[:, None]) / .012) * (1 + SHW * ((PT[sel] == 'Sandal.L') + KW * KNEE['L'][sel]) * ss(.48, .56, t)[:, None]); o[0] = r0s
    for f in range(1, len(R)): q = w[f] * w[f - 1] + 1e-12; o[f, :2] = o[f - 1, :2] - (q[:, None] * (X[f] - X[f - 1])).sum(0)[:2] / q.sum()
    o[:, 2] = gaussian_filter1d(o[:, 2], .7, mode='nearest'); return o
for s, q_ in (('R', -1), ('L', 1)): pass
uR = ss(.34, .54, t)
for it in range(2): root = floor_root(R); X_ = (r.skin(R, r.fk(R, root), sel)[..., 2] - room * uR[:, None]).min(1); root[:, 2] += np.maximum(.001 - X_, 0); root = root * (1 - (1 - ss(0, .1, t))[:, None]) + r0s * (1 - ss(0, .1, t))[:, None]
def rolled(R, root):
    """from the kneeling on the left shin rolls over the floor: turn and shift of the whole body, frame by frame, so that knee and shoe keep the points they touch"""
    m_ = np.nonzero(SHOE['L'] | KNEE['L'])[0]; X = r.skin(R, r.fk(R, root), m_); kn = KNEE['L'][m_]; Z = X[..., 2] - np.where(kn, X[:, kn, 2].min(1)[:, None], X[:, ~kn, 2].min(1)[:, None]); w = np.exp(-Z / .008); Y, o_ = np.zeros(n), root[:, :2].copy(); A = X[..., :2] + 0
    for f in range(17, n):
        q = w[f] * w[f - 1]; q = np.where(kn, q / q[kn].sum(), q / q[~kn].sum()); q /= q.sum(); a, b = X[f, :, :2], A[f - 1]; ca, cb = q @ a, q @ b; u, v = a - ca, b - cb; Y[f] = math.atan2((q * (u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0])).sum(), (q * (u * v).sum(1)).sum()); c_, s_ = math.cos(Y[f]), math.sin(Y[f]); M = np.array([[c_, s_], [-s_, c_]]); A[f] = u @ M + cb; o_[f] = (root[f, :2] - ca) @ M + cb
    root = root.copy(); root[:, :2] = o_; M3 = Ro.from_rotvec(np.outer(Y, [0, 0, 1.])).as_matrix(); print('   left shin rolls: body turned by', round(math.degrees(Y[-1])), 'degrees in all'); return M3[:, None] @ R, root
R, root = rolled(R, root); R[0] = R0s
fr0 = np.maximum(ss(TK - .1, TK + .15, t), 1 - ss(0, .15, t))
for it in range(6):                                            # hands and forearms stay out of the floor and out of the body
    p = r.fk(R, root); ch = 0
    for s in 'LR':
        own = np.nonzero((AW[s] > .5) & np.isin(BASE, ('Arm', 'Bangle0', 'Bangle1', 'Bangle2', 'Bangle3', 'Bangle4')))[0]; zl = .002 - r.skin(R, p, own)[..., 2].min(1); dz = np.maximum(zl, 0); ha = np.nonzero(r.W[:, kin(f'B_{s}_Hand')].sum(1) > .5)[0]; dz = dz + np.minimum(.002 - r.skin(R, p, ha)[..., 2].min(1), 0) * ss(TF - .06, TF + .06, t) * (zl < 0); dh, nh = depth(R, root, s, np.r_[HV[s], FORE[s]], CORE, .004); dv = np.outer(dz, [0, 0, 1.]) + nh * dh[:, None]; ch = max(ch, dz.max(), dh.max())
        dv = gaussian_filter1d(dv, 1., axis=0, mode='nearest') * 1.2
        rel = R[:, ix[f'B_{s}_Forearm']].transpose(0, 2, 1)[:, None] @ R[:, [ix[f'B_{s}_{x}'] for x in ['Hand'] + FN]]; R = arm(R, root, s, p[:, ix[f'B_{s}_Hand']] + dv, pole_of(R, root, s) + 1.2 * dv); R[:, [ix[f'B_{s}_{x}'] for x in ['Hand'] + FN]] = R[:, ix[f'B_{s}_Forearm']][:, None] @ rel
hw = ss(TF + .02, TF + .12, t)
for s in 'LR': k = kin(f'B_{s}_UpperArm'); R[:, k] = np.stack([mix(R[:, j_], R[-1, j_], hw) for j_ in k], 1)      # lying, the arms are still
print('   death: arms still short mm', round(ch * 1000, 1)); R = twists(R); R[0], root[0] = R0s, r0s; report('Death', R, root, t); CL['Dead|R'], CL['Dead|p'], CL['Dead|KR'], CL['Dead|Kp'] = (np.repeat(CL['Death|' + k][-1:], 2, 0) for k in ('R', 'p', 'KR', 'Kp'))
