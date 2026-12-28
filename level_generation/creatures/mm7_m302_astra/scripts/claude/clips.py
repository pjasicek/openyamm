"""All clips of the Claude round. clips.py <out.glb> [clip ...]. Legs and trunk of the gaits, Fidget, Hit and Death come from the Codex round where they were good; attack, arms in the stand, beard and cap are new."""
from motion import *
from ren import geom, CLUB
from write import write
J = json.loads((W / 'donors.json').read_text()); SHAPE = np.load(W / 'shape.npz', allow_pickle=True); SV, STG = SHAPE['v'].astype(float), SHAPE['tags'].astype(str); SN = RIG.names; SJ = np.zeros((len(SV), 4), int); SW = np.zeros((len(SV), 4)); CV = geom(G('', CLUB))[0] * 1000
for i, d in enumerate(SHAPE['w']):
    for t, (k, x) in enumerate(d.items()): SJ[i, t] = SN.index(k); SW[i, t] = x
BP = np.array([RIG.bind[k] for k in SN]); FPS = dict(Walking=48, Jog=48); LEN = dict(Standing=1.8, Walking=.875, Jog=.68, Attack=1.5, Fidget=2.5, Hit=.625, Death=1.2, Dead=1.); times = lambda c: np.linspace(0, LEN[c], round(LEN[c] * FPS.get(c, 30)) + 1)
def skinned(c, i, sel=None):
    k = np.arange(len(SV)) if sel is None else np.flatnonzero(sel); R = np.array([c.R[n][i] for n in SN]); p = np.array([c.p[n][i] for n in SN]); x = np.einsum('vkab,vkb->vka', R[SJ[k]], SV[k][:, None] - BP[SJ[k]]) + p[SJ[k]]; return (x * SW[k][..., None]).sum(1)
def club(c, i): return CV @ c.R['Sword'][i].T + c.p['Sword'][i]
BODY = ['B_Pelvis', 'B_Spine', 'B_Spine2', 'B_Neck', 'B_Head'] + [f'B_{S}_{k}' for S in 'RL' for k in ('Thigh', 'Calf', 'Foot', 'Toe0')]
def frame_dir(u, f): u, f = np.atleast_2d(u), np.atleast_2d(f); u, f = np.broadcast_arrays(u, f); return frame(-unit(u), unit(f))
SHRUG = 7.
def stand_arms(c, o):                                          # upper arms well out, forearms hanging, as the sprite stands
    for S, s in (('R', -1), ('L', 1)):
        u = np.array([[s * .35, -.78, -.40]]); f = np.array([[s * .27, -.94, .19]]) if S == 'R' else np.array([[s * .24, -.94, .23]]); Rc = c.R['B_Spine2'] @ T_(c.R['B_Spine2'][:1]); cl = c.R['B_Spine2'] @ rz(s * SHRUG); Ru = Rc @ frame_dir(u, f); Rf = Rc @ frame_dir(f, [0, .3, 1.]); Rh = o.R[f'B_{S}_Hand']; arm(c, S, Ru, Rf, Rh if S == 'R' else Rc @ frame_dir(f, [-.35, 0, 1.]), clav=cl)
aim = lambda el, az: np.array([np.cos(np.radians(el)) * np.sin(np.radians(az)), np.sin(np.radians(el)), np.cos(np.radians(el)) * np.cos(np.radians(az))])
CARRY = np.tile(minrot(aim(-22, 40), aim(-27, 31)), (1, 1, 1))     # the club hangs as on the sprite (native 0 and -90): steeper, and clear of the right thigh
def take(name):                                                 # body and legs of an old clip
    o, t = old(name); c = Clip(len(t)); o.R['B_R_Hand'] = mixR(np.eye(3)[None], np.repeat(CARRY, len(t), 0), (1 - ss(0, 10, t * 30)) if name in ('Death', 'Dead') else np.ones(len(t))) @ o.R['B_R_Hand']
    for k in BODY: c.R[k], c.p[k] = o.R[k], o.p[k]
    for S in 'RL': c.put(f'B_{S}_Toe0', o.R[f'B_{S}_Toe0'])
    return c, o, t
def stand():
    c, o, t = take('Standing'); stand_arms(c, o); return c, o, t
ST, STO, _ = stand(); S0 = {k: (ST.R[k][0], ST.p[k][0]) for k in ST.R}; O0 = {k: STO.R[k][0] for k in STO.R}
def carry(c, o, gain=1.):
    """arms of an old clip on the new arm pose: the old movement about the old stand, applied to the new stand"""
    for S, s in (('R', -1), ('L', 1)):
        b = f'B_{S}_'; g = lambda k: mixR(o.R[b + k], o.R[b + k] @ O0[b + k].T @ S0[b + k][0], gain); cl = c.R['B_Spine2'] @ rz(s * SHRUG); Rf = g('Forearm'); arm(c, S, g('UpperArm'), Rf, o.R[b + 'Hand'] if S == 'R' else g('Hand'), clav=cl)
# ------------------------------------------------------------------ beard and cap: hanging chains
TIP = {'R': np.array([-14., 690, 168]), 'L': np.array([14., 690, 168])}; CAPT = np.array([0, 1092., -166])
def frames(c, k, u): i = np.clip(int(u), 0, c.n - 2); w = u - i; return None
class Track:                                                    # smooth access to a joint's motion between frames
    def __init__(s, c, k, t, loop): s.R = Slerp(t, Ro.from_matrix(c.R[k])); s.p = c.p[k]; s.t = t; s.b = RIG.bind[k]; s.loop = loop
    def __call__(s, x): x = x % s.t[-1] if s.loop else min(max(x, 0), s.t[-1]); return s.R(x).as_matrix(), np.array([np.interp(x, s.t, s.p[:, a]) for a in range(3)]), s.b
