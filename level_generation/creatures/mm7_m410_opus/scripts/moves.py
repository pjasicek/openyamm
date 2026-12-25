# The moves themselves; run by clips.py in its own namespace. Times in seconds, turns in degrees (to his left, forward, to his left side), places in metres (he faces -Y, his left is +X).
S = {}; V3 = lambda *v: np.array(v, float)
def stand_arms(R, p, br=0.):
    """Both arms hang a little away from the hips, elbows soft, palms towards the thighs."""
    for s in 'LR':
        u, f, th, wr = hang(s, 19 if s == 'L' else 23, 9, 25, 9 if s == 'L' else 12, (0.12 * (1 if s == 'L' else -1), -1, .12), .06); hung(R, p, s, np.broadcast_to(u, (len(R), 3)), np.broadcast_to(f, (len(R), 3)), th, wr)
    return R
STAND = dict(move=(0, .004, -.014), pelvis=(-4, 3, 0), spine=(-4, 4, 0), chest=(-3, 6, 0), neck=(-1, 8, 0), head=(0, 2, 0))
def stand_pose(t, **k): q = dict(STAND); q.update(k); return body(t, **q)
CON = lambda e: {s: [(0, e, FOOT[s])] for s in 'LR'}
KNEE = dict(L=0, R=0)
def own(name, t, keys, plan, roll=None, knee=KNEE, sm=.8):
    """Trunk from keys: {'move'|'pelvis'|...: [(time, x, y, z), ...]}; what is left out stays as in the stand, and every track starts and ends there."""
    q = {}
    for k, v in STAND.items():
        v = np.array(v, float); e = t[-1]
        q[k] = track([(0, v)] + [(a[0], np.array(a[1:]) + (v if k == 'move' else 0)) for a in keys.get(k, [])] + ([(e, v)] if keys.get('back', True) else []), t, sm) if k in keys else np.broadcast_to(v, (len(t), 3))
    c = track([(0, 0, 0, 0, 0)] + [tuple(a) for a in keys['clav']] + [(t[-1], 0, 0, 0, 0)], t, sm) if 'clav' in keys else None
    R, root = body(t, clav=c, **q); rl = {s: track([(0, 0)] + roll[s] + [(t[-1], 0)], t, sm)[:, 0] if roll and s in roll else 0 for s in 'LR'}; R = feet(R, rl); p = fk(R, root); R = stand_arms(R, p)
    return FEET.apply(name, R, root, plan, knee=knee)
# --- Standing: breathing, the weight goes a little from foot to foot
t = np.linspace(0, 3, 91); b = np.sin(2 * math.pi * t / 3); c = np.sin(2 * math.pi * t / 3 - .6); z = 0 * t; col = lambda *v: np.stack([np.broadcast_to(x, t.shape) for x in v], 1)
R, root = stand_pose(t, move=col(.007 * c, .004, -.014 - .003 * b), chest=col(-3 + .5 * c, 6 - 1.1 * b, 0), neck=col(-1, 8 - .3 * b, 0), head=col(1.2 * np.sin(2 * math.pi * t / 3 + 1), 2 + .2 * b, 0), clav=np.stack([.8 * b, z, .8 * b, z], 1))
R = feet(R, dict(L=0, R=0)); p = fk(R, root); R = stand_arms(R, p); R, root = FEET.apply('Standing', R, root, CON(90), knee=KNEE); finish('Standing', R, root, loop=True); S['R'], S['p'] = CL['Standing|R'][0].copy(), CL['Standing|p'][0].copy(); S['R'][[ix['Dagger'], ix['Dagger_Sheathed']]] = BR[[ix['Dagger'], ix['Dagger_Sheathed']]]
SH = {s: S['p'][ix[f'B_{s}_Hand']] for s in 'LR'}; SQ = {s: S['R'][ix[f'B_{s}_Hand']] for s in 'LR'}
# --- the donor's legs and trunk for the gaits and the fall
def resample(R, p, src, tq): return np.stack([Slerp(src, Ro.from_matrix(R[:, j]))(tq).as_matrix() for j in range(R.shape[1])], 1), np.stack([[np.interp(tq, src, p[:, j, c]) for c in range(3)] for j in range(p.shape[1])], 0).transpose(2, 0, 1)
SP = dn.index('Bip01 Spine'); bp = d['bind_p']; seg = lambda a, b: np.linalg.norm(bp[dn.index(a)] - bp[dn.index(b)]); KL = sum(np.linalg.norm(Bp[ix[a]] - Bp[ix[b]]) for a, b in (('B_L_Thigh', 'B_L_Calf'), ('B_L_Calf', 'B_L_Foot'))) / (seg('Bip01 L Thigh', 'Bip01 L Calf') + seg('Bip01 L Calf', 'Bip01 L Foot')); P0 = d[SRC['stand'] + '|p'][0, SP]
def donor(name, warp=None, close=0, dur=None):
    name = SRC[name]; R, p, t = d[name + '|R'], d[name + '|p'], d[name + '|t']
    if close: R = np.concatenate([R, R[:1]]); p = np.concatenate([p, p[:1]]); t = np.r_[t, t[-1] + close]
    T = dur or (warp[-1][0] if warp else t[-1]); n = round(T * 30) + 1; tn = np.linspace(0, T, n); src = np.interp(tn, *zip(*warp)) if warp else tn * t[-1] / T
    if warp: src = gaussian_filter1d(src, 1.0, mode='nearest'); src[0], src[-1] = warp[0][1], warp[-1][1]
    return (*resample(R, p, t, np.clip(src, 0, t[-1])), tn)
