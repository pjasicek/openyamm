"""The actions (run by clips.py). Arm keys: (time, upper arm, forearm, palm, wrist back in degrees), in the chest's frame; the times are the donor's after the warp named with each clip."""
def crouch(c, K):
    """Hips: (time, sideways, forward, down) on top of what the donor does."""
    q = curve(c.t, K, True); c.root = c.root + np.c_[q[:, 0], -q[:, 1], -q[:, 2]]; return c
def pitch(c, K):
    """Trunk: (time, hips, chest, head) extra pitch in degrees, forwards positive."""
    q = curve(c.t, K); [c.turn(n, (1, 0, 0), q[:, i]) for i, n in enumerate(('B_Pelvis', 'B_Spine', 'B_Head'))]; return c
def plant(c, k=0.0):
    c.root[:, :2] = S0['root'][:2] + (c.root[:, :2] - S0['root'][:2]) * np.array([k[0] * .6, k[0]]); c.root[:, 2] = S0['root'][2] + (c.root[:, 2] - S0['root'][2]) * k[1]; return c
# ---------------------------------------------------------------- attack: both hands gather the power beside the head and throw it forwards (robed caster donor)
c = plant(Clip('CASTER', DC['blow'], [(0, 0), (.27, .27), (.55, .58), (.78, .80), (1.05, 1.07), (1.50, 1.70)], chest=.30, neck=.3, head=.3, hips=.15), (.30, .10))
# the sprite's stand from its second to its sixth frame: hips back and down, knees far forwards, the trunk upright or a little back; the hands work before face and chest
crouch(c, [(0, 0, 0, 0), (.24, 0, -.045, .085), (.46, 0, -.062, .135), (.66, 0, -.030, .150), (.90, 0, -.028, .140), (1.14, 0, -.020, .075), (1.50, 0, 0, 0)]); pitch(c, [(0, 0, 0, 0), (.26, 9, -15, 2), (.46, 13, -21, 4), (.66, 12, -14, 6), (.90, 11, -15, 7), (1.14, 6, -8, 4), (1.50, 0, 0, 0)]).ends(.10, .26); c.feet()
A = {'R': [(0, *ARM['R']), (.18, (-.46, -.52, -.72), (-.30, -.70, .64), (.20, -.90, .20), 10), (.38, (-.50, -.34, -.80), (-.04, -.66, .75), (.12, -.95, -.10), 20), (.52, (-.52, -.32, -.80), (.04, -.68, .73), (.10, -.95, -.10), 26), (.60, (-.44, -.52, -.72), (.06, -.76, .64), (.06, -.86, -.40), 34), (.70, (-.28, -.86, -.42), (.04, -.95, .30), (.05, -.45, -.88), 44), (.88, (-.28, -.86, -.42), (.04, -.95, .29), (.08, -.40, -.90), 40), (1.14, (-.40, -.60, -.69), (-.30, -.90, .20), (.45, -.45, -.30), 20), (1.50, *ARM['R'])]}
A['L'] = [(0, *ARM['L']), (.20, (.50, -.40, -.77), (.26, -.90, .30), (-.24, -.62, -.62), 2), (.40, (.52, -.32, -.80), (.04, -.76, .65), (-.12, -.95, -.10), 20), (.54, (.54, -.22, -.82), (-.06, -.72, .69), (-.10, -.95, -.10), 26), (.62, (.46, -.52, -.72), (-.06, -.84, .52), (-.06, -.86, -.40), 34), (.72, (.30, -.86, -.45), (-.04, -.98, .16), (-.05, -.38, -.90), 44), (.90, (.30, -.86, -.45), (-.04, -.98, .15), (-.08, -.34, -.92), 40), (1.16, (.44, -.48, -.76), (.34, -.92, -.10), (-.35, -.10, -.80), 14), (1.50, *ARM['L'])]
c.arms(A); hold = ss(.12, .34, c.t) * ss(.70, .58, c.t); thr = ss(.56, .70, c.t) * ss(1.30, 1.0, c.t); [c.fingers(o, -2 * (1 - thr) + 14 * hold - 9 * thr, -4 + 6 * hold - 6 * thr, 1.5 + 5 * thr) for o in 'LR']; c.put('Attack')
# ---------------------------------------------------------------- cast: the arms open wide over the head and sweep the spell down in front of him, knees bent (robed caster donor)
c = plant(Clip('CASTER', DC['spell'], [(0, 0), (.30, .33), (.52, .93), (.80, 1.31), (1.05, 1.52), (1.60, 2.0)], chest=.40, neck=.2, head=.2, hips=.12), (.20, .25)); crouch(c, [(0, 0, 0, 0), (.45, 0, -.012, .010), (.62, 0, -.020, .060), (.82, 0, -.020, .120), (1.08, 0, -.015, .100), (1.60, 0, 0, 0)]); pitch(c, [(0, 0, 0, 0), (.45, -3, -8, -4), (.60, 1, -13, 2), (.82, 6, -14, 7), (1.10, 5, -11, 6), (1.60, 0, 0, 0)]).ends(.12, .30); c.feet()
A = {'R': [(0, *ARM['R']), (.22, (-.80, -.45, -.36), (-.74, -.52, .42), (.35, -.70, .40), 14), (.48, (-.86, -.12, .46), (-.34, -.16, .93), (.35, -.90, .05), 18), (.60, (-.74, -.50, .10), (-.20, -.44, .88), (.20, -.88, -.25), 22), (.70, (-.50, -.72, -.46), (-.08, -.84, .54), (.10, -.55, -.80), 32), (.84, (-.32, -.76, -.56), (-.06, -.98, .16), (.08, -.20, -.97), 36), (1.06, (-.34, -.68, -.65), (-.12, -.98, .06), (.20, -.10, -.95), 28), (1.32, (-.42, -.56, -.70), (-.48, -.86, .10), (.55, -.30, -.10), 14), (1.60, *ARM['R'])]}
A['L'] = [(t + (.02 if 0 < t < 1.6 else 0), *[tuple(np.array(v) * [-1, 1, 1]) for v in (a, b, n)], e) for t, a, b, n, e in A['R']]; A['L'][0] = (0, *ARM['L']); A['L'][1] = (.25, (.76, -.42, -.44), (.68, -.68, .16), (-.35, -.55, -.35), 4); A['L'][-1] = (1.60, *ARM['L'])
c.arms(A); opn = ss(.15, .45, c.t) * ss(.72, .58, c.t); thr = ss(.62, .78, c.t) * ss(1.40, 1.05, c.t); [c.fingers(o, -2 - 5 * opn - 9 * thr, -4 - 4 * thr, 1.5 + 5 * np.maximum(opn, thr)) for o in 'LR']; c.put('Cast')
# ---------------------------------------------------------------- hit: thrown back from the chest, arms fly up a little
c = plant(Clip('CASTER', DC['hit'], [(0, 0), (.09, .16), (.20, .36), (.36, .75), (.60, 1.40)], chest=.55, neck=.4, head=.4, hips=.3), (.6, .4)); crouch(c, [(0, 0, 0, 0), (.13, 0, -.030, .020), (.30, 0, -.012, .018), (.60, 0, 0, 0)]); pitch(c, [(0, 0, 0, 0), (.11, -5, -7, 9), (.26, 3, 5, 6), (.60, 0, 0, 0)]).ends(.04, .20); c.feet()
A = {'R': [(0, *ARM['R']), (.13, (-.62, -.48, -.55), (-.50, -.72, .52), (.45, -.70, .20), 6), (.30, (-.46, -.50, -.72), (-.40, -.88, .20), (.65, -.40, .40), 20), (.60, *ARM['R'])], 'L': [(0, *ARM['L']), (.14, (.68, -.30, -.60), (.42, -.80, .40), (-.55, -.60, .25), 6), (.31, (.52, -.28, -.80), (.24, -.94, .05), (-.75, -.25, .40), 20), (.60, *ARM['L'])]}
c.arms(A); k = np.exp(-((c.t - .14) / .09) ** 2); [c.fingers(o, -2 + 10 * k, -4 + 4 * k, 1.5 + 3 * k) for o in 'LR']; c.put('Hit')
# ---------------------------------------------------------------- fidget: turns the raised hand over, looks at it and closes the fingers one after another (robed caster donor)
c = plant(Clip('CASTER', DC['fidget'], dur=3.0, chest=.6, neck=.5, head=.5, hips=.4), (.5, .5)).ends(.35, .5); c.feet(); look = ss(.35, .85, c.t) * ss(2.45, 1.95, c.t)
c.turn('B_Neck', (3, 0, -7), look); c.turn('B_Head', (7, 0, -13), look)
A = {'R': [(0, *ARM['R']), (.55, (-.44, -.52, -.73), (-.42, -.62, .66), (.45, -.10, .60), 4), (.95, (-.40, -.56, -.72), (-.34, -.56, .76), (.62, .55, .45), -6), (1.95, (-.40, -.56, -.72), (-.36, -.58, .73), (.60, .50, .45), -6), (2.40, (-.44, -.50, -.76), (-.54, -.66, .50), (.50, -.20, .70), 6), (3.0, *ARM['R'])], 'L': [(0, *ARM['L']), (1.0, (.50, -.04, -.87), (.40, -.85, -.30), (-.65, -.30, .66), 8), (2.0, (.51, -.06, -.86), (.41, -.86, -.28), (-.65, -.30, .66), 9), (3.0, *ARM['L'])]}
c.arms(A); fist = ss(1.0, 1.45, c.t) * ss(2.15, 1.75, c.t); c.fingers('R', -2 + 48 * fist, -4 + 26 * fist, 1.5 * (1 - fist), lag=9); c.fingers('L', -2 + 5 * ss(.6, 1.2, c.t) * ss(2.6, 2.0, c.t), -4, 1.5); c.put('Fidget')
# ---------------------------------------------------------------- walk and run
def steps(c, v, ST, lift, wide, y_mid, ph0=0.0, up=.42, down=-.22):
    """Authored steps on the donor's timing: a planted foot moves back at exactly v (m/s), lands on the heel, rolls flat, leaves over the ball; the swing joins with matching speed."""
    n = c.n - 1; cyc = c.t[-1]; ph = {'L': ph0, 'R': ph0 + .5}; L_ = v * ST * cyc; F, R, TO = {}, {}, {}
    for o, k in (('L', 1), ('R', -1)):
        i = ix[f'B_{o}_Foot']; r = BR[i].T @ (Bp[ix[f'B_{o}_Toe0']] - Bp[i]); r0 = S0f[o] @ r; hl = np.array([-r0[0] * .5, .045, -FOOT_Z])
        def pose(u):                                       # u: share of the stance; ankle and pitch (heel up positive)
            th = down * (1 - ss(0, .16, u)) + up * ss(.58, 1.0, u) ** 1.3; b = np.array([wide * k, y_mid - L_ / 2 + L_ * u + r0[1], FOOT_Z + r0[2]]); M = rx(th)[0]
            if th >= 0: return b - M @ r0, th
            return b - r0 + hl - M @ hl, th
        a0, t0 = pose(0.); a1, t1 = pose(1.); e = 1e-3; V0 = (pose(1.)[0] - pose(1 - e)[0]) / e / ST; V1 = (pose(e)[0] - pose(0.)[0]) / e / ST; P_, A_, S_ = [], [], []
        for f in range(c.n):
            u = (f / n - ph[o]) % 1.0
            if u <= ST: p_, th = pose(u / ST); S_.append(max(th, 0.))
            else: q = (u - ST) / (1 - ST); w = 1 - ST; p_ = (2 * q ** 3 - 3 * q ** 2 + 1) * a1 + (q ** 3 - 2 * q ** 2 + q) * V0 * w * .8 + (3 * q ** 2 - 2 * q ** 3) * a0 + (q ** 3 - q ** 2) * V1 * w * .8; p_[2] = a1[2] * (1 - ss(0, .7, q)) + a0[2] * ss(0, .7, q) + lift * math.sin(math.pi * min(1, q * 1.05)) ** 1.4; th = t1 * (1 - ss(0, .62, q)) + t0 * ss(.45, .95, q); S_.append(t1 * (1 - ss(0, .30, q)))
            P_.append(p_); A_.append(th)
        F[o] = np.array(P_); R[o] = mm(rx(np.array(A_)), np.repeat((S0f[o] @ np.eye(3))[None], c.n, 0)); TO[o] = np.array(S_)
    c.feet(F, R)
    for o in 'LR': i = ix[f'B_{o}_Toe0']; c.R[:, i] = mm(rx(-TO[o]), c.R[:, i])
    c.info['speed, stance m, stride m'] = (round(v, 2), round(L_, 2), round(v * cyc, 3)); return c