to = lambda T, b: T[0] @ (b - T[2]) + T[1]; back = lambda T, q: T[0].T @ (q - T[1]) + T[2]
cos_, sin_ = np.cos, np.sin
def hang(c, t, loop=False, grav=1., stiff=1., kick=None, floor=None, home=True, drag=3.2, zoff=0., press=.45, spread=0., bows=(20, 26, 32, 38)):                       # press: share of gravity that holds the beard on the chest; zoff: how far it sinks into cloth and fleece; both and spread may be functions of time
    zoff_, press_, spread_ = (q if callable(q) else (lambda x, q=q: q) for q in (zoff, press, spread))
    H, C_, P_ = (Track(c, k, t, loop) for k in ('B_Head', 'B_Spine2', 'B_Spine')); B = {S: np.array([RIG.bind[f'Lock{S}{i}'] for i in range(4)] + [TIP[S]]) for S in 'RL'}; ln = {S: np.linalg.norm(np.diff(B[S], axis=0), axis=1) for S in 'RL'}; wid = np.linalg.norm(B['L'] - B['R'], axis=1); KB = np.array([RIG.bind[f'Cap{i}'] for i in (1, 2, 3)] + [CAPT]); kl = np.linalg.norm(np.diff(KB, axis=0), axis=1); fr = np.array([0, 1.5, 1.1, .85, .7]) * stiff; om = (2 * pi * fr) ** 2; ck = np.array([0, 4.2, 3.4, 2.8]); ko = (2 * pi * ck) ** 2; dt = 1 / 240
    lm = bows if callable(bows) else (lambda x: bows); RB_ = {S: unit(np.diff(B[S], axis=0)) for S in 'RL'}; BB = {S: [np.eye(3)] + [minrot(RB_[S][i - 1], RB_[S][i]) for i in range(1, 4)] for S in 'RL'}
    def soft(S, q, h, ch, a):                                   # each joint turns at most a[i] degrees from the line of the one above: a bow, never a kink at the jaw
        d0 = unit(h[0] @ RB_[S][0] * .6 + ch[0] @ RB_[S][0] * .4)
        for i in range(4):
            e = q[i + 1] - q[i]; L = np.linalg.norm(e); e = e / L; co = float(np.clip(d0 @ e, -1, 1)); an = np.arccos(co); m_ = np.radians(a[i])
            if an > m_: p_ = unit(e - co * d0); e = d0 * cos_(m_) + p_ * sin_(m_); q[i + 1] = q[i] + e * L
            if i < 3: d0 = unit(minrot(RB_[S][i], e) @ RB_[S][i + 1])
    ZB = lambda y: np.interp(y, B['R'][::-1, 1], B['R'][::-1, 2]); pre = 2 * t[-1] if loop else 1.6; n = round((pre + t[-1]) / dt); T = np.arange(n + 1) * dt - pre
    h, ch, sp = H(T[0]), C_(T[0]), P_(T[0]); q = {S: np.array([to(ch, b) for b in B[S]]) for S in 'RL'}; q1 = {S: x.copy() for S, x in q.items()}; k_ = np.array([to(h, b) for b in KB]); k1 = k_.copy(); rec = []
    for x in T:
        if not loop and x < 0: x0 = 0.
        else: x0 = x
        h, ch, sp = H(x0), C_(x0), P_(x0); G_ = np.array([0, -9810., 0]) * grav; add = kick(x0) if kick else 0; zo = zoff_(x0); pr = press_(x0) * 9810; lj = lm(x0); wd = wid * (1 + spread_(x0) * np.array([0, .3, .7, 1, 1.6]))
        for S in 'RL':
            rest = np.array([to(ch if i < 3 else sp, b) for i, b in enumerate(B[S])]); G_ = np.array([0, -9810., 0]) * grav - pr * np.array([(ch if i < 3 else sp)[0][:, 2] * min(1, .4 * i) for i in range(5)]); v = (q[S] - q1[S]) * np.exp(-(drag if x >= 0 or loop else 14) * dt); q1[S] = q[S].copy(); q[S] = q[S] + v + (G_ + om[:, None] * (rest - q[S]) + add) * dt * dt
        v = (k_ - k1) * np.exp(-6 * dt); k1 = k_.copy(); kr = np.array([to(h, b) for b in KB]); k_ = k_ + v + (np.array([0, -9810., 0]) * .35 + ko[:, None] * (kr - k_) + ko[:, None] * [[0, 0, 0]] * 1.) * dt * dt
        for _ in range(7):
            for S in 'RL':
                q[S][0] = to(h, B[S][0]); soft(S, q[S], h, ch, lj)
                for i in range(4):
                    e = q[S][i + 1] - q[S][i]; L = np.linalg.norm(e); w = 1. if i == 0 else .55; d = e * (1 - ln[S][i] / L); q[S][i + 1] -= d * w
                    if i: q[S][i] += d * (1 - w)
                for i in range(1, 5):
                    F_ = ch if i < 3 else sp; m = back(F_, q[S][i]); lim = ZB(np.clip(m[1], 690, 1052)) - .0016 * max(0, abs(m[0]) - 40) ** 2 - 2 + zo * min(1, .7 * i)
                    if m[2] < lim and 600 < m[1] < 1120: m[2] = lim; m0 = q[S][i].copy(); q[S][i] = to(F_, m); q1[S][i] += (q[S][i] - m0) * .8
                    if floor is not None and q[S][i][1] < floor: q[S][i][1] = floor
            for i in range(1, 5): e = q['L'][i] - q['R'][i]; L = np.linalg.norm(e) + 1e-6; d = e * (1 - wd[i] / L) * .5 * .7; q['L'][i] -= d; q['R'][i] += d
            k_[0] = to(h, KB[0])
            for i in range(3): e = k_[i + 1] - k_[i]; k_[i + 1] = k_[i] + e * kl[i] / np.linalg.norm(e)
            for i in range(1, 4):
                m = back(h, k_[i]); m[2] = min(m[2], KB[i][2] + 14); m[1] = min(m[1], KB[i][1] + 90); k_[i] = to(h, m)
                if floor is not None and k_[i][1] < 55: k_[i][1] = 55
        rec.append((q['R'].copy(), q['L'].copy(), k_.copy()))
    TT = T; pick = [np.stack([np.stack([np.interp(t, TT, np.array([r[a][i][b] for r in rec])) for b in range(3)], 1) for i in range(rec[0][a].shape[0])], 1) for a in range(3)]
    if home or loop:                                            # start (and end) on the hanging state of the first pose
        for a in range(3):
            if loop: e = pick[a][-1] - pick[a][0]; pick[a] = pick[a] - e[None] * (t / t[-1])[:, None, None]
            else: w = ss(.80, 1, t / t[-1])[:, None, None]; loc = pick[a][0]; pick[a] = pick[a] * (1 - w) + loc[None] * w
    M = c.R['B_Spine2'] ; Hd = c.R['B_Head']
    for S, a in (('R', 0), ('L', 1)):
        for i in range(4): k = f'Lock{S}{i}'; base = mixR(Hd, M, [.3, .6, .85, 1][i]); bv = B[S][i + 1] - B[S][i]; d = pick[a][:, i + 1] - pick[a][:, i]; c.R[k] = minrot(apply(base, bv), d) @ base; c.p[k] = pick[a][:, i]
    for i in range(3): k = f'Cap{i + 1}'; bv = KB[i + 1] - KB[i]; d = pick[2][:, i + 1] - pick[2][:, i]; c.R[k] = minrot(apply(Hd, bv), d) @ Hd; c.p[k] = pick[2][:, i]
    return c
