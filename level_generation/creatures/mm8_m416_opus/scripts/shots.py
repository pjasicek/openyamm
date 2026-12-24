# attack, hit, fidget, death; run from clips.py
CC = lambda t, ks, sm=1.: bow(*(keys(t, [(k[0], k[i]) for k in ks], sm) for i in (1, 2, 3)))
def follow_chest(R, root, C, at, k=1.):
    """an attitude and a place given for the standing chest, carried along by the chest as it is now (k = share)"""
    j = ix['B_Spine1']; p = r.fk(R, root)[:, j]; c0 = r.fk(R0s[None], r0s[None])[0, j]; D_ = Ro.from_rotvec(Ro.from_matrix(R[:, j] @ R0s[j].T).as_rotvec() * k).as_matrix(); return D_ @ C, p + np.einsum('nij,nj->ni', D_, np.broadcast_to(at, p.shape) - c0)
def restL_(R, root, w, dors=None, curl=None): return R
def elbow(R, root, s, WT, deg):
    """turns the elbow round the line from shoulder to wrist (degrees per frame), the wrist stays where it is: a straighter wrist"""
    ax_ = unit(WT - r.fk(R, root)[:, ix[f'B_{s}_UpperArm']]); return arm(R, root, s, WT, Ro.from_rotvec(ax_ * np.radians(deg)[:, None]).apply(pole_of(R, root, s)))
