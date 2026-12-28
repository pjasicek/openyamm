"""The ratman's clips -> work/clips.npz (30 fps, world matrices per joint). Bodies from the library (keys in work/donors.txt): their turns away from their own stand are laid on his hunched stand (stance.py), so the prowl stays;
the feet are planted by plant.py, the gaits calmed by calm.py, the sword hand comes from the forearm and the wanted blade direction (never from a donor's wrist), the tail follows the hips joint by joint, later and wider towards the tip.
clips.py [name ...]: only these (Standing always); the rest of clips.npz stays."""
import json, sys
from motion import *
import calm, stance as ST
from stance import FEET, f3, spin, blade, lefthand, ein
GP = json.loads((P / 'scripts/grip.json').read_text()); GRIP = np.array(GP['hinge']); THUMB['R'] = np.array(GP['base']); OPEN = np.array([[-4, 0, 0], [0, 10, 10], [4, 14, 12], [8, 18, 14]], float); SPREAD = np.array([[-8, 0, 0], [-6, 6, 4], [-4, 8, 6], [-4, 10, 8]], float); CLAW = np.array([[6, 14, 14], [24, 34, 22], [28, 38, 24], [30, 40, 26]], float)
HR, HL, SWD, CH, HD, JW = (ix[x] for x in ('B_R_Hand', 'B_L_Hand', 'Sword', 'B_Spine2', 'B_Head', 'B_Jaw')); UL, FL = np.linalg.norm(loc[ix['B_R_Forearm']]), np.linalg.norm(loc[HR]); TIPY = .692; CL, INFO = {}, {}; M_ = np.array([1., -1, 1])
FX = {s: (*ST.FOOT[s][:2], math.radians(ST.FOOT[s][2])) for s in 'LR'}; KN = {s: ST.FOOT[s][2] * .75 for s in 'LR'}
S, s0, _ = ST.stand(); S0, s0 = S[0], s0[0]; P0 = fk(S0[None], s0[None])[0]; H0, HL0 = P0[HR] * M_, P0[HL] * M_; B0 = S0[SWD][:, 1] * M_; E0 = S0[SWD][:, 0]
rel = lambda j, k: S0[ix[k]].T @ S0[ix[j]]
def rest(n): return np.repeat(S0[None], n, 0).copy(), np.repeat(s0[None], n, 0).copy()
def mix(a, b, w): return np.asarray(a) * (1 - np.reshape(w, (-1, 1))) + np.asarray(b) * np.reshape(w, (-1, 1))
def cyc(x, d):                                             # a loop later by d frames (last frame = first)
    m = len(x) - 1; i = (np.arange(m) - d) % m; a = np.floor(i).astype(int); f = (i - a).reshape(-1, *[1] * (x.ndim - 1)); y = x[:m][a % m] * (1 - f) + x[:m][(a + 1) % m] * f; return np.concatenate([y, y[:1]])
def late(x, d): i = np.clip(np.arange(len(x)) - d, 0, len(x) - 1); a = np.floor(i).astype(int); f = (i - a).reshape(-1, *[1] * (x.ndim - 1)); return x[a] * (1 - f) + x[np.minimum(a + 1, len(x) - 1)] * f
def tail(R, root, loop, sway=None, own=None, k=1., w=None, droop=0.):
    """Every tail joint takes the hips' turn and travel later than the one before it. sway (n,2): his own swing (side, up; degrees at the tip), own: (n,8,3) extra turns; w: share of the resting tail at the clip's ends."""
    n = len(R); Q = Ro.from_matrix(fr(R, 0) @ (S0[0] @ BR[0].T).T).as_rotvec(); v = np.gradient(root, axis=0) * 30
    if loop: v = np.concatenate([(np.roll(root[:-1], -1, 0) - np.roll(root[:-1], 1, 0)) * 15, np.zeros((1, 3))]); v[-1] = v[0]; Q = Q - Q[:-1].mean(0) * 0
    sm = lambda x, s: smooth_t(x, s, loop); sh = cyc if loop else late; sway = np.zeros((n, 2)) if sway is None else sway; prev = R[:, 0] @ BR[0].T; 
    for i in range(8):
        j = ix[f'Tail{i}']; d = 1.0 + 1.55 * i; q = sh(sm(Q, .8 + .45 * i), d); u = sh(sm(v, 1.4 + .3 * i), d); s_ = sh(sway, .75 * i); g_ = ((i + 1) / 8) ** 1.1; gs = .22 + .78 * (i + 1) / 8; e = np.c_[(-u[:, 1] * 9 + u[:, 2] * -10) * g_ * k + s_[:, 1] * gs + droop * g_, s_[:, 0] * gs * .75, u[:, 0] * 14 * g_ * k + s_[:, 0] * gs * .85]      # his own swing runs from the root to the tip, later and wider
        over = .30 * g_ * k * (q - sh(sm(Q, 1.2 + .5 * i), d + 3)); R[:, j] = rv(np.radians(e)) @ rv(q * (1 - .22 * g_) + over) @ S0[j]
        if own is not None: R[:, j] = rv(own[:, i]) @ R[:, j]
        if w is not None: R[:, j] = slerpR(R[:, j], np.repeat(S0[j][None], n, 0), w)
def head(R, w=1., level=0., side=0., nod=0., chest=.25):
    """The face stays on the victim: neck and head share it. nod + = snout up, side + = to his left (degrees)."""
    n = len(R); q = Ro.from_matrix(fr(R, CH) @ (S0[CH] @ BR[CH].T).T).as_rotvec(); one = np.ones(n); a = rv(np.c_[-np.radians(nod * one), 0 * one, np.radians(side * one)]); T_ = lambda k: np.einsum('nij,njk->nik', a if k == 1 else rv(np.c_[-np.radians(nod * one) * k, 0 * one, np.radians(side * one) * k]), rv(q * (chest if k == 1 else .55)))
    for x, k in (('B_Neck', .5), ('B_Head', 1)):
        i = ix[x]; Q = T_(k) @ S0[i]; Q = slerpR(R[:, i], Q, w * one); D = Q @ R[:, i].transpose(0, 2, 1)
        for j in [i] + [z for z in KIDS[i]]: R[:, j] = D @ R[:, j]
def jaw(R, open_, ears=0.):                                # degrees the jaw drops further than at rest; ears laid back
    n = len(R); R[:, JW] = R[:, HD] @ BR[HD].T @ rv(np.outer(np.radians(open_) * np.ones(n), X)) @ BR[JW]
    for s, k in (('L', 1), ('R', -1)): i = ix[f'B_{s}_Ear']; e = np.radians(ears) * np.ones(n); R[:, i] = R[:, HD] @ BR[HD].T @ rv(np.c_[-e, 0 * e, -k * e * .6]) @ BR[i]
def hand_to(R, root, s, pos, pole, soft=.020):             # pos (n,3) in the room
    n = len(R); p = fk(R, root); o = p[:, ix[f'B_{s}_UpperArm']]; v = pos - o; l = np.linalg.norm(v, axis=1); m = (UL + FL) * .990; q = m - soft * np.logaddexp(0, (m - l) / soft); two(R, p, s, 'arm', o + v * (np.minimum(q, l) / l)[:, None], np.broadcast_to(pole, (n, 3)) + 0.); j = ix[f'B_{s}_Hand']; R[:, j] = R[:, ix[f'B_{s}_Forearm']] @ BR[ix[f'B_{s}_Forearm']].T @ BR[j]; follow(R, f'B_{s}_Hand')
def pole_of(R, root, s): p = fk(R, root); a, e, h = (p[:, ix[f'B_{s}_{x}']] for x in ('UpperArm', 'Forearm', 'Hand')); u = unit(h - a); q = e - a; return unit(q - (q * u).sum(1)[:, None] * u)
PO0 = {s: pole_of(S0[None], s0[None], s)[0] for s in 'LR'}
def left_from(R, w, spread=0.):                            # free hand: keeps the way it hangs at rest against its forearm
    R[:, HL] = R[:, ix['B_L_Forearm']] @ rel('B_L_Hand', 'B_L_Forearm'); follow(R, 'B_L_Hand')
def dirs(t, ks, sig=.6): a = np.radians(keys(t, [(k[0], k[1:]) for k in ks], sig)); return np.stack([np.sin(a[:, 0]) * np.cos(a[:, 1]), -np.cos(a[:, 0]) * np.cos(a[:, 1]), np.sin(a[:, 1])], 1)      # (time, side + = to his left, above level) in degrees
ang = lambda b: (math.degrees(math.atan2(b[0], b[1])), math.degrees(math.asin(b[2])))
def low(R, root, m=slice(None)): return skin(R, fk(R, root), m)[..., 2].min(1)
STRIDE = dict(Walking=1.66, Running=3.05, Sprint=3.95); PUSH = dict(Walking=(30., 6), Running=(6., 3))
RELEASE = dict(Sprint=((.040, .042, .022, .006), (20, 16, 6, 0), (.055, .035, .012, 0)))
def calm_toes(R, plan, loop, off=(.72, .42, .16)):
    n = len(R); m = n - 1 if loop else n
    for s in 'LR':
        F, O = ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']; q = fr(R, F); v = Ro.from_matrix(q.transpose(0, 2, 1) @ fr(R, O)).as_rotvec(); air = np.ones(n)
        for c in (plan or {}).get(s, ()): i = np.arange(c[0], c[1] + 1); air[i % m if loop else i[i < n]] = 0
        if loop: air[-1] = air[0]
        v0 = v.copy()
        for c in (plan or {}).get(s, ()):
            for e, d, ws in ((c[1], 1, off), (c[0], -1, (.60, .22))):
                for i, k in enumerate(ws, 1):
                    f = e + d * i
                    if loop: f %= m; v[f] = v[f] + k * (v0[e % m] - v0[f])
                    elif 0 <= f < n: v[f] = v[f] + k * (v0[e] - v0[f])
        if loop: v[-1] = v[0]
        w = np.minimum(smooth_t(air, .8, loop), air)[:, None] * .5; R[:, O] = q @ rv(v + w * (smooth_t(v, 1.8, loop) - v)) @ BR[O]