pi = np.pi
# ------------------------------------------------------------------ attack
def powR(R, g): r = Ro.from_matrix(R).as_rotvec(); return Ro.from_rotvec(r * np.broadcast_to(np.asarray(g, float), len(r))[:, None]).as_matrix()
def attack(donor='mace2', warp=((0, 0), (.44, .262), (.533, .30), (.60, .333), (.667, .352), (.733, .366), (.80, .385), (.90, .45), (1.0, .56), (1.5, .833)), lean=.62, drop=.62, headk=.75, own=True):
    d = Donor(*J[donor]); t = times('Attack'); n = len(t); tq = PchipInterpolator(*np.array(warp).T)(t); c = Clip(n); z = np.zeros(1); m = ss(0, .22, t) * (1 - ss(1.12, 1.5, t)); lead = .036 * ss(.36, .48, t) * (1 - ss(.75, .95, t)); tb = PchipInterpolator(*np.array(warp).T)(t + lead); tch = PchipInterpolator(*np.array(warp).T)(t + lead * .3); rel = lambda k: d.q(k, tch if k in ('B_Spine2', 'B_Head', 'B_Neck') else tb) @ T_(d.q(k, z))
    dh = d.K * (d.pos('B_Pelvis', tb) - d.pos('B_Pelvis', z)); hip = S0['B_Pelvis'][1] + dh * [1, drop, 1] + np.outer(keys(t * 30, (0, 0), (10, 0), (17, 74), (20, 112), (24, 108), (28, 96), (32, 68), (36, 34), (41, 0), (45, 0)) if own else 0 * t, Z) + (np.outer(keys(t * 30, (0, 0), (21, 0), (27, -20), (33, -9), (39, 0), (45, 0)), Y) if own else 0); se = keys(t * 30, (0, 1), (15, 1), (20, 1.16), (27, 1.13), (32, .86), (37, .45), (42, .1), (45, 0)) if own else np.ones(n); g = lambda k, e: powR(rel(k), e * se) @ S0[k][0]; Rc = g('B_Spine2', lean); hd = mixR(g('B_Head', lean), np.tile(S0['B_Head'][0], (n, 1, 1)), headk * np.ones(n)); c.trunk(hip, g('B_Pelvis', .8), mixR(g('B_Pelvis', .8), Rc, .5), Rc, mixR(Rc, hd, .5), hd)
    out = ry(44 * ss(1, 6, t * 30) * (1 - ss(8, 21, t * 30)))
    for S, s in (('R', -1), ('L', 1)):
        b = f'B_{S}_'; f = S0[b + 'Foot'][1] + d.K * (d.pos(b + 'Foot', tq) - d.pos(b + 'Foot', z)); Rf = rel(b + 'Foot') @ S0[b + 'Foot'][0]; kd = d.pos(b + 'Calf', tq) - .5 * (d.pos(b + 'Thigh', tq) + d.pos(b + 'Foot', tq)); leg(c, S, f, Rf, unit(kd) + .5 * Rf[:, :, 2])
        a = {k: mixR(np.tile(S0[b + k][0], (n, 1, 1)), (out if S == 'L' and own else np.eye(3)) @ d.q(b + k, tq), m if S == 'R' or not own else ss(0, .22, t) * (1 - ss(.74, 1.36, t))) for k in ('UpperArm', 'Forearm', 'Hand')}; arm(c, S, a['UpperArm'], a['Forearm'], a['Hand'], clav=Rc @ rz(s * SHRUG))
    if own:
        for _ in range(5):                                      # the rear foot stays on the ground: where the leg is too short, the body holds back
            ex = feet(c, t); s = gaussian_filter1d(maximum_filter1d(np.maximum(ex + 1.5, 0), 3), 1., mode='nearest') * 1.15
            if ex.max() < 0: break
            for k in c.p: c.p[k] = c.p[k] - np.outer(s, .8 * Z + .55 * Y)
        strike(c, t)
    return c, t
# the club arm: key (30 per second), hand x y z, club: angle over the top (180 = straight back, 90 = up, 0 = level at the victim), bearing towards his left.
# Up beside the shoulder, laid back behind the head, over the top, at the victim on key 20, on and down to his left. The club never comes nearer than 45 degrees to the forearm's line (a wrist cannot do that).
BLOW = ((0, -334, 581, 47, -27, 31), (2, -362, 622, 95, -9, 26), (4, -396, 726, 140, 24, 16), (6, -412, 862, 95, 62, 0), (8, -404, 980, -20, 105, -16), (10, -362, 1050, -170, 146, -32), (12, -306, 1112, -300, 184, -44), (13.5, -302, 1180, -240, 207, -32), (15, -355, 1214, -100, 219, -12), (16, -385, 1232, 50, 217, -10), (17, -385, 1210, 232, 193, -9), (18, -335, 1135, 425, 146, -5),
        (19, -268, 990, 632, 91, 0), (20, -218, 806, 742, 31, 4), (21, -194, 676, 730, 2, 13), (22, -182, 598, 650, -14, 25), (23, -172, 556, 565, -18, 38), (24, -170, 530, 535, -17, 47), (27, -177, 502, 498, -25, 57), (30, -192, 494, 446, -29, 55), (34, -243, 512, 338, -26, 45), (38, -302, 547, 208, -24, 36), (42, -328, 574, 95, -24, 33), (45, -334, 581, 47, -27, 31))
HEEL = ((0, 0), (10, 0), (13, 18), (16, 44), (20, 62), (24, 62), (30, 52), (35, 34), (41, 0), (45, 0)); STEP = ((0, 0, 0, 0), (9.5, 0, 0, 0), (12.5, 62, 52, -10), (15.5, 138, 22, -14), (17, 150, 0, 0), (33, 150, 0, 0), (36, 92, 38, 6), (39, 20, 24, 4), (41, 0, 0, 0), (45, 0, 0, 0))
def feet(c, t):
    """rear foot rolls over its ball (the toe cap stays flat on the ground), front foot steps in; knees from the donor's"""
    k = t * 30; h = keys(k, *HEEL); st = keys(k, *STEP); ex = []
    for S in 'RL':
        b = f'B_{S}_'; F0, p0 = S0[b + 'Foot']; pole = unit(c.p[b + 'Calf'] - .5 * (c.p[b + 'Thigh'] + c.p[b + 'Foot'])) * .5 + F0[:, 2] * .8; yaw = np.arctan2(F0[0, 2], F0[2, 2]); flat = ry(np.degrees(yaw))[0]
        if S == 'R': toe0 = p0 + F0 @ RIG.off(b + 'Toe0'); Rf = flat @ rx(h) @ flat.T @ F0; foot = toe0 - apply(Rf, RIG.off(b + 'Toe0')[None]); toe = np.tile(flat, (c.n, 1, 1)); toe = mixR(Rf, toe, ss(0, 6, h))
        else: Rf = flat @ rx(st[:, 2]) @ flat.T @ F0; foot = p0 + st[:, :1] * Z + st[:, 1:2] * Y; toe = Rf
        ex.append(leg(c, S, foot, Rf, pole, toe))
    print('  leg reach left over, mm', [round(float(-e.max()), 1) for e in ex], 'at key', int(ex[0].argmax())); return ex[0]
