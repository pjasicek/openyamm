# the other clips; run from clips.py
def ends(R, root, t, a, b, out=True):
    """leaves the standing pose in a seconds and returns to it in b seconds"""
    w = 1 - ss(0, a, t); w = np.maximum(w, ss(t[-1] - b, t[-1], t)) if out else w
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], w)
    return R, root * (1 - w[:, None]) + r0s * w[:, None], w
def calm(R, names, k, to=None):
    for x in names: R[:, ix[x]] = mix(R[:, ix[x]], (R0s if to is None else to)[ix[x]], k)
    return R
def report(name, R, root, t):
    p = put(name, R, root, t); sp = {s: np.linalg.norm(np.diff(p[:, ix[f'B_{s}_Hand']], axis=0), axis=1) * 30 for s in 'LR'}; b = {s: bend_of(R, s) for s in 'LR'}; print(name, round(t[-1], 2), 's', len(t), 'frames; peak hand speed', {s: (round(float(v.max()), 1), 'm/s at', round(float(v.argmax() + .5) / 30, 2)) for s, v in sp.items()}, 'wrist back/side/roll min max', {s: [(round(float(x.min())), round(float(x.max()))) for x in v] for s, v in b.items()}, 'lowest mm', round(1000 * float(low(R, root).min())), flush=True)
def curls(t, ks, sm=.8): return np.moveaxis(np.array([[keys(t, [(x, y[i_, k]) for x, y in ks], sm) for k in (0, 1)] for i_ in range(5)]), 2, 0)
def oneshot(name, key, warp, trunk, head, drop, a, b, cur=None, back=None, dors=None, shift=.8, via=None, sm=0, lift=None, lean=None, mirror=False, wsm=1.2, spread=None):
    """donor's action between two standing poses on planted feet. via: {side: [(time, target from the pelvis, share)]}; dors: {side: [(time, direction, share)]}, else the donor's own palm; lift: a foot that leaves the floor"""
    D_, clip = don(key); R, root, t = D_.get(clip, warp, mirror=mirror); kk = lambda q: q if np.isscalar(q) else keys(t, q); R = calm(R, T0, kk(trunk)); R = calm(R, ('B_Neck', 'B_Head'), kk(head)); d = root - root[0]; d[:, 2] *= drop; d[:, :2] *= shift; d = np.concatenate([d[:1], gaussian_filter1d(d, sm * 1.3, axis=0, mode='nearest')[1:]]) if sm else d; root = r0s + d; R = np.stack([smoothR(R[:, j_], sm) for j_ in range(len(NM))], 1) if sm else R; ph = {s: smoothR(R[:, ix[f'B_{s}_Hand']], wsm) for s in 'LR'}
    if lean:
        a_ = np.radians(keys(t, lean, 1.2))
        for j_ in range(len(NM)):
            if NM[j_] not in ('B_Pelvis',) and not any(x in NM[j_] for x in ('Thigh', 'Calf', 'Foot', 'Toe')): R[:, j_] = rx(a_ * (.5 if NM[j_] == 'B_Spine' else 1)) @ R[:, j_]
    for s in (via or {}):
        k_ = keys(t, [(x[0], x[2]) for x in via[s]], 1.5)[:, None]; T_ = keys(t, [(x[0], x[1]) for x in via[s]], 1.5) + root; H = r.fk(R, root)[:, ix[f'B_{s}_Hand']]; q_ = 1 if s == 'L' else -1; po = unit(pole_of(R, root, s) + 1e-6); R = arm(R, root, s, H * (1 - k_) + T_ * k_, po * (1 - k_) + unit(np.array([q_ * .8, .6, -.2])) * k_)
    if spread:
        for s, q_ in (('L', 1), ('R', -1)): R = arm(R, root, s, r.fk(R, root)[:, ix[f'B_{s}_Hand']] + np.outer(keys(t, spread, 1.), [q_, 0, 0]), pole_of(R, root, s))
    w = ends(R.copy(), root, t, a, b)[2]
    def solve(R):
        for s in 'LR':
            dr = -ph[s][:, :, 2]
            if dors and s in dors: k_ = keys(t, [(x[0], x[2]) for x in dors[s]])[:, None]; dr = unit(dr * (1 - k_) + unit(keys(t, [(x[0], x[1]) for x in dors[s]])) * k_)
            R = hand(R, s, dr, keys(t, back[s]) if back and s in back else BK[s], 0); R = fingers(R, s, curls(t, cur[s]) if cur and s in cur else CU[s])
        return R
    R = solve(R); R1, rt1, w = ends(R.copy(), root, t, a, b); L_ = {s: (keys(t, v[0], 1.), np.radians(keys(t, v[1], 1.))) for s, v in lift.items()} if lift else None; R1 = plant(R1, rt1, L_)
    def again(Q):
        Q2 = solve(Q.copy())
        for s in 'LR':
            for nn in ['Hand'] + FN: i_ = ix[f'B_{s}_{nn}']; Q[:, i_] = mix(Q2[:, i_], R0s[i_], w)
        return twists(Q)
    R1 = twists(R1); R1 = guard(R1, rt1, again, w); report(name, R1, rt1, t); return R1, rt1, t