def swing(R, root, win, bump=.045, up=16., down=14.):
    """the walk's free foot goes its own even way from toe-off to landing: no kick, no jump out of the push"""
    m = len(R) - 1; v = STRIDE['Walking'] / m; p = fk(R, root)
    for k, (a, b) in win.items():
        F, O = ix[f'B_{k}_Foot'], ix[f'B_{k}_Toe0']; i = np.arange(a, b + 1); u = (i - a) / (b - a); j = i % m; A = p[:, F].copy(); QF, QT = R[:, F] @ BR[F].T, R[:, O] @ BR[O].T; L = b - a; h = lambda y0, y1, s0, s1: (2 * u ** 3 - 3 * u ** 2 + 1) * y0 + (u ** 3 - 2 * u ** 2 + u) * L * s0 + (-2 * u ** 3 + 3 * u ** 2) * y1 + (u ** 3 - u ** 2) * L * s1
        a0, a1, b0 = A[a % m], A[(a - 1) % m], A[b % m]; e = ss(.0, .92, u); g0 = .13; ud = np.clip((u - g0) / (1 - g0), 0, 1); hd_ = (2 * ud ** 3 - 3 * ud ** 2 + 1) * (a0[1] + v * L * g0) + (ud ** 3 - 2 * ud ** 2 + ud) * L * (1 - g0) * v + (-2 * ud ** 3 + 3 * ud ** 2) * b0[1] + (ud ** 3 - ud ** 2) * L * (1 - g0) * v; yw = np.where(u < g0, a0[1] + v * L * u, hd_)      # the ankle lifts first: until g0 the foot stays over its place on the ground
        A[j] = np.stack([h(a0[0], b0[0], 0, 0), yw, h(a0[2], b0[2], .8 * (a0[2] - a1[2]), -.004) + bump * np.sin(math.pi * u ** .72) ** 1.15], 1)
        ex = up * np.exp(-((u - .13) / .13) ** 2) * ss(0, .06, u) - down * np.exp(-((u - .80) / .16) ** 2) * (1 - ss(.94, 1, u)); q0, q1 = QF[a % m].copy(), QF[b % m].copy(); t0, t1 = QT[a % m].copy(), QT[b % m].copy(); QF[j] = rv(np.outer(np.radians(ex), X)) @ slerpR(np.repeat(q0[None], len(i), 0), np.repeat(q1[None], len(i), 0), e); QT[j] = rv(np.outer(np.radians(ex), X)) @ slerpR(np.repeat(t0[None], len(i), 0), np.repeat(t1[None], len(i), 0), ss(-.1, .75, u))
        fm = np.isin(np.array(PARTS)[part], ('Boots', 'Toes', 'ToeClaws')) & (V[:, 0] * (1 if k == 'L' else -1) > 0)
        for _ in range(2): R2, _o = FEET.ik(R, root, k, A, QF, QT); z = skin(R2, fk(R2, root), fm)[..., 2].min(1); zl = np.full(len(z), .002); zl[j] = .002 + .012 * ss(0, .16, u) * ss(1, .88, u); A[:, 2] += np.maximum(0, zl - z)
        A[-1], QF[-1], QT[-1] = A[0], QF[0], QT[0]; R, over = FEET.ik(R, root, k, A, QF, QT); print('swing', k, 'too short mm', (np.maximum(over, 0).max() * 1000).round(1))
    return R
def seat(name, R, root, plan, loop):
    """The sole itself carries: a planted foot is let down (or up) until its lowest point touches the floor; its roll about heel or ball had lifted the rounded sole by up to 14 mm (panel 1, P5). Over four frames of the swing the shift dies out."""
    n = len(R); m = n - 1 if loop else n
    for _ in range(3):
        p = fk(R, root)
        for k in 'LR':
            pin = np.zeros(n, bool); [pin.__setitem__(np.arange(q[0], q[1] + 1) % m if loop else np.arange(q[0], min(q[1], n - 1) + 1), True) for q in plan.get(k, ())]; F, O = ix[f'B_{k}_Foot'], ix[f'B_{k}_Toe0']; z = FEET.low(R, p, k) - .0004; i = np.flatnonzero(pin); d = np.abs(np.arange(n)[:, None] - i[None]); d = np.minimum(d, m - d) if loop else d; j = d.argmin(1); q = z[i[j]] * np.clip(1 - d.min(1) / 4, 0, 1) ** 2; q[-1] = q[0] if loop else q[-1]
            A = p[:, F].copy(); A[:, 2] -= q; R, over = FEET.ik(R, root, k, A, R[:, F] @ BR[F].T, R[:, O] @ BR[O].T)
    print('seat', name, k, 'most mm', round(float(np.abs(q).max() * 1e3), 1)); return R
def release(R, root, plan, up, toe, back):
    """a runner's foot leaves the ground upwards first: ankle and toes are lifted over the frames after the contact (panel 1, P6). up: metres, toe: degrees, back: metres it stays behind, all for the first, second ... frame after it"""
    m = len(R) - 1; p = fk(R, root)
    for k, L in plan.items():
        F, O = ix[f'B_{k}_Foot'], ix[f'B_{k}_Toe0']; A = p[:, F].copy(); QF, QT = R[:, F] @ BR[F].T, R[:, O] @ BR[O].T
        for c in L:
            for i, (u, a, b_) in enumerate(zip(up, toe, back), 1): j = (c[1] + i) % m; A[j, 2] += u; A[j, 1] += b_; ax = QT[j] @ X; QT[j] = rv(-ax * math.radians(a)) @ QT[j]
        A[-1], QT[-1] = A[0], QT[0]; R, over = FEET.ik(R, root, k, A, QF, QT); print('release', k, 'too short mm', (over.max() * 1e3).round(1))
    return R
