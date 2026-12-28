# shared tools of the clips; run from clips.py (ends, calm, report, curls, oneshot, cyc, over_foot, feet)
def ends(R, root, t, a, b, out=True):
    """leaves the standing pose in a seconds and returns to it in b seconds"""
    w = 1 - ss(0, a, t); w = np.maximum(w, ss(t[-1] - b, t[-1], t)) if out else w
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], w)
    return R, root * (1 - w[:, None]) + r0s * w[:, None], w
def calm(R, names, k, to=None):
    for x in names: R[:, ix[x]] = mix(R[:, ix[x]], (R0s if to is None else to)[ix[x]], k)
    return R
def curls(t, ks, sm=.8): return np.moveaxis(np.array([[keys(t, [(x, y[i_, k]) for x, y in ks], sm) for k in (0, 1)] for i_ in range(5)]), 2, 0)
SH_ = {'B_Pelvis': (1., 0.), 'B_Spine': (.67, .33), 'B_Spine1': (.33, .67), 'B_Spine2': (0., 1.), 'B_Neck': (0., .62), 'B_Neck1': (0., .40)}
def rel(key, warp, chest, hips, head=(.1, .1, .1), mirror=False, sm=.6, extra=None):
    """the donor's trunk over his own stance: turn, bow and tilt against the donor's first frame, each with its share; extra: {'chest'|'hips'|'head': keys of (turn, bow, tilt) added}. Returns joints, times and the donor's hips path"""
    o, clip = don(key); Q, rt_, t = o.get(clip, warp, mirror=mirror); n = len(t); e = {}
    for nm_, j_ in (('hips', 'B_Pelvis'), ('chest', 'B_Spine2'), ('head', 'B_Head')): E = Q[:, ix[j_]] @ Q[0, ix[j_]].T; e[nm_] = np.unwrap(Ro.from_matrix(E).as_euler('zxy'), axis=0)
    A = {k: gaussian_filter1d(e[k] * np.array(s_), sm, axis=0, mode='nearest') + (np.radians(keys(t, extra[k], 1.2)) if extra and k in extra else 0) for k, s_ in (('hips', hips), ('chest', chest), ('head', head))}; R = np.repeat(R0s[None], n, 0); m_ = lambda q: rz(q[:, 0]) @ rx(q[:, 1]) @ ry(q[:, 2])
    for j_ in kin('B_Pelvis'):
        x = NM[j_]
        if any(q in x for q in LEG): continue
        a, b = SH_.get(x, (0., 1.)); R[:, j_] = m_(A['head'] if x in ('B_Head', 'B_Jaw') else A['hips'] * a + A['chest'] * b) @ R[:, j_]
    return R, t, rt_ - rt_[0]
def opens(R, root, s, T, t, ks, exact=False):
    """the wrist moves along its line to the shoulder until the elbow has the angle of the keys (time, degrees); before and after the keys nothing changes. exact: undoes the soft stop with which limb() nears a straight arm"""
    S = r.fk(R, root)[:, ix[f'B_{s}_UpperArm']]; d = T - S; l = np.linalg.norm(d, axis=1); a, b = LEN(f'B_{s}_Forearm'), LEN(f'B_{s}_Hand'); q = np.radians(np.interp(t, *zip(*ks))); k = (t > ks[0][0] - .001) & (t < ks[-1][0] + .001); w = np.sqrt(a * a + b * b - 2 * a * b * np.cos(q)); m = (a + b) * .994; w = np.where(w > m * .96, m * .96 + m * .04 * np.arctanh(np.clip((w - m * .96) / (m * .04), 0, .995)), w) if exact else w; return S + d * (np.where(k, w, l) / l)[:, None]
def close(name, R, root, t, tgt, pole, dors, back, cur, a, b, lift=None, jaw=None, rounds=8, over=0., bend=None):
    """arms from the wrists' paths (keys, metres in the world), hands from the forearms, feet planted, both ends in Standing"""
    k3 = lambda ks, s_=1.: keys(t, ks, s_); w = ends(R.copy(), root, t, a, b)[2]; R, root, w = ends(R, root, t, a, b)
    for s in 'LR': T_ = k3(tgt[s], .7); T_ = opens(R, root, s, T_, t, bend[s], 'exact' in bend) if bend and s in bend else T_; R = arm(R, root, s, T_, easy_pole(R, root, s, T_, k3(pole[s], 1.2), over=over))
    def solve(Q):
        for s in 'LR':
            Q = hand(Q, s, unit(k3(dors[s], 1.2)), k3(back[s]) if np.ndim(back[s]) else back[s], 0); Q = fingers(Q, s, curls(t, cur[s]))
            for nn in ['Hand'] + FN: i_ = ix[f'B_{s}_{nn}']; Q[:, i_] = mix(Q[:, i_], R0s[i_], w)
        return twists(Q)
    L_ = {s: (keys(t, v[0], .7), *[np.radians(keys(t, q, .7)) for q in v[1:]]) for s, v in lift.items()} if lift else None; R = plant(R, root, L_); R = guard(solve(R), root, solve, w, it=rounds)
    jw = JW + (k3(jaw) if jaw else 0) * np.ones(len(t)); report(name, R, root, t, jw); return R, root
