"""The actions (run by clips.py). Arm keys: (time, upper arm, forearm, palm, wrist back in degrees), in the chest's frame. Sprite frames in brackets."""
def crouch(c, K):
    """Hips: (time, sideways, forward, down) on top of what the donor does."""
    q = curve(c.t, K, True); c.root = c.root + np.c_[q[:, 0], -q[:, 1], -q[:, 2]]; return c
def pitch(c, K):
    """Trunk: (time, hips, chest, head) extra pitch in degrees, forwards positive."""
    q = curve(c.t, K); [c.turn(n, (1, 0, 0), q[:, i]) for i, n in enumerate(('B_Pelvis', 'B_Chest', 'B_Head'))]; return c
def yaw(c, K):
    """Trunk: (time, hips, chest, head) turn to his left in degrees; each value is the part's own direction in the room."""
    q = curve(c.t, K); a, b, h = q[:, 0], q[:, 1], q[:, 2]; c.turn('B_Pelvis', (0, 0, 1), a); c.turn('B_Chest', (0, 0, 1), b - a); c.turn('B_Neck', (0, 0, 1), (h - b) * .5); c.turn('B_Head', (0, 0, 1), (h - b) * .5); return c
def plant(c, k=0.0):
    c.root[:, :2] = S0['root'][:2] + (c.root[:, :2] - S0['root'][:2]) * np.array([k[0] * .6, k[0]]); c.root[:, 2] = S0['root'][2] + (c.root[:, 2] - S0['root'][2]) * k[1]; return c
def clav(c, o, K):
    """Shoulder: (time, up, forward) in degrees."""
    q = curve(c.t, K); k = 1 if o == 'L' else -1; c.turn(f'B_{o}_Clavicle', (0, 1, 0), -k * q[:, 0]); c.turn(f'B_{o}_Clavicle', (0, 0, 1), -k * q[:, 1]); return c
