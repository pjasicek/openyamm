"""Step 1i: the clips -> work/clips.npz (30 fps) and the numbers. clips.py [names]: only these (the others are read back); CLIP_OUT=name writes them to work/name.npz only."""
import sys, os
from stand import *
import cloth
only = [a for a in sys.argv[1:]]; W_ = lambda n_: not only or n_ in only; CL = {}; OUT = P / 'work/clips.npz'
def ends(R, root, t, a, b, out=True):
    """leaves the standing pose in a seconds and returns to it in b seconds"""
    w = 1 - ss(0, a, t); w = np.maximum(w, ss(t[-1] - b, t[-1], t)) if out else w
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], w)
    return R, root * (1 - w[:, None]) + r0s * w[:, None], w
def calm(R, names, k, to=None):
    for x in names: R[:, ix[x]] = mix(R[:, ix[x]], (R0s if to is None else to)[ix[x]], k)
    return R
def to_stand(R, root, both):
    """one-shots begin (and end) exactly in the first frame of Standing: what is missing there fades out over five frames"""
    d = np.load(P / 'work/c_Standing.npz'); S, sp = d['Standing|R'][0], d['Standing|p'][0, 0]; n = len(R); k = np.arange(n); lc = lambda A: np.stack([np.einsum('nji,njk->nik', A[:, r.par[i]], A[:, i]) if r.par[i] >= 0 else A[:, i] for i in range(len(NM))], 1); L, LS = lc(R), lc(S[None])[0]; root = root.copy()
    for f0, w in ((0, ss(5, 0, k)),) + (((n - 1, ss(n - 6, n - 1, k)),) if both else ()):
        root += np.outer(w, sp - root[f0])
        for i in range(len(NM)): dv = Ro.from_matrix(L[f0, i].T @ LS[i]).as_rotvec(); L[:, i] = L[:, i] @ Ro.from_rotvec(np.outer(w, dv)).as_matrix()
    R = R.copy()
    for i in range(len(NM)): R[:, i] = R[:, r.par[i]] @ L[:, i] if r.par[i] >= 0 else L[:, i]
    return R, root
def put(name, R, root, t, bolt=None, pull=None, loop=False, floor=False):
    if name in ('Attack', 'Hit', 'Fidget', 'Death'): R, root = to_stand(R, root, name != 'Death')
    if not os.environ.get('NOCLOTH'): R = cloth.dress(R, root, loop, floor=floor)
    R = follow(R); p = r.fk(R, root); CL[name + '|R'], CL[name + '|p'] = R, p; n_ = len(R); CL[name + '|bolt'] = np.ones(n_) if bolt is None else bolt; CL[name + '|pull'] = np.ones(n_) if pull is None else pull
    sp = {s: np.linalg.norm(np.diff(p[:, ix[f'B_{s}_Hand']], axis=0), axis=1) * 30 for s in 'LR'}; b = {s: bend_of(R, s) for s in 'LR'}
    dq = {s: np.degrees(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1, ix[f'B_{s}_Hand']], R[1:, ix[f'B_{s}_Hand']])).magnitude()).max() for s in 'LR'}; body = np.nonzero(~np.char.startswith(PT, 'X.'))[0]
    print(name, round(t[-1], 3), 's', n_, 'frames; peak hand speed', {s: (round(float(v.max()), 1), 'm/s at', round(float(v.argmax() + .5) / 30, 2)) for s, v in sp.items()}, 'hand turn deg/frame', {s: round(float(x)) for s, x in dq.items()}, 'wrist back/side/roll min max', {s: [(round(float(x.min())), round(float(x.max()))) for x in v] for s, v in b.items()}, 'lowest mm', round(1000 * float(r.skin(R, p, body)[..., 2].min())), flush=True)
def held(Q, p, k=1., elev=0., yaw=0., at=(0, 0, 0)):
    """the crossbow carried beside the shoulder: it goes with the chest, softly"""
    j = ix['B_Spine1']; D_ = Q[:, j] @ R0s[j].T; D_ = Ro.from_matrix(D_); D_ = Ro.from_rotvec(gaussian_filter1d(D_.as_rotvec(), 1.5, axis=0, mode='nearest') * [.45, .45, .7]).as_matrix(); c0 = r.fk(R0s[None], r0s[None])[0, j]; h = gaussian_filter1d(p[:, j], 1.6, axis=0, mode='nearest'); h = p[:, j] * [1, 1, 0] + np.where(np.arange(3) == 2, h, 0) if k else h
    return D_ @ bow(CARRY['elev'] + elev, CARRY['yaw'] + yaw, CARRY['roll'])[0], h + np.einsum('nij,j->ni', D_, CARRY['at'] + np.asarray(at) - c0)
