"""Step 2d: the dragon hunter's clips. Bodies from the library (keys in work/donors.txt, sampled by donor.py), laid on our skeleton by motion.py; here: his own low stand and sword carry, feet that stay where they stand (plant.py),
a calm head in the gaits (calm.py), the sword hand from the forearm and the blade's direction. Writes work/clips.npz (30 fps, world matrices per joint).
Workshop side: the sword is in his RIGHT hand here, because every donor is right-handed; export.py mirrors the finished figure with all its clips. "R" in this file is his left in the game.
clips.py [name ...]: only these (Standing always), the rest of clips.npz stays. Run with claude_shared/gltf_venv."""
import json, sys
from motion import *
import plant, calm, reshape
GP = json.loads((P / 'scripts/grip.json').read_text()); GRIP = np.array(GP['hinge']); THUMB['R'] = np.array(GP['base']); HR, SWD, S1, HD = (ix[x] for x in ('B_R_Hand', 'Sword', 'B_Spine1', 'B_Head')); K_SW = BR[HR].T @ BR[SWD]; BL = K_SW[:, 1]; TILT = math.asin(-BL[0])      # the blade lies in the hand tilted towards the fingers by this much
FF = json.loads((P / 'scripts/fist_free.json').read_text()); EASE = np.array(FF['hinge']); THUMB['L'] = np.array(FF['base']); OPEN = np.array([[-8, 0, -4], [2, 8, 4], [4, 6, 4], [6, 8, 4], [8, 12, 6]], float)      # the free fist from fist_free.py; spread
ein = lambda R, v: np.einsum('nij,nj->ni' if np.ndim(v) > 1 else 'nij,j->ni', R, v); LOWS = isp('Boot', 'Sole'); CL, INFO, STAND = {}, {}, {}; TIPY = 1.074
bdir = lambda side, elev: np.array([math.sin(math.radians(side)) * math.cos(math.radians(elev)), -math.cos(math.radians(side)) * math.cos(math.radians(elev)), math.sin(math.radians(elev))])
LEAN = 9.                                                  # upright and ready: the chest over the hips, a light bend in the knees
SHOW = -20.                                                 # the blade turned about its long axis by forearm and hand, so that one sees its broad side from the front; the rest of the way (about 20 degrees) comes from the elbow, which hangs in under the hand
CARRY = bdir(-10, 33)                                       # the native stand: blade low, slanting up and forward, a little outwards
def soft(x, lo, hi, k=.10): return np.where(x > hi - k, hi - k + k * np.tanh((x - hi + k) / k), np.where(x < lo + k, lo + k + k * np.tanh((x - lo - k) / k), x))
def wield(R, b, lo=-.42, hi=.33):
    """The sword hand from the forearm and the wanted blade direction b (n,3): forearm and hand stay in one plane with the blade; the wrist tips it towards the fingers (lo) or back (hi, radians), never sideways out of the grip."""
    e = R[:, ix['B_R_Forearm']][:, :, 0]; b = unit(np.broadcast_to(b, e.shape)); s = (b * e).sum(1); pr = unit(b - s[:, None] * e); d = soft(np.arcsin(np.clip(s, -1, 1)) + TILT, lo, hi)[:, None]
    y = np.cos(d) * pr + np.sin(d) * e; x = np.cos(d) * e - np.sin(d) * pr; R[:, HR] = np.stack([x, y, np.cross(x, y)], -1); R[:, SWD] = R[:, HR] @ K_SW; return R
def show(R, w=1.):                                         # turns hand and sword about the blade by SHOW degrees (w: share); rolls() spreads it over the forearm
    y = R[:, SWD][:, :, 1]; Q = rv(y * (np.radians(SHOW) * w * np.ones(len(R)))[:, None]); R[:, HR] = Q @ R[:, HR]; R[:, SWD] = Q @ R[:, SWD]; return R
def swivel(R, root, s, deg):                               # the elbow swings round the line from shoulder to hand; the hand stays
    p = fk(R, root); a, h = p[:, ix[f'B_{s}_UpperArm']], p[:, ix[f'B_{s}_Hand']]; Q = rv(unit(h - a) * math.radians(deg))
    for x in ('UpperArm', 'Forearm'): i = ix[f'B_{s}_{x}']; R[:, i] = Q @ R[:, i]
def soles(R, root): return skin(R, fk(R, root), LOWS)[..., 2].min(1)
def floor(R, root, mode, sig=1.0):
    z = soles(R, root); root = root.copy(); root[:, 2] -= dict(feet=lambda: gaussian_filter1d(z, sig, mode='nearest'), loop=lambda: smooth_t(z, sig, True), low=lambda: np.percentile(z, 4))[mode](); return root
def free(R, left):                                         # the free hand; the swings of the closed fist go with its bend
    left = left if np.ndim(left) == 3 else left[None]; fingers(R, 'L', left, hold=np.clip((left[:, 1, 0] - OPEN[1, 0]) / (EASE[1, 0] - OPEN[1, 0]), 0, 1) * np.ones(len(R)))
FEET = plant.Planter(g, fk); STRIDE = dict(Walking=1.60, Running=3.20, Sprint=4.05); PUSH = dict(Walking=(20., 6), Running=(6., 3))
def calm_feet(R, plan):
    """Sprint: in the air foot and toe turn evenly (low pass of the world rotation over the loop); on the ground they stay as planted."""
    n = len(R); m = n - 1
    for s in 'LR':
        air = np.ones(m)
        for c in plan[s]: air[np.arange(c[0], c[1] + 1) % m] = 0
        w = np.minimum(gaussian_filter1d(air, .6, mode='wrap'), air)
        for x in ('Foot', 'Toe0'):
            i = ix[f'B_{s}_{x}']; q = Ro.from_matrix(R[:m, i]).as_quat()
            for k in range(1, m): q[k] *= 1 if q[k] @ q[k - 1] >= 0 else -1
            assert q[0] @ q[-1] > 0; g_ = gaussian_filter1d(q, 1.1, axis=0, mode='wrap'); R[:m, i] = slerpR(R[:m, i], Ro.from_quat(g_ / np.linalg.norm(g_, axis=1)[:, None]).as_matrix(), w)
        for c in plan[s]: e, k = c[1] % m, (c[1] + 1) % m; i = ix[f'B_{s}_Toe0']; R[k:k + 1, i] = slerpR(R[k:k + 1, i], R[e:e + 1, i], np.array([.18]))      # the first frame after it leaves the ground
        for x in ('Foot', 'Toe0'): R[-1, ix[f'B_{s}_{x}']] = R[0, ix[f'B_{s}_{x}']]
