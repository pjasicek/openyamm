# the fall, run from clips.py: a recoil with the left hand up, her left foot staggers back, both knees go down on the spot, she folds over her thighs; the sword comes down flat in front of her (sprite DEa-DEf). Toes stay on the floor from first to last.
if W_('Death'):
    TK, TF, TE = .5333, 1.10, 1.3333; D_, clip = don('death'); Rd, _, t = D_.get(clip, [(0, 0), (.20, .33), (TK, .85), (TE, 1.0)]); n = len(t); R = np.repeat(R0s[None], n, 0)
    for x in T0 + ('B_Neck', 'B_Head', 'B_L_Clavicle', 'B_R_Clavicle'): j_ = ix[x]; R[:, j_] = mix(R[:, j_], smoothR(Rd[:, j_], 1.2), keys(t, [(0, 0), (.15, .45), (.4, .35), (.62, 0), (TE, 0)], 1.2))
    PIT = {'B_Pelvis': [(0, 0), (.14, -5), (.34, 6), (TK, 10), (.72, 26), (.92, 50), (TF, 60), (TE, 61)], 'B_Spine': [(0, 0), (.14, -9), (.34, 4), (TK, 16), (.72, 42), (.92, 72), (TF, 91), (TE, 92)], 'B_Spine1': [(0, 0), (.14, -14), (.34, 2), (TK, 22), (.72, 56), (.92, 88), (TF, 109), (TE, 111)], 'B_Neck': [(0, 0), (.14, -14), (.34, 12), (TK, 32), (.72, 66), (.92, 88), (TF, 111), (TE, 113)], 'B_Head': [(0, 0), (.14, -14), (.34, 18), (TK, 40), (.72, 72), (.92, 92), (TF, 110), (TE, 112)]}
    up_c = np.radians(keys(t, [(0, 0), (.55, 0), (.92, 24), (TE, 26)], 1.)); fo_c = np.radians(keys(t, [(0, 0), (.55, 0), (.92, 10), (TE, 10)], 1.))      # the shoulders go up and forward with the arms
    un_ = ss(.15, .60, t)                                      # the chest's turn to her left goes out while she sinks
    for b, ks in PIT.items():
        a = np.radians(keys(t, ks, 1.2)); own = [ix[b]] if b != 'B_Spine1' else [ix['B_Spine1']] + [ix[f'B_{s}_Clavicle'] for s in 'LR']
        for j_ in own: sg_ = 1 if '_L_' in NM[j_] else -1; Bc = rz(-sg_ * fo_c) @ ry(-sg_ * up_c) @ (rz([math.radians(4)])[0] @ BR[j_]) if 'Clavicle' in NM[j_] else np.repeat((rz([math.radians(4)])[0] @ BR[j_])[None], n, 0); R[:, j_] = rx(a) @ np.stack([mix(R[i:i + 1, j_], Bc[i], un_[i:i + 1])[0] for i in range(n)])
    HE = np.radians(keys(t, [(0, 0), (.16, 0), (.34, 30), (TK, 74), (.70, 80), (TE, 80)], 1.)); FL = {}
    for s in 'LR': v_ = Bp[ix[f'B_{s}_Foot']] - Bp[ix[f'B_{s}_Toe0']]; v_ = FOOT[s][1]['Foot'] @ BR[ix[f'B_{s}_Foot']].T @ v_; FL[s] = [np.einsum('nab,b->na', rx(HE), v_) - v_, HE]
    FL['L'][0] = FL['L'][0] + np.stack([keys(t, [(0, 0), (.12, 0), (.34, -.055), (TE, -.055)], .8), keys(t, [(0, 0), (.12, 0), (.34, .355), (TE, .355)], .8), keys(t, [(0, 0), (.12, 0), (.23, .040), (.34, 0), (TE, 0)], .6)], 1)
    hip = keys(t, [(0, [0, 0, 0]), (.14, [0, .035, -.012]), (.26, [0, .045, -.080]), (.38, [0, -.06, -.230]), (TK, [0, -.215, -.392]), (.72, [0, -.14, -.450]), (.92, [0, -.07, -.500]), (TF, [0, -.05, -.538]), (TE, [0, -.05, -.540])], 1.); H0 = r.fk(R0s[None], r0s[None])[0]; h0 = (H0[ix['B_L_Thigh']] + H0[ix['B_R_Thigh']]) / 2; z3 = np.zeros((n, 3)); q = r.fk(R, z3); root = h0 + hip - (q[:, ix['B_L_Thigh']] + q[:, ix['B_R_Thigh']]) / 2; w0 = 1 - ss(0, .06, t); root = root * (1 - w0[:, None]) + r0s * w0[:, None]
    KN = {s: np.nonzero(((BASE == 'Fur') | ((BASE == 'Body') & (np.abs(r.V[:, 2] - .47) < .09)) | ((BASE == 'Boot') & (r.V[:, 2] > .30))) & (r.V[:, 0] * k > 0) & (np.abs(r.V[:, 0]) < .21))[0] for s, k in (('L', 1), ('R', -1))}
    yaw0 = {s: FOOT[s][2] for s in 'LR'}
    def legs(R, root):
        Q = R.copy()
        for s, k in (('L', 1), ('R', -1)):
            T = FOOT[s][0] + FL[s][0]; A = r.fk(Q, root)[:, ix[f'B_{s}_Thigh']]; D = unit(T - A); g = np.interp(t, [.2, TK], [yaw0[s], .12]); h = np.stack([k * g, -ONE(n), 0 * t], 1); up_ = np.where(np.abs(D[:, 2]) > .25, -(h * D).sum(1) / np.where(np.abs(D[:, 2]) > .25, D[:, 2], -1), .6); kn_ = ss(.24, .44, t); h[:, 2] = np.clip(up_, -1.5, .6) * (1 - kn_) - .25 * kn_; Q = limb(Q, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', T, unit(h), .999)
            Q[:, ix[f'B_{s}_Foot']] = rx(HE) @ FOOT[s][1]['Foot']; Q[:, ix[f'B_{s}_Toe0']] = rx(HE * .12) @ FOOT[s][1]['Toe0']
        return Q
    for it in range(14):                                       # toes on the floor; from the landing on the knees carry her: the hips give way until both lie on it
        Q = legs(R, root); p = r.fk(Q, root)
        for s in 'LR': z = r.skin(Q, p, np.nonzero(SOLE & np.char.endswith(PT, '.' + s))[0])[..., 2].min(1); FL[s][0][:, 2] += np.where((z < .001) | (t > .36), .001 - z, 0)
        z = np.stack([r.skin(Q, p, KN[s])[..., 2].min(1) for s in 'LR']); low_ = z.min(0); dz = np.where(low_ < .001, .001 - low_, np.where(t >= TK, .001 - low_, 0)); sit = ss(TK, .75, t); m_ = .003 - z.mean(0); root[:, 1] += gaussian_filter1d(np.clip(m_ * 1.3, -.05, .05) * sit, 1., mode='nearest'); root[:, 2] += gaussian_filter1d(np.clip(dz, -.04, .04) * (1 - sit), .6, mode='nearest')
    R = legs(R, root); p = r.fk(R, root); print('   knees over the floor mm from the landing on', {s: (1e3 * r.skin(R, p, KN[s])[int(TK * 30):, :, 2].min(1)).round().astype(int).tolist() for s in 'LR'})
    # left hand: up before the face, then down beside the head
    q = r.fk(R, root); hd = q[:, ix['B_Head']]; HL0 = H0[ix['B_L_Hand']]; LT = keys(t, [(0, HL0), (.16, [.235, -.330, 1.330]), (.32, [.225, -.440, 1.250]), (TK, [.280, -.590, .760]), (.76, [.220, -.830, .260]), (.94, [.120, -.870, .065]), (TE, [.092, -.838, .042])], .9)
    R = arm(R, root, 'L', LT, keys(t, [(0, PLs_), (.16, [.7, .2, -.7]), (TK, [.8, .3, -.2]), (.9, [.92, .1, -.35]), (TE, [.85, .15, -.55])], 1.))
    def lh(Q): return twists(fingers(hand(Q, 'L', keys(t, [(0, DS['L']), (.18, [.4, -.7, .5]), (TK, [.4, -.4, .8]), (.85, [.05, -.1, 1.]), (TE, [.05, -.1, 1.])], 1.), keys(t, [(0, 4), (.2, 14), (TK, 20), (.9, 12), (TE, 6)], 1.), 0), 'L', curls(t, [(0, CU['L']), (.16, OPEN + 12), (.6, OPEN + 20), (1., OPEN + 14), (TE, OPEN + 14)], 1.)))
    R = lh(R)
    KY = [(0, K0[1], K0[0][:, 2], K0[0][:, 0]), (.16, [-.255, -.300, .990], [.78, -.55, .28], [.1, -.4, -.9]), (.32, [-.265, -.360, .840], [.86, -.50, .06], [.1, -.3, -.95]), (TK, [-.270, -.480, .500], [.90, -.43, -.05], [.1, -.5, -.85]), (.72, [-.240, -.780, .230], [.92, -.39, -.08], [-.2, -.75, -.6]), (.90, [-.155, -.895, .062], [.985, -.165, -.050], [-.165, -.985, -.1]), (TE, [-.140, -.885, .050], [.995, -.085, -.050], [-.085, -.995, 0])]
    from scipy.interpolate import PchipInterpolator
    from scipy.spatial.transform import RotationSpline
    kt = np.array([k[0] for k in KY]); kp = np.stack([PchipInterpolator(kt, [k[1][c] for k in KY])(t) for c in range(3)], 1); K = RotationSpline(kt, Ro.from_matrix(np.array([dirs(k[2], k[3]) for k in KY])))(t).as_matrix(); keep = 1 - ss(0, .10, t); hw = keys(t, [(0, .3), (.6, .5), (.85, 3.), (TE, 3.)], 1.)
    EL = np.nonzero(np.isin(BASE, ('Body', 'Glove', 'ArmRing')) & (AW['R'] > .3) & (r.V[:, 0] < 0))[0]
    def elbow_up(Q):                                           # the elbow swings up about the line from shoulder to hand until it lies on the floor
        for it in range(12):
            lo_ = r.skin(Q, r.fk(Q, root), EL)[..., 2].min(1); up_ = np.maximum(.002 - lo_, 0)
            if up_.max() < .001: break
            Q = twists(arm(Q, root, 'R', r.fk(Q, root)[:, ix['B_R_Hand']], pole_of(Q, root, 'R') + np.outer(gaussian_filter1d(up_, .8, mode='nearest') * 1.5, [0, 0, 1.])))
        return Q, lo_
    for it in range(6):                                        # hand, forearm and sword come to rest on the floor, not in it
        Q = sword(R, root, kp, K[:, :, 2], K[:, :, 0], hw, keep=keep, side=22., ylim=.25, quiet=it < 5, rounds=4); Q, lo_ = elbow_up(Q); p = r.fk(Q, root); KR, Kp = GR.in_hand(Q, p); Y = np.einsum('nab,vb->nva', KR, SW.V) + Kp[:, None]; zs = Y[..., 2].min(1); za = r.skin(Q, p, np.r_[HV['R'], FORE['R']])[..., 2].min(1); lack = np.maximum(.001 - np.minimum(zs, za), 0)
        if lack.max() < .001: break
        kp[:, 2] += gaussian_filter1d(lack, .8, mode='nearest') * 1.2
    R = Q
    b_ = bend_of(R, 'R'); print('   right wrist from .8 s on: back', b_[0][24::3].round().tolist(), 'side', b_[1][24::3].round().tolist()); print('   right elbow lowest mm', (1e3 * lo_[::4]).round().tolist()); Q = R; print('   sword lowest mm', (1e3 * zs[::4]).round().tolist(), 'right arm', (1e3 * za[::4]).round().tolist())
    for it in range(16):
        p = r.fk(R, root); YL = r.skin(R, p, np.r_[HV['L'], FORE['L']]); q_ = YL - Kp[:, None]; al = np.einsum('nva,na->nv', q_, KR[:, :, 2]); fl_ = np.where((al > .06) & (al < .95) & (np.abs(np.einsum('nva,na->nv', q_, KR[:, :, 0])) < .036) & (np.abs(KR[:, None, 2, 1]) > .8), Kp[:, None, 2] + al * KR[:, None, 2, 2] + .009, .002) * (t > .8)[:, None] + .002 * (t <= .8)[:, None]; lack = np.maximum(fl_ - YL[..., 2], 0).max(1);      # the left arm comes to lie on the blade (sprite DEf)
        dh, nh = depth(R, root, 'L', np.r_[HV['L'], FORE['L']], CORE, .006)
        if max(lack.max(), dh.max()) < .001: break
        LT = LT + gaussian_filter1d(np.outer(lack, [0, 0, 1.]) + nh * dh[:, None], .8, axis=0, mode='nearest') * 1.2; R = lh(arm(R, root, 'L', LT, pole_of(R, root, 'L')))
    print('   left arm short mm floor', round(1e3 * float(lack.max()), 1), 'body', round(1e3 * float(dh.max()), 1)); w = 1 - ss(0, .07, t)
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], w)
    root[0] = r0s; lw = low(R, root); print('   lowest mm', (1e3 * lw).round().astype(int).tolist()); hs = np.nonzero(np.isin(BASE, ('Head', 'Hair', 'Locks', 'Circlet')))[0]; print('   head over the floor at the end mm', round(1e3 * float(r.skin(R[-1:], r.fk(R[-1:], root[-1:]), hs)[..., 2].min())))
    report('Death', R, root, t)
    for k in ('R', 'p', 'KR', 'Kp'): CL['Dead|' + k] = np.repeat(CL['Death|' + k][-1:], 2, 0)