S0f = {o: BR[ix[f'B_{o}_Foot']] for o in 'LR'}
def donor_phase(src, clip, close):
    """Moment of the left foot's landing in the donor's cycle (0..1): its foremost point."""
    d = D_[src]; dn = [str(x) for x in d['names']]; p = d[clip + '|p']; T = d[clip + '|t'][-1] + close; return float(d[clip + '|t'][int(p[:, dn.index('Bip01 L Foot'), 1].argmin())] / T)
def carried(c, amp, base):
    """Arms carried in the stand's open gesture, lower, swinging against the legs. base[side]: (upper, forearm, palm, wrist)."""
    ph = 2 * math.pi * (c.t / c.t[-1] - c.ph0); K = {}
    for o, s_ in (('R', 1), ('L', -1)): u, f, n, e = base[o]; sw = s_ * np.cos(ph - .25); K[o] = [(t, tuple(np.array(u) + [0, -amp * x, .10 * amp * x]), tuple(np.array(f) + [0, -.5 * amp * y, .9 * amp * y]), n, e + 6 * z) for t, x, y, z in zip(c.t, sw, s_ * np.cos(ph - .55), s_ * np.cos(ph - 1.0))]
    c.arms(K, False); return c
CARRY = {'R': ((-.42, -.16, -.89), (-.40, -.86, -.06), (.72, -.25, .42), 10), 'L': ((.44, -.10, -.89), (.40, -.86, -.18), (-.72, -.25, .42), 10)}
c = Clip('WALKER', DC['walk'], dur=.8, close=.033, loop=True, chest=.55, neck=.45, head=.45, hips=.6); c.ph0 = donor_phase('WALKER', DC['walk'], .033); c.root[:, 0] = S0['root'][0] + (c.root[:, 0] - S0['root'][0]) * .8; c.root[:, 1] = S0['root'][1] - .005; z = c.root[:, 2] - c.root[:-1, 2].mean(); c.root[:, 2] = Bp[0, 2] - .034 + z * .75; pitch(c, [(0, 2, 2.5, -2.5), (.8, 2, 2.5, -2.5)]); steps(c, 1.55, .58, .032, .074, .010, c.ph0, .26, -.16); carried(c, .20, CARRY); [c.fingers(o, 10, 3, .5) for o in 'LR']; c.wind = .25; c.put('Walking')
c = Clip('CASTER', DC['run'], dur=.5, close=.033, loop=True, chest=.30, neck=.25, head=.25, hips=.30); c.ph0 = donor_phase('CASTER', DC['run'], .033); c.root[:, 0] = S0['root'][0] + (c.root[:, 0] - S0['root'][0]) * .5; c.root[:, 1] = S0['root'][1]; z = c.root[:, 2] - c.root[:-1, 2].mean(); c.root[:, 2] = Bp[0, 2] - .052 + z * .55; pitch(c, [(0, 7, 6, -9), (.5, 7, 6, -9)]); steps(c, 3.20, .34, .070, .070, .030, c.ph0, .40, -.10); carried(c, .42, {'R': ((-.46, .06, -.88), (-.34, -.90, .10), (.80, -.10, .30), 6), 'L': ((.48, .06, -.88), (.34, -.90, .02), (-.80, -.10, .30), 6)}); [c.fingers(o, 12, 14, 1) for o in 'LR']; c.wind = .45; c.drag = .955; c.put('Running')
# ---------------------------------------------------------------- death: struck, he stumbles up and falls backwards onto the plate, arms flung out (robed walker donor)
wp = [(0, 0), (.20, .20), (.50, .50), (.72, .72), (.98, 1.00), (1.20, 1.18), (1.45, 1.36), (1.75, 1.50)]; c = Clip('WALKER', DC['death'], wp, chest=1, neck=.8, head=.7, hips=1); q_ = PchipInterpolator(*zip(*wp))(c.t); c.donor_limbs('WALKER', DC['death'], q_, True, 28); c.ends(.22, 0); w = ss(.80, .45, c.t)
fT = {o: S0['p'][ix[f'B_{o}_Foot']] + (c.foot[o] - c.foot0[o]) * (.30 + .5 * ss(.35, .75, c.t))[:, None] for o in 'LR'}; c.feet(fT, {o: mix(np.repeat(S0['R'][ix[f'B_{o}_Foot']][None], c.n, 0), S0['R'][ix[f'B_{o}_Foot']], 0) for o in 'LR'}, w); HARD = np.isin(base_, ('Cuirass', 'RimArm', 'RimNeck', 'RimWaist1', 'RimWaist2', 'Skin', 'Hair', 'Shoe'))
p = c.pos(); kf = ss(.70, 1.10, c.t); FE, RE = {}, {}
for o, k_ in (('L', 1), ('R', -1)):                          # the legs come to lie: heels on the ground, toes up and outwards
    i = ix[f'B_{o}_Foot']; hip = p[-1, ix[f'B_{o}_Thigh']]; e_ = hip * [1, 1, 0] + [.045 * k_, -.79 - .012 * k_, .062]; FE[o] = p[:, i] * (1 - kf[:, None]) + e_ * kf[:, None]; RE[o] = mix(c.R[:, i], rv([0, 0, .55 * k_])[0] @ rv([math.radians(-40), 0, 0])[0] @ S0['R'][i], kf)