if W_('Attack'):
    # native frames of 125 ms: the right foot lifts and steps back, the crossbow comes down to the cheek, the left hand closes round the fore-stock, shot at 0.5 s, kick, the hand lets go, the foot steps home
    T = 1.2; t = np.linspace(0, T, 37); n_ = len(t); R = np.repeat(R0s[None], n_, 0); up = keys(t, [(0, 0), (.02, 0), (.27, 1), (.60, 1), (1.02, 0), (1.2, 0)], 1.6); up = np.clip(up, 0, 1); up[0] = up[-1] = 0; kick = keys(t, [(0, 0), (.4999, 0), (.5667, 1), (.64, .62), (.85, .1), (1.0, 0), (1.2, 0)], .45); AIM = dict(yaw=-34., lean=.02)
    root = r0s + np.outer(up, [.035, .135, -.052]) + np.outer(kick, [0, .035, -.006]); a = np.radians(AIM['yaw'])
    for b, k, kk in (('B_Pelvis', .60, .06), ('B_Spine', .80, .10), ('B_Spine1', 1.0, .17), ('B_Neck', .45, .10), ('B_Head', .10, .04)): R[:, ix[b]] = rx(-kick * kk + up * (.02 if 'Spine' in b else .05 if b == 'B_Neck' else .07 if b == 'B_Head' else 0)) @ rz(a * k * up) @ (ry(-.05 * up) if b == 'B_Neck' else ry(-.11 * up) if b == 'B_Head' else np.eye(3)) @ mix(R[:, ix[b]], BR[ix[b]], .5 * up)
    for s, q in (('L', 1), ('R', -1)):                           # the shoulders go with the chest; the left one reaches forward
        for b in ('Clavicle',): R[:, ix[f'B_{s}_{b}']] = R[:, ix['B_Spine1']] @ R0s[ix['B_Spine1']].T @ (rz(-.42 * up) @ ry(-.10 * up) if s == 'L' else ry(.16 * up) @ rz(-.12 * up)) @ R0s[ix[f'B_{s}_{b}']]
    # feet: the left one stays, the right one goes back and home again
    fw = keys(t, [(0, 0), (.03, 0), (.23, 1), (.66, 1), (.92, 0), (1.2, 0)], 0); fw = fw * fw * (3 - 2 * fw); lift = 4 * fw * (1 - fw); yb = math.radians(-46); f_ = np.array([math.sin(yb), -math.cos(yb), 0]); FB = {'Foot': np.c_[(0, 0, 1), np.cross(f_, (0, 0, 1)), f_], 'Toe0': np.c_[-f_, np.cross(f_, (0, 0, 1)), (0, 0, 1)]}; PB = np.array([-.135, .335, FOOT['R'][0][2]])
    for s, q in (('L', 1), ('R', -1)):
        T_ = np.repeat(FOOT[s][0][None], n_, 0); kn = np.array([q * FOOT[s][2], -1., 0]); po = np.repeat(kn[None], n_, 0)
        if s == 'R': T_ = T_ + np.outer(fw, PB - FOOT[s][0]) + np.outer(lift, [-.02, 0, .100]); po = po + np.outer(fw, [-.45, 0, 0])
        R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', T_, po, .999)
        for nn in ('Foot', 'Toe0'):
            M = np.repeat(FOOT[s][1][nn][None], n_, 0)
            if s == 'R': M = mix(M, FB[nn], fw); ax_ = np.cross([0, 0, 1.], unit(np.array([math.sin(yb / 2), -math.cos(yb / 2), 0]))); M = Ro.from_rotvec(np.outer(lift * .55, ax_)).as_matrix() @ M      # the toe hangs while it is in the air
            R[:, ix[f'B_{s}_{nn}']] = M
    # crossbow: attitude and the place of its handle in the world
    A0, A1 = CARRY, dict(elev=2., yaw=-2., roll=0.); C0 = bow(A0['elev'], A0['yaw'], A0['roll'])[0]; aim = np.clip(keys(t, [(0, 0), (.02, 0), (.30, 1), (.58, 1), (1.02, 0), (1.2, 0)], 1.4), 0, 1); aim[0] = aim[-1] = 0
    EL = CARRY['elev'] + (A1['elev'] - CARRY['elev']) * aim + 13 * kick; YA = CARRY['yaw'] + (A1['yaw'] - CARRY['yaw']) * aim; RO = CARRY['roll'] + (A1['roll'] - CARRY['roll']) * aim; C = bow(EL, YA, RO); _, at0 = follow_chest(R, root, np.repeat(C0[None], n_, 0), CARRY['at'], .4); at1 = np.array(AT1 if 'AT1' in globals() else (-.150, -.165, 1.398)); at = at0 + aim[:, None] * (at1 - at0) + np.outer(4 * aim * (1 - aim), [-.055, -.095, .02]) + np.outer(kick, [0, .040, .012])
    PLA = np.outer(1 - aim, PL) + np.outer(aim, (-.62, .30, -.72)) + np.outer(4 * aim * (1 - aim), [-.75, 0, 0]); R = carry(R, root, C, at, PLA, tight=aim); p = r.fk(R, root); HL, WL = left_on(R, p); C_, o_ = xpose(R, p)
    # left hand: hanging -> up from below with open fingers -> closed on the stock -> open, down and away
    on = keys(t, [(0, 0), (.0, 0), (.2667, 1), (.62, 1), (1.06, 0), (1.2, 0)], 0); on = on * on * (3 - 2 * on); on = gaussian_filter1d(on, .8, mode='nearest'); on[0] = on[-1] = 0; off = keys(t, [(0, .12), (.22, .11), (.30, .030), (.3334, 0), (.5334, 0), (.5667, .030), (.64, .095), (.80, .14), (1.2, .14)], 0); shut = keys(t, [(0, 0), (.32, 0), (.4333, 1), (.5333, 1), (.5667, 0), (1.2, 0)], 0)
    L0 = r.fk(R0s[None], r0s[None])[0, ix['B_L_Hand']]; WT = L0 + on[:, None] * (WL + off[:, None] * -HL[:, :, 2] - L0) + np.outer(4 * on * (1 - on), [.06, -.13, -.02]); stay = np.maximum(ss(.10, .02, t), ss(1.10, 1.18, t)); hold = ((t > .3332) & (t < .535)).astype(float)
    R = arm(R, root, 'L', WT, np.outer(1 - on, [.40, .9, 0]) + np.outer(on, [.10, 0, -1.])); R = elbow(R, root, 'L', WT, -26 * np.maximum(on, hold)); HR = mix(np.repeat(R0s[ix['B_L_Hand']][None], n_, 0), np.eye(3)[None], 0)
    HQ = mix(HR, HL, on); free = hand(R.copy(), 'L', LD * 1. + 0 * WT, 4, 3)[:, ix['B_L_Hand']]; HQ = mix(free, HL, np.maximum(on, hold)); R[:, ix['B_L_Hand']] = HQ
    OPENL = np.array([[20, 0], [-33, 2], [-14, 2], [-4, 2], [-4, 4.]]); cu = LCURL[None] * (1 - on)[:, None, None] + (OPENL[None] * (1 - shut)[:, None, None] + HOLD[0][None] * shut[:, None, None]) * on[:, None, None]; th = np.array([-40., 0, 0]) * (on * (1 - shut))[:, None] + HOLD[1] * (on * shut)[:, None]; R = fingers(R, 'L', cu, th); R = twists(R); p = r.fk(R, root); e_ = np.linalg.norm(p[:, ix['B_L_Hand']] - WL, axis=1)
    print('   left wrist off its place on the stock, mm:', (1000 * e_[hold > 0]).round(1).tolist())
    bolt = np.where((t > .4999) & (t < 1.05), 0., 1.); pull = keys(t, [(0, 1), (.4999, 1), (.5333, 0), (.72, 0), (1.0, 1), (1.2, 1)], 0); put('Attack', R, root, t, bolt, pull); h_ = ix['B_Hair_R']; CL['Attack|R'][:, h_] = Ro.from_rotvec(np.outer(np.maximum(on, hold), np.array([1., -1, -1]) / 3 ** .5 * math.radians(12))).as_matrix() @ CL['Attack|R'][:, h_]     # the right lock stays off the stock when the game turns the head