def club_hand(el, az, tow):                                     # hand rotation with the club along (el, az); the wrist stays in line with the forearm (tow = towards the elbow)
    e, a = np.radians(el), np.radians(az); z = np.stack([np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)], -1); y = unit(tow - (tow * z).sum(-1, keepdims=True) * z); return np.stack([np.cross(y, z), y, z], -1)
def swivel(c, sh, hand, pole, q, w, step=4.):
    """elbow side for every key: the wrist stays within 40 degrees where it can, the elbow stays out of the trunk and near the given side, and turns slowly (shortest path over all keys)"""
    n = c.n; u = unit(hand - sh); e0 = unit(pole - (pole * u).sum(1, keepdims=True) * u); f0 = np.cross(u, e0); ph = np.arange(-64, 41, step); a = np.radians(ph); E = np.zeros((n, len(ph)))
    PO = e0[:, None] * np.cos(a)[None, :, None] + f0[:, None] * np.sin(a)[None, :, None]
    for j in range(len(ph)):
        e, _ = ik(sh, hand, L1, L2, PO[:, j]); f = unit(hand - e); Rh = club_hand(q[:, 3], q[:, 4], -f); wr = np.degrees(np.arccos(np.clip(-(Rh[:, :, 1] * f).sum(1), -1, 1))); m = apply(T_(c.R['B_Spine2']), e - c.p['B_Spine2']); inside = np.maximum(0, 215 + m[:, 0]) * (m[:, 2] < 150); E[:, j] = w * np.maximum(0, wr - 36) ** 2 / 120 + inside ** 2 / 400 + (ph[j] / 60) ** 2 + max(0, ph[j]) ** 2 / 25            # the elbow stays outside, over the hand, never folds in under it
    J_ = ((ph[:, None] - ph[None]) / 20) ** 2; best = E[0].copy(); tr = []
    for i in range(1, n): m = best[None] + J_; k = m.argmin(1); tr.append(k); best = m[np.arange(len(ph)), k] + E[i]
    k = [int(best.argmin())]
    for r in tr[::-1]: k.append(int(r[k[-1]]))
    x = gaussian_filter1d(ph[k[::-1]], 1., mode='nearest') * ss(0, 4, np.arange(n)) * (1 - ss(n - 7, n - 1, np.arange(n))); print('  elbow swivel', x.round().astype(int).tolist()); r = np.radians(x)[:, None]; return e0 * np.cos(r) + f0 * np.sin(r)
REACH = (L1 + L2) / 406                                          # the hand's way of the accepted blow, drawn in towards the shoulder by the shorter arm
def strike(c, t, blow=BLOW, S='R', grip=np.array([44.7, -82.6, 14.])):
    b = f'B_{S}_'; k = t * 30; h0 = S0[b + 'Hand'][1]; blow = [(r[0], *h0, *r[4:]) if r[0] in (0, 45) else (r[0], *(np.array(r[1:4]) + (h0 - [-334, 581, 47]) * (.6 if r[0] in (2, 42) else 0)), *r[4:]) for r in blow]; sk = c.p[b + 'UpperArm'][[int(round(r[0])) for r in blow]]; blow = [r if r[0] in (0, 45) else (r[0], *(s_ + (np.array(r[1:4]) - s_) * REACH), *r[4:]) for r, s_ in zip(blow, sk)]; q = keys(k, *blow); w = ss(0, 3, k) * (1 - ss(39, 45, k)); wp = ss(14, 17, k) * (1 - ss(28, 36, k)); sh = c.p[b + 'UpperArm']; el = c.p[b + 'Forearm']; ha = c.p[b + 'Hand']; hand = ha + (q[:, :3] - ha) * w[:, None]; pole = unit(el - .5 * (sh + ha)) * (1 - wp[:, None]) + wp[:, None] * unit(np.array([-.75, -.62, -.1])); pole = swivel(c, sh, hand, pole, q, w); e, _ = ik(sh, hand, L1, L2, pole); Rh0 = c.R[b + 'Hand']; Rh = mixR(Rh0, club_hand(q[:, 3], q[:, 4], e - hand), w); hand2 = e + unit(hand - e) * L2; Ru0, Rf0 = c.R[b + 'UpperArm'], c.R[b + 'Forearm']; du, df = e - sh, hand2 - e; Ru = minrot(-Ru0[:, :, 1], du) @ Ru0; Rf = minrot(-Rf0[:, :, 1], df) @ Rf0
    if HINGE: a = np.unwrap(twist_about(frame_dir(du, df), Ru)); g = np.sin(np.arccos(np.clip((unit(du) * unit(df)).sum(1), -1, 1))); a = gaussian_filter1d(a * g, 1.5) / gaussian_filter1d(g, 1.5); Ru = Ru @ rot_y(a * w)        # the upper arm's roll follows the elbow's hinge, weighted by the bend
    arm(c, S, Ru, Rf, Rh, clav=c.R[b + 'Clavicle'])
HINGE = not os.environ.get('NOHINGE')
HITC = ((0, -27, 31), (3, 14, 22), (7, 64, -24), (10, 58, -22), (14, 8, 14), (17, -18, 36), (18.75, -27, 31))
def blade(c, t, ks, S='R'):                                    # only turns the hand: club elevation and bearing by keys
    q = keys(t * 30, *ks); b = f'B_{S}_'; arm(c, S, c.R[b + 'UpperArm'], c.R[b + 'Forearm'], club_hand(q[:, 0], q[:, 1], c.p[b + 'Forearm'] - c.p[b + 'Hand']), clav=c.R[b + 'Clavicle'])
def less_kick(c, t):
    """Hit: the front leg comes up two thirds as far as in the Codex round and is down again after .3 s, as on the sprite (third of six frames)"""
    b = 'B_L_'; k = t * 30; o = PchipInterpolator([0, 4.5, 6.8, 9.6, 14, 18.75], [0, 6, 10.2, 16.2, 18, 18.75])(np.clip(k, 0, 18.75)) / 30; o = np.clip(o, 0, t[-1]); f = c.p[b + 'Foot']; kd = c.p[b + 'Calf'] - .5 * (c.p[b + 'Thigh'] + c.p[b + 'Foot']); w = lambda x: np.stack([np.interp(o, t, x[:, a]) for a in range(3)], 1); g = keys(k, (0, .64), (7, .62), (10, .25), (12.5, 0), (18.75, 0)); fo = f[0] + (w(f) - f[0]) * g[:, None]; R = {n: mixR(np.tile(c.R[b + n][0], (c.n, 1, 1)), Slerp(t, Ro.from_matrix(c.R[b + n]))(o).as_matrix(), g) for n in ('Foot', 'Toe0')}; ex = leg(c, 'L', fo, R['Foot'], w(kd) + 20 * Z, R['Toe0']); print('  hit: left foot lifted', round(float((fo[:, 1] - f[0, 1]).max())), 'mm, was', round(float((f[:, 1] - f[0, 1]).max())), '; down again at', round(float(t[np.flatnonzero(fo[:, 1] - f[0, 1] > 12).max()]), 2), 's; reach left', round(float(-ex.max())))