def pose(R, p, lean=0., up=.32):
    """Donor rotations on our joints; the trunk leans a little less than the donor's, the head looks ahead. The shoulders sit on the chest as modelled."""
    n = len(R); out = np.repeat(BR[None], n, 0).copy()
    for i, k in enumerate(DJ):
        if k >= 0: out[:, i] = R[:, k]
    for n_, k in (('B_Head', 1), ('B_Neck', .4)): out[:, ix[n_]] = out[:, ix[n_]] @ Ro.from_rotvec([0, -up * k, 0]).as_matrix()
    for n_, f in (('B_Spine', .5), ('B_Spine1', 1), ('B_Neck', 1), ('B_Head', .55)): out[:, ix[n_]] = rx(np.broadcast_to(lean - .055, n) * f) @ out[:, ix[n_]]
    for s in 'LR': out[:, ix[f'B_{s}_Clavicle']] = out[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T @ BR[ix[f'B_{s}_Clavicle']]
    return out, (p[:, SP] - P0) * KL + [Bp[0, 0], Bp[0, 1], KL * P0[2]]
SOLE = np.zeros(len(V), bool)
for k_ in 'LR': SOLE |= FEET.sole[k_]
def swing(R, root, A):
    """Arms of a gait: they swing against the legs in the frame of the walk's direction, not nailed to the chest. A: amplitude of the upper arm fwd/back, elbow mean and swing, how far out."""
    n = len(R); th = [np.degrees(np.arcsin(np.clip(R[:, ix[f'B_{s}_Thigh']][:, 1, 0], -1, 1))) for s in 'LR']      # + = thigh forward
    sg = th[0] - th[1]; f = np.fft.rfft(sg[:-1]); f[0] = 0; f[2:] = 0; sg = np.fft.irfft(f, n - 1); sg = np.r_[sg, sg[0]] / np.abs(sg).max(); ch = ix['B_Spine1']; Q = R[:, ch] @ BR[ch].T; M = Ro.from_matrix(Q[:-1]).mean().as_matrix(); yaw = lambda q: np.arctan2(-q[..., 0, 1] * -1, q[..., 1, 1]); fr = np.repeat(rx(math.radians(4))[0][None], n, 0)
    for s, k in (('L', -1), ('R', 1)):
        x = k * sg; lag = np.r_[x[:-1][-A['lag']:], x[:-1][:-A['lag']]]; lag = np.r_[lag, lag[0]]; a = np.radians(A['mid'] + A['amp'] * x); e = np.radians(A['bend'] + A['flex'] * lag); m = 1 if s == 'L' else -1; o = math.radians(A['out'] + (2 if s == 'R' else 0)); inw = A['cross'] * np.maximum(0, x)
        u = np.stack([m * math.sin(o) * np.ones(n), -np.sin(a), -np.cos(a)], 1); f_ = np.stack([m * (math.sin(math.radians(A['fout'])) - inw), -np.sin(a + e), -np.cos(a + e)], 1); th_ = unit(np.stack([m * -.15 * np.ones(n), -np.cos(a + e), np.sin(a + e) + .1], 1)); hung(R, fk(R, root), s, unit(u), unit(f_), th_, .05, frame=fr)
    return R
PUSH = dict(Walking=(24., 7), Jog=(8., 3)); STRIDE = dict(Walking=1.66, Jog=3.1, Sprint=3.4); GPLAN = {'Walking': dict(L=[(21, 37, None)], R=[(7, 23, None)]), 'Jog': dict(L=[(9, 13, None)], R=[(18, 23, None)]), 'Sprint': dict(L=[(5, 7, None)], R=[(11, 13, None)])}
ARM = {'Walking': dict(mid=-2, amp=15, bend=24, flex=9, out=20, fout=10, lag=2, cross=.16), 'Jog': dict(mid=-10, amp=30, bend=82, flex=12, out=32, fout=2, lag=1, cross=.25), 'Sprint': dict(mid=-10, amp=40, bend=86, flex=14, out=31, fout=2, lag=1, cross=.25)}
def loop(name, src, close, dur, fl, lean=0.):
    if not wanted(name): return
    R, p, t = donor(src, close=close, dur=dur); R, root = pose(R, p, lean); c = root[:-1].mean(0); root[:, :2] -= c[:2] - S['p'][0, :2]; z = skin(R, fk(R, root), SOLE)[..., 2].min(1); root[:, 2] -= gaussian_filter1d(z, 1.2, mode='wrap') if fl == 'loop' else np.percentile(z, 4)
    if fl == 'low': z = gaussian_filter1d(skin(R, fk(R, root), SOLE)[..., 2].min(1), 1.0, mode='wrap'); root[:, 2] -= .55 * np.maximum(z, 0)
    R[-1], root[-1] = R[0], root[0]; R, root = FEET.apply(name, R, root, GPLAN[name], STRIDE[name] / (len(R) - 1), push=PUSH.get(name, (0., 6)), fade=dict(Walking=12).get(name, plant.FADE)); R, root = calm.calm(name, R, root, FEET, fk); R = swing(R, root, ARM[name]); R[-1], root[-1] = R[0], root[0]; finish(name, R, root, loop=True); INFO[name]['stride m'] = STRIDE[name]
loop('Walking', 'walk', .05, 1.0, 'loop'); loop('Jog', 'run', .033, .8, 'low'); loop('Sprint', 'run', .033, .5, 'low', .06)
# --- Attack: he reaches across, the fist closes on the grip, draws, coils with the blade level at the right hip, steps and thrusts at the victim's belly, and puts the dagger back
def roll_about(b, rho):                                    # hand with the blade along b, turned by rho about it
    b = unit(np.asarray(b, float)); X = unit(np.cross([0, 0, 1.], b) if abs(b[2]) < .95 else np.cross([0, 1., 0], b)); return np.c_[X, b, np.cross(X, b)] @ Ro.from_rotvec([0, rho, 0]).as_matrix() @ HR.T
def wrist(sh, el, wr, H):
    """How the hand stands to the forearm: roll of the thumb (0 = in the elbow's plane, - = palm down), sideways (+ to the little finger), bent (+ to the palm), degrees."""
    f = unit(wr - el); q = unit(sh - el); q = unit(q - f * (q @ f)); F = -H[:, 0]; x = np.cross(F, f); l = np.linalg.norm(x); H0 = Ro.from_rotvec(x / max(l, 1e-9) * math.atan2(l, F @ f)).as_matrix() @ H; T0 = H0[:, 1]; return math.degrees(math.atan2(np.cross(q, T0) @ f, q @ T0)), math.degrees(math.asin(np.clip(-(F @ T0), -1, 1))), math.degrees(math.asin(np.clip(F @ H0[:, 2], -1, 1)))
def unwrist(sh, el, wr, a):
    """The other way round: the hand from roll, sideways and bent."""
    f = unit(wr - el); q = unit(sh - el); q = unit(q - f * (q @ f)); ph, dv, fl = np.radians(a); T0 = q * math.cos(ph) + np.cross(f, q) * math.sin(ph); Z0 = np.cross(-f, T0); u, v = -math.sin(dv), math.sin(fl); F = u * T0 + v * Z0 + f * math.sqrt(max(0, 1 - u * u - v * v)); x = np.cross(f, F); l = np.linalg.norm(x); return Ro.from_rotvec(x / max(l, 1e-9) * math.atan2(l, f @ F)).as_matrix() @ np.stack([-f, T0, Z0], -1)
def elbow(H, w, pole):
    a, b_ = np.linalg.norm(Bp[ix['B_R_Forearm']] - Bp[ix['B_R_UpperArm']]), np.linalg.norm(Bp[ix['B_R_Hand']] - Bp[ix['B_R_Forearm']]); D = w - H; l = min(np.linalg.norm(D), .985 * (a + b_)); D = unit(D); e = unit(pole - (pole @ D) * D); c_ = (a * a + l * l - b_ * b_) / (2 * a * l); return H + D * a * c_ + e * a * math.sqrt(max(0, 1 - c_ * c_)), H + D * l
def best(sh, w, b, pole, near=None):
    """The easiest roll of the hand for blade direction b."""
    o = []
    for rho in np.radians(np.arange(0, 360, 5)):
        H = roll_about(b, rho); el, w_ = elbow(sh, w, pole); a = wrist(sh, el, w_, H); o.append((max(0, abs(a[0] - 50) - 38) ** 2 / 30 + max(0, abs(a[1] - 5) - 10) ** 2 / 8 + max(0, abs(a[2]) - 15) ** 2 / 20 + (0 if near is None else np.degrees((Ro.from_matrix(H) * Ro.from_matrix(near).inv()).magnitude()) / 40), H, a))
    return min(o, key=lambda q: q[0])[1:]
MX = np.diag([-1., 1, 1]); flip = lambda H: np.stack([MX @ H[:, 0], -(MX @ H[:, 1]), np.cross(-(MX @ H[:, 1]), -(MX @ H[:, 0]))], -1)      # a left hand seen in the mirror is a right one, and back
def armkeys(R, p, s, keys, t, sm=.6):
    """keys: (time, wrist, elbow's side, (roll, sideways, bent)); wrist and the rest None = as in the stand at that end. The wrist moves in its own terms, so it never turns the wrong way round."""
    m = MX if s == 'L' else np.eye(3); us = p[:, ix[f'B_{s}_UpperArm']] @ m; J0 = [S['p'][ix[f'B_{s}_{x}']] @ m for x in ('UpperArm', 'Forearm', 'Hand')]; h0 = S['R'][ix[f'B_{s}_Hand']]; h0 = flip(h0) if s == 'L' else h0; a0 = wrist(*J0, h0); D = unit(J0[2] - J0[0]); e0 = J0[1] - J0[0]; e0 = unit(e0 - (e0 @ D) * D); K = [(k[0], J0[2], e0, a0) if k[1] is None else (k[0], np.array(k[1], float) @ m, unit(np.array(k[2], float)) @ m, k[3]) for k in [(0, None)] + keys + [(t[-1], None)]]
    w = track([(k[0], *k[1]) for k in K], t, sm); pl = unit(track([(k[0], *k[2]) for k in K], t, sm)); a = track([(k[0], *k[3]) for k in K], t, sm); H = []
    for f in range(len(t)): el, wr = elbow(us[f], w[f], pl[f]); h = unwrist(us[f], el, wr, a[f]); H.append(flip(h) if s == 'L' else h)
    R = arm(R, p, s, w @ m, pl @ m, np.array(H)); INFO.setdefault('reach', {}); return R
if wanted('Attack'):
    A = dict(n=57, grab=8, reach=6, out=12, coil=18, blow=24, back=42, home=48); T = lambda f: f / 30; t = np.arange(A['n']) / 30; e = A['n'] - 1
    keys = dict(move=[(T(6), .012, -.02, -.018), (T(13), .0, .02, -.03), (T(18), -.01, .06, -.05), (T(24), .02, -.42, -.13), (T(28), .02, -.41, -.125), (T(37), .0, -.06, -.05), (T(43), .01, -.02, -.02), (T(48), .01, -.015, -.018)],
        pelvis=[(T(6), 0, 5, 0), (T(13), -6, 3, 0), (T(18), -18, 2, 0), (T(24), 16, 16, 0), (T(28), 15, 16, 0), (T(37), -4, 6, 0), (T(43), 0, 5, 0), (T(48), 0, 5, 0)],
        spine=[(T(6), 2, 8, 0), (T(13), -10, 4, 0), (T(18), -28, 2, 0), (T(24), 27, 19, 0), (T(28), 26, 18, 0), (T(37), -4, 9, 0), (T(43), 2, 8, 0), (T(48), 2, 8, 0)],
        chest=[(T(6), 5, 8, -5), (T(13), -12, 6, 0), (T(18), -38, 4, 0), (T(24), 40, 20, 0), (T(28), 39, 20, 0), (T(37), -5, 12, 0), (T(43), 4, 8, -4), (T(48), 5, 8, -5)],
        neck=[(T(6), 7, 16, 0), (T(13), -4, 10, 0), (T(18), -14, 8, 0), (T(24), 15, 14, 0), (T(28), 15, 14, 0), (T(37), 0, 14, 0), (T(43), 7, 16, 0), (T(48), 7, 16, 0)],
        head=[(T(6), 9, 12, 0), (T(13), 0, 5, 0), (T(18), 0, 3, 0), (T(24), 0, 3, 0), (T(28), 0, 3, 0), (T(37), 2, 8, 0), (T(43), 9, 12, 0), (T(48), 9, 12, 0)],
        clav=[(T(6), 0, 0, 4, 14), (T(13), 0, 2, 5, 6), (T(18), 2, 8, 6, -14), (T(24), 0, -8, 3, 24), (T(28), 0, -8, 3, 23), (T(37), 0, 0, 3, 4), (T(43), 0, 0, 4, 12), (T(48), 0, 0, 4, 14)])
    LUNGE = (.155, -.715, math.radians(6)); plan = dict(L=[(0, 14, FOOT['L'], .075), (22, 29, LUNGE, .055), (38, e, FOOT['L'])], R=[(0, e, FOOT['R'])]); R, root = own('Attack', t, keys, plan, roll=dict(R=[(T(17), 0), (T(24), 34), (T(28), 34), (T(36), 0)])); p = fk(R, root)
    # the sheath tips with the hand: its mouth comes up and forward to meet the fist and follows the blade while that is in it
    G_, O_ = (-.27, .72, -.64), (.34, .56, -.75); aim = track([(0, *G_, 0), (T(3), *G_, 0), (T(7), *G_, 1), (T(8.5), *G_, 1), (T(12), *O_, 1), (T(13), *O_, 1), (T(20), *G_, 0), (T(36), *G_, 0), (T(40.5), *O_, 1), (T(42.5), *O_, 1), (T(47), *G_, 1), (T(49), *G_, 1), (T(55), *G_, 0), (T(e), *G_, 0)], t); aim[:, :3] = unit(aim[:, :3]); Rs, ps = R.copy(), p.copy(); Rs, ps = sheath(Rs, ps, False, aim); SD = Rs[:, ix['Sheath']]; SPp = ps[:, ix['Sheath']] + np.einsum('nij,j->ni', SD, DG); dn_ = SD[:, :, 1]      # the dagger's place in the sheath, frame by frame
    HS = SD @ HR.T; WS = SPp - np.einsum('nij,j->ni', HS, HP); us = p[:, ix['B_R_UpperArm']]
    slide = track([(0, 0), (T(8), 0), (T(12), .345), (T(e), .345)], t)[:, 0]; slide2 = track([(0, .345), (T(42), .345), (T(47.5), 0), (T(e), 0)], t)[:, 0]
    ahead = lambda f, x, y, z, l: us[f] + unit(V3(x, y, z)) * l      # a stretched arm
    sword = [(15, (-.09, -.395, 1.185), 'own', (-.85, -.35, .1), (-10, -12, 2)), (18, (-.34, .085, 1.12), 'own', (-.50, .85, .15), (24, 12, -14)), (21, (-.245, -.35, 1.13), (.08, -1, .06), (-.70, .60, -.38)), (23.2, ahead(24, -.02, -.905, .05, .507), (.03, -1, .17), (-.75, .17, -.50)), (28, ahead(28, -.02, -.905, .03, .498), (.06, -1, .19), (-.75, .17, -.50)), (35, (-.13, -.53, 1.04), 'own', (-.85, .1, .0), (18, 16, -20))]
    WK, HK, PK = [], [], []; note = {}
    def key(f, w, H, pole): WK.append((T(f), *w)); HK.append((T(f), H)); PK.append((T(f), *unit(np.array(pole, float))))
    ELG = (.0, -.99, .15)                                # where the elbow points while he reaches across: forward
    pre = lambda f, k: WS[f] - dn_[f] * k; key(0, SH['R'], SQ['R'], (-.45, .85, 0)); key(3, WS[6] * .45 + SH['R'] * .55 + [.00, -.27, .10], Ro.from_matrix(np.stack([SQ['R'], HS[6]])).mean().as_matrix(), (-.9, -.15, .1)); 
    for f in (7, 8): key(f, WS[f], HS[f], ELG)
    for f in (10, 12): key(f, WS[f] - dn_[f] * slide[f], HS[f], (-.78, -.60, -.17) if f == 12 else ELG)
    WK += [(T(5), *(WS[7] + V3(-.045, -.120, .045))), (T(6), *(WS[7] + V3(-.022, -.060, .022))), (T(50), *(WS[49] + V3(-.022, -.060, .022))), (T(51), *(WS[49] + V3(-.045, -.120, .045)))]; PK += [(T(5), *unit(V3(*ELG))), (T(51), *unit(V3(*ELG)))]; last = HS[12]
    for f, w, b_, pl, *q in sword:
        if q: note[f] = q[0]; WK.append((T(f), *w)); HK.append((T(f), HK[-1][1])); PK.append((T(f), *unit(V3(*pl)))); continue      # the wrist's own terms instead of a blade direction
        H, a_ = best(us[round(f)], V3(*w), b_, unit(V3(*pl)), last if f == 15 else HK[-1][1]); key(f, w, H, pl); note[f] = a_
    for f in (42, 45): key(f, WS[f] - dn_[f] * slide2[f], HS[f], (-.78, -.60, -.17) if f == 42 else ELG)
    for f in (48, 49): key(f, WS[f], HS[f], ELG)
    key(53, WS[50] * .45 + SH['R'] * .55 + [.00, -.27, .10], Ro.from_matrix(np.stack([SQ['R'], HS[50]])).mean().as_matrix(), (-.9, -.15, .1)); key(e, SH['R'], SQ['R'], (-.45, .85, 0))
    WK.sort(key=lambda q: q[0]); PK.sort(key=lambda q: q[0]); w = track(WK, t, .5); pl = unit(track(PK, t, .8)); on = np.arange(A['n']); m1 = (on >= 7) & (on <= A['out']); m2 = (on >= A['back']) & (on <= 49); w = np.where((m1 | m2)[:, None], WS - dn_ * np.where(on < 30, slide, slide2)[:, None], w)      # while the blade is in the sheath the hand goes exactly along it
    J = [elbow(us[f], w[f], pl[f]) for f in range(A['n'])]; W_ = np.array([wrist(us[f], *J[f], HS[f]) if m1[f] or m2[f] else (0, 0, 0) for f in range(A['n'])]); fk_ = [round(k[0] * 30, 1) for k in HK]; X_ = []      # in between the wrist goes from one hold to the next in its own terms (roll, sideways, bent): never the wrong way round
    for f, (_, h_) in zip(fk_, HK):
        if f in (3, 53): continue
        if f % 1 or not (m1[int(f)] or m2[int(f)]): X_.append((T(f), *(note[f] if f in note else wrist(us[int(f)], *J[int(f)], h_))))
    X_ += [(T(f), *W_[f]) for f in range(A['n']) if m1[f] or m2[f]]; X_ = np.array(sorted(X_)); X_[:, 1] = (X_[:, 1] + 180) % 360 - 180; X_ = track(X_, t); H = np.array([HS[f] if m1[f] or m2[f] else unwrist(us[f], *J[f], X_[f]) for f in range(A['n'])])
    AT = unit(track([(0, .08, -1, .03), (T(18), .08, -1, .03), (T(21), .04, -1, .08), (T(22.6), .02, -1, .19), (T(28), .02, -1, .20), (T(e), .02, -1, .20)], t)); aw = ss(14.6, 18.6, on) * (1 - ss(28.2, 32.5, on))      # from the coil until after the blow the blade points at the victim and moves along itself
    for f in np.flatnonzero(aw > 0): b_ = H[f] @ HR[:, 1]; x_ = np.cross(b_, AT[f]); l_ = np.linalg.norm(x_); H[f] = Ro.from_rotvec(x_ / max(l_, 1e-9) * math.atan2(l_, b_ @ AT[f]) * aw[f]).as_matrix() @ H[f]
    R = arm(R, p, 'R', w, pl, H)
    # left arm: out of the way of the blade, a guard in front while he coils, thrown back for balance at the thrust
    R = armkeys(R, p, 'L', [(T(6), (.40, .05, 1.02), (.5, .85, 0), (30, 0, 0)), (T(13), (.47, .06, 1.05), (.7, .7, 0), (20, 0, -5)), (T(18), (.33, -.26, 1.12), (.85, .3, -.4), (-10, 0, -14)), (T(21), (.42, -.22, 1.06), (.8, .55, -.2), (-10, 0, -12)), (T(24), (.46, -.05, 1.0), (.5, .85, .1), (-20, 0, -14)), (T(28), (.46, -.05, 1.0), (.5, .85, .1), (-20, 0, -14)), (T(36), (.45, -.02, .98), (.6, .8, 0), (10, 0, -5)), (T(48), (.42, .05, 1.02), (.5, .85, 0), (30, 0, 0))], t, .8)
    fist = np.where(on < 30, ss(3, 7.3, on), 1 - ss(49.2, 53, on)); hold = (on >= A['grab']) & (on <= A['home']); op = .35 * np.exp(-((on - 4) / 1.7) ** 2) + .3 * np.exp(-((on - 53) / 1.8) ** 2); R, p = finish('Attack', R, root, fist=fist, spread=(.55 * ss(15, 18, on) * (1 - ss(29, 36, on)), op), aim=aim, dagger=hold)
    q = [wrist(p[f, ix['B_R_UpperArm']], p[f, ix['B_R_Forearm']], p[f, ix['B_R_Hand']], R[f, ix['B_R_Hand']]) for f in range(A['n'])]; print('wrist at the keys', {k: [round(x) for x in a_] for k, a_ in note.items()}); print('hand to forearm (roll, sideways, bent) every frame', [tuple(int(round(x)) for x in a_) for a_ in q]); D_, S_ = ix['Dagger'], ix['Sheath']; jump = [(f, round(1000 * float(np.linalg.norm(p[f, S_] + R[f, S_] @ DG - p[f, ix['B_R_Hand']] - R[f, ix['B_R_Hand']] @ HP)), 2), round(math.degrees((Ro.from_matrix(R[f, S_]) * Ro.from_matrix(R[f, ix['B_R_Hand']] @ HR).inv()).magnitude()), 2)) for f in (A['grab'], A['home'])]; print('hand-over: gap mm, deg', jump)

# --- Hit: thrown back and to his right, both arms fly up, knees give, the feet stay
if wanted('Hit'):
    t = np.arange(18) / 30; at = lambda s, f, *v: p[f, ix[f'B_{s}_UpperArm']] + V3(*v); T = lambda f: f / 30
    keys = dict(move=[(T(6), -.02, .10, -.075), (T(8), -.02, .09, -.07)], pelvis=[(T(6), -6, -10, -3), (T(8), -6, -8, -3)], spine=[(T(6), -9, -17, -6), (T(8), -8, -13, -5)], chest=[(T(6), -14, -24, -9), (T(8), -12, -18, -7)], neck=[(T(3), -8, -8, -4), (T(6), -8, -20, -5), (T(8), -6, -10, -3)], head=[(T(2), 0, 8, 0), (T(6), -4, -22, -5), (T(8), -3, -8, -2)], clav=[(T(6), 4, -3, 7, -3), (T(8), 3, -2, 6, -2)])
    R, root = own('Hit', t, keys, CON(17), sm=.5); p = fk(R, root); R = armkeys(R, p, 'R', [(T(6), at('R', 6, -.30, -.20, .14), (-.75, .1, -.65), (-25, 0, -18)), (T(8), at('R', 8, -.33, -.22, .10), (-.75, .1, -.65), (-25, 0, -14)), (T(12), at('R', 12, -.24, -.10, -.33), (-.5, .8, -.1), (0, 0, -4))], t)
    R = armkeys(R, p, 'L', [(T(6), at('L', 6, .38, -.24, -.02), (.4, .5, -.75), (-25, 0, -20)), (T(8), at('L', 8, .39, -.22, -.08), (.4, .5, -.75), (-22, 0, -14)), (T(12), at('L', 12, .24, -.10, -.35), (.5, .8, -.1), (0, 0, -4))], t); sp = 1.15 * ss(0, 3.5, np.arange(18)) * (1 - ss(7, 15, np.arange(18))); finish('Hit', R, root, spread=(sp, sp))
# --- Fidget: he hears something: a crouched step to his left, arms out with the palms down, a look to the left and to the right
if wanted('Fidget'):
    t = np.arange(82) / 30; at = lambda s, f, *v: p[round(f * 30), ix[f'B_{s}_UpperArm']] + V3(*v); e = 81
    keys = dict(move=[(.45, .045, -.015, -.095), (1.0, .075, -.02, -.105), (1.65, .035, -.02, -.10), (2.05, .02, -.01, -.06)], pelvis=[(.45, 0, 8, 0), (1.0, 6, 9, 0), (1.65, -8, 9, 0), (2.1, -4, 5, 0)], spine=[(.45, 2, 13, 0), (1.0, 11, 14, 0), (1.65, -14, 14, 0), (2.1, -5, 7, 0)], chest=[(.45, 4, 18, 0), (1.0, 17, 18, 0), (1.65, -22, 18, 0), (2.1, -5, 9, 0)], neck=[(.4, 10, 14, 0), (.95, 28, 14, 0), (1.25, 27, 14, 0), (1.62, -36, 14, 0), (1.95, -34, 13, 0)], head=[(.35, 14, 4, 0), (.9, 44, 3, 0), (1.25, 43, 3, 0), (1.6, -52, 3, 0), (1.95, -50, 3, 0)], clav=[(.5, 5, 0, 5, 0), (1.9, 5, 0, 5, 0)])
    SIDE = (.315, -.185, math.radians(20)); plan = dict(L=[(0, 5, FOOT['L'], .055), (17, 56, SIDE, .05), (69, e, FOOT['L'])], R=[(0, e, FOOT['R'])]); R, root = own('Fidget', t, keys, plan, sm=1.); p = fk(R, root)
    R = armkeys(R, p, 'R', [(.5, at('R', .5, -.33, -.24, -.24), (-.45, .75, -.45), (-70, 0, -24)), (1.0, at('R', 1., -.36, -.20, -.21), (-.45, .75, -.45), (-72, 0, -26)), (1.65, at('R', 1.65, -.34, -.23, -.24), (-.45, .75, -.45), (-72, 0, -24)), (2.05, at('R', 2.05, -.26, -.16, -.37), (-.45, .8, -.3), (-30, 0, -10))], t, 1.)
    R = armkeys(R, p, 'L', [(.5, at('L', .5, .33, -.24, -.24), (.45, .75, -.45), (-70, 0, -24)), (1.0, at('L', 1., .34, -.23, -.25), (.45, .75, -.45), (-72, 0, -24)), (1.65, at('L', 1.65, .36, -.20, -.21), (.45, .75, -.45), (-72, 0, -26)), (2.05, at('L', 2.05, .26, -.16, -.37), (.45, .8, -.3), (-30, 0, -10))], t, 1.); sp = 1. * ss(.1, .5, t) * (1 - ss(1.8, 2.3, t)); aim = np.c_[np.einsum('nij,j->ni', R[:, ix['B_Pelvis']] @ BR[ix['B_Pelvis']].T, unit(V3(-.12, .27, -.95))), ss(.1, .45, t) * (1 - ss(2.2, 2.65, t))]; finish('Fidget', R, root, spread=(sp, sp), aim=aim)      # leaning over it, the grip keeps away from the vest
# --- Death: knocked over backwards; from the impact on he settles into a pose that lies on the floor
if wanted('Death'):
    BODY = ~np.isin(part, ('Dagger', 'Dagger_Sheathed', 'Sheath', 'Sheath_loop', 'Sack', 'Sack_cord', 'Sack_loop')) & ~np.char.startswith(part, 'Cap.') & ~np.char.startswith(part, 'Knot'); R, q_, t = donor('death'); R, root = pose(R, q_, np.interp(t, (0, .2), (0, 0))); n = len(t); lowest = lambda sel: skin(R, fk(R, root), sel)[..., 2].min(1)
    for s in 'LR':                                         # hand in line with the forearm, the forearm rolled so that the palm looks up in the end
        f, h = ix[f'B_{s}_Forearm'], ix[f'B_{s}_Hand']; rel = S['R'][f].T @ S['R'][h]; R[:, h] = R[:, f] @ rel
    R = fingers(twists(R))
    def blend(R, root, R0, r0, w):
        for j in range(R.shape[1]): wj = w.get(j, w[None]) if isinstance(w, dict) else w; a = Ro.from_matrix(R[:, j]); b = Ro.from_matrix(np.repeat(R0[j][None], len(R), 0)); R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * wj[:, None])).as_matrix()
        w = w[None] if isinstance(w, dict) else w; return R, root * (1 - w[:, None]) + r0 * w[:, None]
    root = root - root[0] + S['p'][0]; R, root = blend(R, root, S['R'], S['p'][0], 1 - ss(0, .22, t)); z = lowest(BODY); root[:, 2] -= gaussian_filter1d(np.where(z < .004, z - .004, 0), 1); root[:, 2] -= .8 * gaussian_filter1d(np.maximum(lowest(BODY), 0), 1.5) * ss(.1, .3, t); root[:, 2] -= gaussian_filter1d(lowest(BODY), 1.0) * ss(1.0, 1.4, t); root[:, 2] += np.maximum(0, .002 - lowest(BODY))
    root[:, 1] += .36 * ss(5, 16, np.arange(n))      # he goes down behind his standing foot, not on top of it: the left sole stays on the floor until the back lands (no frame with everything in the air)
    R, root = FEET.apply('Death', R, root, dict(L=[(0, 15, FOOT['L']), (30, n - 1, 'free')], R=[(0, 1, FOOT['R']), (4, n - 1, 'free')])); R = fingers(twists(R)); D, d0 = corpse.rest(g, fk, R[55], root[55], verbose=True); f_ = np.arange(n); w0 = ss(37.5, 49.5, f_)      # once he is down the trunk stays down: hips under half a metre, the left leg sinks first, the right one stays up a moment longer
    lie = np.maximum(.85 * ss(11, 19, f_), ss(30, 46, f_)); legs = {'L': ss(16, 29, f_), 'R': np.maximum(.25 * ss(12, 22, f_), ss(28, 47, f_))}; WD = {None: w0}; WD.update({ix[k]: lie for k in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_L_Clavicle', 'B_R_Clavicle')}); WD.update({ix[k]: np.maximum(.6 * ss(11, 19, f_), ss(30, 46, f_)) for k in ('B_Neck', 'B_Head')})
    WD.update({ix[f'B_{s}_{k}']: legs[s] for s in 'LR' for k in ('Thigh', 'Calf', 'Foot', 'Toe0')}); R, root = blend(R, root, D, d0, WD); z = lowest(BODY); root[:, 2] -= gaussian_filter1d(np.maximum(z - .002, 0), 1.2) * ss(12, 18, f_)
    up = np.maximum(0, .0015 - lowest(BODY | np.char.startswith(part, 'Knot'))); up = np.maximum(gaussian_filter1d(maximum_filter1d(up, 3), 1.0), up); up[-10:] = 0; root[:, 2] += up; print('death lifted mm', (up * 1000).round().astype(int).tolist()); aim = np.c_[np.einsum('nij,j->ni', R[:, ix['B_Pelvis']] @ BR[ix['B_Pelvis']].T, unit(V3(-.20, .27, -.95))), ss(.30, .45, t) * (1 - ss(1.1, 1.4, t))]; finish('Death', R, root, floor=True, aim=aim)      # while he folds up on his back the grip keeps off the vest
    CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], 31, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], 31, 0); CL['Dead|hold'] = np.zeros(31, bool)