def arms_out(R, root, t, donor_palm, w, back=8, curl=None):
    """left hand solved from the forearm, back of the hand as the donor has it; w: share of the standing pose"""
    d = unit(-donor_palm * (1 - w)[:, None] + LD * w[:, None]); R = hand(R, 'L', d, back, 3); return fingers(R, 'L', LCURL if curl is None else curl)
HE = eval(os.environ.get('HE', '(-22, 34)'))
if W_('Hit'):                                                  # thrown back, head up, the crossbow drops to the hip, the left arm flies out (donor key `hit`)
    dn, cl = DC['hit']; R, root, t = don(dn).get(cl, [(0, 0), (.10, .11), (.23, .33), (.34, .45), (.56, .70), (.8, 1.0)]); n_ = len(t); R = calm(R, T0, .12); R = calm(R, ('B_Neck', 'B_Head'), .25)
    for b in ('B_L_UpperArm', 'B_L_UpperArmTwist', 'B_L_Forearm', 'B_L_ForearmTwist', 'B_L_Hand'): R[:, ix[b]] = smoothR(R[:, ix[b]], 1.1)
    d = root - root[0]; root = r0s + d * [.7, .7, .5]; ph = smoothR(R[:, ix['B_L_Hand']], 1.2)[:, :, 2]; ph0 = pole_of(R, root, 'L'); R1, rt1, w = ends(R.copy(), root, t, .12, .30); R1 = plant(R1, rt1)
    low_ = np.clip(keys(t, [(0, 0), (.02, 0), (.20, 1), (.33, .95), (.74, 0), (.8, 0)], 1.2), 0, 1); low_[0] = low_[-1] = 0; j = ix['B_Spine1']; C0 = bow(CARRY['elev'], CARRY['yaw'], CARRY['roll'])[0]; _, a0 = follow_chest(R1, rt1, np.repeat(C0[None], n_, 0), CARRY['at'], .7)
    C = bow(CARRY['elev'] + (HE[0] - CARRY['elev']) * low_, CARRY['yaw'] + (HE[1] - CARRY['yaw']) * low_, CARRY['roll'] * (1 - low_)); at = a0 + low_[:, None] * (np.array([-.375, -.215, 1.165]) + (a0 - CARRY['at']) * .6 - a0) + np.outer(4 * low_ * (1 - low_), eval(os.environ.get('HO', '[-.09, -.14, .03]'))); R1 = carry(R1, rt1, C, at, np.outer(1 - low_, PL) + np.outer(low_, (-.6, .8, -.6)) + np.outer(4 * low_ * (1 - low_), eval(os.environ.get('HP', '[-1.2, 0, 0]'))), tight=0.)
    solve = lambda Q: twists(arms_out(Q, rt1, t, ph, w, 10)); R1 = solve(R1); R1 = guard(R1, rt1, solve, w, sides='L'); put('Hit', R1, rt1, t)