def report(name, R, root, t, jaw=None):
    p = put(name, R, root, t, jaw=JW if jaw is None else jaw); sp = {s: np.linalg.norm(np.diff(p[:, ix[f'B_{s}_Hand']], axis=0), axis=1) * 30 for s in 'LR'}; b = {s: bend_of(R, s) for s in 'LR'}; print(name, round(t[-1], 3), 's', len(t), 'frames; peak hand speed', {s: (round(float(v.max()), 1), 'm/s at', round(float(v.argmax() + .5) / 30, 2)) for s, v in sp.items()}, 'wrist back/side/roll min max', {s: [(round(float(x.min())), round(float(x.max()))) for x in v] for s, v in b.items()}, 'lowest mm', round(1000 * float(low(R, root).min())), flush=True); return p
def cyc(name, key, dur, trunk, lean, legs=0., sm=0., carry=None, cur=BL, dr=(.9, -.45, .15), back=4, pole=(.75, .8, -.1), swing=None, longer=1., dip=0., kick=1., quick=(0., .45)):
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
    M = {x: Ro.from_matrix(R[:-1, ix[x]]).mean().as_matrix() for x in T0 + NECK + ('B_Head',)}
    for x in T0 + NECK + ('B_Head',): k = trunk if x in T0 else .7; R[:, ix[x]] = mix(R[:, ix[x]], M[x], k); R[:, ix[x]] = rx(math.radians(lean) * {'B_Pelvis': .6, 'B_Spine': .8, 'B_Spine1': .95, 'B_Spine2': 1, 'B_Neck': .7, 'B_Neck1': .4, 'B_Head': .15}[x]) @ R0s[ix[x]] @ M[x].T @ R[:, ix[x]]      # his hunched back from Standing, moving as the donor's
    for s in 'LR':
        i_ = ix[f'B_{s}_Clavicle']; R[:, i_] = R0s[i_] @ BR[i_].T @ mix(R[:, i_], BR[i_], .5)
    if carry:
        p = r.fk(R, root)
        for s, q in (('L', 1), ('R', -1)): S_ = p[:, ix[f'B_{s}_UpperArm']]; H = p[:, ix[f'B_{s}_Hand']] - S_; c0 = H[:-1].mean(0); T_ = S_ + (H - c0) * carry[1] + c0 * (1 - carry[2]) + np.array(carry[0]) * [q, 1, 1] * carry[2]; R = arm(R, root, s, T_, np.array(pole) * [q, 1, 1])
    if longer != 1:                                            # a longer stride: the feet reach further before and behind her
        p = r.fk(R, root); po = {s: pole_of(R, root, s, 'leg') for s in 'LR'}; A = {s: p[:, ix[f'B_{s}_Foot']].copy() for s in 'LR'}; root[:, 2] -= dip
        for s in 'LR': m_ = A[s][:-1, 1].mean(); A[s][:, 1] = m_ + (A[s][:, 1] - m_) * longer; z_ = A[s][:, 2].min(); A[s][:, 2] = z_ + (A[s][:, 2] - z_) * kick; R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', A[s], po[s] + np.array([0, -.02, 0]), .999)
    if swing:
        p = r.fk(R, root); th = 2 * math.pi * np.arange(N_ - 1) / (N_ - 1); d_ = (p[:-1, ix['B_R_Foot'], 1] - p[:-1, ix['B_L_Foot'], 1]); ph = np.angle((d_ * np.exp(-1j * th)).sum()); sw = {}      # d_ > 0: her left foot is in front, the right hand goes with it
        for s, q in (('L', 1), ('R', -1)): c_ = .5 - .5 * q * np.cos(2 * math.pi * np.arange(N_) / (N_ - 1) + ph - 2 * math.pi * swing[2]); sw[s] = c_; a_, b_ = (np.array(x) * [q, 1, 1] for x in swing[:2]); T_ = p[:, ix[f'B_{s}_UpperArm']] + a_ + np.outer(c_, b_ - a_) + np.outer(4 * c_ * (1 - c_), [0, 0, -.018]); R = arm(R, root, s, T_, easy_pole(R, root, s, T_, np.array(pole) * [q, 1, 1], loop=True))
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
def hold(R, root, t):
    """the ball of a planted foot stays on one line; what it crept sideways is taken back in the swing"""
    n = len(t) - 1
    for s in 'LR':
        q = np.nonzero(SKIN & (r.W[:, ix[f'B_{s}_Toe0']] > .5))[0]; q = q[r.V[q][:, 1] > np.percentile(r.V[q][:, 1], 45)]; tot = np.zeros(n + 1)
        for it in range(4):
            p = r.fk(R, root); on = low(R, root, SOLES[s])[:-1] < .006; x = r.skin(R, p, q)[..., 0].mean(1)[:-1]; k = np.nonzero(on)[0]; m = x[k].mean(); dx = np.interp(np.arange(3 * n), np.r_[k, k + n, k + 2 * n], np.tile(m - x[k], 3))[n:2 * n]; sw = gaussian_filter1d(dx, 1.2, mode='wrap'); dx = np.where(on, dx, sw); dx = np.r_[dx, dx[:1]]; tot += dx; R = over_foot(R, root, s, p[:, ix[f'B_{s}_Foot']] + np.outer(dx, [1, 0, 0]))
        print('   ball held', s, 'moved at most mm', round(1e3 * np.abs(tot).max(), 1), 'left', round(1e3 * float(np.ptp(x[k])), 1))
    return R
def feet(R, root, t, name, drop=.012, reach=.03, wide=None):
    """the planted foot on the floor, no foot through it; then the ground speed the planted feet ask for"""
    n = len(t); sd = {s: SOLES[s] for s in 'LR'}; h = {s: low(R, root, sd[s]) for s in 'LR'}; m = np.minimum(h['L'], h['R']); air = np.median(np.sort(m)[: int(n * .75)]); root = root.copy(); root[:, 2] -= air + drop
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