if W_('Cast'):         # hands low and apart, thrown up and out, then the whole body bent into the burst
    G_ = {s: [(0, [q * .25, -.36, .10], 0), (.12, [q * .27, -.37, .08], 1), (.27, [q * .30, -.36, .12], 1), (.40, [q * .42, -.25, .45], .25), (.47, [q * .4, -.2, .6], 0), (1.35, [q * .3, -.3, .2], 0)] for s, q in (('L', 1), ('R', -1))}
    oneshot('Cast', 'cast', [(0, 0), (.24, .17), (.40, .345), (.53, .50), (.66, .59), (.74, .68), (.90, .86), (1.35, 1.62)], [(0, .5), (.35, .10), (.8, .05), (1.3, .5)], [(0, .6), (.35, .35), (.72, .45), (1.3, .7)], .85, .14, .46, sm=.9, spread=[(0, 0), (.55, 0), (.72, .085), (.95, .085), (1.15, 0), (1.35, 0)], via=G_, cur={s: [(0, CU[s]), (.16, CLAW * .7), (.30, CLAW * .7), (.46, OPEN), (.62, CLAW), (.72, OPEN), (.92, OPEN), (1.3, CU[s])] for s in 'LR'}, back={s: [(0, BK[s]), (.2, 8), (.45, 24), (.60, 30), (.72, 34), (.92, 26), (1.3, BK[s])] for s in 'LR'}, dors={s: [(0, [q * .8, -.3, -.4], .0), (.14, [q * .75, -.25, -.6], 1), (.28, [q * .75, -.25, -.6], 1), (.42, [q * .3, .8, .2], .3), (.55, [0, .6, .8], .2), (.72, [q * .25, .45, .85], .5), (1.3, DS[s], .3)] for s, q in (('L', 1), ('R', -1))})