def put(name, R, root, plan=None, loop=False, left=OPEN, knee=None, floor_=False, close=1., tw=None, **tl):
    if plan: R, root = FEET.apply(name, R, root, plan, STRIDE[name] / (len(R) - 1) if name in STRIDE else 0., push=PUSH.get(name, (0., 6)), fade=dict(Walking=8).get(name, 6), knee=knee)
    if name in calm.CALM: R, root = calm.calm(name, R, root, FEET, fk)
    if plan: R = seat(name, R, root, plan, loop)
    if name == 'Walking': R = swing(R, root, dict(L=(6, 17), R=(17, 28)))
    if name in RELEASE: R = release(R, root, plan, *RELEASE[name])
    calm_toes(R, plan, loop, (.97, .84, .60, .34, .12) if name == 'Sprint' else (.72, .42, .16))
    if name == 'Walking':                                  # a claw that would scratch the floor at toe-off: the toes are turned up
        for k in 'LR':
            fm = (np.array(PARTS)[part] == 'ToeClaws') & (V[:, 0] * (1 if k == 'L' else -1) > 0); j = ix[f'B_{k}_Toe0']
            for _ in range(4): z = skin(R, fk(R, root), fm)[..., 2].min(1); R[:, j] = rv(np.outer(-np.maximum(0, .0025 - z) / .10, X)) @ R[:, j]
    fingers(R, 'R', GRIP[None] * np.reshape(close, (-1, 1, 1)), hold=close); left = left if np.ndim(left) == 3 else left[None]; fingers(R, 'L', left); ro = rolls(R, .30)
    if tw is not False: tail(R, root, loop, w=tw, **tl)
    if loop: R[-1], root[-1] = R[0], root[0]
    p = fk(R, root); CL[name + '|R'], CL[name + '|p'] = R, p; z = skin(R, p)[..., 2]; js = ('B_Pelvis', 'B_Spine2', 'B_Head', 'B_R_Hand', 'B_L_Hand'); st = np.linalg.norm(np.diff(p[:, [ix[x] for x in js]], axis=0), axis=2) * 1000; tip = p[:, SWD] + R[:, SWD][:, :, 1] * TIPY
    dg = {x[2:]: int(np.degrees(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1, ix[x]], R[1:, ix[x]])).magnitude()).max()) for x in ('B_R_Hand', 'B_L_Hand', 'B_R_UpperArm', 'B_Head', 'B_L_Calf', 'B_R_Calf')}
    INFO[name] = {'s': round((len(R) - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'max mm/frame pelvis chest head RH LH': st.max(0).round().astype(int).tolist(), 'deg/frame': dg, 'wrist': (int(bend(R, 'R').min()), int(bend(R, 'R').max())), 'tip low mm': round(tip[:, 2].min() * 1000), 'rolls': ro}
def donor(src, s, gain=1., ref=0.):
    """The donor's trunk laid on the stand: R, root (metres away from the stand), and his own arms as they are."""
    c = load(src); D, r = sample(c, s); D0, r0 = sample(c, np.array([ref])); R, root = rest(len(s))
    for x in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head'): i = ix[x]; R[:, i] = rv(Ro.from_matrix(D[:, i] @ D0[0, i].T).as_rotvec() * gain) @ S0[i]
    for k in 'LR':
        i = ix[f'B_{k}_Clavicle']; Q = Ro.from_matrix(np.einsum('nji,njk->nik', D[:, CH], D[:, i]) @ (D0[0, CH].T @ D0[0, i]).T).as_rotvec() * .7; R[:, i] = R[:, CH] @ rv(Q) @ S0[CH].T @ S0[i]
        for j in KIDS[i]: R[:, j] = R[:, par[j]] @ S0[par[j]].T @ S0[j]
    for j in KIDS[HD]: R[:, j] = R[:, par[j]] @ S0[par[j]].T @ S0[j]
    for i in range(8): R[:, ix[f'Tail{i}']] = S0[ix[f'Tail{i}']]
    return R, root + (r - r0) * gain, D
ARM = ('UpperArm', 'Forearm', 'Hand')
def arms_of(R, D, k, w):                                   # the donor's own arm (direction in the room), w = share of the rest
    for x in ARM[:2]: i = ix[f'B_{k}_{x}']; R[:, i] = slerpR(D[:, i], R[:, i], w)
    i = ix[f'B_{k}_Hand']; R[:, i] = R[:, par[i]] @ (rel('B_L_Hand', 'B_L_Forearm') if k == 'L' else BR[par[i]].T @ BR[i]); follow(R, f'B_{k}_Hand')
def donor_blade(src, s, bone=' R Hand'):
    d = np.load(P / f'work/donors/{src}.npz'); h = next(i for i, x in enumerate(d['names']) if str(x).endswith(bone)); return unit(np.stack([np.interp(s, d['t'], d['R'][:, h, a, 1]) for a in range(3)], 1))
def ends(R, root, w):
    for i in range(NJ): R[:, i] = slerpR(R[:, i], np.repeat(S0[i][None], len(R), 0), w)
    return R, mix(root, np.repeat(s0[None], len(R), 0), w)
import itertools
ONLY = [a for a in sys.argv[1:] if '=' not in a]; wanted = lambda k: not ONLY or k in ONLY
if ONLY and (P / 'work/clips.npz').exists(): CL.update(np.load(P / 'work/clips.npz').items())
def edges_from(R, root, b, t, e0=None):
    """the way the edge looks: along the blade's own travel where it is fast, else as at rest carried along"""
    n = len(t); p = fk(R, root)[:, HR]; v = np.gradient(p + b * .5, t, axis=0); v -= (v * b).sum(1)[:, None] * b; sp = np.linalg.norm(v, axis=1); return unit(v), sp
def swordhand(R, root, b, t, fast=(2.5, 6.), limit=42., rest_edge=None, turn_max=70.):
    """Hand and sword: the blade along b, the edge on its own way when it is fast; between, the hand keeps the turn it takes most easily against the forearm."""
    n = len(t); f = -R[:, ix['B_R_Forearm']][:, :, 0]; e = f if rest_edge is None else rest_edge; easy = unit(e - (e * b).sum(1)[:, None] * b); v, sp = edges_from(R, root, b, t); a = np.arctan2((np.cross(easy, v) * b).sum(1), (easy * v).sum(1)); a = np.where(np.abs(a) > math.pi / 2, a - np.sign(a) * math.pi, a) if False else a
    a = np.clip(a, -math.radians(turn_max), math.radians(turn_max)) * ss(*fast, sp); a = gaussian_filter1d(a, 1.1, mode='nearest'); e = ein(rv(b * a[:, None]), easy); w = blade(R, b, e, limit); return np.degrees(a), w
# ---------------------------------------------------------------- Standing: hunched and ready; slow breath, two sniffs, a look aside, the tail swings
if True:
    T = 3.0; n = 91; t = np.linspace(0, T, n); ph = 2 * math.pi * t / T; R, root = rest(n); br = np.sin(ph); b2 = np.sin(ph - .7) - math.sin(-.7); sw_ = np.sin(ph - 1.1); sw_ -= sw_[0]
    root[:, 0] += .007 * sw_; root[:, 2] -= .0035 * (1 - np.cos(ph)); spin(R, 'B_Pelvis', y=.5 * sw_); spin(R, 'B_Spine1', x=-.7 * b2, y=-.4 * sw_); spin(R, 'B_Spine2', x=-1.1 * b2, z=.8 * sw_)
    for k, q in (('L', 1), ('R', -1)): spin(R, f'B_{k}_Clavicle', y=-q * .9 * b2)
    sn = lambda c, d: np.exp(-((t - c) / d) ** 2); head(R, 1., nod=1.9 * (sn(.95, .15) + sn(1.42, .15)) + .5 * br, side=2.6 * (ss(.3, .9, t) - ss(1.7, 2.4, t)), chest=.3)
    hand_to(R, root, 'R', H0 * M_ + np.outer(b2, [.001, 0, .005]), PO0['R']); hand_to(R, root, 'L', HL0 * M_ + np.outer(b2, [.002, .002, .005]), PO0['L']); left_from(R, 0); blade(R, unit(B0 * M_ + np.outer(b2, [.004, 0, .010])), E0); jaw(R, 1.4 * b2 + 2.5 * (sn(.95, .15) + sn(1.42, .15)), 3. * sn(1.2, .22))
    put('Standing', R, root, dict(L=[(0, n - 1, FX['L'])], R=[(0, n - 1, FX['R'])]), True, left=OPEN[None] + (np.outer(b2, [1, 1, 1])[:, None] * 1.6), knee=dict(L=0 * t, R=0 * t), sway=np.c_[12 * np.sin(ph - .4), 5 * np.sin(ph + .9)])
    S0, s0 = CL['Standing|R'][0].copy(), CL['Standing|p'][0, 0].copy(); P0 = CL['Standing|p'][0]; H0, HL0 = P0[HR] * M_, P0[HL] * M_; B0 = S0[SWD][:, 1] * M_; E0 = S0[SWD][:, 0]; PO0 = {s: pole_of(S0[None], s0[None], s)[0] for s in 'LR'}
SL, SR = FX['L'], FX['R']; FULL = lambda n: dict(L=[(0, n - 1, SL)], R=[(0, n - 1, SR)])
TS = lambda t, ks: keys(t, ks, 1.)
hands = lambda t, ks: keys(t, [(a, np.ravel(b)) for a, b in ks], .8).reshape(-1, 4, 3)
def polar(R, root, s, ks, t):
    """a hand's way as angles about its own shoulder: (time, side + = to his left, above level, reach m)"""
    q = keys(t, [(k[0], k[1:]) for k in ks], .7); a, e = np.radians(q[:, 0]), np.radians(q[:, 1]); o = fk(R, root)[:, ix[f'B_{s}_UpperArm']]; return o + np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], 1) * q[:, 2:]
def even(R, root, s, H, PK, sig=2.6, pin=3, lead=1.4):
    """the elbow's side about the line shoulder-hand, its turn spread evenly over the frames: no upper arm that spins on the spot"""
    o = fk(R, root)[:, ix[f'B_{s}_UpperArm']]; d = unit(H - o); q = unit(PK - (PK * d).sum(1)[:, None] * d); e = [q[0]]
    for i in range(1, len(d)): v = minrot(d[i - 1], d[i]) @ e[-1]; e.append(unit(v - (v @ d[i]) * d[i]))
    e = np.array(e); f = np.cross(d, e); a = np.unwrap(np.arctan2((q * f).sum(1), (q * e).sum(1))); i = np.arange(len(a)); k = np.minimum(ss(0, pin * 2, i), ss(len(a) - 1, len(a) - 1 - pin * 2, i)); a = a * (1 - k) + gaussian_filter1d(np.interp(i + lead, i, a), sig, mode='nearest') * k; return np.cos(a)[:, None] * e + np.sin(a)[:, None] * f
def pol0(s): v = (P0[ix[f'B_{s}_Hand']] - P0[ix[f'B_{s}_UpperArm']]) * M_; r = np.linalg.norm(v); return (math.degrees(math.atan2(v[0], v[1])), math.degrees(math.asin(v[2] / r)), r)
# ---------------------------------------------------------------- Attack
def audition(name, src, warp, eb=.10, eo=.30, gain=.95, steps=None):
    """a donor's blow as it is, on his stand: trunk, both arms, blade; only the edge and the wrist are ours"""
    T = warp[-1][0]; n = round(T * 30) + 1; t = np.linspace(0, T, n); s = gaussian_filter1d(np.interp(t, *zip(*warp)), .8, mode='nearest'); R, root, D = donor(src, s, gain); w = np.maximum(1 - ss(0, eb, t), ss(T - eo, T, t)); arms_of(R, D, 'R', w); arms_of(R, D, 'L', w); head(R, 1., chest=.12); b = unit(mix(gaussian_filter1d(donor_blade(src, s), .7, axis=0, mode='nearest'), np.repeat((B0 * M_)[None], n, 0), w)); swordhand(R, root, b, t); jaw(R, 14 * ss(.3, .6, t) * (1 - ss(T - .5, T - .1, t)))
    put(name, R, root, steps or FULL(n), knee=dict(L=0 * t, R=0 * t), tw=np.maximum(1 - ss(0, .2, t), ss(T - .35, T, t)))
if wanted('Audition') and ONLY:
    audition('AudBack', 'o_w3', [(0, 0), (.50, .27), (.80, .385), (1.0, .50), (1.5, 1.0)]); audition('AudLevel', 'b_w7', [(0, 0), (.50, .30), (.80, .49), (1.05, .72), (1.6, 1.3)]); audition('AudFore', 'o_w1', [(0, 0), (.50, .25), (.80, .38), (1.0, .50), (1.5, .9)])
def relax_to_end(R, t, a, b):
    """from time a to b the hand goes back to its rest against the forearm by the shortest way; the blade rides along"""
    j = ix['B_R_Forearm']; q = np.einsum('nji,njk->nik', R[:, j], R[:, HR]); k = int(np.searchsorted(t, a)); w = ss(a, b, t); i = np.arange(len(t)) >= k; e = np.einsum('nij,njk->nik', np.repeat(S0[j].T[None], 1, 0), S0[HR][None])[0]; q[i] = slerpR(np.repeat(q[k:k + 1], i.sum(), 0), np.repeat(e[None], i.sum(), 0), w[i]); R[:, HR] = np.einsum('nij,njk->nik', R[:, j], q); follow(R, 'B_R_Hand')
