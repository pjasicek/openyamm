from anim import *
CL={}
def over_foot(R, root, s, A, out=2.):
    """the leg to the ankle path A with its knee over the foot as seen from above, a few degrees outwards"""
    n = len(R); q = 1 if s == 'L' else -1; p = r.fk(R, root); a = foot_dir(R, s); a = np.clip(a, -.6, .6); a = gaussian_filter1d(np.r_[a[:-1], a[:-1], a], 1.5)[n - 1:2 * n - 1] + q * math.radians(out); D = unit(A - p[:, ix[f'B_{s}_Thigh']]); h = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); h[:, 2] = -(h * D).sum(1) / np.minimum(D[:, 2], -.2); return limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', A, unit(h), .999)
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