def calm_toes(R, plan, loop, off=(.72, .42, .16)):
    """In the air the toes follow the foot softly instead of flicking; on the ground they stay as planted."""
    n = len(R); m = n - 1 if loop else n
    for s in 'LR':
        F, O = ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']; q = R[:, F] @ BR[F].T; v = Ro.from_matrix(q.transpose(0, 2, 1) @ R[:, O] @ BR[O].T).as_rotvec(); air = np.ones(n)
        for c in (plan or {}).get(s, ()):
            if not isinstance(c[2], str): i = np.arange(c[0], c[1] + 1); air[i % m if loop else i[i < n]] = 0
        if loop: air[-1] = air[0]
        v0 = v.copy()
        for c in (plan or {}).get(s, ()):                  # the bent toes straighten over three frames after they leave the ground, and bend up over two before they land
            if isinstance(c[2], str): continue
            for e, d, ws in ((c[1], 1, off), (c[0], -1, (.60, .22))):
                for i, k in enumerate(ws, 1):
                    f = e + d * i
                    if loop: f %= m; v[f] = v[f] + k * (v0[e % m] - v0[f])
                    elif 0 <= f < n: v[f] = v[f] + k * (v0[e] - v0[f])
        if loop: v[-1] = v[0]
        w = np.minimum(smooth_t(air, .8, loop), air)[:, None] * .5; R[:, O] = q @ rv(v + w * (smooth_t(v, 1.8, loop) - v)) @ BR[O]
HIPS = {}
def hips(name, R, root):
    """The donor's hips run on rails: a small shift over the standing foot, a turn with the leg that goes forward, a tilt towards the free leg. The feet stay exactly where they are (the legs are solved again), trunk and arms keep their directions."""
    f0, A, yw, rl, back = HIPS[name]; n = len(R); m = n - 1; a = 2 * math.pi * (np.arange(n) - f0) / m; c = np.cos(a); p = fk(R, root); want = {k: (p[:, ix[f'B_{k}_Foot']].copy(), fr(R, ix[f'B_{k}_Foot']), fr(R, ix[f'B_{k}_Toe0'])) for k in 'LR'}
    d = p[:, ix['B_L_Foot'], 1] - p[:, ix['B_R_Foot'], 1]; h = np.fft.rfft(d[:-1]); fwd = np.cos(2 * math.pi * np.arange(n) / m + np.angle(-h[1])); fwd /= np.abs(fwd).max()      # + = left foot ahead
    root = root.copy(); R = R.copy(); root[:, 0] += A * c; q = np.repeat(np.eye(3)[None], n, 0); turn(R, 'B_Pelvis', rv(np.outer(np.radians(-yw) * fwd, Z)) @ rv(np.outer(np.radians(-rl) * c, Y)), kids=False); i = [ix[x] for x in ('B_Spine', 'B_Spine1')] + [ix[f'B_{k}_Clavicle'] for k in 'LR']; R[:, i] = np.einsum('nij,nkjl->nkil', rv(np.outer(-back * A * c / .50, Y)), R[:, i]); short = {}
    for k, (A_, QF, QT) in want.items(): R, over = FEET.ik(R, root, k, A_, QF, QT); short[k] = round(1000 * float(np.maximum(over, 0).max()), 1)
    R[-1], root[-1] = R[0], root[0]; print('hips', name, 'leg too short mm', short); return R, root
