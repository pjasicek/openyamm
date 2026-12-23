# the other clips; run from clips.py
DC = __import__('json').loads((P / 'work/donor_clips.json').read_text())   # the donors' own clip names by role; not in git
def ends(R, root, t, a, b, out=True):
    """leaves the standing pose in a seconds and returns to it in b seconds"""
    w = 1 - ss(0, a, t); w = np.maximum(w, ss(t[-1] - b, t[-1], t)) if out else w
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], w)
    return R, root * (1 - w[:, None]) + r0s * w[:, None], w
def calm(R, names, k, to=None):
    for x in names: R[:, ix[x]] = mix(R[:, ix[x]], (R0s if to is None else to)[ix[x]], k)
    return R
def report(name, R, root, t):
    p = put(name, R, root, t); sp = {s: np.linalg.norm(np.diff(p[:, ix[f'B_{s}_Hand']], axis=0), axis=1) * 30 for s in 'LR'}; b = {s: bend_of(R, s) for s in 'LR'}; print(name, round(t[-1], 2), 's', len(t), 'frames; peak hand speed', {s: (round(float(v.max()), 1), 'm/s at', round(float(v.argmax() + .5) / 30, 2)) for s, v in sp.items()}, 'wrist back/side/roll min max', {s: [(round(float(x.min())), round(float(x.max()))) for x in v] for s, v in b.items()}, 'lowest mm', round(1000 * float(r.skin(R, p)[..., 2].min())), flush=True)
def oneshot(name, donor, clip, warp, trunk, head, drop, hd, a, b, cur=None, back=None, side=None, dors=None, steer=None, mirror=False, shift=.8, off=None, sm=0):
    """donor's action between two standing poses on planted feet; hd: {side: dors keys or None = from the donor's own palm}"""
    R, root, t = don(donor).get(clip, warp, mirror=mirror); R = calm(R, T0, trunk if np.isscalar(trunk) else keys(t, trunk)); R = calm(R, ('B_Neck', 'B_Head'), head if np.isscalar(head) else keys(t, head)); d = root - root[0]; d[:, 2] *= drop; d[:, :2] *= shift; root = r0s + d; R = np.stack([smoothR(R[:, j_], sm) for j_ in range(len(NM))], 1) if sm else R; ph = {s: smoothR(R[:, ix[f'B_{s}_Hand']], 1.2) for s in 'LR'}
    for s in (off or {}): R = arm(R, root, s, r.fk(R, root)[:, ix[f'B_{s}_Hand']] + keys(t, off[s], 1.6), pole_of(R, root, s))
    w = ends(R.copy(), root, t, a, b)[2]
    def solve(R):
        for s in 'LR':
            dr = -ph[s][:, :, 2] if not (dors and s in dors) else keys(t, dors[s]); R = hand(R, s, dr, keys(t, back[s]) if back and s in back else 5, keys(t, side[s]) if side and s in side else 0); R = fingers(R, s, np.moveaxis(np.array([[keys(t, [(x, y[i_, k]) for x, y in cur[s]]) for k in (0, 1)] for i_ in range(5)]), 2, 0) if cur and s in cur else RCURL)
        return R
    R = solve(R); R1, rt1, w = ends(R.copy(), root, t, a, b); R1 = plant(R1, rt1)
    def again(Q):
        for s in 'LR':
            H = Q[:, ix[f'B_{s}_Hand']].copy(); Q2 = Q.copy(); Q2 = solve(Q2)
            for nn in [f'B_{s}_Hand'] + [f'B_{s}_Finger{x}{y}' for x in range(1, 6) for y in (1, 2)]: Q[:, ix[nn]] = mix(Q2[:, ix[nn]], R0s[ix[nn]], w)
        return twists(Q)
    R1 = twists(R1); R1 = guard(R1, rt1, again, w); report(name, R1, rt1, t); return R1, rt1, t