M = lambda v: tuple(np.array(v, float) * [-1, 1, 1])
# ---------------------------------------------------------------- attack: arms open to both sides [aa, ab], the right hand is drawn back to the shoulder [ac, ad] and pushes the open palm at the victim [ae], the left arm balances out and down
T_ = 1.30; c = plant(Clip('CASTER', DC['blow'], [(0, 0), (.24, .27), (.46, .58), (.60, .80), (.86, 1.07), (T_, 1.70)], chest=.12, neck=.1, head=.1, hips=.08), (.10, .10))
crouch(c, [(0, 0, 0, 0), (.24, -.008, -.014, .004), (.44, -.010, -.024, .008), (.60, .008, .004, .014), (.74, .008, .004, .013), (1.02, 0, .002, .004), (T_, 0, 0, 0)]); yaw(c, [(0, 0, 0, 0), (.24, -4, -10, -2), (.44, -7, -16, -3), (.60, 6, 12, 3), (.74, 6, 12, 3), (1.02, 3, 6, 0), (T_, 0, 0, 0)]); pitch(c, [(0, 0, 0, 0), (.24, -1, -3, 1), (.44, -2, -5, 2), (.60, 5, 11, -12), (.74, 5, 10, -11), (1.02, 2, 4, -4), (T_, 0, 0, 0)]).ends(.08, .24); c.feet()
clav(c, 'R', [(0, 0, 0), (.22, 6, -4), (.44, 10, -10), (.60, 4, 14), (.74, 4, 12), (1.05, 1, 3), (T_, 0, 0)]); clav(c, 'L', [(0, 0, 0), (.22, 6, 4), (.60, 3, -8), (.74, 3, -8), (T_, 0, 0)])
A = {'R': [(0, *ARM['R']), (.17, (-.74, .04, -.67), (-.86, -.30, -.40), (.10, -.55, -.82), 4), (.30, (-.86, .24, -.45), (-.62, -.34, .70), (.10, -.94, .20), 16), (.44, (-.84, .16, -.53), (-.50, -.66, .56), (.06, -.90, -.42), 34), (.52, (-.80, -.36, -.48), (-.20, -.92, .34), (.05, -.70, -.70), 46), (.60, (-.36, -.925, .12), (.00, -.91, .42), (.0, -.42, -.91), 58), (.72, (-.37, -.925, .10), (.00, -.91, .41), (.0, -.42, -.91), 58), (.95, (-.42, -.66, -.62), (.02, -.92, .38), (.20, -.50, -.80), 34), (1.12, (-.44, -.22, -.87), (-.18, -.80, -.45), (.55, -.40, -.60), 12), (T_, *ARM['R'])]}
A['L'] = [(0, *ARM['L']), (.19, (.58, -.38, -.72), (.52, -.82, .10), (-.30, -.30, -.85), 8), (.33, (.66, -.48, -.58), (.48, -.80, .36), (-.25, -.55, -.80), 18), (.46, (.76, -.30, -.58), (.62, -.76, .16), (-.20, -.40, -.88), 18), (.60, (.80, .26, -.54), (.90, -.16, -.40), (-.05, -.35, -.93), 16), (.76, (.79, .24, -.56), (.88, -.18, -.44), (-.05, -.35, -.93), 14), (1.0, (.60, .10, -.79), (.60, -.32, -.73), (-.50, -.30, -.50), 6), (T_, *ARM['L'])]
c.arms(A); hold = ss(.10, .34, c.t) * ss(.54, .46, c.t); thr = ss(.46, .60, c.t) * ss(1.15, .84, c.t); [c.fingers(o, -5 * ss(.05, .2, c.t) * ss(1.25, 1.0, c.t) + 10 * hold * (o == 'R') - 13 * thr, -8 * thr, 2 + 6 * thr) for o in 'LR']; c.put('Attack')
# ---------------------------------------------------------------- cast: both arms sweep outwards and up, palms to the sky [fa to fd], the face lifts a little; the spell leaves with the arms at their highest
def worship(c, ts, high, head, sink):
    """ts: times of (out, level, high, end of the hold, level again, end)."""
    a, b, d, e, f, T = ts; crouch(c, [(0, 0, 0, 0), (a, 0, -.004, sink * .3), (d, 0, -.006, .0), (e, 0, -.006, .0), (f, 0, -.002, sink * .2), (T, 0, 0, 0)]); pitch(c, [(0, 0, 0, 0), (a, 1, 3, 1), (d, 0, -4, head + 2), (e, 0, -4, head + 2), (f, 0, 1, 0), (T, 0, 0, 0)])
    U = lambda q: (-.97, -.02, q); R = [(0, *ARM['R']), (a, (-.76, .02, -.65), (-.88, -.16, -.45), (.10, -.85, .45), 4), (b, U(-.24), (-.96, -.10, .24), (.10, -.62, .78), 14), (d, U(high), (-.74, -.14, .66), (.60, -.62, .50), 30), (e, U(high + .02), (-.73, -.15, .67), (.60, -.62, .50), 32), (f, U(-.45), (-.92, -.18, -.20), (.15, -.85, .40), 12), (T, *ARM['R'])]
    L_ = [(t + (.03 if 0 < t < T else 0), M(u), M(f_), M(n), e_) for t, u, f_, n, e_ in R]; L_[0] = (0, *ARM['L']); L_[-1] = (T, *ARM['L']); [clav(c, o, [(0, 0, 0), (a, 3, 2), (d, 15, -4), (e, 15, -4), (f, 4, 0), (T, 0, 0)]) for o in 'LR']; c.arms({'R': R, 'L': L_}); k = ss(a * .5, b, c.t) * ss(T - .1, f - .1, c.t); [c.fingers(o, -8 * k, -4 * k, .5 + 4 * k) for o in 'LR']; return c
