"""Step 2d: the dark elf warrior's clips. Bodies from the library (keys in work/donors.txt and work/donors_fbx.txt, sampled by donor.py and donor_fbx.py), laid on our skeleton by motion.py; here: his own stand, the path of the
two-hand sword, both arms solved on it (hold.py), feet that stay where they stand (plant.py), a calm head in the gaits (calm.py), elbow and shoulder plates (dress.py). Writes work/clips.npz (30 fps, world matrices per joint).
clips.py [name ...]: only these (Standing always), the rest of clips.npz stays. Run with claude_shared/gltf_venv."""
import sys
import hold, plant, calm, dress
from hold import *
HD = ix['B_Head']; LOWS = isp('Boot', 'Sole'); CL, INFO = {}, {}; M_ = np.array([1., -1, 1])      # keys are written (left, ahead, up)
EASE = np.array([[4, 6, 8], [10, 16, 10], [14, 20, 12], [18, 24, 14], [22, 28, 16]], float); OPEN = np.array([[-10, -4, -4], [-6, 2, 0], [-4, 0, 0], [-2, 0, 0], [0, 2, 0]], float)
ONLY = sys.argv[1:]; wanted = lambda k: not ONLY or k in ONLY
FEET = plant.Planter(g, fk); STRIDE = dict(Walking=1.62, Running=2.50, Sprint=2.72); PUSH = dict(Walking=(16., 6), Running=(6., 3))
def soles(R, root): return skin(R, fk(R, root), LOWS)[..., 2].min(1)
def look(R, level=-.02, k=1.):                             # the head looks ahead, level
    f = ein(fr(R, HD), -Y); a = np.array([Ro.from_matrix(minrot(x, unit([x[0] * (1 - k), -1, level]))).as_rotvec() for x in f]); turn(R, 'B_Neck', rv(a * .4)); f = ein(fr(R, HD), -Y); turn(R, 'B_Head', np.array([minrot(x, unit([x[0] * (1 - k), -1, level])) for x in f])); return R
def yaw_lean(R, j):
    q = fr(R, j); f = ein(q, -Y); u = ein(q, Z); a = np.arctan2(f[:, 0], -f[:, 1]); d = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); return a, np.arctan2((u * d).sum(1), u[:, 2])
def aim(R, n, yaw=None, lean=None, k=1.):                  # turns joint n and all it carries so that it faces yaw (+ = right side forward) and leans forward by lean (degrees); what else the donor does with it stays
    a, l = yaw_lean(R, ix[n]); y = a if yaw is None else a + k * (np.radians(yaw) - a); q = rv(np.outer(y, Z)) @ rv(np.outer(l * 0 if lean is None else k * (np.radians(lean) - l), X)) @ rv(np.outer(-a, Z)); turn(R, n, q)
def face(R, w, level=-.06, side=.2):                       # eyes on the victim: neck and head share the turn
    for n, k in (('B_Neck', .45), ('B_Head', 1.)): f = ein(fr(R, HD), -Y); turn(R, n, rv(np.array([Ro.from_matrix(minrot(x, unit([x[0] * sd, -1, lv]))).as_rotvec() for x, lv, sd in zip(f, np.broadcast_to(level, len(f)), np.broadcast_to(side, len(f)))]) * (k * w)[:, None]))
ROLL = lambda R, n, a: turn(R, n, rv(np.outer(np.radians(a), Y)))      # tilts to the side: + = right side up
def bdir(side, up): a, e = np.radians(np.broadcast_arrays(np.asarray(side, float), np.asarray(up, float))); return np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1)      # blade: degrees to his left of straight ahead, degrees above level
def put(name, R, root, plan=None, loop=False, left=None, right=None):
    """The last steps every clip shares; the hands are on the sword already. left, right: (weight of the open hand n, its fingers (5,3) or (n,5,3))."""
    calm_toes(R, plan, loop)
    for s in 'LR':                                         # a foot that has just left the ground: its toes never dip below the floor
        m = np.flatnonzero(isp('Boot.' + s, 'Sole.' + s) & (W[:, ix[f'B_{s}_Toe0']] > .3)); O_ = ix[f'B_{s}_Toe0']
        for _ in range(24):
            f = np.flatnonzero(skin(R, fk(R, root), m)[..., 2].min(1) < -.0012)
            if not len(f): break
            q = fr(R[f], ix[f'B_{s}_Foot'])[:, :, 0]; R[f, O_] = rv(-q * .02) @ R[f, O_]
    for s, o in (('R', right), ('L', left)):
        w = np.zeros(len(R)) if o is None else np.asarray(o[0], float); fingers(R, s, HINGE[None] * (1 - w)[:, None, None] + (0 if o is None else np.asarray(o[1]) * w[:, None, None]), hold=1 - w)
    rolls(R); dress.elbows(R); dress.plates(R, loop)
    if loop: R[-1], root[-1] = R[0], root[0]
    p = fk(R, root); CL[name + '|R'], CL[name + '|p'] = R, p; note(name)