CLAW = np.array([[6, 30], [2, 56], [5, 60], [6, 60], [4, 56.]]); OPEN = np.array([[-8, 0], [-12, 4], [-10, 4], [-8, 4], [-8, 6.]])
W_ = lambda n_: not only or n_ in only
if W_('Attack'): oneshot('Attack', 'EBORA', DC['attack'], [(0, 0), (.36, .25), (.46, .34), (.56, .42), (.72, .50), (1.1, .9)], .30, [(0, .6), (.4, .75), (1.1, .6)], .55, None, .20, .42, cur={'R': [(0, RCURL), (.18, CLAW), (.62, CLAW), (1.0, RCURL)], 'L': [(0, RCURL), (.3, OPEN), (.8, RCURL)]}, off={'R': [(0, [0, 0, 0]), (.44, [0, 0, 0]), (.62, [.13, -.10, .12]), (.80, [.02, -.12, .14]), (1.1, [0, 0, 0])]}, back={'R': [(0, 4), (.30, 24), (.42, 18), (.50, -8), (.7, -6), (1., 4)], 'L': [(0, 8), (1, 8)]})
if W_('Hit'): oneshot('Hit', 'EBORA', DC['hit'], [(0, 0), (.16, .20), (.28, .42), (.46, .80), (.66, 1.15), (.9, 1.5)], .25, .3, .55, None, .24, .34, cur={s: [(0, RCURL), (.16, OPEN), (.4, OPEN), (.7, RCURL)] for s in 'LR'}, shift=.6, sm=1.)
def cyc(name, donor, clip, dur, trunk, arms, lean, legs=0., sm=0.):
    """a gait from the donor: made cyclic, trunk calmer, hands from the forearm"""
    o = don(donor); g = np.linalg.norm(o.d[clip + '|p'][0] - o.d[clip + '|p'][-1], axis=1).max(); R, root, t = o.get(clip, dur=dur); print(name, 'loop gap of the donor mm', round(1000 * g)); N_ = len(t); e = np.linspace(0, 1, N_)
    for j_ in range(len(NM)): a_, b_ = Ro.from_matrix(R[0, j_]), Ro.from_matrix(R[-1, j_]); dv = (b_.inv() * a_).as_rotvec(); R[:, j_] = (Ro.from_matrix(R[:, j_]) * Ro.from_rotvec(np.outer(e, dv))).as_matrix()
    root = root + np.outer(e, root[0] - root[-1]); root[:, :2] -= root[:, :2].mean(0) - Bp[0, :2]
    if sm:
        for j_ in range(len(NM)): R[:, j_] = smoothR(np.concatenate([R[:-1, j_]] * 2 + [R[:, j_]]), sm)[N_ - 1:2 * N_ - 1]
        root = gaussian_filter1d(np.concatenate([root[:-1]] * 2 + [root]), sm, axis=0)[N_ - 1:2 * N_ - 1]
    Rm, rm, _ = rt.mirrored(r, R, root, t); hs = (N_ - 1) // 2; q_ = (np.arange(N_) + hs) % (N_ - 1); R = np.stack([mix(R[:, j_], Rm[q_, j_], .5) for j_ in range(len(NM))], 1); root = (root + rm[q_]) / 2      # left and right alike
    for x in ('Thigh', 'Calf', 'Foot'):
        for s in 'LR': i_ = ix[f'B_{s}_{x}']; R[:, i_] = mix(R[:, i_], BR[i_], legs * (.6 if x == 'Foot' else 1))
    M = {x: Ro.from_matrix(R[:-1, ix[x]]).mean().as_matrix() for x in T0 + ('B_Neck', 'B_Head')}
    for x in T0 + ('B_Neck', 'B_Head'): k = trunk if x in T0 else .6; R[:, ix[x]] = mix(R[:, ix[x]], M[x], k); L_ = mix(M[x][None], BR[ix[x]], np.array([lean if x != 'B_Head' else .85]))[0] @ M[x].T; R[:, ix[x]] = L_ @ R[:, ix[x]]
    def tile(f): 
        def g_(R): R3 = np.concatenate([R[:-1], R[:-1], R]); R3 = f(R3); return np.concatenate([R3[N_ - 1:2 * N_ - 2], R3[N_ - 1:N_]])
        return g_
    ph = {s: R[:, ix[f'B_{s}_Hand']].copy() for s in 'LR'}; ph3 = {s: smoothR(np.concatenate([ph[s][:-1]] * 2 + [ph[s]]), 1.5) for s in 'LR'}
    def solve_(Q):
        for s, q in (('L', 1), ('R', -1)): dr = unit(np.array([q * .9, -.45, .15]) + .35 * -ph3[s][:, :, 2]); Q = hand(Q, s, dr, 4, 3); Q = fingers(Q, s, arms)
        return twists(Q)
    solve = tile(solve_); R = solve(R); R = guard(R, root, solve, np.zeros(N_), loop=True); z = low(R, root, SOLE); return R, root, t, z