if W_('Hit'): oneshot('Hit', 'hit', [(0, 0), (.13, .20), (.24, .36), (.40, .72), (.60, 1.30)], .05, .2, .75, .10, .28, shift=.8, sm=.6, cur={s: [(0, CU[s]), (.12, OPEN), (.32, OPEN), (.6, CU[s])] for s in 'LR'}, lift={'L': ([(0, [0, 0, 0]), (.08, [0, -.03, .03]), (.20, [.03, -.24, .20]), (.30, [.02, -.16, .10]), (.42, [0, 0, 0]), (.6, [0, 0, 0])], [(0, 0), (.08, 0), (.20, 26), (.32, 10), (.42, 0), (.6, 0)])})
def cyc(name, key, dur, trunk, lean, legs=0., sm=0., carry=None, cur=RCURL, dr=(.9, -.45, .15), back=4, pole=(.75, .8, -.1), swing=None, longer=1., dip=0.):
    """a gait from the donor: made cyclic, left and right alike, trunk calmer, hands from the forearm. carry: (target from the shoulder, share of the donor's swing, share of the target). swing: (hand from the shoulder at the back, in front, lag of the hand in cycles): the arm goes with the other side's leg. longer: the feet reach further, dip: the hips go lower for it"""
    o, clip = don(key); g = np.linalg.norm(o.d[clip + '|p'][0] - o.d[clip + '|p'][-1], axis=1).max(); R, root, t = o.get(clip, dur=dur); print(name, 'loop gap of the donor mm', round(1000 * g)); N_ = len(t); e = np.linspace(0, 1, N_)
    for j_ in range(len(NM)): a_, b_ = Ro.from_matrix(R[0, j_]), Ro.from_matrix(R[-1, j_]); dv = (b_.inv() * a_).as_rotvec(); R[:, j_] = (Ro.from_matrix(R[:, j_]) * Ro.from_rotvec(np.outer(e, dv))).as_matrix()
    root = root + np.outer(e, root[0] - root[-1]); root[:, :2] -= root[:, :2].mean(0) - Bp[0, :2]
    if sm:
        for j_ in range(len(NM)): R[:, j_] = smoothR(np.concatenate([R[:-1, j_]] * 2 + [R[:, j_]]), sm)[N_ - 1:2 * N_ - 1]
        root = gaussian_filter1d(np.concatenate([root[:-1]] * 2 + [root]), sm, axis=0)[N_ - 1:2 * N_ - 1]
    Rm, rm, _ = rt.mirrored(r, R, root, t); hs = (N_ - 1) // 2; assert (N_ - 1) % 2 == 0; q_ = (np.arange(N_) + hs) % (N_ - 1); R = np.stack([mix(R[:, j_], Rm[q_, j_], .5) for j_ in range(len(NM))], 1); root = (root + rm[q_]) / 2
    for x in ('Thigh', 'Calf', 'Foot'):
        for s in 'LR': i_ = ix[f'B_{s}_{x}']; R[:, i_] = mix(R[:, i_], BR[i_], legs * (.6 if x == 'Foot' else 1))
    M = {x: Ro.from_matrix(R[:-1, ix[x]]).mean().as_matrix() for x in T0 + ('B_Neck', 'B_Head')}
    for x in T0 + ('B_Neck', 'B_Head'): k = trunk if x in T0 else .6; R[:, ix[x]] = mix(R[:, ix[x]], M[x], k); L_ = mix(M[x][None], BR[ix[x]], np.array([1 if x != 'B_Head' else .92]))[0] @ M[x].T; R[:, ix[x]] = rx(math.radians(lean) * {'B_Pelvis': .55, 'B_Spine': .8, 'B_Spine1': 1, 'B_Neck': .8, 'B_Head': .25}[x]) @ L_ @ R[:, ix[x]]
    for s in 'LR':
        i_ = ix[f'B_{s}_Clavicle']; R[:, i_] = mix(R[:, i_], BR[i_], .4)
    if carry:
        p = r.fk(R, root)
        for s, q in (('L', 1), ('R', -1)): S_ = p[:, ix[f'B_{s}_UpperArm']]; H = p[:, ix[f'B_{s}_Hand']] - S_; c0 = H[:-1].mean(0); T_ = S_ + (H - c0) * carry[1] + c0 * (1 - carry[2]) + np.array(carry[0]) * [q, 1, 1] * carry[2]; R = arm(R, root, s, T_, np.array(pole) * [q, 1, 1])
    if longer != 1:                                            # a longer stride: the feet reach further before and behind her
        p = r.fk(R, root); po = {s: pole_of(R, root, s, 'leg') for s in 'LR'}; A = {s: p[:, ix[f'B_{s}_Foot']].copy() for s in 'LR'}; root[:, 2] -= dip
        for s in 'LR': m_ = A[s][:-1, 1].mean(); A[s][:, 1] = m_ + (A[s][:, 1] - m_) * longer; R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', A[s], po[s] + np.array([0, -.02, 0]), .999)
    if swing:
        p = r.fk(R, root); th = 2 * math.pi * np.arange(N_ - 1) / (N_ - 1); d_ = (p[:-1, ix['B_R_Foot'], 1] - p[:-1, ix['B_L_Foot'], 1]); ph = np.angle((d_ * np.exp(-1j * th)).sum()); sw = {}      # d_ > 0: her left foot is in front, the right hand goes with it
        for s, q in (('L', 1), ('R', -1)): c_ = .5 - .5 * q * np.cos(2 * math.pi * np.arange(N_) / (N_ - 1) + ph - 2 * math.pi * swing[2]); sw[s] = c_; a_, b_ = (np.array(x) * [q, 1, 1] for x in swing[:2]); T_ = p[:, ix[f'B_{s}_UpperArm']] + a_ + np.outer(c_, b_ - a_) + np.outer(4 * c_ * (1 - c_), [0, 0, -.018]); R = arm(R, root, s, T_, np.array(pole) * [q, 1, 1])
    def tile(f):
        def g_(R): R3 = np.concatenate([R[:-1], R[:-1], R]); R3 = f(R3); return np.concatenate([R3[N_ - 1:2 * N_ - 2], R3[N_ - 1:N_]])
        return g_
    def solve_(Q):
        for s, q in (('L', 1), ('R', -1)):
            if swing: c_ = np.concatenate([sw[s][:-1], sw[s][:-1], sw[s]])[:, None]; Q = hand(Q, s, unit((np.array(dr[0]) * (1 - c_) + np.array(dr[1]) * c_) * [q, 1, 1]), back[0] + (back[1] - back[0]) * c_[:, 0], 0)
            else: Q = hand(Q, s, unit(np.array(dr) * [q, 1, 1]), back, 0)
            Q = fingers(Q, s, cur)
        return twists(Q)
    solve = tile(solve_); R = solve(R); R = guard(R, root, solve, np.zeros(N_), loop=True); return R, root, t