def heel_up(c, t, a=24.):
    """Hit: the heel of the standing foot lifts as the knee sinks over it, the ball stays"""
    b = 'B_R_'; k = t * 30; h = a * ss(0, 5, k) * (1 - ss(9, 17.5, k)); F = c.R[b + 'Foot'].copy(); T0 = c.R[b + 'Toe0'].copy(); toe = c.p[b + 'Toe0'].copy(); ax = F[:, :, 0]; R = Ro.from_rotvec(ax * np.radians(h)[:, None]).as_matrix() @ F; kd = c.p[b + 'Calf'] - .5 * (c.p[b + 'Thigh'] + c.p[b + 'Foot']); leg(c, 'R', toe - apply(R, RIG.off(b + 'Toe0')), R, kd, T0)
def lay_feet(c, t, curl):
    """corpse: the bent left leg stands on its whole sole, the stretched right one lies on its heel"""
    w = ss(.82, 1.04, t)
    for S in 'LR':
        b = f'B_{S}_'; pole = unit(c.p[b + 'Calf'] - .5 * (c.p[b + 'Thigh'] + c.p[b + 'Foot'])) + [0, .15, 0]; F = c.R[b + 'Foot'].copy()
        if S == 'L': yaw = np.degrees(np.arctan2(F[-1][0, 2], F[-1][2, 2])); goal = np.tile(ry(yaw)[0], (c.n, 1, 1)); F = mixR(F, goal, w); tgt = c.p[b + 'Foot'].copy(); tgt[:, 1] += w * (76.5 - tgt[-1, 1])
        else: tgt = c.p[b + 'Foot'].copy()
        toe = F if S == 'L' else c.R[b + 'Toe0']; ex = leg(c, S, tgt, F, pole, toe)
        for _ in range(4):
            finish(c, curl); lo = np.array([skinned(c, i, (SID == S) & np.isin(BAS, ['boot', 'sole']))[:, 1].min() for i in range(c.n)]); d = np.where(t > .1, np.maximum(.4 - lo, 0), 0) - w * np.maximum(lo - .4, 0) * (t > .95); d = gaussian_filter1d(d, .7, mode='nearest') if _ < 2 else d; tgt = c.p[b + 'Foot'] + np.outer(d, Y); ex = leg(c, S, tgt, F, pole, toe)
        print('  corpse', S, 'boot lowest', round(float(lo[-1]), 1), 'mm; leg reach left', round(float(-ex[-1])))
def reach(c, S, hand, Rh=None, pole=None, w=1.):               # moves a hand to a place, elbow by two-bone solution from its present side
    b = f'B_{S}_'; w = np.broadcast_to(np.asarray(w, float), c.n)[:, None]; sh, el, ha = (c.p[b + k] for k in ('UpperArm', 'Forearm', 'Hand')); pl = unit(el - .5 * (sh + ha)); pl = pl if pole is None else unit(pl * (1 - w) + np.asarray(pole, float) * w); T_h = ha + (hand - ha) * w; e, _ = ik(sh, T_h, L1, L2, pl); h2 = e + unit(T_h - e) * L2; Ru0, Rf0, R0 = c.R[b + 'UpperArm'], c.R[b + 'Forearm'], c.R[b + 'Hand']; Ru = minrot(-Ru0[:, :, 1], e - sh) @ Ru0; Rf = minrot(-Rf0[:, :, 1], h2 - e) @ Rf0; arm(c, S, Ru, Rf, R0 if Rh is None else mixR(R0, Rh, w[:, 0]), clav=c.R[b + 'Clavicle'])
from scipy.ndimage import maximum_filter1d
base = lambda k: k[1:] if k[0] in 'RL' and k[1:2].islower() else k
BAS = np.array([base(k) for k in STG]); SID = np.array([k[0] if base(k) != k else '' for k in STG]); HANDP = np.isin(BAS, ['palm', 'brace'])
def rest_on_floor(c, t, curl, hold):
    """fall: nothing under the floor. First the body as a whole, then each arm by its hand, then the club about the fist"""
    finish(c, curl); low = np.array([skinned(c, i, ~(np.isin(BAS, ['palm', 'brace', 'sleeve', 'boot', 'sole', 'cuff', 'leg', 'laces', 'beard', 'lock', 'tache'])))[:, 1].min() for i in range(c.n)]); up = gaussian_filter1d(maximum_filter1d(np.maximum(.6 - low, 0), 5), 1.2, mode='nearest') * ss(.3, .5, t)
    for k in c.p:
        if not k.startswith(('B_R_Foot', 'B_L_Foot', 'B_R_Toe', 'B_L_Toe', 'B_R_Calf', 'B_L_Calf')): c.p[k] = c.p[k] + np.outer(up, Y)
    for S in 'RL':
        for _ in range(3):
            finish(c, curl); lo = np.array([skinned(c, i, (SID == S) & np.isin(BAS, ['palm', 'brace', 'sleeve']))[:, 1].min() for i in range(c.n)]); d = gaussian_filter1d(maximum_filter1d(np.maximum(1. - lo, 0), 3), .8, mode='nearest')
            if d.max() < .05: break
            reach(c, S, c.p[f'B_{S}_Hand'] + np.outer(d, Y))
    hold(c); finish(c, curl)
def stroke(c, t):
    """Fidget: the free hand takes the beard under the chin and draws it down"""
    k = t * 30; q = keys(k, (0, 150, 640), (9, 175, 800), (17, 100, 872), (22, 92, 876), (47, 86, 745), (55, 158, 700), (62, 252, 662), (68, 272, 634), (75, 262, 600)); hair = np.isin(BAS, ['beard', 'lock', 'tache']); zf = np.zeros(c.n)
    for i in range(c.n): v = skinned(c, i, hair); m = (abs(v[:, 1] - q[i, 1]) < 45) & (abs(v[:, 0]) < 60); zf[i] = v[m, 2].max() if m.any() else np.nan
    zf = np.interp(k, k[~np.isnan(zf)], zf[~np.isnan(zf)]); zf = gaussian_filter1d(zf, 2, mode='nearest'); off = keys(k, (0, 66), (8, 84), (13, 76), (18, 42), (37, 43), (46, 56), (52, 70), (60, 90), (75, 60))[:]; f = unit(np.c_[-.94 + 0 * k, keys(k, (0, .3), (24, .3), (47, -.08), (75, -.1)), -.12 + 0 * k]); x = unit(np.array([.05, .15, 1.])); y = -f; x = unit(x - (y @ x)[:, None] * y); Rh = np.stack([x, y, np.cross(x, y)], -1); w = ss(3, 16, k) * (1 - ss(51, 73, k)); reach(c, 'L', np.c_[q[:, 0], q[:, 1], zf + off], Rh, unit(np.array([.75, -.62, -.2])), w); return w
