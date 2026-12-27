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
def oneshot(name, key, warp, trunk, head, drop, a, b, cur=None, back=None, dors=None, shift=.8, via=None, sm=0, lift=None, lean=None, mirror=False, wsm=1.2, spread=None, turn=None):
    """donor's action between two standing poses on planted feet. via: {side: [(time, target from the pelvis, share)]}; dors: {side: [(time, direction, share)]}, else the donor's own palm; lift: a foot that leaves the floor"""
    D_, clip = don(key); R, root, t = D_.get(clip, warp, mirror=mirror); kk = lambda q: q if np.isscalar(q) else keys(t, q); R = calm(R, T0, kk(trunk)); R = calm(R, ('B_Neck', 'B_Head'), kk(head)); d = root - root[0]; d[:, 2] *= drop; d[:, :2] *= shift; d = np.concatenate([d[:1], gaussian_filter1d(d, sm * 1.3, axis=0, mode='nearest')[1:]]) if sm else d; root = r0s + d; R = np.stack([smoothR(R[:, j_], sm) for j_ in range(len(NM))], 1) if sm else R; ph = {s: smoothR(R[:, ix[f'B_{s}_Hand']], wsm) for s in 'LR'}
    if lean:
        a_ = np.radians(keys(t, lean, 1.2))
        for j_ in range(len(NM)):
            if NM[j_] not in ('B_Pelvis',) and not any(x in NM[j_] for x in ('Thigh', 'Calf', 'Foot', 'Toe')): R[:, j_] = rx(a_ * (.5 if NM[j_] == 'B_Spine' else 1)) @ R[:, j_]
    if turn:
        a_ = np.radians(keys(t, turn, 2.))
        for x, k in (('B_Spine1', .12), ('B_Neck', .5), ('B_Head', 1.)):
            for j_ in ([ix[x]] if x != 'B_Spine1' else [q for q in kin(x) if NM[q] not in ('B_Neck', 'B_Head')]): R[:, j_] = Ro.from_rotvec(np.outer(a_ * k, [0, 0, 1])).as_matrix() @ R[:, j_]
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
def cyc(name, key, dur, trunk, lean, legs=0., sm=0., carry=None, cur=SOFT, dr=(.9, -.45, .15), back=4, pole=(.75, .8, -.1), swing=None, longer=1., dip=0., kick=1., quick=(0., .45)):
    """a gait from the donor: made cyclic, left and right alike, trunk calmer, hands from the forearm. carry: (target from the shoulder, share of the donor's swing, share of the target). swing: (hand from the shoulder at the back, in front, lag of the hand in cycles): the arm goes with the other side's leg. longer: the feet reach further, dip: the hips go lower for it. quick: (share, middle of the left stance as a share of the loop): the planted halves pass faster and the flight longer, so she covers more ground with the same reach"""
    o, clip = don(key); g = np.linalg.norm(o.d[clip + '|p'][0] - o.d[clip + '|p'][-1], axis=1).max(); R, root, t = o.get(clip, dur=dur, phase=lambda u: u + quick[0] * (np.sin(4 * math.pi * (u - quick[1])) + math.sin(4 * math.pi * quick[1])) / (4 * math.pi)); print(name, 'loop gap of the donor mm', round(1000 * g)); N_ = len(t); e = np.linspace(0, 1, N_)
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
        for s in 'LR': m_ = A[s][:-1, 1].mean(); A[s][:, 1] = m_ + (A[s][:, 1] - m_) * longer; z_ = A[s][:, 2].min(); A[s][:, 2] = z_ + (A[s][:, 2] - z_) * kick; R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', A[s], po[s] + np.array([0, -.02, 0]), .999)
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
def over_foot(R, root, s, A, out=2.):
    """the leg to the ankle path A with its knee over the foot as seen from above, a few degrees outwards"""
    n = len(R); q = 1 if s == 'L' else -1; p = r.fk(R, root); a = foot_dir(R, s); a = np.clip(a, -.6, .6); a = gaussian_filter1d(np.r_[a[:-1], a[:-1], a], 1.5)[n - 1:2 * n - 1] + q * math.radians(out); D = unit(A - p[:, ix[f'B_{s}_Thigh']]); h = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); h[:, 2] = -(h * D).sum(1) / np.minimum(D[:, 2], -.2); return limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', A, unit(h), .999)