z = skin(c.R, p, np.isin(base_, ('Cuirass', 'RimArm', 'RimNeck', 'RimWaist1', 'RimWaist2')))[..., 2].min(1); k = ss(.80, 1.05, c.t); c.root[:, 2] -= gaussian_filter1d(np.minimum(z - .004, 0) * (1 - k) + (z - .013) * k, 1.0); c.feet(FE, RE); z = skin(c.R, c.pos(), SOLE)[..., 2].min(1); [FE[o].__setitem__((slice(None), 2), FE[o][:, 2] + np.maximum(.002 - z, 0)) for o in 'LR']; c.feet(FE, RE)
head_limits(c, 20, 14, 38, 12); HV = np.isin(base_, ('Skin', 'Hair')) & (V[:, 2] > 1.50); kh = ss(.85, 1.15, c.t)
for _ in range(8):                                         # the head comes to rest on its hair, not in the floor
    z = np.minimum(skin(c.R, c.pos(), HV)[..., 2].min(1) - .004, 0); 
    if z.min() > -.002: break
    a = np.degrees(gaussian_filter1d(-z, 1.2) / .16); c.turn('B_Neck', (1, 0, 0), a * 1.1); c.turn('B_Head', (1, 0, 0), -a * .8)
for _ in range(5):                                         # hands and sleeves' arms rest on the ground
    p = c.pos()
    for o in 'LR': m = np.isin(part, (f'Hand.{o}',)); z = skin(c.R, p, m)[..., 2].min(1); T = p[:, ix[f'B_{o}_Hand']].copy(); T[:, 2] += gaussian_filter1d(np.maximum(.010 - z, 0), 1.0); el = p[:, ix[f'B_{o}_Forearm']]; T[:, 2] = np.maximum(T[:, 2], .055 * ss(.7, 1.0, c.t)); c.reach((f'B_{o}_UpperArm', f'B_{o}_Forearm', f'B_{o}_Hand'), T)
[c.fingers(o, 6 + 22 * ss(.9, 1.5, c.t), 4 + 14 * ss(.9, 1.5, c.t), 1) for o in 'LR']; c.death = True; c.drag = .955; c.put('Death')