def clear_jaw(name, f0, f1, f2, f3, down=17., out=12., neck=10., nod=5., side=5.):
    """the raised shoulder stood under the jaw: with the look 25 to 35 degrees to his right the cheek went into the upper arm (panel 2, T2). Between the frames f0 and f3 (full from f1 to f2) the shoulder sinks and goes outwards, neck and chin rise, the face looks a little to the left; hand and sword keep place and direction, every other frame stays as it was"""
    R0, p0 = CL[name + '|R'], CL[name + '|p']; R = R0.copy(); root = p0[:, 0]; f = np.arange(len(R)); w = ss(f0, f1, f) * ss(f3, f2, f); H = p0[:, HR]; js = [HR] + KIDS[HR]; RH = R0[:, js].copy(); pole = pole_of(R0, root, 'R'); T_ = lambda n, ax, g: turn(R, n, rv(np.outer(np.radians(g) * w, ax)))
    T_('B_R_Clavicle', Z, -out); T_('B_R_Clavicle', X, down); T_('B_Neck', X, -neck); T_('B_Head', X, neck)
    for x in ('B_Neck', 'B_Head'): T_(x, X, -nod * .5); T_(x, Z, side * .5)
    over = two(R, fk(R, root), 'R', 'arm', H, pole); R[:, js] = RH; rolls(R, .30); k = w > 0; R[~k] = R0[~k]; p = fk(R, root); p[~k] = p0[~k]; CL[name + '|R'], CL[name + '|p'] = R, p; print('clear_jaw: frames', np.flatnonzero(k)[[0, -1]], 'hand off mm', (np.linalg.norm(p[:, HR] - H, axis=1).max() * 1e3).round(2), 'reach left mm', round(float(-over[k].max() * 1e3)))
WU = [(.50, 62.7, -5.5, .510), (.57, 80.2, -3, .512), (.625, 97.2, -13.5, .535), (.675, 73.8, -16.3, .550)]      # the hand's loop over his left shoulder: outwards, up, back over and into the blow without a rest
SHL, SID = 23., -7.; LUNGE = .32      # metres the front foot steps forward; it lands with the hit (frame 17, .567 s)
if wanted('Attack'):
    # the sprite's backhand, 28 December: short and hard (the user: "low energy"). The keys of arm, blade and trunk run on their own clock u; CLOCK lays it on the clip's seconds: a quick deep coil, a hang of two frames, the cut in four, a run-on, home. Hips, chest: o_w3
    from scipy.interpolate import PchipInterpolator
    n = 38; T = (n - 1) / 30; CLOCK = np.array([(0, 0), (.10, .17), (.20, .37), (.30, .545), (.3667, .612), (.4333, .668), (.50, .745), (.5667, .831), (.6333, .945), (.70, 1.03), (.7667, 1.085), (.8667, 1.18), (1.0, 1.36), (1.1333, 1.57), (T, 1.7)]); t = PchipInterpolator(*CLOCK.T)(np.arange(n) / 30); fr_ = lambda u: float(np.interp(u, CLOCK[:, 1], CLOCK[:, 0])) * 30
    K = lambda ks, sig=.7: keys(t, ks, sig)
    s = np.interp(t, *zip((0, 0), (.20, .085), (.48, .235), (.58, .275), (.67, .325), (.80, .405), (.92, .49), (1.10, .58), (1.42, .76), (1.7, 1.0))); s = gaussian_filter1d(s, .7, mode='nearest'); s[0], s[-1] = 0, 1; R, root, D = donor('o_w3', s, .82)
    root = s0 + (root - s0) * [.55, .8, .2] + K([(0, (0, 0, 0)), (.30, (-.025, -.070, -.110)), (.54, (-.030, -.105, -.172)), (.63, (-.020, -.060, -.172)), (.70, (.005, .070, -.135)), (.831, (.030, .235, -.075)), (.97, (.045, .310, -.030)), (1.18, (.030, .215, .005)), (1.45, (.005, .050, 0)), (1.62, (0, 0, 0)), (1.7, (0, 0, 0))]) * M_
    lean = K([(0, 0), (.30, 10), (.54, 15), (.64, 9), (.80, -13), (.96, -23), (1.10, -23), (1.44, -8), (1.7, 0)]); hip = K([(0, 0), (.25, 6), (.50, 12), (.60, 6), (.72, -8), (.90, -14), (1.12, -13), (1.5, 0), (1.7, 0)]); yaw = K([(0, 0), (.20, 9), (.42, 27), (.60, 36), (.70, 20), (.80, -6), (.98, -26), (1.12, -27), (1.52, 0), (1.7, 0)])
    spin(R, 'B_Pelvis', z=hip); spin(R, 'B_Pelvis', x=lean * .35); spin(R, 'B_Spine', x=lean * .25); spin(R, 'B_Spine1', x=lean * .25); spin(R, 'B_Spine2', x=lean * .15); spin(R, 'B_Spine1', z=yaw * .5); spin(R, 'B_Spine2', z=yaw * .5)
    drop = K([(0, 0), (.70, 0), (.90, SHL), (1.22, SHL), (1.55, 0), (1.7, 0)]); turn(R, 'B_L_Clavicle', rv(fr(R, CH) @ [0, 1., 0] * np.radians(drop)[:, None]))      # on the run-on the free shoulder comes up under the jaw: it sinks, so the look may turn (look_range.py)
    thrust = K([(0, 0), (.45, -6), (.62, -6), (.80, 14), (.97, 18), (1.2, 8), (1.55, 0), (1.7, 0)])      # the neck stretches towards the victim with the cut
    head(R, 1., nod=K([(0, 0), (.22, 5), (.5, 17), (.66, 17), (.85, 11), (1.05, 12), (1.4, 5), (1.7, 0)]), side=K([(0, 0), (.45, -4), (.70, -3), (.9, SID), (1.2, SID), (1.5, 0), (1.7, 0)]), chest=.10); turn(R, 'B_Neck', rv(np.outer(np.radians(thrust), X))); turn(R, 'B_Head', rv(np.outer(np.radians(-thrust), X)))
    p_ = pol0('R'); HK = polar(R, root, 'R', [(0, *p_), (.14, 20, -37, .565), (.28, 40, -23, .515), (.40, 53, -14, .487), *WU, (.71, 54, -11, .54), (.75, 36, -28, .556), (.80, 10, -32, .59), (.85, -20, -24, .625), (.90, -45, -12, .62), (.965, -75, -4, .62), (1.03, -92, 8, .615), (1.09, -99, 12, .61), (1.15, -95, 5, .605), (1.22, -81, -10, .60), (1.31, -56, -26, .585), (1.42, -28, -37, .57), (1.54, -8, -41, p_[2]), (1.65, *p_), (1.7, *p_)], t)      # up to the left shoulder in a loop, across, out to the right, round and home: it never stands
    PK = unit(keys(t, [(0, tuple(PO0['R'])), (.34, (-.55, -.15, -.80)), (.58, (-.50, -.45, -.75)), (.72, (-.12, -.45, -.86)), (.83, (.46, -.15, -.86)), (.89, (.42, .10, -.88)), (1.04, (.15, .30, -.93)), (1.25, (-.10, .20, -.97)), (1.58, tuple(PO0['R'])), (1.7, tuple(PO0['R']))], .8)); hand_to(R, root, 'R', HK, even(R, root, 'R', HK, PK))
    b = dirs(t, [(0, *ang(B0)), (.14, 86, 54), (.28, 110, 55), (.40, 134, 51), (.50, 152, 43), (.58, 164, 33), (.63, 159, 27), (.67, 138, 25), (.71, 118, 24), (.75, 88, 20), (.79, 57, 14), (.83, 14, 9), (.87, -12, 5), (.91, -36, 3), (.965, -59, 5), (1.03, -77, 12), (1.09, -84, 18), (1.7, -84, 18)]); a_, w_ = swordhand(R, root, b, t, turn_max=45., fast=(4., 8.)); relax_to_end(R, t, 1.09, 1.64); print('edge turn', a_.round().astype(int).tolist(), '\nwrist wanted', w_.round().astype(int).tolist())
    l_ = pol0('L'); HK = polar(R, root, 'L', [(0, *l_), (.30, l_[0] + 14, l_[1] - 12, l_[2]), (.56, l_[0] + 22, l_[1] - 16, l_[2] + .02), (.72, l_[0] + 14, l_[1] - 4, .50), (.88, 62, -22, .555), (1.05, 58, -20, .565), (1.28, 48, -30, .52), (1.58, *l_), (1.7, *l_)], t); hand_to(R, root, 'L', HK, unit(keys(t, [(0, tuple(PO0['L'])), (.85, (.25, .75, -.60)), (1.1, (.25, .75, -.60)), (1.58, tuple(PO0['L'])), (1.7, tuple(PO0['L']))], .8))); left_from(R, 0)
    jaw(R, K([(0, 0), (.45, 2), (.64, 4), (.74, 22), (.831, 34), (1.02, 34), (1.28, 14), (1.6, 0), (1.7, 0)]), K([(0, 0), (.45, 24), (1.1, 24), (1.6, 0), (1.7, 0)]))
    heel = K([(0, 0), (.58, 0), (.72, 14), (.86, 26), (1.05, 24), (1.30, 6), (1.45, 0), (1.7, 0)]); i_ = ix['B_R_Foot']; q_ = R[:, i_] @ BR[i_].T; f_ = q_ @ FEET.fd['R']; turn(R, 'B_R_Foot', rv(unit(np.cross(f_, -Z)) * np.radians(heel)[:, None]))      # the rear foot pushes: its heel comes up
    L1 = (SL[0] + .015, SL[1] - LUNGE, SL[2] * .6); put('Attack', R, root, dict(L=[(0, 9, SL, .075), (17, 24, L1, .05), (33, n - 1, SL)], R=[(0, n - 1, SR)]), left=hands(t, [(0, OPEN), (.5, CLAW), (.85, SPREAD), (1.1, SPREAD), (1.6, OPEN), (1.7, OPEN)]), knee=dict(L=0 * t, R=0 * t), tw=np.maximum(1 - ss(0, .15, t), ss(1.42, 1.7, t)), sway=K([(0, (0, 0)), (.28, (-18, 6)), (.55, (-32, 12)), (.68, (-20, 20)), (.86, (62, 28)), (1.0, (68, 12)), (1.20, (10, 2)), (1.40, (-20, 0)), (1.6, (0, 0)), (1.7, (0, 0))]))      # the tail is the counterweight
    clear_jaw('Attack', fr_(.225), fr_(.398), fr_(.588), fr_(.726))
