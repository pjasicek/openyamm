# the end of the attack, run from clip_attack.py: from frame 21 on the knife arm is solved anew, so that no joint turns fast while she puts the knife away. Frames 0 to 20 stay as solved.
# The hand comes down in one long curve and the elbow swings from the side to the back on a steady path. The knife goes in through one point, the mouth of the sash over the belly, its handle tilted away from the body and
# upright again as it sinks in; in the opening fist it turns the last degrees into the tucked pose. Its pose against the hand is therefore kept frame by frame from SET on (Attack|settle, read by export.py).
F0 = 20; fr = np.arange(n, dtype=float); R1 = R.copy(); KR1, Kp1 = GR.in_hand(R1, r.fk(R1, rootA)); KRt, Kpt = tucked(R1, r.fk(R1, rootA)); pr = r.fk(R0s[None], r0s[None])[0]; S1 = r.fk(R1, rootA)
POL1 = unit(pole_of(R1, rootA, 'R')); polE = unit(pole_of(R0s[None], r0s[None], 'R'))[0]; MOUTH, UPQ = .095, .118             # from the grip to the sash's edge along the tucked knife; how far the knife is drawn when its tip is just above it
azel = lambda a, e: np.array([-math.sin(math.radians(a)) * math.cos(math.radians(e)), math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e))])
def pch(x, y): return PchipInterpolator(x, np.array(y))(np.clip(fr, x[0], x[-1]))       # a path through keys at frames x; the solved frames up to F0 are part of it
def smooth_from(v, s, till=n + 9):
    w = gaussian_filter1d(v, s, axis=0, mode='nearest'); k = ss(F0, F0 + 2, fr) * (fr < till); k = k.reshape(-1, *[1] * (v.ndim - 1)); return v * (1 - k) + w * k
def sinking(f, q, tilt):
    """the knife drawn q out of the sash: through the mouth, the handle tilted off the body by tilt degrees"""
    X0, Z0 = KRt[f][:, 0], KRt[f][:, 2]; Z0 = Z0 if Z0[0] < 0 else -Z0; M = Ro.from_rotvec(np.cross(X0, -Z0) * math.radians(tilt)).as_matrix() @ KRt[f]; m = Kpt[f] + X0 * MOUTH; return M, m - M[:, 0] * (MOUTH + q)
def ending(q, full=False):
    """q: frame above the waistband, frame of the letting go, elbow direction at both (degrees round, up), roll of the knife in the hand, tilt at the first, way out of the hand, frame of rest, how early it sinks"""
    ia, ib_ = int(round(q[0])), int(round(q[1])); a1, e1, a2, e2, roll, tilt, ox, oy, oz, fe, pw = q[2:]; xs = [F0 - 2, F0 - 1, F0]; fs = list(range(ia, ib_ + 1)); u_ = [(f - ia) / (ib_ - ia) for f in fs]; u_ = [1 - (1 - x) ** pw for x in u_]; SK = [sinking(f, UPQ * (1 - x), tilt * (1 - x)) for f, x in zip(fs, u_)]
    kp_ = smooth_from(pch([*xs, *fs, n], [*Kp1[xs], *[k[1] for k in SK], Kpt[ib_]]), .7, ia); KO = RotationSpline([*xs, *fs, n + 6], Ro.from_matrix([*KR1[xs], *[k[0] for k in SK], KRt[ib_]]))(fr).as_matrix(); KO[ib_:] = KRt[ib_:]; kp_[ib_:] = Kpt[ib_:]
    kp_ = kp_ + np.outer(ss(23, 26.2, fr) * (1 - ss(26.8, 30, fr)), [0, 0, EN('LIFT', .012)])      # the tip clears the sash's rim on its way over it
    rl = roll * ss(F0, ia, fr); HOg = np.stack([Ro.from_rotvec(KO[f][:, 0] * math.radians(rl[f])).as_matrix() @ KO[f] for f in range(n)]) @ GR.GM.T
    fb = q[1]; pl = unit(pch([*xs, ia, fb, fe, n], [*POL1[xs], azel(a1, e1), azel(a2, e2), polE, polE])); pl = unit(smooth_from(pl, .8)); Q = R1.copy(); H_ = HOg
    u = ss(fb - .5, fe, fr)[:, None]; bump = np.sin(math.pi * np.clip((fr - fb) / (fe - fb), 0, 1))[:, None] * [ox, oy, oz]
    for it in range(4):                                         # the grip leads, the wrist keeps its limits, the hand moves so that the fist stays on the grip
        T_ = kp_ - np.einsum('nab,b->na', H_, GR.Gp); T_ = T_ * (1 - u) + pr[ih] * u + bump; Q = arm(R1.copy(), rootA, 'R', T_, pl); H_ = limited(Q, HOg); H_ = mix(H_, R0s[ih], u[:, 0]); H_ = smoothR(H_, .7)
    Q[:, ih] = H_; Q[:F0 + 1] = R1[:F0 + 1]
    return (Q, T_, pl, KO, kp_) if full else Q