if W_('Fidget'):                                               # she looks down and her gloved left hand sets the buckle straight; breathing and weight go on
    t = np.linspace(0, 3, 91); n_ = len(t); R = ST['R'].copy(); root = ST['root'].copy(); g = np.clip(keys(t, [(0, 0), (.25, 0), (.95, 1), (2.05, 1), (2.80, 0), (3, 0)], 2.5), 0, 1); g[0] = g[-1] = 0; h = np.clip(keys(t, [(0, 0), (.10, 0), (.70, 1), (2.15, 1), (2.75, 0), (3, 0)], 3), 0, 1); h[0] = h[-1] = 0; tug = keys(t, [(0, 0), (1.10, 0), (1.25, 1), (1.42, .1), (1.60, 1), (1.80, 0), (3, 0)], 1.5)
    root = root + np.outer(h, [.018, .006, -.006]); 
    for b, m in (('B_Pelvis', ry(-.05 * h)), ('B_Spine', rx(.05 * h) @ ry(.02 * h)), ('B_Spine1', rx(.09 * h + .015 * tug) @ rz(-.05 * h)), ('B_Neck', rx(.20 * h) @ rz(.03 * h)), ('B_Head', rx(.36 * h) @ rz(.06 * h))): R[:, ix[b]] = m @ R[:, ix[b]]
    for s in 'LR': R[:, ix[f'B_{s}_Clavicle']] = R[:, ix['B_Spine1']] @ R0s[ix['B_Spine1']].T @ ST['R'][:, ix[f'B_{s}_Clavicle']]
    R = plant(R, root); C0 = bow(CARRY['elev'] + .5 * br, CARRY['yaw'], CARRY['roll']); C, at = follow_chest(R, root, C0, CARRY['at'] + np.outer(br, [0, .001, .004]), .6); R = carry(R, root, C, at + np.outer(h, [-.01, -.015, -.01]), PL)
    p = r.fk(R, root); X = r.skin(R, p, np.nonzero(PT == 'Buckle')[0]); bk = X.mean(1); f_ = 1 - g; eh = unit(np.array([-.86, .02, -.42])); mh = unit(np.array([.12, .98, .10])); LW = p[:, ix['B_L_UpperArm']] + (ST_L := ST['R'], r.fk(ST['R'], ST['root'])[:, ix['B_L_Hand']] - r.fk(ST['R'], ST['root'])[:, ix['B_L_UpperArm']])[1]; TG = bk - eh * .118 - mh * .083 + np.outer(tug, [.012, -.010, .010]); WT = LW + g[:, None] * (TG - LW) + np.outer(4 * g * (1 - g), [.10, -.10, .03])
    R = arm(R, root, 'L', WT, np.outer(f_, [.40, .9, 0]) + np.outer(g, [.85, .35, -.35])); R = elbow(R, root, 'L', WT, 26 * ss(0, .6, g)); Q = set_hand(R.copy(), 'L', eh, mh)[:, ix['B_L_Hand']]; R = hand(R, 'L', LD, 4, 3); R[:, ix['B_L_Hand']] = mix(R[:, ix['B_L_Hand']], Q, g); PINCH = np.array([[14, 20], [26, 26], [32, 30], [36, 34], [38, 36.]]); R = fingers(R, 'L', LCURL[None] + (PINCH - LCURL)[None] * np.clip(g + .15 * tug, 0, 1.15)[:, None, None]); R = twists(R); put('Fidget', R, root, t)