# ---------------------------------------------------------------- gaits: a long, low stalking stride; the donor's legs, his trunk's turns about our hunched stand; the sword arm swings from level at the hip to raised before him
def gait(name, src, T, plan, legs, lean, drop, rh, lh, blade_, trunk=.8, narrow=3., phase=0., hd=0., jw=0., tl=1., sway=6., wide=0., turn_=1., clav=.5):
    if not wanted(name): return
    c = load(src); ts = c['t'][-1]; n = round(T * 30) + 1; m = n - 1; t = np.linspace(0, T, n); D, r = sample(c, t / T * ts); w = ss(.80, 1., t / T); e = Ro.from_matrix(D[-1] @ D[0].transpose(0, 2, 1)).as_rotvec()
    for i in range(NJ): D[:, i] = rv(-np.outer(w, e[i])) @ D[:, i]
    r = r - np.outer(w, r[-1] - r[0]); r = r - r[:-1].mean(0); R, root = rest(n); one = np.ones(n)
    for x in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head'):
        i = ix[x]; M = Ro.from_matrix(D[:-1, i]).mean(); G = BR[i]; v = (Ro.from_matrix(D[:, i]) * M.inv()).as_rotvec() * trunk * [1, 1, turn_]; k = dict(B_Pelvis=.25, B_Spine=.55, B_Spine1=.8, B_Spine2=1., B_Neck=.5, B_Head=0.)[x]; R[:, i] = rv(v) @ rv(X * math.radians(lean * k)) @ G
    for j in range(NJ):
        if NM[j] not in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head') and not NM[j].startswith('Tail'): R[:, j] = R[:, par[j]] @ S0[par[j]].T @ S0[j] if 'Clavicle' not in NM[j] and 'Ear' not in NM[j] and NM[j] != 'B_Jaw' else R[:, par[j]] @ BR[par[j]].T @ BR[j]
    for k, q in (('L', -1), ('R', 1)):
        for x in ('Thigh', 'Calf', 'Foot', 'Toe0'):
            i = ix[f'B_{k}_{x}']; M = Ro.from_matrix(D[:-1, i]).mean(); R[:, i] = rv(Y * math.radians(-q * narrow * (1 if x in ('Thigh', 'Calf') else .25))) @ (Ro.from_rotvec((Ro.from_matrix(D[:, i]) * M.inv()).as_rotvec() * legs) * M).as_matrix()
    root = Bp[0] + r * [1, .6, 1]; root[:, 0] = r[:, 0]; z = low(R, root, SOLE); root[:, 2] -= smooth_t(z, 1.2, True) if name == 'Walking' else np.percentile(z, 4); root[:, 2] -= drop
    p = fk(R, root); d = -(p[:, ix['B_L_Foot'], 1] - p[:, ix['B_R_Foot'], 1]); h = np.fft.rfft(d[:-1]); a = 2 * math.pi * np.arange(n) / m + np.angle(h[1]); f_ = np.cos(a - phase); g_ = np.cos(a - phase - .55); h2 = np.cos(2 * (a - phase))      # + = left foot ahead = right hand ahead
    side_ = lambda k: np.einsum('nij,j->ni', rv(Ro.from_matrix(fr(R, CH)).as_rotvec() * [0, 0, .5]), P0[0] * 0) + root * [1, 1, 0] - [0, 0, 0]
    pr = lambda q: np.outer(one, (np.array(q[0]) + np.array(q[1])) / 2) + np.outer(f_, (np.array(q[0]) - np.array(q[1])) / 2) + np.outer(1 - h2, np.array(q[2]) / 2)
    pl = lambda q: np.outer(one, (np.array(q[0]) + np.array(q[1])) / 2) - np.outer(f_, (np.array(q[0]) - np.array(q[1])) / 2) + np.outer(1 - h2, np.array(q[2]) / 2)
    o0 = root - Bp[0]; hand_to(R, root, 'R', pr(rh) * M_ + o0 * [1, 0, 1], unit([-.45, .75, -.45])); hand_to(R, root, 'L', pl(lh) * M_ + o0 * [1, 0, 1], unit([.45, .75, -.45])); left_from(R, 0)
    q0, q1 = blade_; el = np.radians((q0[1] + q1[1]) / 2 + (q0[1] - q1[1]) / 2 * g_); az = np.radians((q0[0] + q1[0]) / 2 + (q0[0] - q1[0]) / 2 * g_); b = np.stack([np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)], 1); blade(R, b, np.stack([.25 * one, -.55 * np.sin(el), -np.cos(el)], 1))
    head(R, 1., nod=hd, chest=.10); jaw(R, jw + 1.5 * h2, 6 if name != 'Walking' else 0)
    put(name, R, root, plan, True, left=CLAW * .55 + OPEN * .45, sway=np.c_[sway * np.cos(a - phase + .6) + (4 if name == 'Walking' else 8), 9 * h2 + (3 if name == 'Walking' else 12)], k=tl)
gait('Walking', 'o_walk', .73333, dict(L=[(18, 28, None)], R=[(7, 17, None)]), 1.40, 5., .035, ((-.27, .50, .93), (-.33, .02, .74), (-.01, 0, -.01)), ((.27, .56, 1.03), (.40, .10, .77), (.01, 0, -.02)), ((18, 38), (4, -4)), trunk=.75, narrow=4.0, phase=.25, hd=1., sway=24.)
gait('Running', 'o_run', .667, dict(L=[(7, 11, None)], R=[(17, 21, None)]), .96, 13., .03, ((-.24, .55, 1.03), (-.40, -.12, .90), (-.03, 0, -.04)), ((.24, .56, 1.05), (.42, -.14, .92), (.03, 0, -.05)), ((14, 34), (-2, 6)), trunk=.8, narrow=-.6, phase=.1, hd=4., jw=6., sway=34., tl=.8)
gait('Sprint', 'o_run', .533, dict(L=[(6, 8, None)], R=[(14, 16, None)]), 1.05, 20., .03, ((-.23, .60, 1.06), (-.42, -.18, .92), (-.03, 0, -.04)), ((.23, .62, 1.08), (.44, -.20, .95), (.03, 0, -.05)), ((12, 30), (-2, 4)), trunk=.85, narrow=-.8, phase=.1, hd=6., jw=9., sway=32., tl=.8)
# ---------------------------------------------------------------- Hit and Fidget
if wanted('Hit'):
    n = 25; T = .8; t = np.linspace(0, T, n); s = np.interp(t, (0, .10, .24, .44, .80), (.12, .24, .40, .62, 1.1)); R, root, D = donor('o_hit2', s, .55, ref=.12); w = np.maximum(1 - ss(0, .06, t), ss(.42, .78, t)); q = 1 - w
    R, root = ends(R, root, np.maximum(1 - ss(0, .05, t), ss(.40, .78, t))); root = s0 + (root - s0) * [.6, .7, .18]; im = keys(t, [(0, 0), (.09, 1), (.19, 1.), (.32, .66), (.52, .14), (.67, -.05), (.8, 0)], .7); i2 = keys(t, [(0, 0), (.08, -.25), (.20, 1), (.30, .95), (.46, .30), (.62, -.06), (.8, 0)], .7)      # i2: head and hands follow two frames later
    spin(R, 'B_Pelvis', x=-9 * im, z=-5 * im); spin(R, 'B_Spine1', x=-17 * im, y=-7 * im, z=-9 * im); spin(R, 'B_Spine2', x=-13 * im, z=-8 * im); root += np.outer(im, [-.012, .100, -.050]); spin(R, 'B_R_Clavicle', y=9 * im); spin(R, 'B_L_Clavicle', y=-9 * im); head(R, .6 * q + .4, nod=40 * i2, side=-12 * i2, chest=.4)
    hand_to(R, root, 'R', H0 * M_ + np.outer(im * .5 + i2 * .5, [-.43, .30, .07]), unit(PO0['R'] + np.outer(i2, [-.5, .3, 0]))); hand_to(R, root, 'L', HL0 * M_ + np.outer(im * .4 + i2 * .6, [.12, .16, .29]), PO0['L']); left_from(R, 0); b0 = ang(B0); swordhand(R, root, dirs(t, [(0, *b0), (.10, b0[0] - 45, b0[1] + 18), (.22, b0[0] - 92, b0[1] + 8), (.34, b0[0] - 84, b0[1] - 10), (.52, b0[0] - 34, b0[1] - 8), (.70, *b0), (.8, *b0)]), t, rest_edge=np.repeat(E0[None], n, 0), fast=(90, 99)); jaw(R, 26 * i2, 28 * im)
    put('Hit', R, root, FULL(n), left=hands(t, [(0, OPEN), (.12, SPREAD), (.32, SPREAD), (.7, OPEN), (.8, OPEN)]), knee=dict(L=0 * t, R=0 * t), tw=np.maximum(1 - ss(0, .08, t), ss(.6, .8, t)), k=1.2, sway=TS(t, [(0, (0, 0)), (.09, (-26, 24)), (.24, (30, 14)), (.42, (-18, 4)), (.60, (6, 0)), (.8, (0, 0))]))
