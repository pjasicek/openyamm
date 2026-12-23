"""Step 3: her clips, from the source clips named in work/sources.json (local only, not in git). Writes work/clips.npz."""
from mot import *
import sys
ONLY = sys.argv[1:]; NOD = dict(Hit=(3, 8, 14, 24, 27.), Death=(8, 17, 26, 36, 20.))
def base(name, n=None, close=False, **k):
    d = mm9(name); 
    if n or close: d.M = resample(d.M, n or len(d.M) + 1, close)
    if name in NOD: a, b, c, e, m = NOD[name]; u = np.arange(len(d.M)); k['head'] = -m * ss(a, b, u) * (1 - ss(c, e, u))     # the head falls back less far than the donor's: her knot and curls would go into the collar
    return retarget(d, **k)
OPT = dict(spread=9., head=0.)
def stretch(R, root, k, drop, lift=1., tuck=0.):
    """the same gait with k times the step: every ankle moves k times as far fore and aft of its hip, the knee follows by IK, the trailing heel lifts where the leg gets short"""
    root = root.copy(); root[:, 2] -= drop; p = fk(R, root); q0 = p.copy(); q0[..., 2] += drop
    for S_ in 'LR':
        i, j, a, b = (ix[f'B_{S_}_{x}'] for x in ('Thigh', 'Calf', 'Foot', 'Toe0')); hip, knee, ank = p[:, i], p[:, j], q0[:, a]; y = ank[:, 1] - hip[:, 1]; m = y[:-1].mean(); t = ank.copy(); t[:, 1] = hip[:, 1] + m * .6 + k * (y - m); lo = t[:, 2].min(); t[:, 2] = lo + (t[:, 2] - lo) * lift; t[:, 1] -= tuck * np.maximum(t[:, 2] - lo - .04, 0); l1, l2 = np.linalg.norm(Bp[j] - Bp[i]), np.linalg.norm(Bp[a] - Bp[j]); L = (l1 + l2) * .992
        ex = t - hip; zz = np.sqrt(np.maximum(L ** 2 - ex[:, 0] ** 2 - ex[:, 1] ** 2, .01)); up = np.maximum(-ex[:, 2] - zz, 0); up = np.where(ex[:, 1] > 0, up, 0); t[:, 2] += up; e, c = ik(hip, t, l1, l2, un(knee - (hip + ank) / 2) * .3 + np.array([0, -1., 0]), False); th, ca = un(knee - hip), un(p[:, a] - knee); aim(R, i, th, un(e - hip)); aim(R, j, ca, un(c - e)); f = rv(np.outer(np.arcsin(np.clip(up / .115, 0, .8)), [1., 0, 0])); R[:, a] = f @ R[:, a]; R[:, b] = slerp(R[:, b], f @ R[:, b], np.full(len(R), .35))
    return R, root
def steps(R, root, S, back=.065, d=5.4, hip=.590, bob=.018, lift=.10):
    """the run's feet authored at one ground speed (the donor's change speed while they stand): S metres a cycle, d frames of contact, right foot down at frame .6, left half a cycle later; trunk, arms and the sideways place of the feet stay the donor's"""
    n = len(R) - 1; f = np.arange(n + 1); v = S / n; root = root.copy(); p = fk(R, root); up = (p[:, ix['B_L_Thigh'], 2] + p[:, ix['B_R_Thigh'], 2]) / 2; root[:, 2] += hip + bob * np.cos(4 * math.pi * (f - 6.9) / n) - up; flat = {k: S0[ix[k]] for k in NM if k.endswith(('Foot', 'Toe0'))}
    for S_, t0 in (('R', .6), ('L', .6 + n / 2)):
        i, j, a, b = (ix[f'B_{S_}_{x}'] for x in ('Thigh', 'Calf', 'Foot', 'Toe0')); t = (f - t0) % n; st = t < d; w = np.clip((t - d) / (n - d), 0, 1); y0, y1 = back - v * d / 2, back + v * d / 2; m = v * (n - d); h = lambda w: (2 * w ** 3 - 3 * w ** 2 + 1) * y1 + (w ** 3 - 2 * w ** 2 + w) * m + (-2 * w ** 3 + 3 * w ** 2) * y0 + (w ** 3 - w ** 2) * m * .35
        y = np.where(st, y0 + v * t, h(w)); pit = np.interp(t, [0, 1.2, 2.6, 4., d, d + 2., d + 4.6, n - 1., n], [-10, 0, 0, 14, 42, 58, 30, -4, -10]); toe = np.interp(t, [0, 1.2, 2.6, 4., d, d + 2., d + 4.6, n - 1., n], [-10, 0, 0, 2, 14, 45, 28, -4, -10]); want = np.where(st, 0, lift * np.sin(math.pi * w) ** 1.3)
        p = fk(R, root); x = gf(p[:-1, a, 0], 1.5, mode='wrap')[f % n]; o = Bp[b] - Bp[a]; q = np.radians(np.maximum(pit, 0)); ball = o[1] - (o[1] * np.cos(q) - o[2] * np.sin(q))      # while the heel rises the ball of the foot keeps the ground speed, not the ankle
        T = np.c_[x, y + ball + p[:, i, 1].mean(), np.full(n + 1, .11)]; R[:, a] = rv(np.c_[np.radians(pit), 0 * f, 0 * f]) @ flat[f'B_{S_}_Foot']; R[:, b] = rv(np.c_[np.radians(toe), 0 * f, 0 * f]) @ flat[f'B_{S_}_Toe0']; l1, l2 = np.linalg.norm(Bp[j] - Bp[i]), np.linalg.norm(Bp[a] - Bp[j]); so = sel('Shoe.' + S_)
        for r in range(6):
            p = fk(R, root); hipp, knee, ank = p[:, i], p[:, j], p[:, a]; e, c = ik(hipp, T, l1, l2, np.repeat([[0, -1., .15]], n + 1, 0), False); aim(R, i, un(knee - hipp), un(e - hipp)); aim(R, j, un(ank - knee), un(c - e)); z = skin(R, fk(R, root), so)[..., 2].min(1); T[:, 2] += want - z
        print('  run', S_, 'sole mm', (z * 1000).round().astype(int).tolist(), 'wanted', (want * 1000).round().astype(int).tolist(), 'short of reach mm', (np.linalg.norm(T - c, axis=1) * 1000).round().astype(int).tolist())
    return R, root
