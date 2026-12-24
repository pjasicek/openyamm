"""Step 2d: the mercenary's clips. Bodies from the library (keys in work/donors.txt, sampled by donor.py), laid on our skeleton by motion.py; here: his own stand and sword carry, feet that stay where they stand (plant.py),
a calm head in the gaits (calm.py), the sword hand from the forearm and the blade's direction, and the things that hang on him (dress.py). Writes work/clips.npz (30 fps, world matrices per joint).
clips.py [name ...]: only these (Standing always), the rest of clips.npz stays. Run with claude_shared/gltf_venv."""
import json, sys
from motion import *
import plant, calm, dress
from dress import smooth_t, fr
GP = json.loads((P / 'scripts/grip.json').read_text()); GRIP = np.array(GP['hinge']); THUMB['R'] = np.array(GP['base']); HR, SWD, S1, HD = (ix[x] for x in ('B_R_Hand', 'Sword', 'B_Spine1', 'B_Head')); K_SW = BR[HR].T @ BR[SWD]; BL = K_SW[:, 1]; TILT = math.asin(-BL[0])      # the blade lies in the hand tilted towards the fingers by this much
EASE = np.array([[4, 6, 8], [10, 16, 10], [14, 20, 12], [18, 24, 14], [22, 28, 16]], float); OPEN = np.array([[-8, 0, -4], [-4, 2, 0], [-2, 0, 0], [0, 0, 0], [2, 2, 0]], float)
ein = lambda R, v: np.einsum('nij,nj->ni' if np.ndim(v) > 1 else 'nij,j->ni', R, v); LOWS = isp('Boot', 'Sole'); CL, INFO, STAND = {}, {}, {}
CARRY = unit(np.array([-.05, -.16, 1.]))                   # the native carry: blade upright before the right shoulder
def soft(x, lo, hi, k=.10): return np.where(x > hi - k, hi - k + k * np.tanh((x - hi + k) / k), np.where(x < lo + k, lo + k + k * np.tanh((x - lo - k) / k), x))
def wield(R, b, lo=-.42, hi=.33):
    """The sword hand from the forearm and the wanted blade direction b (n,3): forearm and hand stay in one plane with the blade; the wrist tips it towards the fingers (lo) or back (hi, radians), never sideways out of the grip."""
    e = R[:, ix['B_R_Forearm']][:, :, 0]; b = unit(np.broadcast_to(b, e.shape)); s = (b * e).sum(1); pr = unit(b - s[:, None] * e); d = soft(np.arcsin(np.clip(s, -1, 1)) + TILT, lo, hi)[:, None]
    y = np.cos(d) * pr + np.sin(d) * e; x = np.cos(d) * e - np.sin(d) * pr; R[:, HR] = np.stack([x, y, np.cross(x, y)], -1); R[:, SWD] = R[:, HR] @ K_SW; return R
def soles(R, root): return skin(R, fk(R, root), LOWS)[..., 2].min(1)
def floor(R, root, mode, sig=1.0):
    z = soles(R, root); root = root.copy(); root[:, 2] -= dict(feet=lambda: gaussian_filter1d(z, sig, mode='nearest'), loop=lambda: smooth_t(z, sig, True), low=lambda: np.percentile(z, 4))[mode](); return root