def cyc(name, role, dur, trunk, arms, lean, legs=0., sm=0., bob=1., hold=None, swing=0.):
    """a gait from the donor: made cyclic, trunk calmer, hands from the forearm"""
    donor, clip = DC[role]; o = don(donor); g = np.linalg.norm(o.d[clip + '|p'][0] - o.d[clip + '|p'][-1], axis=1).max(); R, root, t = o.get(clip, dur=dur); print(name, 'loop gap of the donor mm', round(1000 * g)); N_ = len(t); e = np.linspace(0, 1, N_)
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
    if swing:                                                  # the donor hardly moves her arms: the free arm swings against the leg
        q = r.fk(R, root)[:, ix['B_L_Foot'], 1]; a_ = rx(-math.radians(swing) * (q - q.mean()) / np.abs(q - q.mean()).max())
        for j_ in kin('B_L_UpperArm'): R[:, j_] = a_ @ R[:, j_]
    ph = R[:, ix['B_L_Hand']].copy(); ph3 = smoothR(np.concatenate([ph[:-1]] * 2 + [ph]), 1.5); lag = lambda A, k: gaussian_filter1d(np.concatenate([A[:-1]] * 2 + [A]), k, axis=0)[N_ - 1:2 * N_ - 1]
    def solve_(Q):
        if len(Q) != 3 * N_ - 2: return Q
        p3 = r.fk(Q, np.concatenate([root[:-1]] * 2 + [root])); C, at = held(Q, p3, bob, **(hold or {})); Q = carry(Q, p3[:, 0], C, at, PL); dr = unit(np.array([.9, -.45, .15]) + .35 * -ph3[:, :, 2]); Q = hand(Q, 'L', dr, 4, 3); Q = fingers(Q, 'L', arms); return twists(Q)
    solve = tile(solve_); R = solve(R); R = guard(R, root, solve, np.zeros(N_), loop=True, sides='L'); z = low(R, root, SOLE); return R, root, t, z
def feet(R, root, t, name, drop=.012, reach=.03, lift=0.):
    """the planted foot on the floor, no foot through it; then the ground speed the planted feet ask for"""
    n = len(t); sd = {s: SOLE & np.char.endswith(PT, '.' + s) for s in 'LR'}; h = {s: low(R, root, sd[s]) for s in 'LR'}; m = np.minimum(h['L'], h['R']); air = np.median(np.sort(m)[: int(n * .75)]); root = root.copy(); root[:, 2] -= air + drop
    for it in range(4):
        p = r.fk(R, root); h = {s: low(R, root, sd[s]) for s in 'LR'}; worst = 0
        for s, q in (('L', 1), ('R', -1)):
            want = np.where(h[s] < .001, .001, np.where(h[s] < reach, .001 + (h[s] - .001) * ss(reach * .5, reach, h[s]), h[s])); dz = want - h[s]; worst = max(worst, np.abs(dz).max()); dz = gaussian_filter1d(np.r_[dz[:-1], dz[:-1], dz], .8 if it < 3 else .4)[n - 1:2 * n - 1]; dz[-1] = dz[0]; po = pole_of(R, root, s, 'leg'); A = p[:, ix[f'B_{s}_Foot']] + np.outer(dz, [0, 0, 1]); R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', A, po + np.array([0, -.02, 0]), .999)
    if lift:                                                   # the swinging foot clears the floor
        p = r.fk(R, root)
        for s in 'LR':
            y = p[:-1, ix[f'B_{s}_Foot'], 1]; g_ = np.gradient(np.r_[y[-3:], y, y[:3]])[3:-3]; sw = np.clip(-g_ / np.abs(g_).max(), 0, 1) ** .7; sw = gaussian_filter1d(np.r_[sw, sw, sw], 1.3)[n - 1:2 * n - 2]; dz = np.r_[sw, sw[:1]] * lift; po = pole_of(R, root, s, 'leg'); R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', p[:, ix[f'B_{s}_Foot']] + np.outer(dz, [0, 0, 1]), po + np.array([0, -.02, 0]), .999)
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

if W_('Standing'): put('Standing', ST['R'].copy(), ST['root'], ST['t'], loop=True)
RUNF = np.array([[12, 14], [26, 26], [28, 28], [30, 30], [32, 32.]])
if W_('Walk2'): R, root, t, z = cyc('Walk2', 'walk', 1.26667, .35, LCURL, .5, legs=.20, sm=.5); R, root = feet(R, root, t, 'Walk2', reach=.014, lift=.034); put('Walk2', R, root, t, loop=True)
if W_('Walking'): R, root, t, z = cyc('Walking', 'run', .8, .35, RUNF, .5, legs=.59, sm=.7, hold=dict(at=(-.012, -.008, .01)), swing=20); R, root = feet(R, root, t, 'Walking'); put('Walking', R, root, t, loop=True)
if W_('Jog2'): R, root, t, z = cyc('Jog2', 'jog', .7667, .45, RUNF, .45, legs=.33, sm=.9, hold=dict(at=(-.02, -.02, .012), elev=5, yaw=5)); R, root = feet(R, root, t, 'Jog2'); put('Jog2', R, root, t, loop=True)
if W_('Sprint'): R, root, t, z = cyc('Sprint', 'sprint', .6667, .3, RUNF, .35, legs=.12, sm=.6, hold=dict(at=(-.016, -.016, .004), elev=-5)); R, root = feet(R, root, t, 'Sprint'); put('Sprint', R, root, t, loop=True)
exec((P / 'scripts/shots.py').read_text())
if 'CLIP_OUT' in os.environ: np.savez(P / f"work/{os.environ['CLIP_OUT']}.npz", **CL)
else: old = np.load(OUT) if OUT.exists() else None; CL = {**({k: old[k] for k in old.files if k not in CL} if old else {}), **CL}; np.savez(OUT, **CL)
print('CLIPS', sorted({k.split('|')[0] for k in CL}))
