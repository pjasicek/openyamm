# the gaits, run from clips.py: legs and trunk from the donor, upright and gliding in the walk, bent in the runs; the sword arm swings with the left leg, the blade low
def phase_of(q, s):
    """+1 when foot s is furthest behind"""
    n = len(q); o = 'R' if s == 'L' else 'L'; d = q[:-1, ix[f'B_{s}_Foot'], 1] - q[:-1, ix[f'B_{o}_Foot'], 1]; th = 2 * math.pi * np.arange(n - 1) / (n - 1); return 2 * math.pi * np.arange(n) / (n - 1) + np.angle((d * np.exp(-1j * th)).sum())
def carried(R, root, a, b, lag, side=22.):
    """sword from place and direction a (hand behind) to b (hand in front), both from the shoulder"""
    q = r.fk(R, root); c = .5 - .5 * np.cos(phase_of(q, 'R') - lag); c = c[:, None]; S = q[:, ix['B_R_UpperArm']]; m = S[:-1].mean(0); S = m + (S - m) * .8; kp = S + np.array(a[0]) * (1 - c) + np.array(b[0]) * c + 4 * c * (1 - c) * np.array([0, 0, -.035]); ky = unit(unit(np.array(a[1], float)) * (1 - c) + unit(np.array(b[1], float)) * c); return blade(R, root, kp, ky, [.1, -.3, -.95], .25, loop=True, side=side, wz=.0)
def level(root, up, side):
    q = root[:-1]; f = np.fft.rfft(q, axis=0); f[4:] = 0; q = np.fft.irfft(f, len(q), axis=0); m = q.mean(0); q = m + (q - m) * [side, 1, up]; return np.vstack([q, q[:1]])
def head_up(R, up):
    """the skull is carried forward on the thin neck and looks ahead"""
    R = R.copy(); R[:, ix['B_Neck']] = rx(math.radians(up[0]))[0] @ R[:, ix['B_Neck']]; R[:, ix['B_Head']] = rx(math.radians(up[1]))[0] @ R[:, ix['B_Head']]; return R
def knees(R, root, cap, soft):
    """thighs lifted beyond `cap` degrees before the vertical come up less; shank and foot go with them"""
    R = R.copy(); q = r.fk(R, root)
    for s in 'LR':
        d = q[:, ix[f'B_{s}_Calf']] - q[:, ix[f'B_{s}_Thigh']]; a = np.degrees(np.arctan2(-d[:, 1], -d[:, 2])); w = soft * np.log1p(np.exp((a - cap) / soft)); c = (w - .30 * w); print('   thigh of', s, 'at most', a.max().round(), '->', (a - c).max().round(), 'deg before the vertical')
        for nm, k in (('Thigh', 1.), ('Calf', .8), ('Foot', .55), ('Toe0', .55)): j_ = ix[f'B_{s}_{nm}']; R[:, j_] = rx(np.radians(c * k)) @ R[:, j_]
    return R
GA = dict(Walk2=dict(key='walk', dur=28 / 30, kw=dict(longer=.980, trunk=.45, lean=9, sm=.7, swing=([.13, .17, -.50], [.10, -.36, -.42], .02), dr=([.85, .30, .30], [.75, -.55, .35]), back=(2, 8)), fw=dict(wide=.075, drop=.022), level=(.75, .8), sw=(([-.13, .16, -.60], [.10, -.80, -.55]), ([.02, -.47, -.45], [.12, -.80, .50]), .25), head=(9, 1)),
          Jog=dict(key='run', dur=22 / 30, kw=dict(longer=1.0305, trunk=.40, lean=17, sm=.6, swing=([.15, .20, -.38], [.02, -.34, -.24], .02), dr=([.90, .10, .30], [.72, -.35, .60]), back=(2, 6)), fw=dict(wide=.062), level=(.85, .9), sw=(([-.17, .10, -.52], [.05, -.93, -.30]), ([-.03, -.38, -.42], [.18, -.86, .35]), .25), head=(4, -4), cap=38),
          Sprint=dict(key='sprint', dur=18 / 30, kw=dict(trunk=.5, lean=28, sm=.6, swing=([.15, .22, -.34], [.00, -.36, -.18], .02), dr=([.90, .10, .30], [.72, -.35, .60]), back=(2, 6)), fw=dict(wide=.056), level=(.85, .7), sw=(([-.18, .08, -.50], [.02, -.95, -.25]), ([-.05, -.36, -.42], [.15, -.90, .25]), .25), head=(3, -11), cap=46))
for nm, g_ in GA.items():
    if W_(nm):
        R, root, t = cyc(nm, g_['key'], g_['dur'], **g_['kw']); root = level(root, *g_['level']); R = knees(R, root, g_['cap'], 4.) if 'cap' in g_ else R; R, root = feet(R, root, t, nm, **g_['fw']); R = head_up(R, g_['head']); R = carried(R, root, *g_['sw']); report(nm, R, root, t)