c = plant(Clip('CASTER', DC['spell'], [(0, 0), (.30, .33), (.78, .93), (1.00, 1.31), (1.25, 1.52), (1.70, 2.0)], chest=.12, neck=.1, head=.1, hips=.08), (.10, .10)); worship(c, (.24, .46, .76, .98, 1.32, 1.70), .20, -9, .016).ends(.10, .26); c.feet(); c.put('Cast')
# ---------------------------------------------------------------- fidget: the same worship, slower and lower
c = plant(Clip('CASTER', DC['fidget'], dur=3.6, chest=.3, neck=.25, head=.25, hips=.25), (.4, .4)); worship(c, (.70, 1.15, 1.70, 2.20, 2.85, 3.60), -.02, -10, .010).ends(.30, .45); c.feet(); c.put('Fidget')
# ---------------------------------------------------------------- hit: thrown back from the chest, both arms fly out [na]
c = plant(Clip('CASTER', DC['hit'], [(0, 0), (.09, .16), (.20, .36), (.36, .75), (.62, 1.40)], chest=.22, neck=.2, head=.2, hips=.2), (.6, .4)); crouch(c, [(0, 0, 0, 0), (.13, 0, -.045, .022), (.32, 0, -.016, .018), (.62, 0, 0, 0)]); pitch(c, [(0, 0, 0, 0), (.12, -7, -11, 6), (.28, 2, 3, 5), (.62, 0, 0, 0)]).ends(.04, .20); c.feet()
A = {'R': [(0, *ARM['R']), (.14, (-.76, -.26, -.60), (-.70, -.66, .12), (.30, -.62, -.60), 10), (.32, (-.56, -.18, -.80), (-.44, -.78, -.40), (.60, -.40, -.40), 12), (.62, *ARM['R'])], 'L': [(0, *ARM['L']), (.15, (.78, -.30, -.56), (.70, -.66, .16), (-.30, -.62, -.60), 10), (.33, (.56, -.18, -.80), (.44, -.78, -.42), (-.60, -.40, -.40), 12), (.62, *ARM['L'])]}
c.arms(A); k = np.exp(-((c.t - .14) / .09) ** 2); [c.fingers(o, -8 * k, -4 * k, .5 + 4 * k) for o in 'LR']; c.put('Hit')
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
CARRY = {'R': ((-.38, .02, -.92), (-.26, -.46, -.85), ARM['R'][2], ARM['R'][3]), 'L': ((.38, .02, -.92), (.26, -.46, -.85), ARM['L'][2], ARM['L'][3])}
c = Clip('WALKER', DC['walk'], dur=.9, close=.033, loop=True, chest=.55, neck=.45, head=.45, hips=.6); c.ph0 = donor_phase('WALKER', DC['walk'], .033); c.root[:, 0] = S0['root'][0] + (c.root[:, 0] - S0['root'][0]) * .8; c.root[:, 1] = S0['root'][1] - .005; z = c.root[:, 2] - c.root[:-1, 2].mean(); c.root[:, 2] = Bp[0, 2] - .026 + z * .75; pitch(c, [(0, 2, 2, -2), (.9, 2, 2, -2)]); c.v = 1.35; steps(c, c.v, .60, .032, .080, .010, c.ph0, .26, -.16); carried(c, .16, CARRY); [c.fingers(o, 4, 2, .5) for o in 'LR']; c.put('Walking')
c = Clip('CASTER', DC['run'], dur=.6, close=.033, loop=True, chest=.30, neck=.25, head=.25, hips=.30); c.ph0 = donor_phase('CASTER', DC['run'], .033); c.root[:, 0] = S0['root'][0] + (c.root[:, 0] - S0['root'][0]) * .5; c.root[:, 1] = S0['root'][1]; z = c.root[:, 2] - c.root[:-1, 2].mean(); c.root[:, 2] = Bp[0, 2] - .048 + z * .55; pitch(c, [(0, 5, 6, -8), (.6, 5, 6, -8)]); c.v = 2.70; steps(c, c.v, .36, .070, .078, .030, c.ph0, .40, -.10); carried(c, .34, {'R': ((-.42, .06, -.90), (-.30, -.62, -.72), (.80, -.25, .30), 6), 'L': ((.42, .06, -.90), (.30, -.62, -.72), (-.80, -.25, .30), 6)}); [c.fingers(o, 10, 10, .5) for o in 'LR']; c.put('Running')
# ---------------------------------------------------------------- death: struck, he doubles up, arches back with both arms thrown up [da, db], sinks at the knees and falls on his back [dc to de]; the trunk from the robed walker donor, the heels stay on the floor
wp = [(0, 0), (.20, .20), (.50, .50), (.72, .72), (.98, 1.00), (1.20, 1.16), (1.45, 1.165), (1.75, 1.165)]; c = Clip('WALKER', DC['death'], wp, chest=1, neck=.8, head=.7, hips=1); q_ = PchipInterpolator(*zip(*wp))(c.t); c.donor_limbs('WALKER', DC['death'], q_, True, 28); c.ends(.22, 0); c.spine(); c.root[:, 2] = np.minimum(c.root[:, 2], S0['root'][2] - .012); c.root[:, 1] += .40 * ss(.36, .95, c.t)
c.feet(); HARD = np.isin(base_, ('Bodice', 'Collar', 'Cap', 'Shoe'))
p = c.pos(); kf = ss(.60, 1.08, c.t); FE, RE = {}, {}
for o, k_ in (('L', 1), ('R', -1)):                          # the legs come to lie: heels on the ground, toes up and outwards
    i = ix[f'B_{o}_Foot']; hip = p[-1, ix[f'B_{o}_Thigh']]; e_ = hip * [1, 1, 0] + [.045 * k_, -.825 - .008 * k_, .080]; FE[o] = p[:, i] * (1 - kf[:, None]) + e_ * kf[:, None]; RE[o] = mix(c.R[:, i], rv([0, 0, .80 * k_])[0] @ rv([math.radians(-26), 0, 0])[0] @ S0['R'][i], kf)