if wanted('Fidget'):
    # he smells something: the head goes out and round, he rubs his snout with the free claw as rats do, and settles
    T = 3.0; n = 91; t = np.linspace(0, T, n); R, root = rest(n); a = ss(.10, .55, t) * (1 - ss(1.0, 1.45, t)); u = ss(1.05, 1.55, t) * (1 - ss(2.35, 2.9, t)); sn = lambda c, d: np.exp(-((t - c) / d) ** 2)
    root += np.outer(a, [.020, -.030, -.012]) + np.outer(u, [-.008, .015, -.018]); spin(R, 'B_Pelvis', z=4 * a - 4 * u, y=-1. * a); spin(R, 'B_Spine1', x=3 * a + 1 * u, z=7 * a - 7 * u); spin(R, 'B_Spine2', x=2 * a + 1 * u, z=6 * a - 6 * u)
    rub = np.sin(2 * math.pi * (t - 1.55) / .42) * ss(1.45, 1.6, t) * (1 - ss(2.2, 2.35, t)); head(R, 1., side=26 * a - 5 * u + 2.5 * rub, nod=9 * a + 3 * (sn(.55, .09) + sn(.78, .09)) - 4 * u + 2.0 * rub, chest=.6)
    hand_to(R, root, 'R', H0 * M_ + np.outer(np.maximum(a, ss(.5, .9, t) * (1 - ss(1.6, 2.3, t))), [-.055, .01, -.07]) + np.outer(u, [-.08, .03, -.07]), PO0['R']); blade(R, dirs(t, [(0, *ang(B0)), (.5, ang(B0)[0] + 12, ang(B0)[1] - 18), (1.0, ang(B0)[0] + 12, ang(B0)[1] - 20), (1.6, ang(B0)[0] - 72, 4), (2.2, ang(B0)[0] - 72, 3), (2.85, *ang(B0)), (3., *ang(B0))], 1.), np.repeat(E0[None], n, 0))
    p = fk(R, root); Q = fr(R, HD); at = lambda q: p[:, HD] + ein(Q, np.asarray(q) * M_ - Bp[HD]); nose = at(np.c_[.170 + .0 * t, .630 + .018 * rub, 1.130 + .030 * rub]); air = keys(t, [(0, tuple(HL0)), (.75, tuple(HL0)), (1.12, (.42, .40, 1.00)), (1.50, (.20, .56, 1.08)), (2.2, (.16, .58, 1.10)), (2.55, (.40, .38, 1.00)), (2.88, tuple(HL0)), (3., tuple(HL0))], 1.) * M_; k = ss(1.10, 1.58, t) * (1 - ss(2.15, 2.6, t)); hand_to(R, root, 'L', mix(air, nose, k), unit(mix(np.tile(PO0['L'], (n, 1)), np.tile(unit([.75, .35, -.60]), (n, 1)), k)))
    j, h = ix['B_L_Forearm'], HL; rest_ = R[:, j] @ rel('B_L_Hand', 'B_L_Forearm'); lefthand(R, mix(-R[:, j][:, :, 0], unit([-.55, -.25, .55]), .45 * np.ones(n)), [-.55, .75, .30]); R[:, h] = slerpR(rest_, R[:, h], k); follow(R, 'B_L_Hand'); jaw(R, 3 * (sn(.55, .09) + sn(.78, .09)) - 5 * u, 8 * a + 12 * u)
    R, root = ends(R, root, np.maximum(1 - ss(0, .12, t), ss(2.82, 2.98, t))); put('Fidget', R, root, FULL(n), left=hands(t, [(0, OPEN), (1.1, OPEN), (1.55, CLAW * .7), (2.2, CLAW * .7), (2.7, OPEN), (3., OPEN)]), knee=dict(L=0 * t, R=0 * t), tw=np.maximum(1 - ss(0, .3, t), ss(2.5, 3.0, t)), sway=np.c_[24 * np.sin(2 * math.pi * t / 1.5), 5 * np.sin(2 * math.pi * t / 3)], k=1.)