def floor(R, root, z, k): return root - np.array([0, 0, 1.]) * (z.min() - .0005 if k == 'min' else 0)
RUNF = np.array([[12, 14], [26, 26], [28, 28], [30, 30], [32, 32.]])
def feet(R, root, t, name, drop=.012, reach=.03):
    """the planted foot on the floor, no foot through it; then the ground speed the planted feet ask for"""
    n = len(t); sd = {s: SOLE & np.char.endswith(PT, '.' + s) for s in 'LR'}; h = {s: low(R, root, sd[s]) for s in 'LR'}; m = np.minimum(h['L'], h['R']); air = np.median(np.sort(m)[: int(n * .75)]); root = root.copy(); root[:, 2] -= air + drop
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
    print('  sole mm L', (low(R, root, sd['L']) * 1000).round().astype(int).tolist(), 'R', (low(R, root, sd['R']) * 1000).round().astype(int).tolist())
    print('  ', name, 'floor fix last mm', round(worst * 1000, 1), 'planted frames', {s: int(x.sum()) for s, x in st.items()}, 'speeds', np.round(sorted(v), 2).tolist(), 'authored m/s', round(V_, 2), 'stride', round(V_ * t[-1], 3)); return R, root
if W_('Walking'): R, root, t, z = cyc('Walking', 'KIRA', 'walk', 1.2, .35, RCURL, .5, legs=.20, sm=.5); R, root = feet(R, root, t, 'Walking'); report('Walking', R, root, t)
if W_('Running'): R, root, t, z = cyc('Running', 'PEASANTHOFEMALE', 'run', .8, .3, RUNF, .45, legs=.32, sm=1.1); R, root = feet(R, root, t, 'Running'); report('Running', R, root, t)
if W_('Fidget'):                                               # right hand strokes the hair at the temple (PRINCESS, a hair gesture), the rest keeps standing
    T = 3.0; t = np.linspace(0, T, 91); wp = [(0, 0), (.35, .05), (.95, .62), (1.5, .95), (2.0, 1.12), (2.7, 1.66), (3.0, 1.7)]; Q, rq, _ = don('PRINCESS').get(DC['fidget'], wp); S = np.load(OUT) if 'Standing|R' not in CL else CL; R, root = S['Standing|R'].copy(), S['Standing|p'][:, 0].copy(); w = np.maximum(1 - ss(.15, .75, t), ss(2.25, 2.95, t)); jc = ix['B_Spine1']
    for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand'): i_ = ix['B_R_' + x]; G_ = np.einsum('nab,nbc->nac', np.einsum('nab,ncb->nac', R[:, jc], Q[:, jc]), Q[:, i_]); R[:, i_] = mix(G_, R[:, i_], w)
    R = arm(R, root, 'R', r.fk(R, root)[:, ix['B_R_Hand']] + keys(t, [(0, [0, 0, 0]), (.4, [-.03, -.02, 0]), (1.0, [-.062, .050, .01]), (2.0, [-.058, .05, 0]), (2.5, [-.03, 0, 0]), (3., [0, 0, 0])], 3), pole_of(R, root, 'R') + np.array([-.06, 0, 0]))
    k = 1 - w; R[:, ix['B_Head']] = np.einsum('nab,nbc->nac', (Ro.from_rotvec(np.outer(k, [.10, .10, -.16]))).as_matrix(), R[:, ix['B_Head']]); ph = smoothR(R[:, ix['B_R_Hand']], 2.)
    def solve(R): dr = -ph[:, :, 2]; R = hand(R, 'R', dr, keys(t, [(0, 4), (1., 18), (2., 12), (2.9, 4)], 3), 3); R = fingers(R, 'R', np.moveaxis(np.array([[keys(t, [(0, RCURL[a_, b_]), (.9, OPEN[a_, b_] + 8), (2.1, OPEN[a_, b_] + 14), (2.8, RCURL[a_, b_])], 3) for b_ in (0, 1)] for a_ in range(5)]), 2, 0)); return twists(R)
    R0_ = R.copy(); R = solve(R)
    for nn in [n_ for n_ in NM if n_.startswith('B_R_') and ('Hand' in n_ or 'Finger' in n_ or 'Twist' in n_)]: pass
    R = guard(R, root, solve, w, sides='R')
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], CL['Standing|R'][:, j_] if 'Standing|R' in CL else R[:, j_], ss(.72, 1., w))
    report('Fidget', R, root, t)