FEET = plant.Planter(g, fk); STRIDE = dict(Walking=1.75, Running=3.16, Sprint=3.95); PUSH = dict(Walking=(20., 6), Running=(6., 3))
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
HIPS = dict(Walking=(1, .0125, 5.0, 2.2, .75), Running=(9, .010, 6., 1.2, .8), Sprint=(7, .010, 9., 2.0, .8))      # middle of the left foot's contact (frame); metres over the standing foot, degrees of turn and of tilt to each side; share of the shift that the spine takes back before the head
def hips(name, R, root):
    """The donor's hips run on rails: a small shift over the standing foot, a turn with the leg that goes forward, a tilt towards the free leg. The feet stay exactly where they are (the legs are solved again), trunk and arms keep their directions."""
    f0, A, yw, rl, back = HIPS[name]; n = len(R); m = n - 1; a = 2 * math.pi * (np.arange(n) - f0) / m; c = np.cos(a); p = fk(R, root); want = {k: (p[:, ix[f'B_{k}_Foot']].copy(), fr(R, ix[f'B_{k}_Foot']), fr(R, ix[f'B_{k}_Toe0'])) for k in 'LR'}
    d = p[:, ix['B_L_Foot'], 1] - p[:, ix['B_R_Foot'], 1]; h = np.fft.rfft(d[:-1]); fwd = np.cos(2 * math.pi * np.arange(n) / m + np.angle(-h[1])); fwd /= np.abs(fwd).max()      # + = left foot ahead
    root = root.copy(); R = R.copy(); root[:, 0] += A * c; q = np.repeat(np.eye(3)[None], n, 0); turn(R, 'B_Pelvis', rv(np.outer(np.radians(-yw) * fwd, Z)) @ rv(np.outer(np.radians(-rl) * c, Y)), kids=False); i = [ix[x] for x in ('B_Spine', 'B_Spine1')] + [ix[f'B_{k}_Clavicle'] for k in 'LR']; R[:, i] = np.einsum('nij,nkjl->nkil', rv(np.outer(-back * A * c / .50, Y)), R[:, i]); short = {}
    for k, (A_, QF, QT) in want.items(): R, over = FEET.ik(R, root, k, A_, QF, QT); short[k] = round(1000 * float(np.maximum(over, 0).max()), 1)
    R[-1], root[-1] = R[0], root[0]; print('hips', name, 'leg too short mm', short); return R, root
def put(name, R, root, plan=None, loop=False, left=EASE, close=1.0, plate=None, knee=None):
    """The last steps every clip shares. plan: contacts of the feet (plant.py)."""
    if plan: R, root = FEET.apply(name, R, root, plan, STRIDE[name] / (len(R) - 1) if name in STRIDE else 0., push=PUSH.get(name, (0., 6)), fade=dict(Walking=10).get(name, plant.FADE), knee=knee)
    if name in calm.CALM: R, root = calm.calm(name, R, root, FEET, fk)
    if name in HIPS: R, root = hips(name, R, root)
    calm_toes(R, plan, loop, (.97, .84, .60, .34, .12) if name == 'Sprint' else (.72, .42, .16)); name == 'Sprint' and calm_feet(R, plan); fingers(R, 'R', GRIP[None] * np.reshape(close, (-1, 1, 1)), hold=close); fingers(R, 'L', left if np.ndim(left) == 3 else left[None]); ro = rolls(R, .38); dress.elbows(R); dress.plates(R, loop);
    if plate: [R.__setitem__((slice(None), i), slerpR(R[:, i], np.repeat(plate[0][i][None], len(R), 0), plate[1])) for i in (ix['B_L_Pauldron'], ix['B_R_Pauldron'])]
    al, _ = dress.skirts(R, root, loop, name=name, floor=plate is not None); sh = dress.scabbard(R, root, loop, al, name=name)
    if plate:                                              # the last word has the floor
        z = np.minimum(skin(R, fk(R, root))[..., 2].min(1), .002); root[:, 2] += np.maximum(gaussian_filter1d(.002 - z, 1.), .002 - z)
    if loop: R[-1], root[-1] = R[0], root[0]
    p = fk(R, root); p[:, ix['Scabbard']] += sh
    if loop: p[-1] = p[0]
    CL[name + '|R'], CL[name + '|p'] = R, p; z = skin(R, p)[..., 2]; js = ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand'); st = np.linalg.norm(np.diff(p[:, [ix[x] for x in js]], axis=0), axis=2) * 1000; tip = p[:, SWD] + R[:, SWD][:, :, 1] * .79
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
def look(R, level=-.02, k=1.):                             # the head looks ahead, level
    f = ein(fr(R, HD), -Y); a = np.array([Ro.from_matrix(minrot(x, unit([x[0] * (1 - k), -1, level]))).as_rotvec() for x in f]); turn(R, 'B_Neck', rv(a * .4)); f = ein(fr(R, HD), -Y); turn(R, 'B_Head', np.array([minrot(x, unit([x[0] * (1 - k), -1, level])) for x in f])); return R