STRIDE = {}
def steps(c, t, donor, name, wide, long_=1.1, hip=0., out=5., lift=0.):
    """legs of an accepted dwarf gait (heel strike, roll over the ball, heel release) under the given trunk; the ball of a planted foot stands still on the ground"""
    d = Donor(*J[donor]); n = c.n; m = n - 1; u = t / t[-1]; f0 = lambda S: int(np.argmax(c.p[f'B_{S}_Foot'][:-1, 2])) / m; ud = np.linspace(0, 1, 201)[:-1]; ph = ud[np.argmax(d.pos('B_R_Foot', ud * d.dur)[:, 2])] - f0('R'); tq = ((u + ph) % 1) * d.dur; mid = np.mean([d.pos(f'B_{S}_Toe0', ud * d.dur)[:, 2].mean() for S in 'RL']); rec = {}
    if hip is not None:
        old_ = c.p['B_Pelvis'].copy(); new = old_.copy(); hy = d.pos('B_Pelvis', tq)[:, 1]; new[:, 1] = hy - d.pos('B_Pelvis', ud * d.dur)[:, 1].mean() + 566 + hip; dy = np.outer(new[:, 1] - old_[:, 1], Y)
        for k in c.p: c.p[k] = c.p[k] + dy
    for S, s in (('R', -1), ('L', 1)):
        b = f'B_{S}_'; Rf, Rt = ry(s * out) @ d.q(b + 'Foot', tq), ry(s * out) @ d.q(b + 'Toe0', tq); pt = np.degrees(np.arctan2(-Rf[:, 1, 2], Rf[:, 2, 2])); Rf = Rf @ rx(lift * np.maximum(pt, 0)); toe = d.pos(b + 'Toe0', tq); toe = np.c_[s * wide + (toe[:, 0] - d.pos(b + 'Toe0', ud * d.dur)[:, 0].mean()) * .6, toe[:, 1] - 30 + 16, (toe[:, 2] - mid) * long_ + 60]; flat = abs(np.degrees(np.arctan2(-Rt[:, 1, 2], Rt[:, 2, 2]))) < 2.6; kd = d.pos(b + 'Calf', tq) - .5 * (d.pos(b + 'Thigh', tq) + d.pos(b + 'Foot', tq)); rec[S] = [toe, Rf, Rt, flat, unit(kd) + [s * .10, 0, .25]]
    def put():
        for S in 'RL': toe, Rf, Rt, _, pole = rec[S][:5]; b = f'B_{S}_'; ex[S] = leg(c, S, toe - apply(Rf, RIG.off(b + 'Toe0')), Rf, pole, Rt)
    ex = {}; put()
    for _ in range(4):                                          # sole on the floor, never under it
        hang_none(c)
        for S in 'RL': lo = np.array([skinned(c, i, (SID == S) & np.isin(BAS, ['boot', 'sole']))[:, 1].min() for i in range(n)]); q = rec[S]; st = q[3] & (lo < 14); dn = np.where((lo < 0) | st, -lo, 0); q[0] = q[0] + np.outer(dn, Y); q.append(st) if len(q) < 6 else q.__setitem__(5, st)
        put()
    sl = []
    for S in 'RL':
        st = rec[S][5][:-1]; i0 = next(i for i in range(m) if st[i] and not st[i - 1]); L = next(j for j in range(1, m) if not st[(i0 + j) % m]); rec[S].append((i0, L)); ix = np.arange(i0, i0 + L); sl.append(np.polyfit(ix / m, rec[S][0][ix % m, 2], 1)[0])
    stride = -float(np.mean(sl)); STRIDE[name] = round(stride / 1000, 4)
    for S in 'RL':
        i0, L = rec[S][6]; ix = np.arange(i0, i0 + L); zz = rec[S][0][ix % m, 2]; dl = -stride * (ix - ix.mean()) / m + zz.mean() - zz; kk = np.r_[ix[-2:] - m, ix, ix[:2] + m]; w = PchipInterpolator(np.r_[ix, ix[0] + m], np.r_[dl, dl[0]]); a = np.arange(n); a = np.where(a < i0, a + m, a); rec[S][0][:, 2] += w(a); rec[S][0][-1] = rec[S][0][0]; print('  ', name, S, 'ball planted for', L, 'of', m, 'keys, corrected by', round(float(abs(dl).max())), 'mm')
    put(); print('  ', name, 'stride', STRIDE[name], 'm; reach left over', {S: round(float(-e.max())) for S, e in ex.items()}, 'mm')
    for k in c.R: c.R[k][-1] = c.R[k][0]; c.p[k][-1] = c.p[k][0]
def run(donor='run_d'):
    """a real run from the library, on his short legs: trunk, legs and arms of the donor, hips and feet scaled to his leg length"""
    d = Donor(*J[donor]); t = times('Jog'); n = len(t); tq = t / t[-1] * d.dur; c = Clip(n); lp = lambda k, g=1.: powR(smoothR(d.q(k, tq), .8, True), g); mean = lambda k: d.pos(k, tq)[:-1].mean(0)
    hp = d.pos('B_Pelvis', tq); hy = hp - mean('B_Pelvis'); hip = np.array([0, 602., 0]) + hy * d.K * [.25, .36, .5]; Rc = lp('B_Spine2', .62); hd = mixR(Rc, np.tile(S0['B_Head'][0], (n, 1, 1)), .85); c.trunk(hip, lp('B_Pelvis', .75), lp('B_Spine', .75), Rc, mixR(Rc, hd, .5), hd); low = min(d.pos(f'B_{S}_Foot', tq)[:, 1].min() for S in 'RL'); air = gaussian_filter1d(np.minimum(*(d.pos(f'B_{S}_Foot', tq)[:, 1] for S in 'RL')) - low, 1.5, mode='wrap') * d.K
    for S, s in (('R', -1), ('L', 1)):
        b = f'B_{S}_'; f = (d.pos(b + 'Foot', tq) - [0, low, mean('B_Pelvis')[2]]) * d.K * [.55, .92, .92] + [s * 38, 72, 0] - np.outer(.62 * air, Y); Rf = lp(b + 'Foot'); toe = lp(b + 'Toe0') if b + 'Toe0' in d.R else Rf; kd = d.pos(b + 'Calf', tq) - .5 * (d.pos(b + 'Thigh', tq) + d.pos(b + 'Foot', tq)); leg(c, S, f, Rf, c.R['B_Pelvis'][:, :, 2] + [s * .16, .35, 0], toe)
        o = rz(s * 13)[0]; arm(c, S, o @ lp(b + 'UpperArm'), rz(s * 5)[0] @ lp(b + 'Forearm'), rz(s * 5)[0] @ lp(b + 'Hand'), clav=Rc @ rz(s * SHRUG))
    for k in c.R: c.R[k][-1] = c.R[k][0]; c.p[k][-1] = c.p[k][0]
    return c, t