z = skin(c.R, p, np.isin(base_, ('Bodice', 'Cord')))[..., 2].min(1); k = ss(.80, 1.05, c.t); c.root[:, 2] -= gaussian_filter1d(np.minimum(z - .004, 0) * (1 - k) + (z - .024) * k, 1.0); c.feet(FE, RE); z = skin(c.R, c.pos(), SOLE)[..., 2].min(1); [FE[o].__setitem__((slice(None), 2), FE[o][:, 2] + np.maximum(.002 + .016 * kf - z, 0)) for o in 'LR']; c.feet(FE, RE)
for _ in range(6):                                         # the stiff collar and the mantle bunched under him prop the shoulders: the chest rises until the collar is out of the floor
    z = np.minimum(skin(c.R, c.pos(), base_ == 'Collar')[..., 2].min(1) - .006, 0)
    if z.min() > -.001: break
    c.turn('B_Chest', (1, 0, 0), np.degrees(gaussian_filter1d(-z, 1.0) / .50)); c.spine()
head_limits(c, 20, 14, 26, 10); HV = np.isin(base_, ('Skin', 'Cap', 'Mask', 'Rim', 'Strap')) | np.char.startswith(base_.astype(str), 'Ray'); kh = ss(.85, 1.15, c.t); c.turn('B_Neck', (-28, 0, 0), ss(.88, 1.12, c.t))      # the head falls back over the collar that props his shoulders
for _ in range(8):                                         # the head comes to rest on its hair, not in the floor
    z = np.minimum(skin(c.R, c.pos(), HV)[..., 2].min(1) - .004, 0); 
    if z.min() > -.002: break
    a = np.degrees(gaussian_filter1d(-z, 1.2) / .16); c.turn('B_Neck', (1, 0, 0), a * 1.1); c.turn('B_Head', (1, 0, 0), -a * .8)
DA = lambda k, d: [(0, *ARM['L' if k > 0 else 'R']), (.16 + d, (k * .76, -.24, -.60), (k * .74, -.62, .16), (-k * .30, -.62, -.60), 10), (.42 + d, (k * .84, -.16, .08), (k * .46, -.14, .87), (-k * .40, -.80, .30), 22), (.68 + d, (k * .93, -.06, .06), (k * .70, -.30, .64), (-k * .20, -.90, .30), 18), (.92 + d, (k * .88, .04, -.34), (k * .88, -.26, -.20), (0, -.98, .10), 8),
                   (1.14 + d, (k * .80, .16, -.56), (k * .70, .06, -.71), (0, -1, 0), 4), (1.75, (k * .80, .16, -.56), (k * .70, .06, -.71), (0, -1, 0), 4)]
c.arms({'L': DA(1, .03), 'R': DA(-1, 0)})                  # flung out and up [da, db], they fall wide and come to lie beside him, palms up
for _ in range(5):                                         # hands and sleeves' arms rest on the ground
    p = c.pos()
    for o in 'LR': m = np.isin(part, (f'Arm.{o}', f'Cuff.{o}')); z = skin(c.R, p, m)[..., 2].min(1); T = p[:, ix[f'B_{o}_Hand']].copy(); T[:, 2] += gaussian_filter1d(np.maximum(.012 - z, 0), 1.0); el = p[:, ix[f'B_{o}_Forearm']]; T[:, 2] = np.maximum(T[:, 2], dict(L=.036, R=.040)[o] * ss(.7, 1.0, c.t)); T[:, 2] += (np.minimum(T[:, 2], dict(L=.036, R=.050)[o]) - T[:, 2]) * ss(.95, 1.25, c.t); c.reach((f'B_{o}_UpperArm', f'B_{o}_Forearm', f'B_{o}_Hand'), T)
[c.fingers(o, -4 + 6 * ss(.9, 1.5, c.t), 2 + 4 * ss(.9, 1.5, c.t), 2) for o in 'LR']; c.death = True; c.put('Death')