def feet(R, root, t, name, drop=.012, reach=.03, wide=None):
    """the planted foot on the floor, no foot through it; then the ground speed the planted feet ask for"""
    n = len(t); sd = {s: SOLE & np.char.endswith(PT, '.' + s) for s in 'LR'}; h = {s: low(R, root, sd[s]) for s in 'LR'}; m = np.minimum(h['L'], h['R']); air = np.median(np.sort(m)[: int(n * .75)]); root = root.copy(); root[:, 2] -= air + drop
    if wide is not None:                                       # the feet pass under her, not beside her
        p = r.fk(R, root)
        for s, q in (('L', 1), ('R', -1)): A = p[:, ix[f'B_{s}_Foot']].copy(); A[:, 0] += wide * q - A[:-1, 0].mean(); R = over_foot(R, root, s, A)
    for it in range(4):
        p = r.fk(R, root); h = {s: low(R, root, sd[s]) for s in 'LR'}; worst = 0
        for s, q in (('L', 1), ('R', -1)):
            want = np.where(h[s] < .001, .001, np.where(h[s] < reach, .001 + (h[s] - .001) * ss(reach * .5, reach, h[s]), h[s])); dz = want - h[s]; worst = max(worst, np.abs(dz).max()); dz = gaussian_filter1d(np.r_[dz[:-1], dz[:-1], dz], .8 if it < 3 else .4)[n - 1:2 * n - 1]; dz[-1] = dz[0]; po = pole_of(R, root, s, 'leg'); A = p[:, ix[f'B_{s}_Foot']] + np.outer(dz, [0, 0, 1]); R = over_foot(R, root, s, A)
    for it in range(3):                                        # every planted foot travels back at one speed
        p = r.fk(R, root); st = {}; v = []
        for s in 'LR':
            h_ = low(R, root, sd[s])[:-1]; q_ = p[:-1, ix[f'B_{s}_Toe0']]; on = h_ < .006; on &= (np.gradient(np.r_[q_[-1:, 1], q_[:, 1], q_[:1, 1]])[1:-1] > 0); st[s] = on; d_ = np.diff(np.r_[q_[:, 1], q_[:1, 1]]) * 30; v += list(d_[on & np.roll(on, -1)])
        V_ = float(np.median(v)) if it == 0 else V_
        if it == 2: break
        for s in 'LR':
            on = st[s]; n1 = n - 1; k0 = next((i for i in range(n1) if on[i] and not on[i - 1]), 0); seq = [(k0 + i) % n1 for i in range(n1)]; run = [i for i in seq if on[i]]; run = run[:next((i for i in range(1, len(run)) if (run[i] - run[i - 1]) % n1 > 1), len(run))]; y = p[run, ix[f'B_{s}_Toe0'], 1]; x = np.arange(len(run)) / 30 * V_; dy = np.zeros(n1); dy[run] = x + np.mean(y - x) - y; dy = gaussian_filter1d(np.r_[dy, dy, dy], .9)[n1:2 * n1 + 1]; dy = np.where(np.r_[on, on[:1]], np.r_[[(x + np.mean(y - x) - y)[run.index(i)] if i in run else dy[i] for i in range(n1)], [0]], dy); dy[-1] = dy[0]; po = pole_of(R, root, s, 'leg'); R = over_foot(R, root, s, p[:, ix[f'B_{s}_Foot']] + np.outer(dy, [0, 1, 0]))
    p = r.fk(R, root); print('  sole mm L', (low(R, root, sd['L']) * 1000).round().astype(int).tolist(), 'R', (low(R, root, sd['R']) * 1000).round().astype(int).tolist(), 'feet apart mm', round(1000 * float((p[:, ix['B_L_Foot'], 0] - p[:, ix['B_R_Foot'], 0]).mean())))
    print('  ', name, 'floor fix last mm', round(worst * 1000, 1), 'planted frames', {s: int(x.sum()) for s, x in st.items()}, 'speeds', np.round(sorted(v), 2).tolist(), 'authored m/s', round(V_, 2), 'stride', round(V_ * t[-1], 3)); CL[name + '|v'] = np.array([V_]); return R, root