def yaw_lean(R, j):
    q = fr(R, j); f = ein(q, -Y); u = ein(q, Z); a = np.arctan2(f[:, 0], -f[:, 1]); d = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); return a, np.arctan2((u * d).sum(1), u[:, 2])
def aim(R, n, yaw=None, lean=None, k=1.):                  # turns joint n and all it carries so that it faces yaw (+ = right side forward) and leans forward by lean (degrees); what else the donor does with it stays
    a, l = yaw_lean(R, ix[n]); y = a if yaw is None else a + k * (np.radians(yaw) - a); q = rv(np.outer(y, Z)) @ rv(np.outer(l * 0 if lean is None else k * (np.radians(lean) - l), X)) @ rv(np.outer(-a, Z)); turn(R, n, q)
def trunk(R, t, hips, chest, lean, hl=.25):                # own keys (time, degrees): the hips lead, the chest follows, the spine lies between
    h, c, l = (keys(t, x, .8) for x in (hips, chest, lean)); aim(R, 'B_Pelvis', h, l * hl); aim(R, 'B_Spine', h * .5 + c * .5, l * .62); aim(R, 'B_Spine1', c, l)
def face(R, w, level=-.06, side=.2):                       # eyes on the victim: neck and head share the turn
    for n, k in (('B_Neck', .45), ('B_Head', 1.)): f = ein(fr(R, HD), -Y); turn(R, n, rv(np.array([Ro.from_matrix(minrot(x, unit([x[0] * side, -1, lv]))).as_rotvec() for x, lv in zip(f, np.broadcast_to(level, len(f)))]) * (k * w)[:, None]))
# --- standing: the donor's trunk, his own feet, carry and hanging arm; one slow breath
ROLL = lambda R, n, a: turn(R, n, rv(np.outer(np.radians(a), Y)))      # tilts to the side: + = right side up
REL = np.array([-.115, -.245, -.215]); T = 3.0; n = 91; t = np.linspace(0, T, n); c = load('s_stand'); R, root = sample(c, np.zeros(n)); br = np.sin(2 * math.pi * t / T); b2 = np.sin(2 * math.pi * t / T - .7)
turn(R, 'B_Spine', rv(np.outer(-.010 * br, X))); turn(R, 'B_Spine1', rv(np.outer(-.016 * br, X) + np.outer(.010 * b2, Y))); o_ = np.ones(n); sway = np.sin(2 * math.pi * t / T - 1.2); sway -= sway[0]
aim(R, 'B_Pelvis', -5 * o_); ROLL(R, 'B_Pelvis', 3.2 * o_ - .5 * sway); aim(R, 'B_Spine', -4 * o_); ROLL(R, 'B_Spine', -2.4 * o_ - .5 * sway); aim(R, 'B_Spine1', -3 * o_ + .6 * sway, 1.5 * o_); ROLL(R, 'B_Spine1', -2.2 * o_ - .1 * sway)      # weight on the right leg, the left hip lower, the shoulders against it
look(R, -.03); root[:, :2] = [-.022, -.010]; root[:, 0] += .009 * sway; root[:, 2] = Bp[0, 2] - .014 - .003 * (1 - np.cos(2 * math.pi * t / T)) * .5
FX = {'L': (.120, -.180, 15), 'R': (-.112, -.082, -19)}; right_arm(R, root, REL + np.outer(b2 - b2[0], [0, -.004, .006])); left_arm(R, root, .025 * b2); wield(R, CARRY + np.outer(b2 - b2[0], [.004, .012, 0])); STAND = {s: (x, y, math.radians(a)) for s, (x, y, a) in FX.items()}
for s in 'LR':                                             # both feet flat: the donor only gives the bend of the knees
    for x in ('Thigh', 'Calf', 'Foot', 'Toe0'): R[:, ix[f'B_{s}_{x}']] = (rv([0, 0, STAND[s][2]]) if x in ('Foot', 'Toe0') else rv([0, 0, STAND[s][2] * .7]) @ rv([-.10 if x == 'Thigh' else .10, 0, 0])) @ BR[ix[f'B_{s}_{x}']]