def feet(R, root, t, name, drop=.012, reach=.03, wide=None):
    """the planted foot on the floor, no foot through it; then the ground speed the planted feet ask for"""
    n = len(t); sd = {s: SOLE & np.char.endswith(PT, '.' + s) for s in 'LR'}; h = {s: low(R, root, sd[s]) for s in 'LR'}; m = np.minimum(h['L'], h['R']); air = np.median(np.sort(m)[: int(n * .75)]); root = root.copy(); root[:, 2] -= air + drop
    if wide is not None:                                       # the feet pass under her, not beside her
        p = r.fk(R, root)
        for s, q in (('L', 1), ('R', -1)): A = p[:, ix[f'B_{s}_Foot']].copy(); A[:, 0] += wide * q - A[:-1, 0].mean(); R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', A, pole_of(R, root, s, 'leg') + np.array([0, -.02, 0]), .999)
    for it in range(4):
        p = r.fk(R, root); h = {s: low(R, root, sd[s]) for s in 'LR'}; worst = 0
        for s, q in (('L', 1), ('R', -1)):
            want = np.where(h[s] < .001, .001, np.where(h[s] < reach, .001 + (h[s] - .001) * ss(reach * .5, reach, h[s]), h[s])); dz = want - h[s]; worst = max(worst, np.abs(dz).max()); dz = gaussian_filter1d(np.r_[dz[:-1], dz[:-1], dz], .8 if it < 3 else .4)[n - 1:2 * n - 1]; dz[-1] = dz[0]; po = pole_of(R, root, s, 'leg'); A = p[:, ix[f'B_{s}_Foot']] + np.outer(dz, [0, 0, 1]); R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', A, po + np.array([0, -.02, 0]), .999)
    for it in range(3):                                        # every planted foot travels back at one speed
        p = r.fk(R, root); st = {}; v = []
        for s in 'LR':
            h_ = low(R, root, sd[s])[:-1]; q_ = p[:-1, ix[f'B_{s}_Toe0']]; on = h_ < .006; on &= (np.gradient(np.r_[q_[-1:, 1], q_[:, 1], q_[:1, 1]])[1:-1] > 0); st[s] = on; d_ = np.diff(np.r_[q_[:, 1], q_[:1, 1]]) * 30; v += list(d_[on & np.roll(on, -1)])
        V_ = float(np.median(v)) if it == 0 else V_
        if it == 2: break
        for s in 'LR':
            on = st[s]; n1 = n - 1; k0 = next((i for i in range(n1) if on[i] and not on[i - 1]), 0); seq = [(k0 + i) % n1 for i in range(n1)]; run = [i for i in seq if on[i]]; run = run[:next((i for i in range(1, len(run)) if (run[i] - run[i - 1]) % n1 > 1), len(run))]; y = p[run, ix[f'B_{s}_Toe0'], 1]; x = np.arange(len(run)) / 30 * V_; dy = np.zeros(n1); dy[run] = x + np.mean(y - x) - y; dy = gaussian_filter1d(np.r_[dy, dy, dy], .9)[n1:2 * n1 + 1]; dy = np.where(np.r_[on, on[:1]], np.r_[[(x + np.mean(y - x) - y)[run.index(i)] if i in run else dy[i] for i in range(n1)], [0]], dy); dy[-1] = dy[0]; po = pole_of(R, root, s, 'leg'); R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', p[:, ix[f'B_{s}_Foot']] + np.outer(dy, [0, 1, 0]), po + np.array([0, -.02, 0]), .999)
    p = r.fk(R, root); print('  sole mm L', (low(R, root, sd['L']) * 1000).round().astype(int).tolist(), 'R', (low(R, root, sd['R']) * 1000).round().astype(int).tolist(), 'feet apart mm', round(1000 * float((p[:, ix['B_L_Foot'], 0] - p[:, ix['B_R_Foot'], 0]).mean())))
    print('  ', name, 'floor fix last mm', round(worst * 1000, 1), 'planted frames', {s: int(x.sum()) for s, x in st.items()}, 'speeds', np.round(sorted(v), 2).tolist(), 'authored m/s', round(V_, 2), 'stride', round(V_ * t[-1], 3)); CL[name + '|v'] = np.array([V_]); return R, root