def put(name, R, root, plan=None, loop=False, left=EASE, close=1.0, floor_=False, knee=None):
    """The last steps every clip shares. plan: contacts of the feet (plant.py)."""
    if plan: R, root = FEET.apply(name, R, root, plan, STRIDE[name] / (len(R) - 1) if name in STRIDE else 0., push=PUSH.get(name, (0., 6)), fade=dict(Walking=10).get(name, plant.FADE), knee=knee)
    if name in calm.CALM: R, root = calm.calm(name, R, root, FEET, fk)
    if name in HIPS: R, root = hips(name, R, root)
    calm_toes(R, plan, loop, (.97, .84, .60, .34, .12) if name == 'Sprint' else (.72, .42, .16)); name == 'Sprint' and calm_feet(R, plan); fingers(R, 'R', GRIP[None] * np.reshape(close, (-1, 1, 1)), hold=close); free(R, left); ro = rolls(R, .38); halves(R)
    if floor_: z = np.minimum(skin(R, fk(R, root))[..., 2].min(1), .002); root[:, 2] += np.maximum(gaussian_filter1d(.002 - z, 1.), .002 - z)
    if loop: R[-1], root[-1] = R[0], root[0]
    p = fk(R, root)
    if loop: p[-1] = p[0]
    CL[name + '|R'], CL[name + '|p'] = R, p; z = skin(R, p)[..., 2]; js = ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand'); st = np.linalg.norm(np.diff(p[:, [ix[x] for x in js]], axis=0), axis=2) * 1000; tip = p[:, SWD] + R[:, SWD][:, :, 1] * TIPY
    ang = {x[2:]: int(np.degrees(np.linalg.norm(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1, ix[x]], R[1:, ix[x]])).as_rotvec(), axis=1)).max()) for x in ('B_R_Hand', 'B_L_Hand', 'B_R_UpperArm', 'B_Head', 'B_L_Calf', 'B_R_Calf')}
    INFO[name] = {'s': round((len(R) - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'max step mm pelvis chest head RH LH': st.max(0).round().astype(int).tolist(), 'deg/frame': ang, 'wrist deg': (int(bend(R, 'R').min()), int(bend(R, 'R').max())), 'blade tip lowest mm': round(tip[:, 2].min() * 1000), 'rolls': ro}
UL, FL = np.linalg.norm(loc[ix['B_R_Forearm']]), np.linalg.norm(loc[HR])
def right_arm(R, root, rel, pole=(-.55, .55, -.65)):
    """Sword hand at rel (chest axes, from the shoulder)."""
    q = fr(R, S1); p = fk(R, root); two(R, p, 'R', 'arm', p[:, ix['B_R_UpperArm']] + ein(q, np.broadcast_to(rel, (len(R), 3))), ein(q, np.asarray(pole, float))); return R
def left_arm(R, root, sw=0., out=.27, bent=.35, fwd=-.04):
    """The free arm hangs from the shoulder and swings: sw (n) radians forwards, the elbow gives more as it comes forward."""
    n = len(R); sw = np.broadcast_to(sw, n) + fwd; q = Ro.from_matrix(fr(R, S1)).as_rotvec(); q = rv(q * [.4, .4, .8]); be = np.broadcast_to(bent, n) + .30 * sw; out = out + .12 * np.maximum(-sw, 0)
    u = np.stack([np.sin(out) * np.ones(n), -np.sin(sw) * np.cos(out), -np.cos(sw) * np.cos(out)], 1); f = np.stack([np.sin(out * .8) * np.ones(n), -np.sin(sw + be) * np.cos(out * .8), -np.cos(sw + be) * np.cos(out * .8)], 1); h = np.tile([1., 0, -.12], (n, 1)); 
    for nm, d in (('UpperArm', u), ('Forearm', f)): x = -ein(q, d); y = ein(q, h); y = unit(y - (y * x).sum(1)[:, None] * x); R[:, ix[f'B_L_{nm}']] = np.stack([x, y, np.cross(x, y)], -1)
    # the palm faces the thigh
    F_ = -R[:, ix['B_L_Forearm']][:, :, 0]; A_ = ein(q, np.array([-.25, -1., 0])); A_ = unit(A_ - (A_ * F_).sum(1)[:, None] * F_); F2 = unit(F_ + .10 * ein(q, -X)); A_ = unit(A_ - (A_ * F2).sum(1)[:, None] * F2); R[:, ix['B_L_Hand']] = np.stack([-F2, A_, np.cross(-F2, A_)], -1); return R
def look(R, level=-.02, k=1., kn=.4):                             # the head looks ahead, level
    f = ein(fr(R, HD), -Y); a = np.array([Ro.from_matrix(minrot(x, unit([x[0] * (1 - k), -1, level]))).as_rotvec() for x in f]); turn(R, 'B_Neck', rv(a * kn)); f = ein(fr(R, HD), -Y); turn(R, 'B_Head', np.array([minrot(x, unit([x[0] * (1 - k), -1, level])) for x in f])); return R
def yaw_lean(R, j):
    q = fr(R, j); f = ein(q, -Y); u = ein(q, Z); a = np.arctan2(f[:, 0], -f[:, 1]); d = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); return a, np.arctan2((u * d).sum(1), u[:, 2])
def aim(R, n, yaw=None, lean=None, k=1.):                  # turns joint n and all it carries so that it faces yaw (+ = right side forward) and leans forward by lean (degrees); what else the donor does with it stays
    a, l = yaw_lean(R, ix[n]); y = a if yaw is None else a + k * (np.radians(yaw) - a); q = rv(np.outer(y, Z)) @ rv(np.outer(l * 0 if lean is None else k * (np.radians(lean) - l), X)) @ rv(np.outer(-a, Z)); turn(R, n, q)
def trunk(R, t, hips, chest, lean, hl=.25):                # own keys (time, degrees): the hips lead, the chest follows, the spine lies between
    h, c, l = (keys(t, x, .8) for x in (hips, chest, lean)); aim(R, 'B_Pelvis', h, l * hl); aim(R, 'B_Spine', h * .5 + c * .5, l * .62); aim(R, 'B_Spine1', c, l)
def face(R, w, level=-.06, side=.2):                       # eyes on the victim: neck and head share the turn
    for n, k in (('B_Neck', .12), ('B_Head', 1.)): f = ein(fr(R, HD), -Y); turn(R, n, rv(np.array([Ro.from_matrix(minrot(x, unit([x[0] * side, -1, lv]))).as_rotvec() for x, lv in zip(f, np.broadcast_to(level, len(f)))]) * (k * w)[:, None]))
ROLL = lambda R, n, a: turn(R, n, rv(np.outer(np.radians(a), Y)))      # tilts to the side: + = right side up
M_ = np.array([1., -1, 1])                                 # keys are written (left, ahead, up)
def hand_to(R, root, s, pos, pole, w=1., lift=0.):                  # an arm by its hand: pos (n,3) in the room, the elbow towards pole; w: share against the pose that is there
    n = len(R); p = fk(R, root); Q = R.copy(); o = p[:, ix[f'B_{s}_UpperArm']]; v = pos - o; l = np.linalg.norm(v, axis=1); m = (UL + FL) * .986; q = m - .022 * np.logaddexp(0, (m - l) / .022); pos = o + v * (np.minimum(q, l) / l)[:, None];      # the elbow never locks
    d = two(Q, p, s, 'arm', pos, np.broadcast_to(pole, (n, 3)).astype(float)); js = [ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')]; Q[:, js[2]] = Q[:, js[1]] @ BR[js[1]].T @ BR[js[2]] @ rv(np.outer(np.radians(lift) * np.ones(n), Y))      # lift: the hand bent back, degrees
    for i in js: R[:, i] = slerpR(R[:, i], Q[:, i], np.broadcast_to(w, n))
    return d
def palm(R, s, to, w=1., tip=0.):                          # rolls hand s about its forearm so that the palm looks towards `to`; tip: hand bent back (+) or towards the palm (-), degrees
    j, h = ix[f'B_{s}_Forearm'], ix[f'B_{s}_Hand']; n = len(R); F = -R[:, j][:, :, 0]; k = 1 if s == 'L' else -1; N = np.broadcast_to(np.asarray(to, float), (n, 3)); N = unit(N - (N * F).sum(1)[:, None] * F); t = np.broadcast_to(np.radians(tip), n)[:, None]; F2 = F * np.cos(t) - N * np.sin(t); N2 = N * np.cos(t) + F * np.sin(t); A = np.cross(N2, F2) * k      # N = F x A * k
    Q = np.stack([-F2, A, np.cross(-F2, A)], -1); R[:, h] = slerpR(R[:, h], Q, np.broadcast_to(w, n)); return R
# --- standing: crouched and ready as on the sprite: feet wide, knees bent, both arms off the body, blade low and slanting up and forward; the donor's low stand under his own hips, chest and hands; one slow breath
T = 3.0; n = 91; t = np.linspace(0, T, n); c = load('o_stand'); R, root = sample(c, np.zeros(n)); br = np.sin(2 * math.pi * t / T); b2 = np.sin(2 * math.pi * t / T - .7); o_ = np.ones(n); sway = np.sin(2 * math.pi * t / T - 1.2); sway -= sway[0]; br0 = br * 1.
aim(R, 'B_Pelvis', 5 * o_, 4 * o_); ROLL(R, 'B_Pelvis', 1.2 * o_ - .5 * sway); aim(R, 'B_Spine', 3 * o_, 6.5 * o_ - .5 * br); ROLL(R, 'B_Spine', -.8 * o_ - .5 * sway); aim(R, 'B_Spine1', 0 * o_ + .6 * sway, LEAN * o_ - 1.2 * br); ROLL(R, 'B_Spine1', -.6 * o_ - .1 * sway)
look(R, -.05, kn=.08); root[:, :2] = [-.004, -.030]; root[:, 0] += .008 * sway; root[:, 2] = Bp[0, 2] - .050 - .004 * (1 - np.cos(2 * math.pi * t / T)) * .5
EP_R, EP_L = (-.25, .35, -1.), (.30, .85, -.40)              # where the elbows point: back, a little out
FX = {'L': (.195, -.205, 14), 'R': (-.190, -.035, -24)}; STAND = {s: (x, y, math.radians(a)) for s, (x, y, a) in FX.items()}; bb = np.outer(b2 - b2[0], [0, .003, .006])
hand_to(R, root, 'R', np.array([-.385, .245, .950]) * M_ + bb, unit(EP_R)); hand_to(R, root, 'L', np.array([.300, .255, .905]) * M_ + bb * [1, -1, 1], unit(EP_L)); palm(R, 'L', unit([-.75, .10, .10]), tip=-6.); show(wield(R, CARRY + np.outer(b2 - b2[0], [.004, 0, .012]), hi=.42))
for s in 'LR':                                             # both feet flat: the donor only gives the bend of the knees
    for x in ('Thigh', 'Calf', 'Foot', 'Toe0'): R[:, ix[f'B_{s}_{x}']] = (rv([0, 0, STAND[s][2]]) if x in ('Foot', 'Toe0') else rv([0, 0, STAND[s][2] * 1.]) @ rv([-.35 if x == 'Thigh' else .35, 0, 0])) @ BR[ix[f'B_{s}_{x}']]
put('Standing', R, root, dict(L=[(0, n - 1, STAND['L'])], R=[(0, n - 1, STAND['R'])]), True); S0, s0 = CL['Standing|R'][0].copy(), CL['Standing|p'][0, 0].copy()
ONLY = sys.argv[1:]; wanted = lambda k: not ONLY or k in ONLY
if ONLY and (P / 'work/clips.npz').exists(): CL = {**dict(np.load(P / 'work/clips.npz').items()), **CL}
def blend(R, root, w):
    for i in range(NJ): R[:, i] = slerpR(R[:, i], np.repeat(S0[i][None], len(R), 0), w)
    return R, root * (1 - w[:, None]) + s0 * w[:, None]
def soften(R, js, sig):                                    # takes the snap out of a joint's turning (low pass of the world rotation), ends kept
    for j in js:
        q = Ro.from_matrix(R[:, ix[j]]).as_quat()
        for k in range(1, len(q)): q[k] *= 1 if q[k] @ q[k - 1] >= 0 else -1
        e = q.copy(); q = gaussian_filter1d(q, sig, axis=0, mode='nearest'); w = np.minimum(1, np.minimum(np.arange(len(q)), np.arange(len(q))[::-1]) / 2)[:, None]; q = q * w + e * (1 - w); R[:, ix[j]] = Ro.from_quat(q).as_matrix()
# --- one-shots
def once(src, warp, ein_=.12, eout=.25, out=True):
    c = load(src); T = warp[-1][0]; n = round(T * 30) + 1; t = np.linspace(0, T, n); s = np.interp(t, *zip(*warp)); s = gaussian_filter1d(s, .8, mode='nearest'); s[0], s[-1] = warp[0][1], warp[-1][1]; R, root = sample(c, s); DON['b'] = donor_blade(src, s); R[:, SWD] = R[:, HR] @ K_SW; root[:, :2] += s0[:2] - root[0, :2]; w = 1 - ss(0, ein_, t); w = np.maximum(w, ss(T - eout, T, t)) if out else w; return R, root, t, w
DON = {}
def donor_blade(src, s):
    d = np.load(P / f'work/donors/{src}.npz'); h = [str(x) for x in d['names']].index('Bip01 R Hand'); return unit(np.stack([np.interp(s, d['t'], d['R'][:, h, a, 1]) for a in range(3)], 1))
def sword_dir(R, w):                                       # the donor's own blade, the carry at both ends
    b = gaussian_filter1d(DON['b'], .8, axis=0, mode='nearest'); return unit(b * (1 - w[:, None]) + CARRY * w[:, None])
def elbow_pole(R, root, s):                                # where the elbow points now
    p = fk(R, root); a, e, h = (p[:, ix[f'B_{s}_{x}']] for x in ('UpperArm', 'Forearm', 'Hand')); u = unit(h - a); q = e - a; return unit(q - (q * u).sum(1)[:, None] * u)
SHIFT = reshape.arm(np.array([[-1., 0, 0], [1., 0, 0]])) - [[-1., 0, 0], [1., 0, 0]]     # how far reshape.py moved the arms at rest
def along(R, HK, s, w): return HK + ein(fr(R, S1), SHIFT['RL'.index(s)]) * w[:, None]      # hand keys of the accepted attack: the arm keeps its shape on the narrower shoulders
def dirs(t, ks):                                           # blade keys (time, side, above level) in degrees -> directions
    a = np.radians(keys(t, [(k[0], k[1:]) for k in ks], .6)); return np.stack([np.sin(a[:, 0]) * np.cos(a[:, 1]), -np.cos(a[:, 0]) * np.cos(a[:, 1]), np.sin(a[:, 1])], 1)
def mix(a, b, w): return a * (1 - w[:, None]) + b * w[:, None]
M_ = np.array([1., -1, 1])                                 # keys are written (left, ahead, up)
# --- gaits: the donor's march and run; sword carried upright as on the sprite, the free arm swings against the left leg
def harm(x, k):                                            # the first k harmonics of a loop
    f = np.fft.rfft(x[:-1], axis=0); f[k + 1:] = 0; y = np.fft.irfft(f, len(x) - 1, axis=0); return np.concatenate([y, y[:1]])
def gait(name, src, T, plan, legs=1.0, lean=0., carry=CARRY, own=.4, fl='loop', arm=1., k=2, narrow=6.):
    """arm: share of the donor's arm swing that stays (upper and lower arms, both sides); own: share of the donor's blade swing; the rest is carry."""
    if not wanted(name): return
    c = load(src); ts = c['t'][-1]; n = round(T * 30) + 1; t = np.linspace(0, T, n); R, root = sample(c, t / T * ts); b = donor_blade(src, t / T * ts); w = ss(.80, 1., t / T); e = Ro.from_matrix(R[-1] @ R[0].transpose(0, 2, 1)).as_rotvec()      # close the loop
    for i in range(NJ): R[:, i] = rv(-np.outer(w, e[i])) @ R[:, i]
    root -= np.outer(w, root[-1] - root[0]); m = root[:-1].mean(0); root[:, :2] -= m[:2]; b[-1] = b[0]
    for q, js in ((legs, ('Thigh', 'Calf', 'Foot', 'Toe0')), (arm, ('UpperArm', 'Forearm'))):      # longer or shorter steps, wider or smaller swings about their mean
        if q == 1: continue
        for x in js:
            for s in 'LR': i = ix[f'B_{s}_{x}']; M = Ro.from_matrix(R[:-1, i]).mean(); R[:, i] = (Ro.from_rotvec((Ro.from_matrix(R[:, i]) * M.inv()).as_rotvec() * q) * M).as_matrix()
    for s, q in (('L', -1), ('R', 1)):                     # his armoured donor walks with his legs apart; the sprite sets one foot almost before the other
        for x in ('Thigh', 'Calf', 'Foot', 'Toe0'): i = ix[f'B_{s}_{x}']; R[:, i] = rv(Y * math.radians(-q * narrow * (1 if x in ('Thigh', 'Calf') else .25))) @ R[:, i]
    if lean: turn(R, 'B_Spine', np.repeat(rv(X * lean)[None], n, 0))
    look(R, -.05, .8); root = floor(R, root, fl, 1.2)
    for s in 'LR':                                         # arms on the first harmonics: no twitch in the hands
        for x in ('UpperArm', 'Forearm'): i = ix[f'B_{s}_{x}']; M = Ro.from_matrix(R[:-1, i]).mean(); R[:, i] = (Ro.from_rotvec(harm((Ro.from_matrix(R[:, i]) * M.inv()).as_rotvec(), k)) * M).as_matrix()
    b = harm(b, 1); b = unit(carry + own * (b - b[:-1].mean(0))); palm(R, 'L', [-.85, .30, 0], tip=-6.); name == 'Walking' and swivel(R, root, 'R', -24.); wield(R, b); name == 'Walking' and show(R, -.5); put(name, R, root, plan, True)
gait('Walking', 'o_walk', .967, dict(L=[(25, 39, None)], R=[(9, 23, None)]), legs=1.20, carry=bdir(-12, -17), own=.35, arm=.95, narrow=7., lean=.14)
gait('Running', 'o_run', .667, dict(L=[(7, 11, None)], R=[(17, 21, None)]), legs=.96, carry=bdir(-14, 12), own=.5, fl='low', arm=.85, narrow=6., lean=.10)
gait('Sprint', 'o_run', .533, dict(L=[(6, 8, None)], R=[(14, 16, None)]), legs=1.05, carry=bdir(-14, 8), own=.5, fl='low', arm=.95, lean=.17, narrow=6.)
SL, SR = STAND['L'], STAND['R']; H0 = CL['Standing|p'][0, HR] * M_; HL0 = CL['Standing|p'][0, ix['B_L_Hand']] * M_; clench = lambda t, ks: keys(t, [(a, (EASE * (1 - q) + OPEN * q).ravel()) for a, q in ks]).reshape(-1, 5, 3)
def edge_pole(R, root, HK, b, t, base, reach=110, keep=.30, wrist=0., wlo=-.34):
    """Where the elbow points so that the blade cuts with its edge: the edge lies in the plane of forearm and blade, so the elbow swings round the line from shoulder to hand until that plane holds the way the blade moves.
    base: where the elbow would like to be; keep: the price of leaving it. wrist: the price of a forearm that would leave more than wlo (radians) of sideways bend to the wrist. One path through all frames (dynamic programming), so nothing jumps; only outwards, or it finds the back edge as well."""
    n = len(t); sh = fk(R, root)[:, ix['B_R_UpperArm']]; v = np.gradient(HK + b * .72, t, axis=0); v = v - (v * b).sum(1)[:, None] * b; sp = np.linalg.norm(v, axis=1); vu = v / np.maximum(sp, 1e-6)[:, None]; w = ss(4., 9., sp); u = unit(HK - sh); d = np.minimum(np.linalg.norm(HK - sh, axis=1), (UL + FL) * .985); ca = (UL ** 2 + d ** 2 - FL ** 2) / (2 * UL * d); e0 = unit(base - (base * u).sum(1)[:, None] * u); e1 = np.cross(u, e0); A = np.radians(np.arange(-reach, 22, 3.)); E = e0[:, None] * np.cos(A)[None, :, None] + e1[:, None] * np.sin(A)[None, :, None]
    F = unit(HK[:, None] - (sh[:, None] + UL * (u[:, None] * ca[:, None, None] + E * np.sqrt(np.maximum(1 - ca ** 2, 0))[:, None, None]))); X_ = F - (F * b[:, None]).sum(2)[..., None] * b[:, None]; X_ = X_ / np.maximum(np.linalg.norm(X_, axis=2), 1e-6)[..., None]; C = w[:, None] * (1 - np.abs((X_ * vu[:, None]).sum(2))) * 6 + keep * (A / 1.5) ** 2 * (1 - .96 * w[:, None]); C = C + wrist * np.maximum(0, wlo - np.arcsin(np.clip((F * b[:, None]).sum(2), -1, 1)) - TILT) ** 2; J = C[0].copy(); back = []; D_ = 3. * (A[:, None] - A[None]) ** 2
    for f in range(1, n): Q = J[None] + D_ + 7. * (1 - X_[f] @ X_[f - 1].T); k = Q.argmin(1); back.append(k); J = Q[np.arange(len(A)), k] + C[f]
    k = [int(J.argmin())]; [k.append(int(q[k[-1]])) for q in back[::-1]]; a = gaussian_filter1d(A[np.array(k[::-1])], 1.2, mode='nearest'); print('elbow swivel', np.degrees(a).round().astype(int).tolist()); return e0 * np.cos(a)[:, None] + e1 * np.sin(a)[:, None]
def edge_roll(R, HK, b, t, lim=31.3):
    """The rest of the way to a clean edge comes from the wrist: the hand turns about the blade, at most lim degrees (it bends towards the palm or the back of the hand)."""
    v = np.gradient(HK + b * .72, t, axis=0); y = R[:, SWD][:, :, 1]; v = v - (v * y).sum(1)[:, None] * y; sp = np.linalg.norm(v, axis=1); vu = v / np.maximum(sp, 1e-6)[:, None]; x = R[:, SWD][:, :, 0]; s = np.sign((x * vu).sum(1)); s[s == 0] = 1; vu = vu * s[:, None]; a = np.arctan2((np.cross(x, vu) * y).sum(1), (x * vu).sum(1)); a = np.clip(a, -math.radians(lim), math.radians(lim)) * ss(4., 9., sp); a = gaussian_filter1d(a, 1.1, mode='nearest'); Q = rv(y * a[:, None]); R[:, HR] = Q @ R[:, HR]; R[:, SWD] = Q @ R[:, SWD]; print('wrist turns for the edge', np.degrees(a).round().astype(int).tolist())
if wanted('Attack'):
    # 2026-12-25, after the user's rejection. Legs and shifts of weight: o_w1. Sword arm: b_w1 draws the hand back beside the ear, the blade hanging behind him, and brings it over the shoulder; at the hit its pose and that of b_w2 are almost the same, there b_w2 takes over and carries the cut across to his other side.
    # Trunk, hips and step: own keys, one after the other: the foot lands, hips, chest, upper arm, blade.
    R, root, t, w = once('o_w1', [(0, 0), (.34, .24), (.46, .31), (.60, .42), (.74, .52), (1.0, .68), (1.6, .9)], .14, .45); R, root = blend(R, root, w); n = len(t)
    A, B = load('b_w1'), load('b_w2'); tf = np.linspace(-.1, 1.6, 1701); rt = keys(tf, [(0, 0), (.08, .25), (.20, .72), (.30, .85), (.37, 1.45), (.42, 1.15), (.46, .85), (.50, .92), (.54, 1.2), (.575, 1.65), (.61, 1.7), (.66, 1.2), (.80, .2), (1.6, 0)], 12); sA = np.cumsum(rt); sA = .03 + (sA - np.interp(0, tf, sA)) * (.562 - .03) / (np.interp(.60, tf, sA) - np.interp(0, tf, sA))      # how fast b_w1 runs: faster and faster into the hit
    sB = keys(tf, [(-.1, .20), (.46, .25), (.60, .360), (.66, .410), (.72, .440), (.80, .458), (.92, .47), (1.10, .48), (1.6, .48)], 12)
    def swing(q):                                          # the sword arm and its blade at the moments q
        k_ = ss(.55, .70, q)[:, None]; down = ss(1.00, 1.44, q); st = 1 - ss(0, .36, q) * (1 - down); o = {}
        for x, d in (('B_R_Clavicle', 0.), ('B_R_UpperArm', 0.), ('B_R_Forearm', .006)): i = ix[x]; o[i] = slerpR(slerpR(sample(A, np.interp(q - d, tf, sA))[0][:, i], sample(B, np.interp(q - d, tf, sB))[0][:, i], k_[:, 0]), np.repeat(S0[i][None], len(q), 0), st)
        b = unit(mix(mix(donor_blade('b_w1', np.interp(q - .012, tf, sA)), donor_blade('b_w2', np.interp(q - .012, tf, sB)), k_[:, 0]), np.repeat(CARRY[None], len(q), 0), st) + np.outer(.55 * ss(.98, 1.16, q) * (1 - ss(1.24, 1.44, q)) - .34 * ss(.58, .72, q) * (1 - ss(.90, 1.12, q)), Z)); return o, b
    q = np.linspace(0, .42, 253); o, b = swing(q); a_ = np.r_[0, np.cumsum(Ro.from_matrix(np.einsum('nji,njk->nik', o[ix['B_R_UpperArm']][:-1], o[ix['B_R_UpperArm']][1:])).magnitude() + .5 * np.arccos(np.clip((b[1:] * b[:-1]).sum(1), -1, 1)))]      # the way arm and blade have gone
    f_ = np.cumsum(keys(q, [(0, 0), (.05, .20), (.16, .95), (.22, 1.), (.29, .95), (.37, .72), (.42, .60)], 8)); f_ = (f_ - f_[0]) / (f_[-1] - f_[0]) * a_[-1]; tq = np.where(t < .42, np.interp(np.interp(t, q, f_), a_, q), t); arm, b = swing(tq)      # ... is gone evenly up to the turn: no jerk at the start
    d_ = (s0 - [-.004, .030, Bp[0, 2] - .088]) * M_; root = s0 - d_ * M_ + keys(t, [(0, tuple(d_)), (.14, (-.012, -.045, -.030)), (.30, (-.040, -.095, -.010)), (.40, (-.035, -.030, -.020)), (.48, (.000, .100, -.055)), (.56, (.025, .200, -.090)), (.66, (.045, .245, -.120)), (.82, (.055, .245, -.128)), (1.02, (.035, .180, -.095)), (1.28, (.012, .040, -.070)), (1.46, tuple(d_)), (1.60, tuple(d_))], .8) * M_
    trunk(R, t, [(0, 5), (.16, -10), (.32, -26), (.38, -24), (.43, -10), (.48, 8), (.55, 21), (.66, 27), (.90, 24), (1.22, 9), (1.6, 5)], [(0, 0), (.16, -22), (.32, -46), (.39, -42), (.455, -24), (.505, 0), (.565, 22), (.66, 40), (.78, 48), (.94, 42), (1.28, 8), (1.6, 0)], [(0, LEAN), (.18, 8), (.34, -7), (.44, -1), (.53, 13), (.60, 23), (.70, 31), (.82, 33), (1.02, 28), (1.35, LEAN), (1.6, LEAN)], .42)
    face(R, ss(0, .2, t) * (1 - ss(1.25, 1.5, t)), -.05 + .16 * ss(.10, .28, t) * (1 - ss(.42, .54, t)) - .22 * ss(.48, .66, t) * (1 - ss(1.0, 1.35, t)))
    for i, Q in arm.items(): R[:, i] = Q
    i, j = ix['B_R_Clavicle'], ix['B_Spine1']; R[:, i] = slerpR(R[:, i], R[:, j] @ S0[j].T @ S0[i], .25 + .60 * ss(.44, .60, t) * (1 - ss(1.05, 1.40, t)))      # after the hit the shoulder stays with the chest: pulled forward it leaves the armhole open behind it
    wield(R, b, lo=-.405, hi=.42); HK = fk(R, root)[:, HR]; edge_roll(R, HK, b, t)
    hand_to(R, root, 'L', keys(t, [(0, tuple(HL0)), (.14, (.36, .36, 1.05)), (.30, (.24, .46, 1.22)), (.36, (.25, .44, 1.17)), (.47, (.39, .24, .93)), (.55, (.44, .08, .81)), (.62, (.46, .00, .765)), (.72, (.47, -.05, .745)), (.92, (.47, -.06, .74)), (1.18, (.42, .04, .80)), (1.45, tuple(HL0)), (1.6, tuple(HL0))], 1.) * M_, unit(keys(t, [(0, EP_L), (.14, (.55, .45, -.70)), (.32, (.55, .45, -.70)), (.50, (.55, .85, -.20)), (1.0, (.55, .85, -.10)), (1.45, EP_L), (1.6, EP_L)], 1.))); R[:, ix['B_L_Hand']] = R[:, ix['B_L_Forearm']] @ S0[ix['B_L_Forearm']].T @ S0[ix['B_L_Hand']]
    R, root = blend(R, root, np.maximum(1 - ss(0, .12, t), ss(1.42, 1.58, t))); L1_ = (SL[0] + .015, SL[1] - .33, SL[2] * .8)
    put('Attack', R, root, dict(L=[(0, 5, SL, .070), (13, 33, L1_, .055), (43, n - 1, SL)], R=[(0, n - 1, SR)]), left=clench(t, [(0, 0), (.35, .06), (1.0, .04), (1.6, 0)]), knee=dict(L=keys(t, [(0, 0), (.30, 2), (.62, 4), (.85, 4), (1.30, 0), (1.60, 0)], 1.5), R=keys(t, [(0, 0), (.32, 4), (.62, -4), (.85, -4), (1.30, 0), (1.60, 0)], 1.5)))
if wanted('Hit'):
    R, root, t, w = once('o_hit2', [(0, .14), (.10, .27), (.22, .43), (.35, .58), (.50, .74), (.69, .95), (.90, 1.17)], .22, .44); b = dirs(t, [(0, -10, 33), (.12, -18, 52), (.28, -34, 74), (.45, -32, 70), (.66, -16, 46), (.84, -10, 33), (.9, -10, 33)]); R, root = blend(R, root, w); root[:, 2] = s0[2] + .3 * (root[:, 2] - s0[2]); show(wield(R, b, hi=.42)); a_ = np.radians(-9) * ss(.03, .16, t) * (1 - ss(.26, .50, t)); ax_ = ein(fr(R, S1), np.array([1., 0, 0])); turn(R, 'B_Neck', rv(ax_ * a_[:, None] * .45)); turn(R, 'B_Head', rv(ax_ * a_[:, None] * .55)); palm(R, 'L', [-.75, .10, .10], np.maximum(1 - ss(0, .36, t), ss(.40, .84, t)), -6.); soften(R, ['B_L_Clavicle', 'B_L_UpperArm', 'B_L_Forearm', 'B_L_Hand'], 1.3)
    put('Hit', R, root, dict(L=[(0, len(R) - 1, SL)], R=[(0, len(R) - 1, SR)]), left=clench(t, [(0, 0), (.36, .22), (.50, .20), (.9, 0)]), knee=dict(L=0 * t, R=0 * t))
if wanted('Fidget'):
    # as on the sprite: the blade sinks, he bows his head and wipes his brow with the back of the free hand, shakes the hand out and looks up again
    T = 3.0; n = 91; t = np.linspace(0, T, n); R = np.repeat(S0[None], n, 0); u = ss(.15, .80, t) * (1 - ss(2.15, 2.85, t)); q = ss(.35, .85, t) * (1 - ss(1.62, 2.10, t)); root = s0 + np.outer(u, [-.028, .004, .012])
    ROLL(R, 'B_Pelvis', 2.4 * u); aim(R, 'B_Pelvis', 5 - 3 * u); aim(R, 'B_Spine', 3 - 7 * u); aim(R, 'B_Spine1', 0 - 9 * u, LEAN - 8 * u + 3 * q); ROLL(R, 'B_Spine1', -2.0 * u); face(R, np.ones(n), -.05 - .20 * q)
    p = fk(R, root); H = p[:, HD]; Qh = fr(R, HD); at = lambda ks: H + ein(Qh, reshape.head(keys(t, ks, 1.2) * M_) - Bp[HD])      # places given on the head at rest: (left, ahead, up)
    wipe = at([(0, (-.02, .265, 1.550)), (.80, (-.02, .265, 1.550)), (.95, (-.005, .252, 1.552)), (1.45, (.150, .235, 1.552)), (1.60, (.215, .235, 1.542)), (3., (.215, .235, 1.542))]); air = keys(t, [(0, tuple(HL0)), (.12, tuple(HL0)), (.42, (.46, .33, 1.00)), (.70, (.25, .46, 1.30)), (.95, (.10, .47, 1.43)), (1.55, (.30, .43, 1.40)), (1.78, (.47, .36, 1.18)), (1.92, (.51, .30, 1.02)), (2.10, (.50, .24, .95)), (2.60, tuple(HL0)), (3., tuple(HL0))], 1.2) * M_
    k = ss(.62, .92, t) * (1 - ss(1.50, 1.78, t)); hand_to(R, root, 'L', mix(air, wipe, k), unit(mix(np.tile(unit(EP_L), (n, 1)), np.tile(unit([.80, .10, -.62]), (n, 1)), ss(.2, .8, t) * (1 - ss(1.6, 2.2, t)))))
    N_ = unit(mix(np.tile([-.75, .10, .10], (n, 1)), np.tile([-.10, -.90, -.30], (n, 1)), ss(.30, .85, t) * (1 - ss(1.55, 2.0, t)))); palm(R, 'L', N_, 1., keys(t, [(0, -6), (.5, -8), (.9, -14), (1.45, -10), (1.72, -26), (1.88, 24), (2.02, -14), (2.2, -4), (3., -6)], 1.))
    hand_to(R, root, 'R', (H0 + np.outer(u, [-.01, -.035, -.045])) * M_, unit(EP_R)); wield(R, dirs(t, [(0, -10, 33), (.15, -10, 33), (.90, -12, 4), (1.9, -12, 3), (2.75, -10, 33), (3., -10, 33)]), hi=.42); show(R); R, root = blend(R, root, np.maximum(1 - ss(0, .12, t), ss(2.82, 2.98, t)))
    put('Fidget', R, root, dict(L=[(0, n - 1, SL)], R=[(0, n - 1, SR)]), left=clench(t, [(0, 0), (.6, .55), (1.5, .45), (1.72, .40), (1.94, .80), (2.20, .5), (2.7, 0), (3., 0)]))
if wanted('Death'):
    import corpse
    R, root, t, w = once('b_die2', [(0, 0), (.22, .19), (.50, .45), (.78, .72), (1.14, 1.04), (1.50, 1.36), (1.75, 1.50), (2.1, 1.60)], .27, out=False); n = len(t); b = sword_dir(R, 1 - ss(0, .30, t)); R, root = blend(R, root, w); root[:, :2] -= np.outer(ss(.3, 1.2, t), s0[:2]); a_ = np.radians(-16) * ss(.22, .42, t) * (1 - ss(1.1, 1.4, t)); ax_ = ein(fr(R, ix['B_Spine1']), np.array([1., 0, 0])); turn(R, 'B_Neck', rv(ax_ * a_[:, None] * .45)); turn(R, 'B_Head', rv(ax_ * a_[:, None] * .55))      # the chin stays off the collar
    show(wield(R, b), 1 - ss(0, .35, t)); left = clench(t, [(0, 0), (.80, .70), (1.0, .75), (2.1, .5)]); fingers(R, 'R', GRIP[None]); free(R, left); rolls(R); halves(R)
    def flat(Q, turn_, lean, dip):                         # the blade level on its side, ahead of the forearm
        e = -Q[ix['B_R_Forearm']][:, 0] * [1, 1, 0]; e = unit(e); y = rv(Z * (turn_ + SIDE * math.radians(62))) @ e; y = unit(y * math.cos(dip) - Z * math.sin(dip)); z = unit(Z - y * (Z @ y)) * FACE; M = np.stack([np.cross(y, z), y, z], -1) @ rv(Y * lean); Q[SWD] = M; Q[HR] = M @ K_SW.T; [Q.__setitem__(i, Q[par[i]] @ BR[par[i]].T @ BR[i]) for i in KIDS[HR] if i != SWD]; fingers(Q[None], 'R', GRIP[None])
    k = round(1.55 * 30); D, d0, z0 = None, None, None
    SIDE, FACE = 1, 1; q0 = R[k, ix['B_R_Forearm']]; best = None
    for SIDE, FACE in ((1, 1), (1, -1), (-1, 1), (-1, -1)):      # the back of the hand up or down, the blade towards his feet: whichever turns the wrist least
        Q = R[k].copy(); flat(Q, 0., 0., 0.); bn = math.degrees(math.acos(np.clip((Q[ix['B_R_Forearm']][:, 0] @ Q[HR][:, 0]), -1, 1))); tw = abs(math.degrees(float(twistang((Q[ix['B_R_Forearm']].T @ Q[HR] @ BR[HR].T @ BR[ix['B_R_Forearm']])[None])[0]))); foot = Q[SWD][:, 1] @ unit((fk(R[k:k + 1], root[k:k + 1])[0, 0] - fk(R[k:k + 1], root[k:k + 1])[0, HD]) * [1, 1, 0]); c_ = bn + .5 * tw - 40 * foot; print('flat', SIDE, FACE, round(bn), round(tw), round(float(foot), 2)); best = min(best, (c_, SIDE, FACE)) if best else (c_, SIDE, FACE)
    _, SIDE, FACE = best
    # the fall itself: his left foot stays on the floor while the hips sink back over it, then hips, back and head land one after the other and the legs settle; nothing is thrown up again
    LAND = 17; tl = LAND / 30; LEG = ('Thigh', 'Calf', 'Foot', 'Toe0'); low_ = lambda m: skin(R, fk(R, root), m)[..., 2].min(1); J_ = lambda *q: np.isin(W.argmax(1), [ix[x] for x in q])
    wk = .38 * ss(.08, .25, t)                             # the other leg comes up less than the donor's
    for x in LEG: i = ix[f'B_R_{x}']; R[:, i] = slerpR(R[:, i], np.repeat(S0[i][None], n, 0), wk)
    root[:, 1] = s0[1] + keys(t, [(0, 0), (.13, .03), (.30, .13), (.45, .24), (tl, .30), (.75, .32), (2.1, .32)], .8); root[:, 0] = s0[0]
    yaw_ = lambda M: math.atan2(*(M @ BR[0].T @ np.array([1., 0, 0]))[[1, 0]]); a = yaw_(R[LAND, 0]) - yaw_(R[k, 0]); Rk = rv(Z * a) @ R[k]; r_ = root[LAND].copy(); r_[2] = .2; D, d0 = corpse.rest(Rk, r_, K_SW, flat); d0[:2] = root[LAND, :2]
    lt, la, lh, ll = ss(tl - .10, tl + .22, t), ss(.62, 1.30, t), ss(tl - .02, tl + .42, t), ss(tl, tl + .55, t)      # trunk, arms, head, legs
    jf, jh = ix['B_L_Forearm'], ix['B_L_Hand']; r0_ = R[:, jf].transpose(0, 2, 1) @ R[:, jh]; r1_ = np.repeat((D[jf].T @ D[jh])[None], n, 0)
    for s in 'LR':
        for x in LEG: i = ix[f'B_{s}_{x}']; R[LAND + 1:, i] = R[LAND, i]
    lane = {i: la for i in range(NJ)}; lane.update({ix[x]: lt for x in ('B_Pelvis', 'B_Spine', 'B_Spine1')}); lane.update({ix[x]: lh for x in ['B_Neck'] + [NM[j] for j in KIDS[ix['B_Neck']]]})
    for i in range(NJ):
        if not any(NM[i] == f'B_{s}_{x}' for s in 'LR' for x in LEG): R[:, i] = slerpR(R[:, i], np.repeat(D[i][None], n, 0), lane[i])
    R[:, jh] = R[:, jf] @ slerpR(r0_, r1_, ss(.55, 1.5, t))
    root[:, 2] = keys(t, [(0, s0[2]), (.13, s0[2] + .005), (.27, .80), (.37, .66), (.47, .39), (tl, .17), (.70, d0[2]), (2.1, d0[2])], .5)
    tr = J_('B_Pelvis', 'B_Spine', 'B_Spine1') & isp('Cuirass', 'Belt', 'Waist', 'Legs')
    for _ in range(3): z = low_(tr); root[:, 2] += gaussian_filter1d(np.where(t >= tl, .0015 - z, np.maximum(0, .0015 - z)), .5, mode='nearest')
    m_ = J_('B_L_Foot', 'B_L_Toe0'); p0_ = fk(S0[None], s0[None])[0, ix['B_L_Foot']]; A = np.repeat(p0_[None], n, 0); A[:, 1] += keys(t, [(0, 0), (.25, 0), (.40, -.06), (tl, -.20), (2.1, -.20)], .8); q = rv(np.outer(keys(t, [(0, 0), (.33, 0), (tl, -.42), (2.1, -.42)], .8), X)) @ rv(Z * STAND['L'][2]); R0 = R.copy()
    for _ in range(4): R1, over = FEET.ik(R0, root, 'L', A, q, q); z = skin(R1, fk(R1, root), m_)[..., 2].min(1); A[:, 2] += .0015 - z
    print('planted foot, leg too short mm', round(1000 * float(over[:LAND + 1].max())))
    for s in 'LR':
        for x in LEG: i = ix[f'B_{s}_{x}']; R[:LAND + 1, i] = R1[:LAND + 1, i]; R[LAND:, i] = slerpR(np.repeat(R[LAND:LAND + 1, i], n - LAND, 0), np.repeat(D[i][None], n - LAND, 0), ll[LAND:])
    def lift(m, joint, w, extra=None, reach=.3):           # whatever would sink into the floor is turned up at its own joint
        i = ix[joint]; js = [i] + KIDS[i]
        for _ in range(16):
            p = fk(R, root); v = skin(R, p, m); j = v[..., 2].argmin(1); lo = v[np.arange(n), j]
            if extra is not None: e = np.einsum('nij,vj->nvi', R[:, SWD], extra) + p[:, SWD][:, None]; j = e[..., 2].argmin(1); e = e[np.arange(n), j]; lo = np.where((e[:, 2] < lo[:, 2])[:, None], e, lo)
            sh_ = np.maximum(0, .003 - lo[:, 2]) * w
            if sh_.max() < .001: break
            u = lo - p[:, i]; a = gaussian_filter1d(np.maximum(sh_, np.r_[sh_[1:], 0]), 1.) / np.maximum(np.linalg.norm(u[:, :2], axis=1), reach); Q = rv(unit(np.cross(u, Z)) * a[:, None] * 1.1); R[:, js] = np.einsum('nij,nkjl->nkil', Q, R[:, js])
    for s in 'LR': lift(J_(*[f'B_{s}_{x}' for x in LEG[1:]]), f'B_{s}_Thigh', (t >= tl) * 1.)
    lift(J_('B_Head'), 'B_Neck', 1 - lh); lift(J_('B_L_Forearm', 'B_L_ForearmTwist', *[NM[j] for j in [jh] + KIDS[jh]]), 'B_L_UpperArm', 1 - la); lift(J_('B_R_Forearm', 'B_R_ForearmTwist', *[NM[j] for j in [HR] + KIDS[HR]]), 'B_R_UpperArm', 1 - la, corpse.SWV)
    keep_ = R[:, HR].copy(), R[:, SWD].copy(); put('Death', R, root, None, left=left, floor_=True); m = 31; CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], m, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], m, 0)
np.savez_compressed(P / 'work/clips.npz', **CL)
for k, v in INFO.items(): print(k, v)
print({k: v for k, v in FEET.log.items() if 'mm' in str(k)})