# ---------------------------------------------------------------- Death: thrown on his back, legs and arms fly up, back, head and arms land, the legs sink; at rest everything lies on the floor
own = W.argmax(1); JM = lambda *q: np.isin(own, [ix[x] for x in q]); FIN = lambda k: [x for x in NM if x.startswith(f'B_{k}_Finger')]; TRK = JM('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2'); LEGJ = ('Thigh', 'Calf', 'Foot', 'Toe0')
def corpse():
    """the pose at rest: every part is turned at its own joint until it touches the floor"""
    from scipy.optimize import brentq
    R = BR.copy(); root = np.array([0, 0, .16]); G = .0015; swv = np.vstack([np.load(P / f'work/parts/{q}.npz')['lv'] for q in ('SwBlade', 'SwGrip', 'SwCollar', 'SwPommel')])
    def tq(n, a, ax): Q = rv(np.asarray(ax, float) * math.radians(a)); js = [ix[n]] + KIDS.get(ix[n], []); R[js] = np.einsum('ij,njk->nik', Q, R[js])
    lo = lambda m: float(skin(R[None], fk(R[None], root[None]), m)[0, :, 2].min())
    def touch(n, ax, m, span=60, at=G):
        keep = R.copy()
        def f(a): R[:] = keep; tq(n, a, ax); return lo(m) - at
        a = np.linspace(-span, span, 41); y = np.array([f(x) for x in a]); k = np.flatnonzero(np.sign(y[:-1]) != np.sign(y[1:]))
        if not len(k): R[:] = keep; print('corpse: no contact', n, y[[0, 20, 40]].round(3)); return
        k = k[np.abs(a[k]).argmin()]; f(brentq(f, a[k], a[k + 1], xtol=1e-3))
    R[:] = np.einsum('ij,njk->nik', rv(Y * math.radians(5)) @ rv(X * math.radians(-97)), R)      # on his back, the head away from the victim, a little on his right side
    for n, a in (('B_Pelvis', 14), ('B_Spine', -11), ('B_Spine1', -13), ('B_Spine2', -10)): tq(n, a, X)
    tq('B_Neck', -26, X); tq('B_Head', -16, X); tq('B_Neck', 14, Y); tq('B_Head', 24, Y); ch, pe, hd = JM('B_Spine1', 'B_Spine2', 'B_Neck'), JM('B_Pelvis', 'B_Spine') & ~isp('Belt', 'Pouch', 'Stud', 'Strap'), JM('B_Head', 'B_L_Ear', 'B_R_Ear')
    root[2] -= lo(ch) - G; 
    for _ in range(6): root[2] -= lo(pe) - G; touch('B_Pelvis', X, ch, 40)
    root[2] -= min(lo(ch), lo(pe)) - G
    touch('B_Neck', X, hd | JM('B_Neck'), 80); touch('B_Head', X, hd, 60); p = fk(R[None], root[None])[0]; q = R[None].copy(); hp = p[ix['B_Pelvis']]
    # legs as in the sprite's corpse: the left knee stays up, the foot flat; the right one has slid out and lies long on the floor, the foot fallen outwards (panel 1, P7)
    A, QF, QT = FEET.stand('L', np.zeros(1), np.radians([16]), np.array([[hp[0] + .16, hp[1] - .45]])); q, over = FEET.ik(q, root[None], 'L', A, QF, QT, side=np.radians([26])); print('corpse leg L', over.round(3))
    i, kf, o0 = ix['B_R_Foot'], FEET.fd['R'], ix['B_R_Toe0']; f1 = unit(np.array([-.66, -.52, .54])); lg = unit(np.array([-.20, -.97, 0.])); u1 = unit(-lg - (-lg @ f1) * f1); M0 = np.stack([kf, Z, np.cross(kf, Z)], -1); M1 = np.stack([f1, u1, np.cross(f1, u1)], -1); QF = (M1 @ M0.T)[None]; LL = sum(np.linalg.norm(Bp[ix[f'B_R_{b_}']] - Bp[ix[f'B_R_{a_}']]) for a_, b_ in (('Thigh', 'Calf'), ('Calf', 'Foot'))); th = p[ix['B_R_Thigh']]; d_ = .955 * LL; an = np.array([[th[0] + lg[0] * d_, th[1] + lg[1] * d_, .062]]); q, over = FEET.ik(q, root[None], 'R', an, QF, QF, side=np.radians([-52])); print('corpse leg R', over.round(3)); R[:] = q[0]
    for _ in range(3): d = fk(R[None], root[None])[0]; u = unit((d[ix['B_R_Foot']] - d[ix['B_R_Thigh']]) * [1, 1, 0]); touch('B_R_Thigh', np.cross(u, Z), JM(*[f'B_R_{x}' for x in LEGJ[1:]]), 40)
    for _ in range(2): d = fk(R[None], root[None])[0]; u = unit((d[ix['B_R_Foot']] - d[ix['B_R_Calf']]) * [1, 1, 0]); touch('B_R_Calf', np.cross(u, Z), JM('B_R_Foot', 'B_R_Toe0'), 25)
    # arms on the floor, two-bone; hands: left palm up, right lets the sword lie flat beside it
    for k, w_, hz in (('L', (.42, -.16), .050), ('R', (-.24, -.47), .055)):
        s_ = 1 if k == 'L' else -1; q = R[None].copy(); p = fk(q, root[None]); sh = p[0, ix[f'B_{k}_UpperArm']]; two(q, p, k, 'arm', np.array([[sh[0] + w_[0], sh[1] + w_[1], hz]]), unit(np.array([[(.75 if k == 'R' else .55) * s_, .30 if k == 'R' else .75, -3. if k == 'R' else -.30]]))); R[:] = q[0]; i = ix[f'B_{k}_Hand']; R[i] = R[par[i]] @ BR[par[i]].T @ BR[i]
        for j in KIDS[i]: R[j] = R[par[j]] @ BR[par[j]].T @ BR[j]
        for _ in range(3): d = fk(R[None], root[None])[0]; u = unit((d[ix[f'B_{k}_Forearm']] - d[ix[f'B_{k}_UpperArm']]) * [1, 1, 0]); touch(f'B_{k}_UpperArm', np.cross(u, Z), JM(f'B_{k}_UpperArm', f'B_{k}_UpperArmTwist', f'B_{k}_Forearm') & (np.linalg.norm(V - Bp[ix[f'B_{k}_Forearm']], axis=1) < .10), 50); u = unit((d[i] - d[ix[f'B_{k}_Forearm']]) * [1, 1, 0]); touch(f'B_{k}_Forearm', np.cross(u, Z), JM(*TWN(k), f'B_{k}_Hand', *FIN(k)) if k == 'L' else JM(*TWN(k)), 50, .004)
    q = R[None].copy(); F_ = -R[ix['B_L_Forearm']][:, 0] * [1, 1, 0]; best = None
    for up in (1, -1):
        lefthand(q, F_, Z * up); tw = abs(float(twistang((R[ix['B_L_Forearm']].T @ q[0, HL] @ BR[HL].T @ BR[ix['B_L_Forearm']])[None])[0])); best = min(best, (tw, up)) if best else (tw, up)
    lefthand(q, F_, Z * best[1]); fingers(q, 'L', (CLAW * .5)[None]); R[:] = q[0]; print('left palm', best); d = fk(R[None], root[None])[0]; u = unit((d[HL] - d[ix['B_L_Forearm']]) * [1, 1, 0]); touch('B_L_Forearm', np.cross(u, Z), JM(*TWN('L'), 'B_L_Hand', *FIN('L')), 50)
    # sword hand: blade flat on the floor, pointing down along his side; the forearm rises just as much as the hand needs
    keep = R.copy(); best = None; e = unit(-R[ix['B_R_Forearm']][:, 0] * [1, 1, 0]); HM = JM('B_R_Hand', *FIN('R'))
    for face in (1, -1):
        for a in range(20, 106, 8):
            for sd in (1, -1):
                R[:] = keep; y_ = rv(Z * math.radians(a * sd)) @ e; M = np.stack([np.cross(y_, Z * face), y_, Z * face], -1); H_ = M @ ST.K_SW.T; bn = math.degrees(math.acos(np.clip(H_[:, 0] @ R[ix['B_R_Forearm']][:, 0], -1, 1))); tw = abs(math.degrees(float(twistang((R[ix['B_R_Forearm']].T @ H_ @ BR[HR].T @ BR[ix['B_R_Forearm']])[None])[0]))); c_ = bn + .35 * tw + 25 * (y_[1] > .5) + 90 * (y_[0] > -.25); best = min(best, (c_, face, a, sd, bn, tw), key=lambda v: v[0]) if best else (c_, face, a, sd, bn, tw)
    _, face, a, sd, bn, tw = best; print('corpse sword: wrist', round(bn), 'twist', round(tw), 'face', face, 'angle', a * sd)
    def set_(h, dip):
        R[:] = keep; d = fk(R[None], root[None])[0]; u = unit((d[HR] - d[ix['B_R_Forearm']]) * [1, 1, 0]); tq('B_R_Forearm', h, np.cross(u, Z)); y_ = rv(Z * math.radians(a * sd)) @ e; y_ = unit(y_ - Z * math.sin(math.radians(dip))); z_ = unit(Z * face - y_ * (y_[2] * face)); M = np.stack([np.cross(y_, z_), y_, z_], -1); R[HR] = M @ ST.K_SW.T; q = R[None].copy(); follow(q, 'B_R_Hand'); fingers(q, 'R', GRIP[None] * .93); R[:] = q[0]; p = fk(R[None], root[None])[0]; c = swv @ R[SWD].T + p[SWD]; return c[swv[:, 1] > .45, 2].min(), min(c[:, 2].min(), lo(HM)), lo(JM(*TWN('R')))
    for again in range(3):
      if again: u = unit((fk(R[None], root[None])[0][ix['B_R_Forearm']] - fk(R[None], root[None])[0][ix['B_R_UpperArm']]) * [1, 1, 0]); touch('B_R_UpperArm', np.cross(u, Z), JM('B_R_UpperArm', 'B_R_Forearm') & (np.linalg.norm(V - Bp[ix['B_R_Forearm']], axis=1) < .10), 40); keep = R.copy()
      bh = min(((abs(v[0] - G) * 3 + abs(v[1] - G) * 3 + 4 * max(0, -v[2]), h, dp) for h in np.arange(-24, 34, 1.) for dp in np.arange(-6, 14, 1.) for v in [set_(h, dp)]), key=lambda v: v[0]); bh = min(((abs(v[0] - G) * 3 + abs(v[1] - G) * 3 + 4 * max(0, -v[2]), h, dp) for h in bh[1] + np.arange(-1, 1.01, .2) for dp in bh[2] + np.arange(-1, 1.01, .2) for v in [set_(h, dp)]), key=lambda v: v[0]); print('sword rests', np.round(set_(*bh[1:]), 4), bh)
    # the tail comes out under him, runs along the floor between his feet and curls to his left
    hd = [-.02, .04, .02, -.05, -.12, -.05, .25, .70]; rad = []
    for i in range(8): m = isp('Tail') & (W.argmax(1) == ix[f'Tail{i}']); u = -BR[ix[f'Tail{i}']][:, 0]; q = V[m] - Bp[ix[f'Tail{i}']]; rad.append(float(np.percentile(np.linalg.norm(q - np.outer(q @ u, u), axis=1), 85)) if m.any() else .006)
    for i in range(8):                                         # its middle line sinks from the root to its own half thickness above the floor and stays there
        j = ix[f'Tail{i}']; pj = fk(R[None], root[None])[0, j]; L_ = np.linalg.norm(Bp[ix[f'Tail{i + 1}']] - Bp[j]) if i < 7 else .09; want = (rad[min(i + 1, 7)] if i < 6 else .013) + G; dz = np.clip((want - pj[2]) / L_, -.75, .75); h = unit(np.array([hd[i], -1., 0])) * math.sqrt(1 - dz * dz); R[j] = minrot(-R[j][:, 0], h + Z * dz) @ R[j]
    d = skin(R[None], fk(R[None], root[None]), isp('Tail'))[0]; print('tail at rest: lowest mm', (d[:, 2].min() * 1e3).round(1), 'radii', np.round(rad, 3), 'root', (fk(R[None], root[None])[0, ix['Tail0'], 2]).round(3))
    q = R[None].copy(); jaw(q, 12., 10.); R[:] = q[0]; q = R[None].copy(); rolls(q, .30); return q[0], root
def sink(R, root):
    """the dead sword arm lets go: forearm, knuckles and the flat of the blade come down to the floor (panel 2, T4). In corpse() the tip alone had carried the sword and the hand hung 12 cm up"""
    R = R.copy(); G = .0015; swv = np.vstack([np.load(P / f'work/parts/{q}.npz')['lv'] for q in ('SwBlade', 'SwGrip', 'SwCollar', 'SwPommel')]); f, u = ix['B_R_Forearm'], ix['B_R_UpperArm']; HM, FM = JM('B_R_Hand', *FIN('R')), JM(*TWN('R')); low_ = lambda R, m: float(skin(R[None], fk(R[None], root[None]), m)[0, :, 2].min()); keep = R.copy(); d = fk(R[None], root[None])[0]; ax = np.cross(unit((d[HR] - d[f]) * [1, 1, 0]), Z); y0 = R[SWD][:, 1]; y0 = unit(y0 * [1, 1, 0]); z0 = np.sign(R[SWD][2, 2])
    axu = np.cross(unit((d[f] - d[u]) * [1, 1, 0]), Z)
    def pose(h, dip, roll, el):
        R[:] = keep; js = [u] + KIDS[u]; R[js] = np.einsum('ij,njk->nik', rv(axu * math.radians(el)), R[js]); js = [f] + KIDS[f]; R[js] = np.einsum('ij,njk->nik', rv(ax * math.radians(h)), R[js]); y_ = unit(y0 - Z * math.tan(math.radians(dip))); z_ = rv(y_ * math.radians(roll)) @ unit(Z * z0 - y_ * (y_[2] * z0)); M = np.stack([np.cross(y_, z_), y_, z_], -1); R[HR] = M @ ST.K_SW.T; q = R[None].copy(); follow(q, 'B_R_Hand'); fingers(q, 'R', GRIP[None] * .93); R[:] = q[0]; p = fk(R[None], root[None])[0]; c = swv @ R[SWD].T + p[SWD]; return c[swv[:, 1] > .45, 2].min(), min(c[swv[:, 1] < .2, 2].min(), low_(R, HM)), low_(R, FM)
    def cost(h, dp, ro, el): v = pose(h, dp, ro, el); return abs(v[0] - G) * 3 + abs(v[1] - G) * 3 + 6 * max(0, G - v[2]) + .0010 * math.hypot(dp, ro) + .0022 * max(0, el - 1.2) + .01 * max(0, -el)
    b = min((cost(*q_), *q_) for q_ in itertools.product(np.arange(-26, -6, 2.), np.arange(3, 8, 1.), (-12, -8, -4, 0, 4), (0, 1.5, 3, 4.5)))
    for st_ in (1., .5, .25, .12): b = min((cost(*q_), *q_) for q_ in itertools.product(*[b[i + 1] + st_ * np.arange(-2, 3) * m_ for i, m_ in enumerate((1, .5, 2, .5))]))
    v = pose(*b[1:]); q = R[None].copy(); rolls(q, .30); print('sword hand sinks: forearm, slope, roll, elbow', np.round(b[1:], 1), 'lowest mm: tip, hand and hilt, forearm', np.round(np.array(v) * 1e3, 1), 'hand joint z', fk(q, root[None])[0, HR, 2].round(3)); return q[0]