if W_('Walking'): R, root, t = cyc('Walking', 'walk', 14 / 15, .35, 10, legs=.0, sm=.5, swing=([.105, .060, -.430], [.090, -.350, -.245], .05), longer=1.16, dip=.012, pole=(.55, .80, -.25), cur=OPEN * .45 + CLAW * .55, dr=((.85, -.45, .20), (.55, -.10, .85)), back=(8, 26)); R, root = feet(R, root, t, 'Walking', wide=.062); report('Walking', R, root, t)
if W_('Jog'): R, root, t = cyc('Jog', 'run', 2 / 3, .52, 15, legs=.15, sm=.8, cur=RCURL + 6, back=4); R, root = feet(R, root, t, 'Jog', wide=.055); report('Jog', R, root, t)
if W_('Fidget'):       # hand to the waist, a slow cold look to either side
    D_, clip = don('fidget'); T_ = 10 / 3; Q, rq, t = D_.get(clip, dur=T_, mirror=True); n_ = len(t); w = np.maximum(1 - ss(0, .45, t), ss(T_ - .5, T_, t)); br = np.sin(2 * math.pi * t / T_); R = np.repeat(R0s[None], n_, 0); root = np.repeat(r0s[None], n_, 0) + np.outer(1 - w, [.004, 0, 0]) * br[:, None]
    for x in T0 + ('B_Neck', 'B_Head'):
        i_ = ix[x]; dq = np.einsum('nab,cb->nac', Q[:, i_], Q[0, i_]); R[:, i_] = mix(dq @ R[:, i_], R0s[i_], np.maximum(w, 1 - (.7 if x == 'B_Head' else .9 if x == 'B_Neck' else .55)))
    p = r.fk(R, root); jc = ix['B_Spine1']; Sg = p[:, ix['B_R_UpperArm']]; k_ = 1 - w[:, None]; H0 = p[:, ix['B_R_Hand']]; TT_ = np.einsum('nab,cb,c->na', R[:, jc], BR[jc], np.array([.155, -.215, -.135])) + Sg; k2 = keys(t, [(0, 0), (.12, 0), (.95, 1), (2.45, 1), (3.15, 0), (T_, 0)], 2.5)[:, None]; H = H0 * (1 - k2) + TT_ * k2 + np.array([-.06, -.11, 0]) * (4 * k2 * (1 - k2)); R = arm(R, root, 'R', H, np.array(POL['R']) * (1 - k2) + np.array([-.9, .25, -.25]) * k2)
    ph = np.array(DS['R']) * (1 - k2) + np.array([-.45, -.80, .40]) * k2
    def solve(R): R = hand(R, 'R', unit(ph), BK['R'] * (1 - k2[:, 0]) - 6 * k2[:, 0], 0); R = fingers(R, 'R', curls(t, [(0, RCURL), (.9, OPEN + 10), (2.5, OPEN + 10), (3.1, RCURL)], 2.)); R = hand(R, 'L', DS['L'], BK['L'], 0); R = fingers(R, 'L', CU['L']); return twists(R)
    R = solve(R); R = guard(R, root, solve, w); 
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], np.maximum(1 - ss(0, .10, t), ss(T_ - .12, T_, t)))
    root = root * (1 - w[:, None]) + r0s * w[:, None]; R = plant(R, root); report('Fidget', R, root, t)
