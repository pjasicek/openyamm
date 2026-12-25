# the attack, run from clips.py: knee up and shield across, then a deep lunge with the spear level (sprite ATa-ATf); underhand as in the accepted attack. The shaft lies on the line to the victim from .20 s on and moves only along its own length. Blow at TH.
TH, TE = .4333, 1.0
if W_('Attack'):
    D_, clip = don('lunge'); R, _, t = D_.get(clip); n = len(t); assert n == 31
    w0 = np.maximum(1 - ss(0, .12, t), ss(.80, .96, t))
    turn = keys(t, [(0, 0), (.10, -11), (.20, -25), (.255, -28), (.30, -24), (TH, 25), (.50, 31), (.58, 31), (.78, 9), (.95, 0), (TE, 0)], .8); hipt = keys(t, [(0, 0), (.10, -10), (.18, -22), (.225, -24), (.37, 21), (TH, 27), (.58, 28), (.78, 8), (.95, 0), (TE, 0)], .8); bow = keys(t, [(0, 0), (.12, -6), (.24, -9), (.30, -2), (TH, 36), (.50, 41), (.58, 41), (.78, 12), (.95, 0), (TE, 0)], .8)      # the hips lead, the chest follows, then the arm
    dn = {x: R[:, ix[x]].copy() for x in T0}; R = np.repeat(R0s[None], n, 0)
    for j_ in kin('B_Pelvis'):
        if any(x in NM[j_] for x in ('Thigh', 'Calf', 'Foot', 'Toe', 'Neck', 'Head')): continue
        k_, b_ = (0., .45) if NM[j_] == 'B_Pelvis' else (.55, .75) if NM[j_] == 'B_Spine' else (1., 1.); R[:, j_] = rz(np.radians(turn * k_ + hipt * (.55 if k_ == 0 else .45 * (1 - k_)))) @ rx(np.radians(bow * b_)) @ R[:, j_]
    # what is left of the donor's own trunk: its small sideways and rolling movement, half
    e_ = np.einsum('nab,ncb->nac', dn['B_Spine1'], np.repeat(dn['B_Spine1'][:1], n, 0)); ro = Ro.from_matrix(e_).as_euler('zxy'); side = gaussian_filter1d(ro[:, 2], 1.) * .5 * (1 - w0)
    for j_ in kin('B_Spine1'):
        if NM[j_] not in ('B_Neck', 'B_Head'): R[:, j_] = ry(side) @ R[:, j_]
    R[:, ix['B_Neck']] = rz(np.radians(turn * .35)) @ rx(np.radians(bow * .55)) @ R[:, ix['B_Neck']]; R[:, ix['B_Head']] = rz(np.radians(turn * .06)) @ rx(np.radians(bow * .18)) @ R[:, ix['B_Head']]
    R[:, ix['B_R_Clavicle']] = rz(np.radians(keys(t, [(0, 0), (.25, -14), (.31, -12), (TH, 16), (.56, 17), (.85, 0), (TE, 0)], .8))) @ R[:, ix['B_R_Clavicle']]
    rA = r0s + keys(t, [(0, [0, 0, 0]), (.10, [-.045, .040, -.020]), (.20, [-.075, .075, -.030]), (.24, [-.070, .065, -.028]), (.33, [-.030, -.170, -.085]), (.40, [.005, -.355, -.175]), (TH, [.010, -.385, -.190]), (.50, [.015, -.405, -.206]), (.57, [.015, -.405, -.206]), (.70, [-.020, -.200, -.085]), (.86, [-.010, -.020, -.008]), (.97, [0, 0, 0]), (TE, [0, 0, 0])], .8); rA[0] = rA[-1] = r0s
    st = keys(t, [(0, [0, 0, 0]), (.06, [0, 0, .004]), (.16, [-.015, -.060, .190]), (.25, [-.020, -.150, .290]), (.33, [0, -.380, .200]), (.40, [.010, -.555, .012]), (TH, [.010, -.560, 0]), (.64, [.010, -.560, 0]), (.76, [.005, -.300, .080]), (.88, [0, -.020, .012]), (.92, [0, 0, 0]), (TE, [0, 0, 0])], .45); pit = np.radians(keys(t, [(0, 0), (.10, 14), (.22, 30), (.32, 6), (.40, -7), (TH, 0), (.64, 0), (.72, 16), (.84, 4), (.90, 0), (TE, 0)], .6))
    down = ((t >= TH - .01) & (t <= .635)) | (t >= .92) | (t <= .001); st[(t >= TH - .01) & (t <= .635)] = [.010, -.560, 0]; st[(t >= .92) | (t <= .001)] = 0; pit[down] = 0
    R = plant(R, rA, {'L': (st, -pit)}); LF = low(R, rA, SOLES['L']); st[:, 2] += np.where(down, .001 - LF, np.maximum(.001 - LF, 0)); R = plant(R, rA, {'L': (st, -pit)}); print('   left sole mm', (1e3 * low(R, rA, SOLES['L'])).round().astype(int).tolist(), 'right', (1e3 * low(R, rA, SOLES['R'])).round().astype(int).tolist())
    p = r.fk(R, rA); fh = int(round(TH * 30)); S_ = p[fh, ix['B_R_UpperArm']]; La = LEN('B_R_Forearm') + LEN('B_R_Hand'); Pb = S_ + [.050, -math.sqrt((La * .99) ** 2 - .20 ** 2) - .066, -.235]; tip = np.array([-.005, Pb[1] - .93, Pb[2] + .080]); a0 = np.array([-.340, .060, Pb[2] - .100]); ax = unit(tip - a0); Pb = tip - ax * .935; print('   line of the thrust, degrees from straight ahead', np.degrees([math.atan2(ax[0], -ax[1]), math.asin(ax[2])]).round(1), 'grip at the blow', Pb.round(3), 'point', tip.round(3))
    s = keys(t, [(0, .60), (.10, .84), (.1667, 1.02), (.2333, 1.10), (.2667, 1.08), (.30, 1.00), (.3333, .82), (.3667, .54), (.40, .235), (TH, .0), (.4667, -.030), (.5333, -.022), (.58, .06), (.66, .50), (.78, .72), (TE, .52)], .35); on = ss(.05, .20, t) * (1 - ss(.66, .92, t)); oz = ss(.0, .16, t) * (1 - ss(.72, .95, t)); kl = Pb - np.outer(s, ax); S0 = KS['p']; kp = S0 * (1 - on[:, None]) + kl * on[:, None]; kz = unit(K0[0][:, 2] * (1 - oz[:, None]) + ax * oz[:, None])
    SL = p[:, ix['B_L_UpperArm']]; r00 = r.fk(R0s[None], r0s[None])[0]; rel0 = r00[ix['B_L_Hand']] - r00[ix['B_L_UpperArm']]; HT = SL + keys(t, [(0, rel0), (.06, [.255, -.130, -.400]), (.14, [.120, -.290, -.270]), (.23, [.020, -.385, -.120]), (.30, [.030, -.370, -.115]), (TH, [.290, -.275, -.110]), (.58, [.305, -.265, -.125]), (.78, [.275, -.170, -.340]), (.95, rel0), (TE, rel0)], .9)
    po = keys(t, [(0, PLs_), (.10, [.60, .70, -.10]), (.25, [.95, .15, -.35]), (TH, [.55, .55, -.45]), (.6, [.55, .6, -.4]), (.95, PLs_), (TE, PLs_)], 1.); R = arm(R, rA, 'L', HT, po)
    def lh(Q):
        Q = hand(Q, 'L', keys(t, [(0, DS['L']), (.22, [.15, -.85, .45]), (TH, [.42, -.68, .55]), (.6, [.46, -.64, .5]), (.95, DS['L']), (TE, DS['L'])], 1.), BK['L'], 0); Q = fingers(Q, 'L', curls(t, [(0, CU['L']), (.25, CU['L'] + 22), (.55, CU['L'] + 22), (.9, CU['L']), (TE, CU['L'])], 1.))
        for j_ in kin('B_L_UpperArm'): Q[:, j_] = mix(Q[:, j_], R0s[j_], w0 * (w0 > .0))
        return twists(Q)
    keep = np.maximum(1 - ss(0, .06, t), ss(.90, .99, t)); R = lh(R); R = spear(R, rA, kp, kz, [0, 0, 1.], 0., keep=keep, sm=.7, side=20., wz=-.015); R = guard(R, rA, lh, w0, sides='L')
    w = np.maximum(1 - ss(0, .04, t), ss(TE - .06, TE, t))
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], w)
    report('Attack', R, rA, t); R = CL['Attack|R']; p = CL['Attack|p']; tell('Attack', R, rA); z_ = R[:, ix['Spear']][:, :, 2]; g_ = p[:, ix['Spear']]; tp = g_ + z_ * .935; off_ = np.linalg.norm(np.cross(g_ - tip, ax), axis=1)
    print('   shaft against the thrust line deg', np.degrees(np.arccos(np.clip(z_ @ ax, -1, 1))).round().astype(int).tolist(), '\n   grip off the line mm', (1e3 * off_).round().astype(int).tolist(), '\n   point forward m/s', (-np.diff(tp[:, 1]) * 30).round(1).tolist()); a_, h_, w_ = (p[:, ix[f'B_R_{x}']] for x in ('UpperArm', 'Forearm', 'Hand')); print('   right elbow deg', np.degrees(np.arccos((unit(a_ - h_) * unit(w_ - h_)).sum(1))).round().astype(int).tolist())
    print('   right hand m/s', (np.linalg.norm(np.diff(w_, axis=0), axis=1) * 30).round(1).tolist())
    b = bend_of(R, 'R'); print('   right wrist back', b[0].round().astype(int).tolist(), 'side', b[1].round().astype(int).tolist())