if W_('Death'):
    R, root, t = don('PEASANTFEMALE').get(DC['death'], [(0, 0), (.12, .28), (.35, .62), (.62, .92), (.95, 1.25), (1.25, 1.55), (1.6, 1.87)]); d = root - root[0]; d[:, 1] -= .38 * ss(.42, .95, t); root = r0s + d; R = np.stack([smoothR(R[:, j_], .9) for j_ in range(len(NM))], 1); R1, rt1, w = ends(R.copy(), root.copy(), t, .26, .1, out=False); ph = {s: smoothR(R[:, ix[f'B_{s}_Hand']], 1.5) for s in 'LR'}
    def solve(Q):
        for s in 'LR':
            Q2 = hand(Q.copy(), s, -ph[s][:, :, 2], keys(t, [(0, 5), (.6, 18), (1.1, 4), (1.6, 2)]), 0); Q2 = fingers(Q2, s, RCURL)
            for nn in [f'B_{s}_Hand'] + [f'B_{s}_Finger{x}{y}' for x in range(1, 6) for y in (1, 2)]: Q[:, ix[nn]] = mix(Q2[:, ix[nn]], R0s[ix[nn]], w)
        return twists(Q)
    R1 = solve(R1); wf = 1 - ss(.30, .55, t); RP = plant(R1.copy(), rt1)     # feet stay until she topples
    for nn in ('Thigh', 'Calf', 'Foot', 'Toe0'):
        for s in 'LR': i_ = ix[f'B_{s}_{nn}']; R1[:, i_] = mix(R1[:, i_], RP[:, i_], wf)
    for _ in range(3): R1 = guard(R1, rt1, solve, w, it=3); z = low(R1, rt1); z = np.where(z < 0, z, np.where(t > 1.0, z, 0)); rt1[:, 2] -= gaussian_filter1d(z, 1., mode='nearest') * (1 - 0 * w)
    R1, rt1 = lie(R1, rt1, ss(.42, .92, t)); R1 = legs_up(solve(R1), rt1, ss(.55, .88, t)); z = low(R1, rt1); rt1[:, 2] -= gaussian_filter1d(np.where(z < 0, z, z * ss(.30, .45, t)), 1., mode='nearest')
    z = np.maximum(-low(R1, rt1), 0) + .0003; rt1[:, 2] += gaussian_filter1d(maximum_filter1d(z, 5), 1., mode='nearest') * (z.max() > .0008)
    report('Death', R1, rt1, t); m = 31; put('Dead', np.repeat(R1[-1:], m, 0), np.repeat(rt1[-1:], m, 0), np.linspace(0, 1, m))