put('Standing', R, root, dict(L=[(0, n - 1, STAND['L'])], R=[(0, n - 1, STAND['R'])]), True); S0, s0 = CL['Standing|R'][0].copy(), CL['Standing|p'][0, 0].copy()
ONLY = sys.argv[1:]; wanted = lambda k: not ONLY or k in ONLY
if ONLY: CL = {**{k: v for k, v in np.load(P / 'work/clips.npz').items()}, **CL}
def blend(R, root, w):
    for i in range(NJ): R[:, i] = slerpR(R[:, i], np.repeat(S0[i][None], len(R), 0), w)
    return R, root * (1 - w[:, None]) + s0 * w[:, None]
# --- gaits: the donor's march and run; sword carried upright as on the sprite, the free arm swings against the left leg
def harm(x, k):                                            # the first k harmonics of a loop
    f = np.fft.rfft(x[:-1], axis=0); f[k + 1:] = 0; y = np.fft.irfft(f, len(x) - 1, axis=0); return np.concatenate([y, y[:1]])
def gait(name, src, T, plan, legs=1.0, swing=.55, bent=.35, lean=0., rel=REL, bob=(0, 0), carry=CARRY, share=.10, fl='loop', out=.37, lagf=1.):
    if not wanted(name): return
    c = load(src); ts = c['t'][-1]; n = round(T * 30) + 1; t = np.linspace(0, T, n); R, root = sample(c, t / T * ts); w = ss(.80, 1., t / T); e = Ro.from_matrix(R[-1] @ R[0].transpose(0, 2, 1)).as_rotvec()      # close the loop
    for i in range(NJ): R[:, i] = rv(-np.outer(w, e[i])) @ R[:, i]
    root -= np.outer(w, root[-1] - root[0]); m = root[:-1].mean(0); root[:, :2] -= m[:2]
    if legs != 1:                                          # longer or shorter steps: the legs swing more or less about their mean
        for x in ('Thigh', 'Calf', 'Foot', 'Toe0'):
            for s in 'LR': i = ix[f'B_{s}_{x}']; M = Ro.from_matrix(R[:-1, i]).mean(); R[:, i] = (Ro.from_rotvec((Ro.from_matrix(R[:, i]) * M.inv()).as_rotvec() * legs) * M).as_matrix()
    if lean: turn(R, 'B_Spine', np.repeat(rv(X * lean)[None], n, 0))
    look(R, -.04, .8); th = lambda s: (lambda a: harm(a - a[:-1].mean(), 2))(np.arcsin(np.clip(ein(R[:, ix[f'B_{s}_Thigh']], X)[:, 1], -1, 1))); aL, aR = th('L'), th('R'); aL, aR = aL / np.abs(aL).max(), aR / np.abs(aR).max()      # + = thigh forwards
    root = floor(R, root, fl, 1.2); ph = harm(aL, 1); left_arm(R, root, -swing * ph, bent=bent, out=out); lag = np.interp((np.arange(n) - lagf) % (n - 1), np.arange(n), ph); lb = np.interp((np.arange(n) - lagf - 1.5) % (n - 1), np.arange(n), ph); right_arm(R, root, np.asarray(rel) + np.outer(lag, [0, -bob[0], bob[1]])); b = carry + share * np.outer(lb, [0, -1., 0]); wield(R, b); put(name, R, root, plan, True)