if W_('Death'):
    D_, clip = don('death'); R, root, t = D_.get(clip, [(0, 0), (.14, .30), (.28, .50), (.55, .80), (.80, 1.06), (1.0, 1.25), (1.4, 1.5)]); d = root - root[0]; d[:, 1] -= .30 * ss(.40, .9, t); root = r0s + d; R = np.stack([smoothR(R[:, j_], .9) for j_ in range(len(NM))], 1); R1, rt1, w = ends(R.copy(), root.copy(), t, .22, .1, out=False); ph = {s: smoothR(R[:, ix[f'B_{s}_Hand']], 1.5) for s in 'LR'}
    def solve(Q):
        for s in 'LR':
            Q2 = hand(Q.copy(), s, -ph[s][:, :, 2], keys(t, [(0, BK[s]), (.5, 18), (1.0, 4), (1.4, 2)]), 0); Q2 = fingers(Q2, s, RCURL)
            for nn in ['Hand'] + FN: i_ = ix[f'B_{s}_{nn}']; Q[:, i_] = mix(Q2[:, i_], R0s[i_], w)
        return twists(Q)
    R1 = solve(R1); wf = 1 - ss(.26, .48, t); RP = plant(R1.copy(), rt1)     # the feet stay until she topples
    for nn in ('Thigh', 'Calf', 'Foot', 'Toe0'):
        for s in 'LR': i_ = ix[f'B_{s}_{nn}']; R1[:, i_] = mix(R1[:, i_], RP[:, i_], wf)
    for _ in range(3): R1 = guard(R1, rt1, solve, w, it=3); z = low(R1, rt1); z = np.where(z < 0, z, np.where(t > .9, z, 0)); rt1[:, 2] -= gaussian_filter1d(z, 1., mode='nearest')
    R1, rt1 = lie(R1, rt1, ss(.36, .84, t)); R1 = legs_up(solve(R1), rt1, ss(.48, .80, t)); z = low(R1, rt1); rt1[:, 2] -= gaussian_filter1d(np.where(z < 0, z, z * ss(.26, .40, t)), 1., mode='nearest')
    z = np.maximum(-low(R1, rt1), 0) + .0003; rt1[:, 2] += gaussian_filter1d(maximum_filter1d(z, 5), 1., mode='nearest') * (z.max() > .0008)
    report('Death', R1, rt1, t); m = 31; put('Dead', np.repeat(R1[-1:], m, 0), np.repeat(rt1[-1:], m, 0), np.linspace(0, 1, m))