def hang_none(c):
    finish(c)
    for k in RIG.names:
        if k not in c.R: c.put(k, c.R['B_Head'] if k.startswith('Cap') else c.R['B_Spine2'])
HITW = lambda k: 1 - .6 * ss(0, 5, k) * (1 - ss(10, 18, k))         # Hit throws him back by itself
LEAN = json.loads(os.environ['LEAN']) if os.environ.get('LEAN') else dict(pelvis=5., spine=10., chest=12., neck=17., head=2., hip=0.)      # degrees back from the accepted upright stand (native 2), world; hip: mm forward
def posture(c, w):
    """base posture: trunk leans back over the hips, the head keeps its gaze, feet and hands (club) stay where they are. w (n): share of it; 0 leaves the clip as it was"""
    w = np.broadcast_to(np.asarray(w, float), c.n); old_ = {k: v.copy() for k, v in c.p.items()}; lean = lambda k: rx(-LEAN[k] * w); hip = c.p['B_Pelvis'] + np.outer(w * LEAN['hip'], Z); turn = {}
    for k, n in (('B_Pelvis', 'pelvis'), ('B_Spine', 'spine'), ('B_Spine2', 'chest'), ('B_Neck', 'neck'), ('B_Head', 'head')): c.put(k, lean(n) @ c.R[k], hip if k == 'B_Pelvis' else None)
    c.eyes = rx(LEAN['head'] * w)                                # the eyes stay level
    def limb(a, b, e, la, lb, more=()):
        o, m0, e0, o0 = c.put(a, c.R[a]), old_[b], old_[e], old_[a]; m, ex = ik(o, e0, la, lb, unit(m0 - .5 * (o0 + e0))); e1 = m + unit(e0 - m) * lb; T1, T2 = minrot(m0 - o0, m - o), minrot(e0 - m0, e1 - m); c.R[a] = T1 @ c.R[a]; c.put(b, T2 @ c.R[b], m)
        for k in more: c.put(k, T2 @ c.R[k])
        c.put(e, c.R[e], e1); return ex.max()
    r = []
    for S in 'RL':
        b = f'B_{S}_'; r.append(limb(b + 'Thigh', b + 'Calf', b + 'Foot', 279, 250)); c.put(b + 'Toe0', c.R[b + 'Toe0']); c.put(b + 'Clavicle', lean('chest') @ c.R[b + 'Clavicle']); r.append(limb(b + 'UpperArm', b + 'Forearm', b + 'Hand', L1, L2, [b + 'ForearmTwist']))
    print('  posture: reach left over (legs, arms), mm', [round(float(-x), 1) for x in r]); return c