def sway(R, root, side=.033, up=.020, hip=1., low=.008, tilt=.34, mid=(8.5, 18.5)):
    """the walk's weight shift (user, 2026-12-23): the donor's trunk stands still sideways and only the head joint tilts, 11 degrees, a wobble on the neck. The pelvis moves `side` metres (whole travel) over the standing foot and
    rises `up` over it (`low` lower on the whole, so the knee stays bent), the hip of the swinging leg drops `hip` degrees; trunk and arms stay upright, the head keeps `tilt` of its tilt about zero. Ankles and feet stay where they are, the legs are solved again. mid: middle of the right and left foot's stand."""
    n = len(R) - 1; f = np.arange(n + 1); a = 2 * math.pi * (f - mid[1]) / n; R, root = R.copy(), root.copy(); p = fk(R, root); fw = np.array([0, 1., 0]); keep = {S_: [p[:, ix[f'B_{S_}_{k}']].copy() for k in ('Thigh', 'Calf', 'Foot')] for S_ in 'LR'}; sp = p[:, ix['B_Spine']].copy()
    root[:, 0] += side / 2 * np.cos(a); root[:, 2] += root[:-1, 2].mean() - low - root[:, 2] + up / 2 * np.cos(2 * a); R[:, 0] = rv(np.outer(-np.radians(hip) * np.cos(a), fw)) @ R[:, 0]
    h = ix['B_Head']; D_ = R[:, h] @ BR[h].T; t = np.arctan2(D_[:, 0, 2], D_[:, 2, 2]); R[:, h] = rv(np.outer(tilt * (t - t[:-1].mean()) - t, fw)) @ R[:, h]; p = fk(R, root)
    for S_ in 'LR':
        i, j, b = (ix[f'B_{S_}_{k}'] for k in ('Thigh', 'Calf', 'Foot')); h0, k0, a0 = keep[S_]; l1, l2 = np.linalg.norm(Bp[j] - Bp[i]), np.linalg.norm(Bp[b] - Bp[j]); e, c = ik(p[:, i], a0, l1, l2, k0 - (h0 + a0) / 2, False); q = fk(R, root); aim(R, i, un(q[:, j] - q[:, i]), un(e - q[:, i])); q = fk(R, root); aim(R, j, un(q[:, b] - q[:, j]), un(c - q[:, j]))
        print('  walk', S_, 'ankle off its old place, mm', np.round(np.linalg.norm(fk(R, root)[:, b] - a0, axis=1) * 1000, 1).tolist())
    return R, root
def loopclip(name, src, n, k_=1., drop=0., lift=1., tuck=0., **k):
    R, root = base(src, n, True, **{**OPT, **k})
    if k_ != 1 and name != 'Running': R, root = stretch(R, root, k_, drop, lift, tuck)
    c = root[:-1].mean(0); root[:, :2] -= c[:2] - Bp[0][:2]; root = ground(R, root, 'loop', 1.0)
    if name == 'Running':                                     # the donor's feet change speed while they stand
        R, root = steps(R, root, 1.40)
    if name == 'Walking': R, root = sway(R, root)
    put(name, R, root, True); return R, root