def note(name):
    R, p = CL[name + '|R'], CL[name + '|p']; z = skin(R, p)[..., 2]; js = ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand'); st = np.linalg.norm(np.diff(p[:, [ix[x] for x in js]], axis=0), axis=2) * 1000; tip = p[:, SWD] + R[:, SWD][:, :, 1] * 1.2; gap = np.linalg.norm(p[:, HL] + ein(R[:, HL], O_L) - p[:, SWD] - R[:, SWD][:, :, 1] * LEFT, axis=1) * 1000
    ang = {x[2:]: int(np.degrees(np.linalg.norm(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1, ix[x]], R[1:, ix[x]])).as_rotvec(), axis=1)).max()) for x in ('B_R_Hand', 'B_L_Hand', 'B_R_UpperArm', 'B_L_UpperArm', 'B_Head', 'B_L_Calf', 'B_R_Calf')} if len(R) > 1 else {}
    INFO[name] = {'s': round((len(R) - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'max step mm pelvis chest head RH LH': st.max(0).round().astype(int).tolist(), 'deg/frame': ang, 'left fist off the grip mm': round(float(gap.max()), 1), 'tip lowest mm': round(tip[:, 2].min() * 1000)}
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
# --- standing: the donor's guard, less deep than his, as on the sprite: knees bent, left foot ahead, hands before the belly, blade up over the right shoulder
T = 3.0; n = 91; t = np.linspace(0, T, n); R, root = sample(load('gi4'), t / T * 2.); br = np.sin(2 * math.pi * t / T); b2 = np.sin(2 * math.pi * t / T - .7); b2 -= b2[0]; o_ = np.ones(n); sway = np.sin(2 * math.pi * t / T - 1.2); sway -= sway[0]
aim(R, 'B_Pelvis', -14 * o_, 8 * o_); aim(R, 'B_Spine', -10 * o_, 15 * o_); aim(R, 'B_Spine1', -6 * o_ + .6 * sway, 20 * o_ + .8 * br); ROLL(R, 'B_Pelvis', 1.5 * o_ - .4 * sway); ROLL(R, 'B_Spine1', -1.5 * o_); look(R, -.05)
root[:] = Bp[0] + [-.010, .050, -.072]; root[:, 0] += .008 * sway; root[:, 2] -= .004 * (1 - np.cos(2 * math.pi * t / T)) * .5
STAND = dict(L=(.185, -.250, math.radians(16)), R=(-.195, .060, math.radians(-32)))
for s in 'LR':
    for x in ('Thigh', 'Calf', 'Foot', 'Toe0'): R[:, ix[f'B_{s}_{x}']] = (rv([0, 0, STAND[s][2]]) if x in ('Foot', 'Toe0') else rv([0, 0, STAND[s][2] * .8]) @ rv([-.12 if x == 'Thigh' else .12, 0, 0])) @ BR[ix[f'B_{s}_{x}']]
R, root = FEET.apply('Standing', R, root, dict(L=[(0, n - 1, STAND['L'])], R=[(0, n - 1, STAND['R'])]))
PS0, B0 = np.array([-.165, -.375, .995]), unit(np.array([-.46, .10, 1.]))
arms('Standing', R, root, PS0 + np.outer(b2, [0, -.002, .006]), B0 + np.outer(b2, [.003, .008, 0]), True, stand=True); hold.report('Standing'); put('Standing', R, root, None, True); S0, s0 = CL['Standing|R'][0].copy(), CL['Standing|p'][0, 0].copy()
if ONLY: CL = {**{k: v for k, v in np.load(P / 'work/clips.npz').items()}, **CL}
# --- gaits: the donor's guarded walk and run; the trunk keeps the stand's carriage and takes the donor's turns about it, the sword rides on the chest as on the sprite
TRUNK = ['B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Neck', 'B_Head', 'B_L_Clavicle', 'B_R_Clavicle']; REL = S0[S1].T @ (PS0 - CL['Standing|p'][0, S1]); BREL = S0[S1].T @ B0
def harm(x, k):                                            # the first k harmonics of a loop
    f = np.fft.rfft(x[:-1], axis=0); f[k + 1:] = 0; y = np.fft.irfft(f, len(x) - 1, axis=0); return np.concatenate([y, y[:1]])
def loopR(R, k): M = Ro.from_matrix(R[:-1]).mean(); return (Ro.from_rotvec(harm((Ro.from_matrix(R) * M.inv()).as_rotvec(), k)) * M).as_matrix()
def gait(name, src, T, plan, legs=1.0, lean=0., up=0., turn_=1., rel=(0, 0, 0), carry=(0, 0, 0), k=3, sway=.5, yaw=0., side=0.):
    """legs: longer or shorter steps; up: metres the pelvis rides above the donor's; turn_: share of the donor's trunk turns; carry: added to the blade's direction (left, ahead, up); sway: share of the chest's turns that the sword takes."""
    if not wanted(name): return
    c = load(src); ts = c['t'][-1]; n = round(T * 30) + 1; t = np.linspace(0, T, n); R, root = sample(c, t / T * ts); w = ss(.80, 1., t / T); e = Ro.from_matrix(R[-1] @ R[0].transpose(0, 2, 1)).as_rotvec()      # close the loop
    for i in range(NJ): R[:, i] = rv(-np.outer(w, e[i])) @ R[:, i]
    root -= np.outer(w, root[-1] - root[0]); m = root[:-1].mean(0); root[:, :2] -= m[:2]; p = fk(R, root); want = {}
    for s in 'LR':
        i = ix[f'B_{s}_Foot']; A = p[:, i].copy(); h = p[:, ix[f'B_{s}_Thigh']]; A[:, 0] += side; A[:, 1] = root[:, 1].mean() + (A[:, 1] - root[:, 1].mean()) * legs; want[s] = (A, fr(R, i), fr(R, ix[f'B_{s}_Toe0']))
    for j in TRUNK: i = ix[j]; M = Ro.from_matrix(R[:-1, i]).mean(); d = harm((Ro.from_matrix(R[:, i]) * M.inv()).as_rotvec(), k) * turn_; R[:, i] = rv(d) @ (rv([math.radians(lean) * dict(B_Pelvis=.5, B_Spine=.8).get(j, 1.) * (j not in ('B_Neck', 'B_Head')), 0, 0]) @ rv(Z * math.radians(yaw)) @ S0[i])
    root = harm(root, k); root[:, 2] += up; root[:, 1] += .02
    for s, (A, QF, QT) in want.items(): R, _ = FEET.ik(R, root, s, A, QF, QT)
    look(R, -.04, .85); R[-1], root[-1] = R[0], root[0]; R, root = FEET.apply(name, R, root, plan, STRIDE[name] / (n - 1), push=PUSH.get(name, (0., 6)), fade=dict(Walking=10).get(name, plant.FADE)); R, root = calm.calm(name, R, root, FEET, fk)
    p = fk(R, root); q = R[:, S1]; qm = Ro.from_matrix(q[:-1]).mean().as_matrix(); lagk = lambda x, f: np.stack([np.interp((np.arange(n) - f) % (n - 1), np.arange(n), x[:, a]) for a in range(x.shape[1])], 1); v = harm((Ro.from_matrix(q) * Ro.from_matrix(qm).inv()).as_rotvec(), 2); qs = rv(v) @ qm; ql = rv(lagk(v, 1.) * sway) @ qm
    ps = harm(p[:, S1], 3) + ein(qs, REL) + np.asarray(rel) * M_; b = unit(ein(ql, BREL) + np.asarray(carry) * M_); arms(name, R, root, ps, b, True); hold.report(name); put(name, R, root, plan, True)
gait('Walking', 'gw0', .967, dict(L=[(8, 23, None)], R=[(23, 37, None)]), legs=1.10, up=.115, turn_=.9, side=-.035)
gait('Running', 'gr0', .667, dict(L=[(4, 8, None)], R=[(14, 18, None)]), legs=1.10, up=.060, lean=7, turn_=.6, carry=(-.02, -.06, 0), rel=(0, -.01, .02))
gait('Sprint', 'gr0', .533, dict(L=[(3, 6, None)], R=[(11, 14, None)]), legs=1.06, up=.045, lean=11, turn_=.6, carry=(-.03, -.08, 0), rel=(-.01, .03, .055))
# --- one-shots: the stand's body, turned, leaned and moved by keys measured on the donors; the sword on a path of its own, both arms solved on it
SC = lambda p: (p[:, ix['B_L_UpperArm']] + p[:, ix['B_R_UpperArm']]) / 2
def dirs(t, ks, sig=.5): return unit(keys(t, [(k[0], tuple(np.array(k[1]) * M_ / np.linalg.norm(k[1]))) for k in ks], sig))
Y0 = dict(hips=-14., chest=-6., lean=20.); SF = (PS0 - SC(CL['Standing|p'][:1])[0]) * M_; SB = B0 * M_
def body(T, move, hips, chest, lean, tilt=None, shrug=None):
    """The stand's body on keys (time, value), all as differences from the stand: move (left, ahead, up) metres of the hips; hips, chest: degrees (+ = right side forward); lean: degrees forward; tilt: + = right side up."""
    n = round(T * 30) + 1; t = np.linspace(0, T, n); R = np.repeat(S0[None], n, 0); root = s0 + keys(t, move, .8) * M_; h, c, l = (keys(t, x, .8) for x in (hips, chest, lean)); l2 = keys(t, tilt or [(0, 0), (T, 0)], .8)
    q = lambda y, k: rv(np.outer(np.radians(y), Z)) @ rv(np.outer(np.radians(k), X))
    for j, y, k, r_ in (('B_Pelvis', h, l * .25, l2 * .3), ('B_Spine', h * .5 + c * .5, l * .62, l2 * .7), ('B_Spine1', c, l, l2)):
        a, l0 = yaw_lean(R[:1], ix[j]); y0 = {'B_Pelvis': S0Y[0], 'B_Spine': S0Y[1], 'B_Spine1': S0Y[2]}[j]; base = np.repeat(S0[ix[j]][None], n, 0); f = rv(Z * y0[0]); new = rv(np.outer(np.radians(y), Z)) @ f @ rv(np.outer(np.radians(k), X)) @ rv(np.outer(np.radians(r_), Y)) @ f.T @ base; turn(R, j, new @ R[:, ix[j]].transpose(0, 2, 1))
    return n, t, R, root
S0Y = [tuple(x[0] for x in yaw_lean(S0[None], ix[j])) for j in ('B_Pelvis', 'B_Spine', 'B_Spine1')]
def shrugs(R, t, L, Rr):                                   # shoulders forwards / up, degrees: keys (time, (forwards, up))
    for s, ks, k in (('L', L, 1), ('R', Rr, -1)): v = np.radians(keys(t, ks, .8)); q = fr(R, S1); w = ein(q, np.stack([0 * t, -k * v[:, 1], -k * v[:, 0]], 1)); turn(R, f'B_{s}_Clavicle', rv(w))
def ends(t, a, b): return np.maximum(1 - ss(0, a, t), ss(t[-1] - b, t[-1], t))
UP = (.45, .24, .35); CLAV = 14      # Attack: how much he straightens after the blow, turns back, and stands more upright in the wind-up; degrees the collar bones may leave the stand's place
NOD = [(0, (0, 0)), (.12, (0, -2)), (.20, (-10, -18)), (.27, (-6, -14)), (.33, (-4, -13)), (.42, (0, -4)), (.54, (6, -4)), (.60, (20, -10)), (.70, (28, -13)), (.80, (17, -9)), (.90, (16, -6)), (1.0, (8, 0)), (1.10, (8, 6)), (1.20, (4, 9)), (1.32, (0, 5)), (1.45, (0, 0)), (1.6, (0, 0))]      # the head: degrees to his left, degrees up
# the Attack's free numbers, chosen together by a search: wrists, forearm twist, elbows, room to the face, hand speed, the place of the point at the hit
PLATE = (1.18, 0.20); BOW = (16.0, 0.91); TWIST, EARLY = (0.84, 0.74), dict(B_Pelvis=0.075, B_Spine=0.100, B_Spine1=0.003)
SHIFT = [(0, (0, 0, 0)), (0.36, (0, 0, 0)), (0.46, (-0.114, 0.214, -0.147)), (0.52, (-0.06, -0.033, -0.253)), (0.57, (0.01, -0.113, -0.16)), (0.64, (0.043, -0.143, -0.032)), (0.76, (0, 0, 0)), (1.6, (0, 0, 0))]; LOWL = np.array([0.00, 0.41, -1.38])      # against the donor's hands (left, ahead, up); the left elbow's side
HANDS = [(0, SF), (0.12, (-0.2, 0.255, -0.082)), (0.26, (-0.366, 0.119, -0.099)), (0.38, (-0.439, -0.057, -0.004)), (0.46, (-0.38, -0.02, 0.15)), (0.6, (-0.38, -0.02, 0.15))]      # wind-up: from the middle of the shoulders (left, ahead, up)
BLADE = [(0, (-102, 65)), (0.12, (-110, 60)), (0.26, (-142, 46)), (0.36, (-173.8, 48)), (0.433, (-148.7, 59.9)), (0.467, (-109.3, 71.3)), (0.5, (-48.7, 61.4)), (0.533, (-26.7, 38.2)), (0.567, (-10.8, 19.9)), (0.6, (0.6, 10.1)), (0.633, (11.2, 6.3)), (0.7, (35.6, 18.4)), (0.8, (31.6, 38.5)), (0.92, (20.7, 44.1)), (1.08, (19.3, 55.2)), (1.26, (-14, 66)), (1.45, (-102, 65)), (1.6, (-102, 65))]      # degrees to his left of straight ahead, degrees above level
if wanted('Attack'):                                       # 2026-12-25, after the lead's review: step, hips, chest and the way of the hands are the whole two-handed cut of gs2; the wind-up at the shoulder and the blade are his own, as on the sprite
    T = 1.6; n = round(T * 30) + 1; t = np.linspace(0, T, n); c = load('gs2'); q = np.linspace(-.2, T + .2, 2001)
    way = keys(q, [(-.2, 0), (0, 0), (.10, .10), (.36, .425), (.47, .515), (.57, .625), (.67, .715), (.77, .80), (.88, .885), (1.06, 1.0), (1.22, 1.10), (1.42, 1.23), (1.6, 1.267), (1.8, 1.267)], 12); at = lambda x: np.interp(x, q, way)      # moments of the donor
    R, root = sample(c, at(t)); p_ = fk(R, root); ps = p_[:, HR] + ein(R[:, HR], O_R) - SC(p_); near_ = ss(.30, .46, t) * (1 - ss(.72, .95, t))
    ah = {x: sample(c, at(t + d * near_))[0] for x, d in EARLY.items()}; [turn(R, x, ah[x][:, ix[x]] @ R[:, ix[x]].transpose(0, 2, 1)) for x in EARLY]      # hips first, then the chest, then the arms
    YL = {x: yaw_lean(R, ix[x]) for x in ('B_Pelvis', 'B_Spine', 'B_Spine1')}; bow = ss(.40, .60, t) * (1 - ss(.90, 1.25, t)); aim(R, 'B_Pelvis', None, np.degrees(YL['B_Pelvis'][1]) + BOW[0] * bow)      # the hips bow with the cut; back and chest turn and bow a little less than the donor's
    up_ = 1 - UP[0] * ss(.62, .92, t) * (1 - ss(1.2, 1.5, t)) - UP[2] * ss(.06, .20, t) * (1 - ss(.34, .50, t)); un_ = 1 - UP[1] * ss(.62, .80, t)      # after the blow he straightens and turns back sooner than the donor
    for j_, k_ in (('B_Spine', .5), ('B_Spine1', 1.)): a, l = YL[j_]; a, l = a * (1 - k_ * (1 - un_)), l * up_; aim(R, j_, np.degrees(a * np.where(a > 0, 1 - k_ * (1 - TWIST[0]), 1 - k_ * (1 - TWIST[1]))), np.degrees(l * (1 - (1 - BOW[1]) * bow)))
    w = ends(t, .20, .34)      # w: the stand at both ends
    for i in range(NJ): R[:, i] = slerpR(R[:, i], np.repeat(S0[i][None], n, 0), w)
    for s in 'LR':                                         # the shoulders stay in their armholes: a soft limit on what the collar bones do beyond the stand
        i = ix[f'B_{s}_Clavicle']; q0 = fr(S0[None], S1)[0].T @ fr(S0[None], i)[0]; v = Ro.from_matrix(np.einsum('nji,njk->nik', fr(R, S1), fr(R, i)) @ q0.T).as_rotvec(); a = np.linalg.norm(v, axis=1, keepdims=True); m = np.radians(CLAV); v = v * m * np.tanh(a / m) / np.maximum(a, 1e-9); turn(R, f'B_{s}_Clavicle', fr(R, S1) @ rv(v) @ q0 @ fr(R, i).transpose(0, 2, 1))
    move = root - root[0]; move[:, 2] *= .75; root = s0 + move * (1 - ends(t, .02, .30))[:, None]; face(R, ss(0, .2, t) * (1 - ss(1.35, 1.6, t)), -.06 - .04 * ss(.08, .20, t) * (1 - ss(.32, .46, t)) - .18 * ss(.55, .65, t) * (1 - ss(.90, 1.05, t)), .2 + .2 * ss(.08, .20, t) * (1 - ss(.32, .46, t)) + .42 * ss(.55, .68, t) * (1 - ss(.86, 1.1, t)))
    q_ = keys(t, NOD); q_ = (Ro.from_euler('z', q_[:, :1], degrees=True) * Ro.from_euler('x', -q_[:, 1:], degrees=True)).as_rotvec() / 2; turn(R, 'B_Neck', rv(q_)); turn(R, 'B_Head', rv(q_))      # chin down in the wind-up, the head goes with the blow for a moment
    L_ = STAND['L']; plan = dict(L=[(0, 4, L_, .075), (13, 31, (.30, -.60, L_[2]), .055), (43, n - 1, L_)], R=[(0, n - 1, STAND['R'])]); turn(R, 'B_R_Foot', rv(np.outer(np.radians(20) * ss(.42, .60, t) * (1 - ss(.95, 1.3, t)), X))); R, root = FEET.apply('Attack', R, root, plan, knee=dict(L=0 * t, R=0 * t))
    own = (1 - ss(.36, .52, t))[:, None]; up = np.outer(ss(.64, .90, t) * (1 - ss(.92, 1.25, t)), Z) + np.outer(ss(.74, .88, t) * (1 - ss(.90, 1.10, t)), [.3, 0, 0]); ps = ps * (1 - own) + own * keys(t, HANDS, .6) * M_ + keys(t, SHIFT, .6) * M_ + up * .20      # hands back at the right shoulder; after the cut they go round in an arc, not back the same way
    ps = SC(fk(R, root)) + ps * (1 - w)[:, None] + (PS0 - SC(CL['Standing|p'][:1])[0]) * w[:, None]; k_ = keys(t, BLADE, .4); b = unit(bdir(k_[:, 0], k_[:, 1]) * [1, 1, 1] * (1 - w)[:, None] + B0 * w[:, None]); ps[[0, -1]] = PS0; b[[0, -1]] = B0
    low_ = np.outer(ss(.36, .46, t) * (1 - ss(1.05, 1.3, t)), LOWL); arms('Attack', R, root, ps, b, edge=ss(.44, .50, t) * (1 - ss(.70, .78, t)), poles=dict(R=hold.POLE['R'], L=hold.POLE['L'] + low_), want=2.0); hold.report('Attack'); 'table' in ONLY and hold.table('Attack'); o_ = dress.PAUL['R']; dress.PAUL['R'] = PLATE; put('Attack', R, root, plan); dress.PAUL['R'] = o_
APART = math.radians(25); SREL = [(0, SF)]
def carry(R, root, dF, dB, t):                             # the stand's grip, riding on the chest, plus keys: place (left, ahead, up) and direction
    p = fk(R, root); q = fr(R, S1) @ fr(S0[None], S1)[0].T; h = Ro.from_matrix(q).as_rotvec(); q = rv(h * [.7, .7, .8]); ps = SC(p) + ein(q, SF * M_) + keys(t, dF, .6) * M_; b = unit(ein(q, B0) + keys(t, dB, .6) * M_); ps[0], b[0] = PS0, B0; return ps, b
def close(ps, b): ps[-1], b[-1] = PS0, B0; return ps, b
def hand_free(R, root, pos, HRot, pole, w):
    """The left hand off the grip: pos (n,3), its rotation HRot (n,3,3), elbow towards pole; w: 0 on the grip, 1 free."""
    n = len(R); p = fk(R, root); a, f, h = (ix[f'B_L_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); T = p[:, h] * (1 - w[:, None]) + pos * w[:, None]; HRt = slerpR(R[:, h], HRot, w); o = p[:, a]; u = unit(p[:, h] - o); e = p[:, f] - o; e = unit(e - (e * u).sum(1)[:, None] * u)
    v = T - o; d = np.linalg.norm(v, axis=1); lim = (np.linalg.norm(loc[f]) + np.linalg.norm(loc[h])) * .985; T = o + v * (np.minimum(d, lim) / d)[:, None]; pl = unit(e * (1 - w[:, None]) + unit(np.broadcast_to(pole, (n, 3))) * w[:, None]); two(R, p, 'L', 'arm', T, pl); R[:, h] = HRt; return (d - lim).max()
def palm(F, N_):                                           # left hand: fingers along F, palm towards N_
    F, N_ = unit(np.asarray(F, float)), np.asarray(N_, float); N_ = unit(N_ - F * (N_ @ F)); A_ = np.cross(N_, F); return np.stack([-F, A_, np.cross(-F, A_)], -1)
if wanted('Hit'):
    # as on the sprite: the blow throws chest and head back to his right, the left foot comes off the ground and is set down again, the sword is held on to
    T = .667; n, t, R, root = body(T, [(0, z3 := (0, 0, 0)), (.10, (-.02, -.050, -.012)), (.20, (-.03, -.075, -.030)), (.36, (-.015, -.035, -.022)), (T, z3)], [(0, 0), (.10, 9), (.22, 12), (.42, 3), (T, 0)], [(0, 0), (.09, 16), (.19, 21), (.38, 5), (T, 0)], [(0, 0), (.09, -17), (.17, -21), (.36, 5), (.50, 4), (T, 0)], [(0, 0), (.09, -7), (.20, -10), (.42, -1), (T, 0)])
    v = keys(t, [(0, z3), (.07, (-9, 6, 4)), (.16, (-20, 12, 9)), (.34, (7, 3, 0)), (T, z3)], .6); turn(R, 'B_Neck', rv(np.radians(v) * [1, -1, 1] * .5)); turn(R, 'B_Head', rv(np.radians(v) * [1, -1, 1] * .5))
    plan = dict(L=[(0, 2, STAND['L'], .060), (11, n - 1, STAND['L'])], R=[(0, n - 1, STAND['R'])]); R, root = FEET.apply('Hit', R, root, plan, knee=dict(L=0 * t, R=0 * t)); ps, b = close(*carry(R, root, [(0, z3), (.12, (.0, .02, .05)), (.24, (.0, .0, .06)), (.42, (0, .0, -.02)), (T, z3)], [(0, z3), (.12, (.05, .22, 0)), (.25, (-.10, -.22, 0)), (.42, (-.12, .05, 0)), (T, z3)], t))
    arms('Hit', R, root, ps, b); hold.report('Hit'); put('Hit', R, root, plan)
if wanted('Fidget'):
    # as on the sprite: he straightens up, the weight goes over to the right leg, the blade sinks out to his right; he looks along it and to the other side, then takes his guard again
    T = 2.6; z3 = (0, 0, 0); n, t, R, root = body(T, [(0, z3), (.55, (-.045, .012, .022)), (1.35, (-.050, .012, .026)), (1.95, (.012, .0, .006)), (T, z3)], [(0, 0), (.55, 8), (1.4, 8), (2.0, -2), (T, 0)], [(0, 0), (.5, -9), (1.0, -13), (1.45, 7), (1.9, 5), (T, 0)], [(0, 0), (.6, -11), (1.4, -11), (2.0, 1), (T, 0)], [(0, 0), (.6, 3.5), (1.4, 3), (2.0, -1), (T, 0)])
    v = keys(t, [(0, (0, 0)), (.45, (-24, -3)), (.95, (-28, -3)), (1.32, (24, 2)), (1.68, (26, 2)), (2.1, (0, 0)), (T, (0, 0))], 1.2); face(R, ss(0, .3, t) * (1 - ss(2.2, 2.55, t)), -.05); [turn(R, j, rv(np.outer(np.radians(v[:, 0]) * .5, Z) + np.outer(np.radians(v[:, 1]) * .5, X))) for j in ('B_Neck', 'B_Head')]
    plan = dict(L=[(0, n - 1, STAND['L'])], R=[(0, n - 1, STAND['R'])]); R, root = FEET.apply('Fidget', R, root, plan, knee=dict(L=0 * t, R=0 * t)); ps, b = close(*carry(R, root, [(0, z3), (.55, (-.01, .02, -.035)), (1.4, (.0, .02, -.045)), (2.0, (.02, .02, .01)), (T, z3)], [(0, z3), (.5, (-.36, .16, -.10)), (.95, (-.46, .24, -.22)), (1.4, (-.36, .30, -.16)), (2.0, (.10, .10, 0)), (T, z3)], t))
    arms('Fidget', R, root, ps, b); hold.report('Fidget'); put('Fidget', R, root, plan)
if wanted('Cast'):
    # the proposal for the spells: the left hand leaves the grip, gathers at the chest and pushes the spell at the victim, the right holds the sword back over the shoulder
    T = 1.6; z3 = (0, 0, 0); n, t, R, root = body(T, [(0, z3), (.26, (-.025, -.045, -.006)), (.44, (.0, .03, -.016)), (.58, (.02, .115, -.040)), (.80, (.02, .120, -.042)), (1.20, (.005, .03, -.008)), (T, z3)], [(0, 0), (.26, -5), (.42, -10), (.58, -20), (.82, -20), (1.25, -4), (T, 0)],
        [(0, 0), (.24, 12), (.36, 6), (.50, -26), (.60, -36), (.82, -34), (1.25, -6), (T, 0)], [(0, 0), (.26, -10), (.42, -6), (.58, 5), (.80, 5), (1.25, 1), (T, 0)]); face(R, ss(0, .2, t) * (1 - ss(1.35, T, t)))
    plan = dict(L=[(0, n - 1, STAND['L'])], R=[(0, n - 1, STAND['R'])]); turn(R, 'B_R_Foot', rv(np.outer(np.radians(12) * ss(.40, .58, t) * (1 - ss(.9, 1.2, t)), X))); R, root = FEET.apply('Cast', R, root, plan, knee=dict(L=0 * t, R=0 * t))
    ps, b = close(*carry(R, root, [(0, z3), (.25, (-.055, -.02, .05)), (.58, (-.12, -.10, .06)), (.82, (-.12, -.10, .05)), (1.18, (-.03, -.0, .02)), (1.40, z3), (T, z3)], [(0, z3), (.25, (.0, -.20, 0)), (.58, (-.06, -.40, 0)), (.82, (-.06, -.38, 0)), (1.2, (0, -.05, 0)), (1.40, z3), (T, z3)], t)); arms('Cast', R, root, ps, b); hold.report('Cast'); w = ss(.06, .24, t) * (1 - ss(1.12, 1.36, t))
    sh = fk(R, root)[:, ix['B_L_UpperArm']]; g_ = keys(t, [(0, (-.10, .24, -.12)), (.24, (-.03, .20, -.10)), (.36, (.0, .17, -.05)), (.48, (-.05, .36, -.05)), (.57, (-.070, .445, .015)), (.82, (-.070, .44, .010)), (1.05, (-.05, .33, -.10)), (T, (-.10, .24, -.16))], .5) * M_
    H = [palm(f, n_) for f, n_ in (((-.35, -.75, .55), (-.55, .1, -.8)), ((-.30, -.55, .75), (-.40, -.75, -.60)), ((-.16, -.40, .90), (-.05, -.90, -.40)), ((-.25, -.80, .45), (-.5, -.3, -.75)))]; tk = [.24, .38, .56, 1.12]; from_ = Slerp([0, *tk[:3], .84, tk[3], T], Ro.from_matrix(np.array([H[0], H[0], H[1], H[2], H[2], H[3], H[3]]))); print('   Cast left arm too short mm', round(1000 * hand_free(R, root, sh + g_, from_(t).as_matrix(), (.75, .25, -.60), w)))
    SPREAD = np.array([[-8, 0, 2], [-2, 2, 2], [-4, 2, 2], [-2, 4, 2], [0, 6, 4]], float); CUP = np.array([[0, 8, 10], [16, 20, 12], [18, 22, 14], [22, 24, 16], [26, 28, 18]], float); put('Cast', R, root, plan, left=(np.minimum(1, ss(.0, .12, t)) * (1 - ss(1.30, 1.48, t)), keys(t, [(0, CUP.ravel()), (.38, CUP.ravel()), (.56, SPREAD.ravel()), (.84, SPREAD.ravel()), (1.12, CUP.ravel()), (T, CUP.ravel())], .8).reshape(-1, 5, 3)))
if wanted('Death'):
    import corpse
    # the donor sinks onto the left knee and then both, the trunk goes over and he rolls onto his left side; the sword slips out of the hands as the knees give way and falls flat in front of him
    T = 2.0; n = 61; t = np.linspace(0, T, n); ts = np.interp(t, *zip((0, 0), (.30, .38), (.62, .80), (.98, 1.25), (1.35, 1.72), (1.62, 2.05), (T, 2.45))); ts = gaussian_filter1d(ts, 1., mode='nearest'); R, root = sample(load('gd1', True), ts); w = 1 - ss(0, .28, t); y = -(root[:, 1] - root[0, 1]); root[:, 1] = s0[1] - np.interp(y, [0, .42, 1.3], [0, .34, .52]); root[:, 0] = s0[0] + (root[:, 0] - root[0, 0]) * .8
    for i in range(NJ): R[:, i] = slerpR(R[:, i], np.repeat(S0[i][None], n, 0), w)
    root = root * (1 - w[:, None]) + s0 * w[:, None]; z = skin(R, fk(R, root))[..., 2].min(1); on = ss(.05, .5, t); root[:, 2] -= np.minimum(z, 0) + on * np.maximum(z, 0); R, root = FEET.apply('Death', R, root, dict(R=[(0, 3, STAND['R']), (9, n - 1, 'free')], L=[(0, 14, STAND['L']), (19, n - 1, 'free')]))
    for s in 'LR':                                         # the toes: only the hinge, softly
        F_, O_ = ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']; q = fr(R, F_); a = Ro.from_matrix(np.einsum('nji,njk->nik', q, fr(R, O_))).as_rotvec()[:, 0]; R[:, O_] = q @ rv(np.outer(gaussian_filter1d(np.clip(a, -.6, .05), 1.2), X)) @ BR[O_]
    free = R.copy(); m = 13; ps, b = carry(R, root, [(0, z3 := (0, 0, 0)), (.2, (-.05, .03, .0)), (.45, (-.10, .10, -.02)), (T, (-.10, .10, -.02))], [(0, z3), (.2, (-.10, .10, 0)), (.45, (-.35, .45, 0)), (T, (-.35, .45, 0))], t); R1 = R[:m + 1].copy(); arms('Death', R1, root[:m + 1], ps[:m + 1], b[:m + 1], off=None); hold.report('Death')
    R[:m + 1] = R1; tail = [ix[f'B_{s}_{x}'] for s in 'LR' for x in ('UpperArm', 'Forearm', 'Hand')]; u = ss(m / 30, .85, t); L1 = {i: fr(R[m:m + 1], S1)[0].T @ R[m, i] for i in tail}      # the arms let go of the grip pose slowly
    for i in tail: R[m:, i] = slerpR(np.einsum('nij,jk->nik', fr(R, S1)[m:], L1[i]), free[m:, i], u[m:])
    ap = ss(m / 30, m / 30 + .12, t) * (1 - ss(1.42, 1.72, t)); up_ = fr(R, S1)[:, :, 2]; [turn(R, f'B_{s}_UpperArm', rv(up_ * (k_ * APART * ap)[:, None])) for s, k_ in (('L', 1), ('R', -1))]      # empty hands go apart
    lt, rt = (np.repeat(x[None], n, 0) for x in (OPEN, OPEN)); op = ss(m / 30, m / 30 + .11, t); [fingers(R, s, HINGE[None] * (1 - op)[:, None, None] + corpse.LIE[None] * op[:, None, None], hold=1 - op) for s in 'LR']; rolls(R); dress.elbows(R); dress.plates(R, False)
    D, d0 = corpse.rest(R[-1], root[-1]); lie = ss(.98, 1.72, t)
    z = skin(R, fk(R, root))[..., 2].min(1); root[:, 2] -= gaussian_filter1d(np.minimum(z, 0), .8) + on * gaussian_filter1d(np.maximum(z, 0), 1.)
    for i in range(NJ): R[:, i] = slerpR(R[:, i], np.repeat(D[i][None], n, 0), lie)
    root = root * (1 - lie[:, None]) + d0 * lie[:, None]
    for _ in range(4): z = np.minimum(skin(R, fk(R, root))[..., 2].min(1) - .0005, 0); root[:, 2] += np.maximum(-z, gaussian_filter1d(-z, 1.))
    p = fk(R, root); Sf, pf = corpse.flat((.12, -1.10), -97); f0 = m; R0_, p0_ = R[f0, SWD].copy(), p[f0, SWD].copy(); v0 = (p[f0, SWD] - p[f0 - 1, SWD]) * 30; tf = np.maximum(0, t - t[f0]); land = .36; k = np.clip(tf / land, 0, 1); drop = p0_[2] - pf[2]; zf = p0_[2] - drop * (.25 * k + .75 * k * k); xy = p0_[:2] + (pf[:2] - p0_[:2]) * (k * (1.6 - .6 * k))[:, None]; turn_ = k * (.35 + .65 * k)
    Sw = slerpR(np.repeat(R0_[None], n, 0), np.repeat(Sf[None], n, 0), turn_); hop = .030 * np.sin(np.pi * np.clip((tf - land) / .16, 0, 1)); tip_ = np.radians(2.2) * np.sin(np.pi * np.clip((tf - land) / .20, 0, 1)); Sw = rv(np.outer(tip_, np.cross(Sf[:, 1], Z))) @ Sw; ps_ = np.c_[xy, zf]; low_ = np.einsum('nij,vj->nvi', Sw, corpse.SWV)[..., 2].min(1); ps_[:, 2] = np.maximum(ps_[:, 2], .001 - low_); fly = np.arange(n) > f0; R[fly, SWD] = Sw[fly]
    CL['Death|R'], CL['Death|p'] = R, p; p[fly, SWD] = ps_[fly]; note('Death'); INFO['Death'].pop('left fist off the grip mm'); CL['Dead|R'] = np.repeat(R[-1:], 31, 0); CL['Dead|p'] = np.repeat(p[-1:], 31, 0)
np.savez_compressed(P / 'work/clips.npz', **CL)
for k, v in INFO.items(): print(k, v)
print({k: v for k, v in FEET.log.items() if 'mm' in str(k)})