W1 = CARRY
gait('Walking', 's_walk', .967, dict(L=[(23, 37, None)], R=[(8, 22, None)]), legs=1.08, swing=.52, bob=(.062, .014), lean=.13, share=.09, out=.31)
gait('Running', 's_run', .667, dict(L=[(7, 11, None)], R=[(17, 21, None)]), legs=.86, swing=.50, bent=.95, bob=(.080, .022), carry=unit(np.array([-.10, -.42, 1.])), fl='low', out=.30, lean=.11)
gait('Sprint', 's_run', .533, dict(L=[(6, 8, None)], R=[(14, 16, None)]), legs=.98, swing=.50, bent=1.05, bob=(.085, .024), carry=unit(np.array([-.12, -.55, 1.])), fl='low', out=.30, lean=.17)
# --- one-shots
ARM_R = [ix['B_R_UpperArm']] + KIDS[ix['B_R_UpperArm']]
def once(src, warp, ein_=.12, eout=.25, out=True):
    c = load(src); T = warp[-1][0]; n = round(T * 30) + 1; t = np.linspace(0, T, n); s = np.interp(t, *zip(*warp)); s = gaussian_filter1d(s, .8, mode='nearest'); s[0], s[-1] = warp[0][1], warp[-1][1]; R, root = sample(c, s); DON['b'] = donor_blade(src, s); R[:, SWD] = R[:, HR] @ K_SW; root[:, :2] += s0[:2] - root[0, :2]; w = 1 - ss(0, ein_, t); w = np.maximum(w, ss(T - eout, T, t)) if out else w; return R, root, t, w
DON = {}
def donor_blade(src, s):
    d = np.load(P / f'work/donors/{src}.npz'); h = [str(x) for x in d['names']].index('Bip01 R Hand'); return unit(np.stack([np.interp(s, d['t'], d['R'][:, h, a, 1]) for a in range(3)], 1))
def sword_dir(R, w):                                       # the donor's own blade, the carry at both ends
    b = gaussian_filter1d(DON['b'], .8, axis=0, mode='nearest'); return unit(b * (1 - w[:, None]) + CARRY * w[:, None])