# ------------------------------------------------------------------ the fall, after native d a0 to x a0: thrown on his back, club, free hand, beard and the left boot fly up, then the arms drop wide, the legs follow, the club lies still
FALLT = ((0, 0), (3, .15), (6, .29), (9, .405), (12, .505), (14, .55), (17, .61), (20, .68), (24, .80), (29, .97), (36, 1.2))      # key: time in the old fall (its trunk path)
def fall():
    t = times('Death'); k = t * 30; tq = keys(k, *FALLT); o, _ = old('Death', tq); n = len(t); c = Clip(n)
    for j in BODY: c.R[j], c.p[j] = o.R[j].copy(), o.p[j].copy()
    c.trunk(o.p['B_Pelvis'], *[o.R[j] for j in ('B_Pelvis', 'B_Spine', 'B_Spine2', 'B_Neck')], rx(-10 * ss(1, 5, k) * (1 - ss(9, 15, k))) @ o.R['B_Head'])
    for S in 'RL': c.put(f'B_{S}_Toe0', o.R[f'B_{S}_Toe0'])
    o.R['B_R_Hand'] = CARRY @ o.R['B_R_Hand']; carry(c, o); hip = lambda S: c.p[f'B_{S}_Thigh']
    # legs: direction hip to ankle (elevation above ahead, sideways) and length, the ankle's bend against the shin
    foot = dict(L=((0, 105, 76, 159), (1.5, 106, 95, 168), (4, 112, 330, 300), (6.5, 118, 610, 225), (9, 122, 760, 110), (12, 130, 690, -20), (15, 140, 610, -85), (19, 152, 575, -105), (22, 163, 535, -100), (25.5, 178, 400, -45), (29, 192, 170, 25), (31.5, 196, 92, 35), (36, 196, 91, 35)),
                R=((0, -105, 76, -159), (4, -105, 76, -159), (6.5, -106, 100, -120), (9, -110, 215, -10), (12, -122, 400, 55), (15, -134, 510, 25), (18, -146, 520, -25), (21, -158, 480, -65), (24, -172, 380, -50), (27, -186, 235, 55), (30, -195, 118, 140), (32.5, -196, 98, 143), (36, -196, 98, 143)))
    bend = dict(L=((0, 8), (3, 6), (6.5, 4), (10, 12), (18, 20), (25, 16), (29, 20), (36, 28)), R=((0, -26), (6.5, 2), (11, 12), (18, 18), (25, 6), (30, -8), (36, -12)))
    for S, s in (('R', -1), ('L', 1)):
        b = f'B_{S}_'; F0 = o.R[b + 'Foot'].copy(); T0 = o.R[b + 'Toe0'].copy(); f = keys(k, *foot[S]); d = f - hip(S); L = np.linalg.norm(d, axis=1); f = hip(S) + d * np.minimum(1, 520 / L)[:, None]; up = c.R['B_Pelvis'][:, :, 1]; ah = c.R['B_Pelvis'][:, :, 2]; pole = ah * .9 + up * .55 + [s * .28, 0, 0]
        w = ss(0, 3, k) if S == 'L' else ss(4.5, 8, k); kd = o.p[b + 'Calf'] - .5 * (o.p[b + 'Thigh'] + o.p[b + 'Foot']); pole = unit(kd) * (1 - w[:, None]) + unit(pole) * w[:, None]; ex = leg(c, S, f, F0, pole); r_ = c.R[b + 'Calf'] @ rx(keys(k, *bend[S])); e = ss(27, 33, k); Rf = mixR(mixR(F0, r_, w), F0, e); leg(c, S, f, Rf, pole, mixR(mixR(T0, Rf @ rx(-6), w), T0, e))
        print('  fall', S, 'leg reach left', round(float(-ex.max())), 'ankle bend', np.degrees(np.arctan2(*(lambda q: (q[:, 2, 1], q[:, 1, 1]))(T_(c.R[b + 'Calf']) @ c.R[b + 'Foot']))).round().astype(int).tolist())
    # arms: directions of upper arm and forearm in the world, then the old pose on the ground
    dirs = dict(R=((0, 0, 0, 0, 0, 0, 0), (3, -.80, -.35, .45, -.50, .45, .74), (6, -.80, .42, .42, -.42, .86, .28), (9, -.82, .50, .10, -.36, .92, .10), (12, -.90, .34, -.12, -.42, .88, -.08), (15, -.97, .10, -.20, -.80, .55, -.15), (18, -.98, -.10, -.18, -.97, -.05, -.18), (36, -.98, -.10, -.18, -.97, -.05, -.18)),
                L=((0, 0, 0, 0, 0, 0, 0), (3, .70, -.10, .70, .40, .62, .67), (6, .66, .66, .36, .22, .95, .20), (9, .74, .66, .02, .24, .96, -.05), (12, .88, .44, -.12, .36, .92, -.12), (15, .97, .14, -.18, .76, .62, -.18), (18, .98, -.10, -.16, .97, -.02, -.20), (36, .98, -.10, -.16, .97, -.02, -.20)))
    wa = ss(0, 4, k) * (1 - ss(17, 21, k)); hel = keys(k, (0, -27, 31), (3, 35, 28), (6, 80, 60), (9, 97, 60), (12, 88, 100), (15, 62, 168), (18, 12, 176), (20, -20, 178), (36, -20, 178))
    for S, s in (('R', -1), ('L', 1)):
        b = f'B_{S}_'; q = keys(k, *dirs[S]); q[0] = q[1]; u, f = unit(q[:, :3]), unit(q[:, 3:]); Ru = frame_dir(u, f + .02 * Z); Rf = frame_dir(f, unit(np.array([0, .2, 1.]) - f * (f @ np.array([0, .2, 1.]))[:, None])); hd = c.R[b + 'Hand'] if S == 'R' else mixR(c.R[b + 'Hand'], Rf @ ry(-s * 60) @ rx(-14), wa); arm(c, S, mixR(c.R[b + 'UpperArm'], Ru, wa), mixR(c.R[b + 'Forearm'], Rf, wa), hd, clav=c.R['B_Spine2'] @ rz(s * (SHRUG + 9 * wa)))
    c.grip = hel; posture(c, 1 - ss(0, 6, k)); cu = keys(k, (0, 0), (5, -.85), (18, -.85), (24, -.55), (36, -.4)); up_ = lambda x: float(ss(.05, .14, x) * (1 - ss(.34, .50, x)))
    kw = dict(home=False, floor=14, drag=2.6, stiff=.9, grav=1.25, kick=lambda x: np.array([0, 17000., 1200.]) * up_(x), bows=lambda x: np.array([20, 26, 32, 38]) + np.array([6, 6, 4, 2]) * up_(max(x - .06, 0)), press=lambda x: .45 * (1 - float(ss(.06, .14, x))) + 1.2 * float(ss(.42, .60, x)) - .1 * float(ss(.65, .9, x)), zoff=lambda x: -6 - 36 * float(ss(.55, .90, x)), spread=lambda x: .34 * float(ss(.60, .95, x)))
    def hold(cl):                                               # the club: by keys while it flies, then flat on the floor; one touch, no rebound
        b = 'B_R_'; el = hel[:, 0].copy(); tow = cl.p[b + 'Forearm'] - cl.p[b + 'Hand']; fl = np.full(n, -90.)
        for i in range(n):
            if k[i] < 12: continue
            a = -60.; z = 60.
            for _ in range(22):
                m = .5 * (a + z); Q = club_hand(np.array([m]), hel[i:i + 1, 1], tow[i:i + 1])[0]; y = (CV @ (Q @ rx(90)[0]).T)[:, 1].min() + cl.p[b + 'Hand'][i, 1] + (Q @ RIG.off('Sword', b + 'Hand'))[1]; a, z = (a, m) if y > .8 else (m, z)
            fl[i] = z
        rest = np.maximum(el, fl); j = np.flatnonzero(fl >= el); j = j[0] if len(j) else n - 1; print('  club on the floor from key', int(j), 'elevation', rest[j:].round(1).tolist()); Rh = club_hand(rest, hel[:, 1], tow); w = ss(0, 3, k); arm(cl, 'R', cl.R[b + 'UpperArm'], cl.R[b + 'Forearm'], mixR(cl.R[b + 'Hand'], Rh, w), clav=cl.R[b + 'Clavicle'])
    hold(c); hang(c, t, **kw); rest_on_floor(c, t, cu, hold); lay_feet(c, t, cu); hang(c, t, **kw); finish(c, cu)
    v = np.array([club(c, i) for i in (n - 1,)])[0]; print('  Dead: club lowest', v[:, 1].min().round(1), 'highest', v[:, 1].max().round(1), 'mm'); return c, t
def make(name):
    if name == 'Attack': c, t = attack(); k = t * 30; posture(c, 1 - ss(0, 9, k) + ss(31, 44, k)); hang(c, t, drag=7., stiff=1.25); finish(c, 0.); return c, t
    if name in ('Standing',): c, o, t = stand(); posture(c, 1.); hang(c, t, loop=True, zoff=-9); finish(c); return c, t
    if name == 'Jog': c, t = run(); steps(c, t, 'run_a', name, 52, 1.1, -8.); hang(c, t, loop=True); finish(c, .5); return c, t
    if name == 'Walking': c, o, t = take(name); t = t / t[-1] * LEN[name]; carry(c, o); steps(c, t, 'walk_a', name, 80, 1.1, -22., lift=.42); hang(c, t, loop=True); finish(c); return c, t
    if name == 'Hit': c, o, t = take(name); carry(c, o); w = ss(0, 1.5, t * 30) * (1 - ss(17, 18.75, t * 30)); L = [mixR(c.R['B_L_' + k], smoothR(c.R['B_L_' + k], 1.1), w) for k in ('UpperArm', 'Forearm', 'Hand')]; arm(c, 'L', *L, clav=c.R['B_L_Clavicle']); blade(c, t, HITC); less_kick(c, t); heel_up(c, t); posture(c, HITW(t * 30)); hang(c, t, grav=1.15, press=.55, zoff=-6, drag=5.); finish(c, -.45 * ss(0, .12, t) * (1 - ss(.35, .6, t))); return c, t
    if name == 'Fidget': c, o, t = take(name); stand_arms(c, o); posture(c, 1.); hang(c, t); finish(c); w = stroke(c, t); finish(c, -.40 * w); return c, t
    if name == 'Death': return fall()
    if name == 'Dead':
        c0, t0 = make('Death'); c = Clip(2)
        for k in c0.R: c.R[k] = np.repeat(c0.R[k][-1:], 2, 0); c.p[k] = np.repeat(c0.p[k][-1:], 2, 0)
        return c, np.array([0., 1.])
if __name__ == '__main__':
    out = {}
    for k in sys.argv[2:] or LEN: c, t = make(k); out[k] = (t, c); print(k, len(t))
    write(sys.argv[1], out)