if W_('Death'):                                                # knocked over backwards, legs up, down on her back; the crossbow stays in the hand and comes to rest on its handle and its nose
    dn, cl = DC['death']; R, root, t = don(dn).get(cl, [(0, 0), (.16, .16), (.40, .42), (.62, .72), (.95, 1.10), (1.30, 1.55), (1.7, 2.03)]); n_ = len(t); d = root - root[0]; root = r0s + d; R = np.stack([smoothR(R[:, j_], .8) for j_ in range(len(NM))], 1); R1, rt1, w = ends(R.copy(), root.copy(), t, .22, .1, out=False); ph = smoothR(R[:, ix['B_L_Hand']], 1.5)[:, :, 2]
    solve = lambda Q: twists(arms_out(Q, rt1, t, ph, w, keys(t, [(0, 4), (.5, 16), (1.1, 4), (1.7, 2)]))); R1 = solve(R1); wf = 1 - ss(.14, .30, t); RP = plant(R1.copy(), rt1)
    for nn in ('Thigh', 'Calf', 'Foot', 'Toe0'):
        for s in 'LR': i_ = ix[f'B_{s}_{nn}']; R1[:, i_] = mix(R1[:, i_], RP[:, i_], wf if s == 'R' else np.maximum(wf, 0))
    body_ = np.nonzero(~np.char.startswith(PT, 'X.') & ~np.isin(BASE, ('Quiver', 'Arm', 'Tail')) & (PT != 'Arm.R') & (r.W[:, [ix[x] for x in ('B_Hair_L', 'B_Hair_R', 'B_Hair_M', 'B_Scarf_L', 'B_Scarf_R')]].sum(1) < .4))[0]; low = lambda R, root, sel=body_: r.skin(R, r.fk(R, root), sel)[..., 2].min(1)
    for _ in range(3): R1 = guard(R1, rt1, solve, w, it=3, sides='L'); z = low(R1, rt1); z = np.where(z < 0, z, np.where(t > .9, z, 0)); rt1[:, 2] -= gaussian_filter1d(z, 1., mode='nearest')
    R1, rt1 = lie(R1, rt1, ss(.45, 1.3, t)); R1 = solve(R1); z = low(R1, rt1); rt1[:, 2] -= gaussian_filter1d(np.where(z < 0, z, z * ss(.40, .60, t)), 1., mode='nearest'); z = np.maximum(-low(R1, rt1), 0) + .0003; rt1[:, 2] += gaussian_filter1d(maximum_filter1d(z, 5), 1., mode='nearest') * (z.max() > .0008)
    p = r.fk(R1, rt1); S_ = p[:, ix['B_R_UpperArm']]; d0 = CARRY['at'] - r.fk(R0s[None], r0s[None])[0, ix['B_R_UpperArm']]; dv = keys(t, [(0, d0), (.13, [-.22, -.25, .02]), (.27, [-.36, -.18, .10]), (.42, [-.42, -.14, .16]), (.62, [-.44, -.11, .16]), (.88, [-.455, -.11, .02]), (1.7, [-.455, -.11, 0])], 1.5); dv[0] = d0; at = S_ + dv; rest = np.clip(keys(t, [(0, 0), (.50, 0), (.90, 1), (1.7, 1)], 1.), 0, 1)
    DZ, DE = .0725, -25.3; KE = [(0, 50, 27, -13), (.13, 46, 40, -12), (.27, 40, 60, -6), (.42, 34, 72, 0), (.62, 14, 78, 0), (.88, DE, 76, 0), (1.7, DE, 76, 0)]; C = CC(t, KE, 1.2); C[0] = bow(CARRY['elev'], CARRY['yaw'], CARRY['roll'])[0]; at[:, 2] = at[:, 2] * (1 - rest) + DZ * rest; R1 = carry(R1, rt1, C, at, np.outer(1 - rest, PL) + np.outer(rest, (-.1, 1., -.06)), tight=rest); R1 = follow(R1); p = r.fk(R1, rt1); zf = r.skin(R1, p, XV)[..., 2].min(1); print('   crossbow lowest mm', (1000 * zf).round().astype(int).tolist()); wd = np.maximum(-zf, 0)
    if wd.max() > .0005: at[:, 2] += gaussian_filter1d(maximum_filter1d(wd, 5), 1., mode='nearest') + .0005; R1 = carry(R1, rt1, C, at, np.outer(1 - rest, PL) + np.outer(rest, (-.1, 1., -.06)), tight=rest)
    R1 = twists(R1); put('Death', R1, rt1, t, floor=True); m = 31; R1 = CL['Death|R']; put_ = os.environ.get('NOCLOTH'); os.environ['NOCLOTH'] = '1'; put('Dead', np.repeat(R1[-1:], m, 0), np.repeat(rt1[-1:], m, 0), np.linspace(0, 1, m)); os.environ.pop('NOCLOTH') if put_ is None else 0