if wanted('Death'):
    D0, d0 = corpse(); T = 1.5; n = 46; t = np.linspace(0, T, n); s = np.interp(t, (0, .10, .25, .55, .68, 1.10, 1.5), (0, .08, .24, .56, .70, 1.16, 1.42)); R, root, D = donor('b_die2', s, 1.); LAND = .60
    k = ss(.05, .30, t); 
    for x in LEGJ:
        for q in 'LR': i = ix[f'B_{q}_{x}']; R[:, i] = slerpR(R[:, i], D[:, i], k)
    arms_of(R, D, 'R', 1 - ss(0, .28, t)); arms_of(R, D, 'L', 1 - ss(0, .28, t)); head(R, 1 - ss(.10, .50, t), nod=10 * ss(0, .15, t), chest=.5); lag = keys(t, [(0, 0), (.15, 14), (.38, 20), (.62, 4), (1.5, 0)], 1.); turn(R, 'B_Neck', rv(np.outer(np.radians(lag * .5), X))); turn(R, 'B_Head', rv(np.outer(np.radians(lag * .5), X)))      # the head stays behind the chest while he falls
    d0[:2] = [s0[0] + .01, s0[1] + .26]; root[:, 0] = s0[0] + (d0[0] - s0[0]) * ss(.1, .7, t); root[:, 1] = s0[1] + keys(t, [(0, 0), (.12, .035), (.30, .14), (.48, .225), (.62, .255), (.75, .26), (1.5, .26)], .8); root[:, 2] = keys(t, [(0, s0[2]), (.12, s0[2] - .012), (.24, s0[2] - .075), (.36, .665), (.48, .435), (.60, .215), (.68, d0[2] + .012), (.80, d0[2]), (1.5, d0[2])], .5)
    lane = {i: ss(.62, 1.22, t) for i in range(NJ)}; lane.update({ix[x]: ss(.42, .72, t) for x in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2')}); lane.update({i: ss(.50, .86, t) for i in [ix['B_Neck']] + KIDS[ix['B_Neck']]})
    for q, a, b in (('L', .66, 1.30), ('R', .62, 1.22)): lane.update({ix[f'B_{q}_{x}']: ss(a, b, t) for x in LEGJ})
    for q, a, b in (('L', .52, .98), ('R', .48, .92)): lane.update({i: ss(a, b, t) for i in [ix[f'B_{q}_Clavicle']] + KIDS[ix[f'B_{q}_Clavicle']]})
    fingers(R, 'R', GRIP[None]); fingers(R, 'L', hands(t, [(0, OPEN), (.3, SPREAD), (.8, CLAW * .6), (1.5, CLAW * .5)])); jaw(R, keys(t, [(0, 0), (.15, 22), (.6, 24), (1.1, 12), (1.5, 12)], 1.), 15); tail(R, root, False, k=.5)
    hs = [(i, np.einsum('nji,njk->nik', R[:, par[i]], R[:, i])) for i in range(NJ) if 'Finger' in NM[i] or NM[i] == 'Sword' or NM[i][:4] == 'Tail' and NM[i] != 'Tail0']      # fingers, sword and tail go over within their own parent's frame
    for i in range(NJ):
        if NM[i].startswith('Tail'): lane[i] = ss(.40, .80 + .03 * int(NM[i][4]), t)
        R[:, i] = slerpR(R[:, i], np.repeat(D0[i][None], n, 0), lane[i])
    for i, L_ in hs: R[:, i] = np.einsum('nij,njk->nik', R[:, par[i]], slerpR(L_, np.repeat((D0[par[i]].T @ D0[i])[None], n, 0), lane[i]))
    swv = np.vstack([np.load(P / f'work/parts/{q}.npz')['lv'] for q in ('SwBlade', 'SwPommel')])
    def lift(m, joint, w, extra=False, reach=.25, top=None):         # whatever would sink into the floor is turned up at its own joint
        i = ix[joint]; js = [i] + KIDS[i]
        for _ in range(14):
            p = fk(R, root); v = skin(R, p, m); lo_ = v[np.arange(n), v[..., 2].argmin(1)]
            if extra: e = np.einsum('nij,vj->nvi', R[:, SWD], swv) + p[:, SWD][:, None]; e = e[np.arange(n), e[..., 2].argmin(1)]; lo_ = np.where((e[:, 2] < lo_[:, 2])[:, None], e, lo_)
            sh_ = np.maximum(0, .002 - lo_[:, 2]) * w
            if sh_.max() < .001: break
            u = lo_ - p[:, i]; a = gaussian_filter1d(np.maximum(sh_, np.r_[sh_[1:], 0]), 1.) / np.maximum(np.linalg.norm(u[:, :2], axis=1), reach); Q = rv(unit(np.cross(u, Z)) * a[:, None] * 1.1); R[:, js] = np.einsum('nij,nkjl->nkil', Q, R[:, js])
    # the feet: planted until the hips have gone back over them, then they leave the floor
    z = low(R, root, TRK); root[:, 2] += gaussian_filter1d(np.maximum(0, .0015 - z), .6, mode='nearest'); z = low(R, root, TRK); root[:, 2] += np.maximum(0, .0015 - z)
    for q, off in (('L', .30), ('R', .16)):
        f = round(off * 30); A, QF, QT = FEET.stand(q, np.radians(keys(t, [(0, 0), (off * .5, 0), (off, -14 if q == 'L' else 10), (1.5, 0)], .5)), np.full(n, FX[q][2]), np.repeat(np.array([FX[q][:2]]), n, 0)); R2, over = FEET.ik(R.copy(), root, q, A, QF, QT); w_ = ss(f - 2, f + (9 if q == 'L' else 5), np.arange(n)); print('planted', q, 'too short mm', round(1000 * float(over[:f].max())))
        for x in LEGJ: i = ix[f'B_{q}_{x}']; R[:, i] = slerpR(R2[:, i], R[:, i], w_)
    for q in 'LR':                                             # the toes follow the foot evenly, no snap when it leaves the floor
        F_, O_ = ix[f'B_{q}_Foot'], ix[f'B_{q}_Toe0']; M_s = gaussian_filter1d(np.einsum('nji,njk->nik', R[:, F_], R[:, O_]), 2.2, axis=0, mode='nearest'); U_, _, Vt_ = np.linalg.svd(M_s); R[:, O_] = np.einsum('nij,njk->nik', R[:, F_], U_ @ Vt_)
    one = np.ones(n)
    for q in 'LR': lift(JM(*[f'B_{q}_{x}' for x in LEGJ[1:]]), f'B_{q}_Thigh', one)
    lift(JM('B_Head', 'B_L_Ear', 'B_R_Ear', 'B_Jaw'), 'B_Neck', one); lift(JM('B_L_Forearm', *TWN('L'), 'B_L_Hand', *FIN('L')), 'B_L_UpperArm', one); lift(JM('B_R_Forearm', *TWN('R'), 'B_R_Hand', *FIN('R')), 'B_R_UpperArm', one, True)
    for sg_ in (1.6, 1.2, .8):
      for i_ in range(8): j_ = ix[f'Tail{i_}']; M_s = gaussian_filter1d(R[:, j_], sg_, axis=0, mode='nearest'); U_, _, Vt_ = np.linalg.svd(M_s); R[:, j_] = U_ @ Vt_
      for i_ in range(1, 8): lift(W[:, ix[f'Tail{i_}']] > .25, f'Tail{max(i_ - 1, 0)}', 1 - ss(.75, 1.1, t), reach=.28)
    D1 = sink(R[-1], root[-1]); w_ = ss(25.5, 36, np.arange(n)); hs = [(i, np.einsum('nji,njk->nik', R[:, par[i]], R[:, i])) for i in [HR] + KIDS[HR]]; F_ = ix['B_R_Forearm']; q0 = R.copy()
    for i in (ix['B_R_UpperArm'], F_): R[:, i] = slerpR(R[:, i], np.repeat(D1[i][None], n, 0), w_)
    for i, L_ in hs: q_ = D1[F_ if i == HR else par[i]].T @ D1[i]; R[:, i] = np.einsum('nij,njk->nik', R[:, F_ if i == HR else par[i]], slerpR(np.einsum('nji,njk->nik', q0[:, F_], q0[:, HR]) if i == HR else L_, np.repeat(q_[None], n, 0), w_))
    R[:26] = q0[:26]; lift(JM('B_R_Forearm', *TWN('R'), 'B_R_Hand', *FIN('R')), 'B_R_UpperArm', w_ * (1 - ss(35, 36, np.arange(n))), True); R[:26] = q0[:26]
    rolls(R); p = fk(R, root); CL['Death|R'], CL['Death|p'] = R, p;      # the twist joints belong to the pose, not to the blend
    z = skin(R, p)[..., 2].min(1); print('Death low mm', (z * 1000).round().astype(int).tolist()); print('pelvis z', root[:, 2].round(2).tolist()); m = 31; CL['Dead|R'] = np.repeat(R[-1:], m, 0); CL['Dead|p'] = np.repeat(p[-1:], m, 0)
    tip = p[:, SWD] + R[:, SWD][:, :, 1] * TIPY; print('tip z cm', (tip[:, 2] * 100).round().astype(int).tolist())
np.savez_compressed(P / 'work/clips.npz', **CL)
for k, v in INFO.items(): print(k, v)
print({k: v for k, v in FEET.log.items() if 'mm' in str(k)})