def hand_to(R, root, s, pos, pole, w=1., lift=0.):                  # an arm by its hand: pos (n,3) in the room, the elbow towards pole; w: share against the pose that is there
    n = len(R); p = fk(R, root); Q = R.copy(); o = p[:, ix[f'B_{s}_UpperArm']]; v = pos - o; l = np.linalg.norm(v, axis=1); m = (UL + FL) * .986; q = m - .022 * np.logaddexp(0, (m - l) / .022); pos = o + v * (np.minimum(q, l) / l)[:, None];      # the elbow never locks
    d = two(Q, p, s, 'arm', pos, np.broadcast_to(pole, (n, 3)).astype(float)); js = [ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')]; Q[:, js[2]] = Q[:, js[1]] @ BR[js[1]].T @ BR[js[2]] @ rv(np.outer(np.radians(lift) * np.ones(n), Y))      # lift: the hand bent back, degrees
    for i in js: R[:, i] = slerpR(R[:, i], Q[:, i], np.broadcast_to(w, n))
    return d
def elbow_pole(R, root, s):                                # where the elbow points now
    p = fk(R, root); a, e, h = (p[:, ix[f'B_{s}_{x}']] for x in ('UpperArm', 'Forearm', 'Hand')); u = unit(h - a); q = e - a; return unit(q - (q * u).sum(1)[:, None] * u)
def dirs(t, ks):                                           # blade keys (time, side, above level) in degrees -> directions
    a = np.radians(keys(t, [(k[0], k[1:]) for k in ks], .6)); return np.stack([np.sin(a[:, 0]) * np.cos(a[:, 1]), -np.cos(a[:, 0]) * np.cos(a[:, 1]), np.sin(a[:, 1])], 1)
def mix(a, b, w): return a * (1 - w[:, None]) + b * w[:, None]
M_ = np.array([1., -1, 1])                                 # keys are written (left, ahead, up)
if wanted('Attack'):
    # the donor's chop with his own blade up to the hit; own keys for hips, chest and free arm, and for the short low end and the way back
    R, root, t, w = once('b_w1', [(0, 0), (.05, .035), (.25, .13), (.36, .24), (.395, .335), (.60, .55), (.80, .72), (1.80, 1.70)], .14, .50); b = sword_dir(R, 1 - ss(0, .24, t)); R, root = blend(R, root, w); root[:, 1] -= .15 * ss(.32, .56, t); p = fk(R, root); H0, E0 = p[:, HR].copy(), elbow_pole(R, root, 'R')
    root = s0 + (keys(t, [(0, (0, 0, 0)), (.20, (-.025, -.025, -.005)), (.36, (-.045, -.045, .005)), (.45, (-.035, .01, 0)), (.53, (-.005, .10, -.02)), (.60, (.02, .155, -.035)), (.70, (.045, .19, -.055)), (.84, (.05, .20, -.065)), (1.02, (.04, .17, -.045)), (1.30, (0, .06, -.012)), (1.52, (-.004, .004, -.002)), (1.80, (0, 0, 0))], .8)) * M_
    trunk(R, t, [(0, 0), (.15, -10), (.30, -22), (.37, -20), (.45, 0), (.53, 11), (.60, 16), (.75, 17), (.95, 14), (1.30, 4), (1.60, 0)], [(0, 0), (.15, -24), (.30, -46), (.38, -44), (.46, -15), (.53, 6), (.60, 21), (.70, 30), (.84, 31), (1.0, 23), (1.35, 5), (1.65, 0)], [(0, 0), (.18, -7), (.36, -12), (.45, -8), (.53, 0), (.60, 9), (.70, 16), (.84, 18), (1.05, 13), (1.35, 4), (1.65, 0)])
    face(R, ss(0, .2, t) * (1 - ss(1.4, 1.7, t)))
    P1 = fk(R, root)[:, HR]; HK = keys(t, [(.0, (0, .70, 1.05)), (.60, (-.01, .68, 1.08)), (.65, (.02, .66, .94)), (.74, (.045, .60, .86)), (.84, (.035, .56, .83)), (.97, (-.02, .53, .87)), (1.17, (-.15, .47, .95)), (1.38, (-.25, .37, 1.02)), (1.62, tuple(H0[-1] * M_)), (1.80, tuple(H0[-1] * M_))], .8) * M_; k = ss(.575, .645, t); hand_to(R, root, 'R', mix(mix(H0, P1, .5 * ss(.38, .44, t) * (1 - ss(.50, .60, t))), HK, k), unit(mix(E0, np.tile(unit([-.85, .25, -.50]), (len(t), 1)), ss(.57, .78, t))))
    b = unit(mix(b, dirs(t, [(0, 8, 28), (.60, 0, 32), (.65, 7, 10), (.71, 12, -3), (.79, 15, -11), (.88, 14, -9), (1.0, 9, 12), (1.20, 2, 42), (1.40, -4, 67), (1.62, 17, 80.5), (1.80, 17, 80.5)]), ss(.60, .67, t))); b = unit(mix(b, np.tile(CARRY, (len(t), 1)), ss(1.40, 1.66, t))); wield(R, b, lo=-.62 + .09 * ss(.60, .70, t))
    hand_to(R, root, 'L', keys(t, [(0, (.31, .07, .83)), (.14, (.30, .20, 1.0)), (.28, (.20, .39, 1.22)), (.42, (.18, .43, 1.22)), (.52, (.28, .27, 1.06)), (.60, (.35, .10, .97)), (.74, (.37, .02, .93)), (.95, (.37, .02, .91)), (1.25, (.35, .05, .87)), (1.55, (.31, .07, .83)), (1.8, (.31, .07, .83))], .8) * M_, unit([.55, .70, -.60]), ss(0, .16, t) * (1 - ss(1.25, 1.6, t)), 38 * ss(.03, .27, t) * (1 - ss(.45, .62, t)))
    turn(R, 'B_R_Foot', rv(np.outer(np.radians(16) * ss(.44, .60, t) * (1 - ss(1.0, 1.3, t)), X))); L_ = STAND['L']; L1_ = (L_[0] + .07, L_[1] - .27, L_[2] * 1.); R, root = blend(R, root, np.maximum(1 - ss(0, .13, t), ss(1.35, 1.7, t)))
    put('Attack', R, root, dict(L=[(0, 8, L_, .055), (16, 33, L1_, .045), (43, len(R) - 1, L_)], R=[(0, len(R) - 1, STAND['R'])]), left=keys(t, [(0, EASE.ravel()), (.30, OPEN.ravel()), (1.0, OPEN.ravel()), (1.8, EASE.ravel())]).reshape(-1, 5, 3),
        knee=dict(L=keys(t, [(0, 0), (.30, 1), (.62, 8), (.85, 8), (1.30, 0), (1.80, 0)], 1.5), R=keys(t, [(0, 0), (.32, 9), (.62, 5), (.85, 5), (1.30, 0), (1.80, 0)], 1.5)))      # the hips have their own keys: the knees go with the feet
if wanted('Hit'):
    R, root, t, w = once('s_hit2', [(0, .17), (.07, .22), (.20, .34), (.33, .46), (.70, .80)], .14, .40); b = sword_dir(R, np.maximum(1 - ss(0, .14, t), ss(.26, .66, t))); R, root = blend(R, root, w); wield(R, b); put('Hit', R, root, dict(L=[(0, len(R) - 1, STAND['L'])], R=[(0, len(R) - 1, STAND['R'])]), left=keys(t, [(0, EASE.ravel()), (.2, OPEN.ravel()), (.7, EASE.ravel())]).reshape(-1, 5, 3), knee=dict(L=0 * t, R=0 * t))
if wanted('Fidget'):
    # as on the sprite: he lifts the sword, holds it upright before his face, looks at it and lets it down again; the weight goes over to the left leg and back
    R, root, t, w = once('s_f1', [(0, 0), (2.4, 2.2)], .35, .45); R = np.repeat(S0[None], len(t), 0); u = ss(.35, 1.0, t) * (1 - ss(1.55, 2.2, t)); q = ss(.15, .75, t) * (1 - ss(1.7, 2.35, t))
    root = s0 + np.outer(u, [.026, .004, -.006]); ROLL(R, 'B_Pelvis', -3.2 * u); aim(R, 'B_Pelvis', -5 + 7 * u); ROLL(R, 'B_Spine', 1.8 * u); aim(R, 'B_Spine', -4 + 9 * q); aim(R, 'B_Spine1', -3 + 12 * q, 1.5 - 4 * q); ROLL(R, 'B_Spine1', 1.8 * u)
    HF = keys(t, [(0, (-.30, .33, 1.07)), (.12, (-.30, .33, 1.07)), (.42, (-.26, .42, 1.22)), (.72, (-.13, .40, 1.31)), (.95, (-.06, .345, 1.27)), (1.25, (-.06, .335, 1.255)), (1.50, (-.065, .34, 1.26)), (1.80, (-.17, .385, 1.20)), (2.10, (-.285, .345, 1.09)), (2.4, (-.30, .33, 1.07))], 2.) * M_
    hand_to(R, root, 'R', HF, unit([-.75, .30, -.60]), np.maximum(0, ss(.05, .35, t) * (1 - ss(2.0, 2.35, t)))); wield(R, unit(mix(np.tile(CARRY, (len(t), 1)), np.tile(unit([.0, -.05, 1.]), (len(t), 1)), q)))
    hand_to(R, root, 'L', keys(t, [(0, (.29, .09, .84)), (.3, (.30, .10, .85)), (.95, (.29, .19, .90)), (1.5, (.29, .18, .90)), (2.2, (.29, .09, .84)), (2.4, (.29, .09, .84))], 2.) * M_, unit([.55, .70, -.60]), ss(.1, .5, t) * (1 - ss(1.9, 2.3, t)), 10.)
    e = ss(.55, 1.0, t) * (1 - ss(1.50, 1.95, t)); face(R, np.ones(len(t)), -.03 + .17 * e); turn(R, 'B_Head', rv(np.outer(np.radians(-5) * e, Y))); R, root = blend(R, root, np.maximum(1 - ss(0, .10, t), ss(2.25, 2.4, t)))
    put('Fidget', R, root, dict(L=[(0, len(R) - 1, STAND['L'])], R=[(0, len(R) - 1, STAND['R'])]))
if wanted('Death'):
    import corpse
    R, root, t, w = once('s_die', [(0, 0), (.55, .50), (.95, .80), (1.30, 1.03), (1.80, 1.40)], .22, out=False); n = len(t); b = sword_dir(R, 1 - ss(0, .30, t)); R, root = blend(R, root, w); root[:, :2] -= np.outer(ss(.3, 1.2, t), s0[:2]);      # the dead body lies where it lay before
    wield(R, b); OP = OPEN.ravel(); left = keys(t, [(0, EASE.ravel()), (.35, OP), (1.0, OP), (1.8, (OPEN * .5 + EASE * .5).ravel())]).reshape(-1, 5, 3); fingers(R, 'R', GRIP[None]); fingers(R, 'L', left); rolls(R); dress.elbows(R)
    def flat(Q, turn_, lean, dip):                         # the blade level on its side, ahead of the forearm
        e = -Q[ix['B_R_Forearm']][:, 0] * [1, 1, 0]; e = unit(e); a = turn_ + math.radians(62); y = rv(Z * a) @ e; y = unit(y * math.cos(dip) - Z * math.sin(dip)); z = unit(Z - y * (Z @ y)); M = np.stack([np.cross(y, z), y, z], -1) @ rv(Y * lean); Q[SWD] = M; Q[HR] = M @ K_SW.T; [Q.__setitem__(i, Q[par[i]] @ BR[par[i]].T @ BR[i]) for i in KIDS[HR] if i != SWD]; fingers(Q[None], 'R', GRIP[None])
    k = n - 1; D, d0 = corpse.rest(R[k], root[k], K_SW, flat); lie = ss(1.02, 1.42, t); solid = ~isp('Skirt'); z = skin(R, fk(R, root))[..., 2].min(1); root[:, 2] -= gaussian_filter1d(np.minimum(z, 0) , .8) + ss(.1, .5, t) * gaussian_filter1d(np.maximum(z, 0), 1.2)
    jf, jh = ix['B_L_Forearm'], ix['B_L_Hand']; r0_ = R[:, jf].transpose(0, 2, 1) @ R[:, jh]; r1_ = np.repeat((D[jf].T @ D[jh])[None], n, 0)
    for i in range(NJ): R[:, i] = slerpR(R[:, i], np.repeat(D[i][None], n, 0), lie)
    R[:, jh] = R[:, jf] @ slerpR(r0_, r1_, ss(.55, 1.42, t))      # the free hand turns with its forearm, over a longer time, so that it never flips round
    root = root * (1 - lie[:, None]) + d0 * lie[:, None]
    for _ in range(14):                                    # the arm holds the blade off the floor, the body stays down
        p = fk(R, root); z = np.einsum('nij,vj->nvi', R[:, SWD], corpse.SWV)[..., 2].min(1) + p[:, SWD, 2]; sh_ = np.maximum(0, .004 - z) * (1 - lie)
        if sh_.max() < .001: break
        u = p[:, SWD] + R[:, SWD][:, :, 1] * .6 - p[:, ix['B_R_UpperArm']]; a = gaussian_filter1d(np.maximum(sh_, np.r_[sh_[1:], 0]), 1.) / np.maximum(np.linalg.norm(u[:, :2], axis=1), .3); q = rv(unit(np.cross(u, Z)) * a[:, None] * 1.1); R[:, ARM_R] = np.einsum('nij,nkjl->nkil', q, R[:, ARM_R])
    for _ in range(3): p = fk(R, root); z = np.minimum(skin(R, p)[..., 2].min(1), (np.einsum('nij,vj->nvi', R[:, SWD], corpse.SWV)[..., 2]).min(1) + p[:, SWD, 2]); up = np.maximum(0, .001 - z); root[:, 2] += np.maximum(up, gaussian_filter1d(up, 1.)) 
    put('Death', R, root, None, left=left, plate=(D, lie)); m = 31; CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], m, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], m, 0)
np.savez_compressed(P / 'work/clips.npz', **CL)
for k, v in INFO.items(): print(k, v)
print({k: v for k, v in FEET.log.items() if 'mm' in str(k)})
