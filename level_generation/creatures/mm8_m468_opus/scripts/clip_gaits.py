# the gaits, run from clips.py: legs and the play of the trunk from the donors, back and head from his own hunched stance, arms hang wide and swing against the legs with half open claws (sprite WA)
CALM = dict(Walk2=(.9, .55), Jog=(.95, 1.), Sprint=(.80, .5))
def level(root, up, side):
    q = root[:-1]; f = np.fft.rfft(q, axis=0); f[4:] = 0; q = np.fft.irfft(f, len(q), axis=0); m = q.mean(0); q = m + (q - m) * [side, 1, up]; return np.vstack([q, q[:1]])
def roll(R, root):
    """the heel comes up as the planted foot falls behind the hips; the toes stay as they are"""
    p = r.fk(R, root)
    for s in 'LR':
        i, h, k = ix[f'B_{s}_Foot'], ix[f'B_{s}_Thigh'], ix[f'B_{s}_Toe0']; b = (p[:, i, 1] - p[:, h, 1]); a = np.radians(46) * ss(.02, .55, b); q = np.linalg.norm(p[:, i] - p[:, h], axis=1) / .88; a = a * ss(.72, .92, q); a = gaussian_filter1d(a, .7, mode='wrap'); a[-1] = a[0]; M = Ro.from_rotvec(np.outer(a, [1, 0, 0])).as_matrix(); R[:, i] = M @ R[:, i]
    return R
def even(R, root, t, sig=1.3):
    """Jog and Sprint: the swinging foot travels with one push and one braking; the donor's went 26, 29, 23, 27, 22 cm from frame to frame"""
    n = len(t) - 1
    for s in 'LR':
        on = low(R, root, SOLES[s])[:-1] < .006; k0 = next(i for i in range(n) if on[i] and not on[(i + 1) % n]); m = next(i for i in range(1, n + 1) if on[(k0 + i) % n]); y = r.fk(R, root)[:-1, ix[f'B_{s}_Foot'], 1]; q = y[(k0 + np.arange(m + 1)) % n]; v = np.diff(q); v2 = gaussian_filter1d(v, sig, mode='nearest'); v2 += (v.sum() - v2.sum()) / m; d = np.zeros(n); d[(k0 + np.arange(m + 1)) % n] = np.r_[0, np.cumsum(v2)] - (q - q[0]); d = np.r_[d, d[:1]]; print('   swing', s, 'moved at most mm', round(1e3 * np.abs(d).max())); R = over_foot(R, root, s, r.fk(R, root)[:, ix[f'B_{s}_Foot']] + np.outer(d, [0, 1, 0]))
    return R
def push(R, root, t, knee=36.):
    """Sprint: the pushing leg snapped straight for one frame at toe-off (knee 51, 11, 54 degrees) and took the trouser hem with it; it now stays bent by at least this much and the foot leaves the ground instead"""
    for s in 'LR':
        p = r.fk(R, root); h, c, a = (p[:, ix[f'B_{s}_{x}']] for x in ('Thigh', 'Calf', 'Foot')); l1, l2 = (np.linalg.norm(x, axis=1) for x in (c - h, a - c)); full = np.sqrt(l1 ** 2 + l2 ** 2 + 2 * l1 * l2 * math.cos(math.radians(knee))); d = np.linalg.norm(a - h, axis=1); cut = np.maximum(d - full, 0); cut[-1] = cut[0]; print('   push', s, 'leg shortened mm', (cut * 1e3).round().astype(int).tolist()); R = over_foot(R, root, s, a + (h - a) / d[:, None] * cut[:, None])
    return R
def clear(R, root, t, deg=9., lift=.004):
    """Walk2: the donor's swinging foot hangs toe down and brushed the floor for the whole step (toe_drag.py: 175 cm). It turns up at the ankle and rises a little between toe-off and landing; planted frames stay as they are."""
    n = len(t) - 1
    for s in 'LR':
        y = r.fk(R, root)[:-1, ix[f'B_{s}_Toe0'], 1]; fwd = np.roll(y, -1) - np.roll(y, 1) < 0; k0 = next(i for i in range(n) if fwd[i] and not fwd[i - 1]); m = next(i for i in range(1, n + 1) if not fwd[(k0 + i) % n]) + 3; k0 -= 2; b = np.zeros(n); x = (np.arange(m + 1)) / m
        b[(k0 + np.arange(m + 1)) % n] = np.sin(np.pi * x ** .85) ** .9; b = np.r_[b, b[:1]]; A = r.fk(R, root)[:, ix[f'B_{s}_Foot']] + np.outer(b * lift, [0, 0, 1]); R = over_foot(R, root, s, A)
        M = Ro.from_rotvec(np.outer(np.radians(deg) * b, [-1, 0, 0])).as_matrix()
        for j in (ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']): R[:, j] = M @ R[:, j]
        print('   swing', s, 'from frame', k0, 'for', m, 'sole mm', (low(R, root, SOLES[s]) * 1000).round().astype(int).tolist())
    return R
CLW = np.array([[4, 8], [4, 20], [8, 24], [10, 26], [12, 28]])
for nm, key, dur, kw, fw in (('Walk2', 'walk', 32 / 30, dict(trunk=.35, lean=0, sm=.7, swing=([.255, .245, -.335], [.115, -.320, -.375], .04), pole=(.75, .75, .1), dr=((.80, .20, .50), (.70, -.35, .60)), back=(6, 14), cur=CLW), dict(wide=.095, drop=.012)),
                             ('Jog', 'run_t', 24 / 30, dict(trunk=.40, lean=9, sm=.6, swing=([.250, .200, -.290], [.120, -.390, -.230], .04), pole=(.80, .70, -.15), dr=((.80, .10, .55), (.60, -.45, .65)), back=(8, 16), cur=CLW), dict(wide=.080, drop=.012)),
                             ('Sprint', 'run_g', 16 / 30, dict(trunk=.55, lean=16, longer=1.38, dip=.05, kick=1.15, quick=(.25, .45), sm=.6, swing=([.250, .200, -.250], [.120, -.400, -.170], .04), pole=(.80, .70, -.15), dr=((.80, .0, .60), (.50, -.50, .70)), back=(8, 18), cur=CLW), dict(wide=.075, drop=.012))):
    if W_(nm): R, root, t = cyc(nm, key, dur, **kw); root = level(root, *CALM[nm]); R = roll(R, root) if nm == 'Sprint' else R; R, root = feet(R, root, t, nm, **fw); R = clear(R, root, t) if nm == 'Walk2' else even(push(R, root, t) if nm == 'Sprint' else R, root, t); R = hold(R, root, t); R = guard(R, root, lambda q: q, np.zeros(len(t)), it=1, loop=True); report(nm, R, root, t)