QE = [28.132, 31.749, 45.279, -30.358, 30.057, -34.515, 8.109, 15.013, 0.0, -0.002, 0.006, 37.955, 1.0]      # found by end_search.py
FA, FB = int(round(QE[0])), int(round(QE[1])); TB = FB / 30; SET = ((FA - 3) / 30, TB)
def finish(Q):
    Q[:, ih] = np.where((fr > n - 1.5)[:, None, None], R0s[ih], Q[:, ih]); c_ = ss(TG - .14, TG + .01, t) * (1 - ss(TB - .02, TB + .19, t)); h_ = ss(.02, .09, t) * (1 - ss(TB + .05, TE, t)); Z = fingers(Q.copy(), 'R', CU['R'] + (OPEN - CU['R']) * h_[:, None, None]); GR.fist(Z, c_); Z = twists(Z); Z[:F0 + 1] = R1[:F0 + 1]; return Z
Q_, HT_, pl_, KS, KSp = ending(QE, True); free = ss(F0, F0 + 3, fr) * (1 - ss(36, n - 1, fr))
SM = EN('SM', .9)                                             # hand and elbow a last time over all of it: no corner where the way down begins, the knife makes up for it in the fist
if SM: sm_ = lambda v: v * (1 - free[:, None]) + free[:, None] * gaussian_filter1d(v, SM, axis=0, mode='nearest'); HT_ = np.where((fr <= F0)[:, None], S1[:, ih], HT_); HT_, pl_ = sm_(HT_), unit(sm_(pl_)); hk = Q_[:, ih].copy(); Q_ = arm(Q_, rootA, 'R', HT_, pl_); Q_[:, ih] = hk; Q_[:F0 + 1] = R1[:F0 + 1]
R = finish(Q_)
for it in range(int(EN('OFF', 10))):                             # hand and forearm keep off the body, softly
    dh, nh = depth(R, rootA, 'R', HV['R'], CORE, .003); df, nf = depth(R, rootA, 'R', FORE['R'], CORE, .003); print('   end, mm short of clear: hand', (1000 * dh[F0:]).round().astype(int).tolist(), 'forearm', (1000 * df[F0:]).round().astype(int).tolist())
    if max((dh * free).max(), (df * free).max()) < .0015: break
    HT_ = HT_ + gaussian_filter1d((nh * dh[:, None] + .5 * nf * df[:, None]) * free[:, None], 1.3, axis=0, mode='nearest') * 1.2 * free[:, None]; hk = R[:, ih].copy(); Z = arm(R.copy(), rootA, 'R', HT_, pl_); Z[:, ih] = hk; Z[:F0 + 1] = R1[:F0 + 1]; R = finish(Z)
hold = (t > TG - .001) & (t < TB + .001); i1 = np.flatnonzero(hold)[-1]; CL['Attack|settle'] = np.array(SET)
def knife_end(g_):
    """in the fist, from SET on more and more on its own way into the sash"""
    w = ss(SET[0], FA / 30, t); a, b = mix(g_[0], KS, w), g_[1] * (1 - w[:, None]) + KSp * w[:, None]; print('   knife against the closed fist, frame: mm, deg', [(f, round(1000 * float(np.linalg.norm(b[f] - g_[1][f])), 1), round(float(np.degrees(np.linalg.norm(Ro.from_matrix(a[f].T @ g_[0][f]).as_rotvec()))))) for f in range(FA - 3, FB + 1)]); return a, b