if ONLY == ['Standing']: R, root = loopclip('Standing', 'Standing', 68); np.savez(P / 'work/c_Standing.npz', R=CL['Standing|R'], p=CL['Standing|p'], s0=root[0]); sys.exit()
g_ = np.load(P / 'work/c_Standing.npz'); S0, s0 = g_['R'][0].copy(), g_['s0'].copy()
def blend(R, root, w):
    for j in range(NJ): R[:, j] = slerp(R[:, j], np.repeat(S0[j][None], len(R), 0), w)
    return R, root * (1 - w[:, None]) + s0 * w[:, None]
def once(name, src, n=None, a=.15, b=.25, **k):
    R, root = base(src, n, False, **{**OPT, **k}); t = np.arange(len(R)) / 30; T = t[-1]; w = np.maximum(1 - ss(0, a, t), ss(T - b, T, t)); R, root = blend(R, root, w); st = None
    if name == 'Hit': u = ss(5 / 30, 9 / 30, t) * (1 - ss(23 / 30, 28 / 30, t)); st = dict(R=(.24 * u, .035 * np.sin(math.pi * u)))
    return plant(R, root, S0, s0, st), root, t
def death():
    t = np.arange(42) / 30; R, root = base('Death', None, False, pelvis=.5 + .45 * ss(.3, .9, t), **OPT); n = len(R); w = 1 - ss(0, .15, t); R, root = blend(R, root, w); body = np.setdiff1d(np.arange(len(V)), sel('Skirt', 'Apron', 'Pocket', 'Scissors', 'Ringlets')); body = body[W[body][:, [ix[f'BowTail{a}_{b}'] for a in 'LR' for b in (0, 1)]].sum(1) < .01]; up = np.where(np.isin(part[body], [i for i, x in enumerate(PARTS) if x.split('.')[0] in ('Leg', 'Shoe')]), 1., 0); up = up[None] * (.028 * ss(.55, .85, t) + .03 * ss(.60, .85, t) * (1 - ss(1.05, 1.35, t)))[:, None]; z = (skin(R, fk(R, root), body)[..., 2] - up).min(1); root[:, 2] -= gf(z, .8, mode='nearest'); return R, root, t
def job(k):
    if k == 'Walking': loopclip(k, 'Walking', 21, 1.36, .022)
    elif k == 'Running': loopclip(k, 'Running', 15, 1.45, .02, .80)
    elif k == 'Death': R, root, t = death(); put(k, R, root, drop=1 + 3.5 * ss(.15, .4, t) * (1 - ss(.80, 1.1, t)) - .35 * ss(.95, 1.25, t))
    elif k == 'Attack': import attack; attack.build(S0, s0, blend)
    else: R, root, t = once(k, k); put(k, R, root)
    return {q: CL[q] for q in (k + '|R', k + '|p')}
import subprocess
if ONLY and ONLY[0] == '-one': o = job(ONLY[1]); np.savez(P / f'work/c_{ONLY[1]}.npz', R=o[ONLY[1] + '|R'], p=o[ONLY[1] + '|p']); sys.exit()
ALL = ['Standing', 'Walking', 'Running', 'Hit', 'Fidget', 'Fidget2', 'Fidget3', 'Talk', 'Death', 'Attack']; pr = [subprocess.Popen([sys.executable, __file__, '-one', k]) for k in (ONLY or ALL) if k != 'Standing']; assert not any(q.wait() for q in pr)
for k in ALL: g_ = np.load(P / f'work/c_{k}.npz'); CL[k + '|R'], CL[k + '|p'] = g_['R'], g_['p']
CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], 2, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], 2, 0)
np.savez_compressed(P / 'work/clips.npz', **CL); X = {}
for k in [x[:-2] for x in CL if x.endswith('|R')]:
    s = skin(CL[k + '|R'], CL[k + '|p']); q = [f'{k} n {len(s)} floor mm {s[..., 2].min() * 1000:.0f}']
    if k in ('Walking', 'Running'):
        o = []
        for e in 'LR': v = s[:, sel('Shoe.' + e)]; z = v[..., 2].min(1); i = v[..., 2].argmin(1); d = np.array([v[f + 1, i[f], 1] - v[f, i[f], 1] for f in range(len(v) - 1)]) * 30; m = (z[:-1] < .02) & (z[1:] < .02); o.append(np.median(d[m]) if m.any() else np.nan)
        q.append(f'sole speed {np.round(o, 2)} stride m {np.nanmean(o) * (len(s) - 1) / 30:.3f}')
    print(*q)