if W_('Walk2'): R, root, t = cyc('Walk2', 'walk', 11 / 15, .45, 1.5, legs=.0, sm=.6, swing=([.130, .095, -.388], [.104, -.190, -.366], .04), longer=.90, dip=.0, pole=(.45, .88, -.1), cur=SOFT, dr=((.92, -.35, .1), (.85, -.40, .30)), back=(6, 10)); R, root = feet(R, root, t, 'Walk2', wide=.052); report('Walk2', R, root, t)
if W_('Jog'): R, root, t = cyc('Jog', 'run', 8 / 15, .50, 7, legs=.0, sm=.7, swing=([.128, .125, -.232], [.066, -.240, -.150], .03), longer=.54, kick=.5, quick=(.30, .45), dip=.0, pole=(.45, .85, -.25), cur=SOFT + 14, dr=((.95, -.15, .1), (.80, -.35, .45)), back=(4, 6)); R, root = feet(R, root, t, 'Jog', wide=.046); report('Jog', R, root, t)
if W_('Sprint'): R, root, t = cyc('Sprint', 'run', 2 / 5, .50, 11, legs=.0, sm=.6, swing=([.118, .150, -.215], [.055, -.270, -.120], .03), longer=.64, kick=.55, quick=(.42, .44), dip=.0, pole=(.45, .85, -.25), cur=SOFT + 20, dr=((.95, -.15, .1), (.80, -.35, .45)), back=(4, 6)); R, root = feet(R, root, t, 'Sprint', wide=.042); report('Sprint', R, root, t)
if W_('Hit'): oneshot('Hit', 'hit', [(0, 0), (.12, .16), (.20, .25), (.5333, .60)], .45, .5, .6, .07, .24, shift=.55, sm=.6, lean=[(0, 0), (.10, 9), (.17, 11), (.36, 3), (.5333, 0)], via={s: [(0, [q * .235, -.06, -.06], 0), (.08, [q * .225, -.12, .02], .9), (.17, [q * .205, -.19, .08], 1), (.30, [q * .225, -.12, .0], 1), (.5333, [q * .235, -.06, -.06], 1)] for s, q in (('L', 1), ('R', -1))}, dors={s: [(0, [q, -.2, .1], 1), (.15, [q * .75, -.45, .5], 1), (.5333, [q, -.2, .1], 1)] for s, q in (('L', 1), ('R', -1))}, cur={s: [(0, CU[s]), (.13, OPEN), (.28, OPEN), (.5333, CU[s])] for s in 'LR'})
if W_('Fidget'): oneshot('Fidget', 'fidget', [(0, 0), (.45, .28), (1.55, 1.15), (2.0, 1.70)], .6, .75, .7, .30, .45, shift=.5, sm=1.4, turn=[(0, 0), (.20, 0), (.60, -30), (1.25, -32), (1.65, -6), (2., 0)], via={'L': [(0, [.235, -.06, -.06], 1), (.25, [.245, -.09, -.01], 1), (.60, [.196, -.030, .085], 1), (1.0, [.196, -.028, .087], 1), (1.35, [.196, -.030, .085], 1), (1.70, [.240, -.07, -.03], 1), (2., [.235, -.06, -.06], 1)], 'R': [(0, [-.235, -.06, -.06], 1), (2., [-.235, -.06, -.06], 1)]}, dors={'L': [(0, [1, -.2, .1], 1), (.55, [.9, .25, .45], 1), (1.4, [.9, .25, .45], 1), (2., [1, -.2, .1], 1)], 'R': [(0, [-1, -.2, .1], 1), (2., [-1, -.2, .1], 1)]}, cur={'L': [(0, CU['L']), (.5, OPEN + 14), (1.4, OPEN + 14), (2., CU['L'])]})
if W_('Attack'): exec((P / 'scripts/clip_attack.py').read_text())
if W_('Death'): exec((P / 'scripts/clip_death.py').read_text())
