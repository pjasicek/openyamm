# the fall, run from clips.py: struck back, arms fly out, the feet stay on the floor while the hips sink behind them, he lands on his seat, then on his back; spear and shield come down flat beside him (sprite DEa-DEf)
if W_('Death'):
    TH_, TB, TE = .6333, .8000, 1.4667; n = 45; t = np.linspace(0, TE, n); R = np.repeat(R0s[None], n, 0); K_ = lambda ks, s=1.: keys(t, ks, s); BACK_UP = .024      # the crushed cape lies under him
    PIT = {'B_Pelvis': [(0, 0), (.12, 7), (.26, 23), (.42, 48), (.56, 70), (TB, 84), (.95, 86), (TE, 86)], 'B_Spine': [(0, 0), (.12, 17), (.26, 38), (.42, 58), (.56, 74), (TB, 86), (.95, 89), (TE, 89)], 'B_Spine1': [(0, 0), (.12, 27), (.26, 49), (.42, 65), (.56, 76), (TB, 87), (.95, 91), (TE, 91)], 'B_Neck': [(0, 0), (.12, 33), (.26, 47), (.42, 56), (.56, 66), (TB, 84), (.97, 92), (TE, 90)], 'B_Head': [(0, 0), (.12, 37), (.26, 42), (.42, 48), (.56, 58), (TB, 84), (.95, 95), (1.07, 88), (TE, 89)]}
    TWI = K_([(0, 0), (.13, -24), (.36, -22), (.60, -9), (TB, -3), (TE, 0)], 1.3); TIL = np.radians(K_([(0, 0), (.13, 5), (.32, 13), (.50, 13), (.66, 5), (TB, 0), (TE, 0)], 1.2))      # he turns away from the blow and goes over his right side
    for b, ks in PIT.items():
        own = [ix[b]] + ([ix[f'B_{s}_Clavicle'] for s in 'LR'] if b == 'B_Spine1' else []); a = np.radians(K_(ks)); k_ = {'B_Pelvis': .3, 'B_Spine': .7}.get(b, 1.)
        for j_ in own: un_ = ss(.2, TB, t); R[:, j_] = ry(-TIL * (.6 if b == 'B_Pelvis' else 1.)) @ rx(-a) @ rz(np.radians(TWI * k_)) @ mix(R[:, j_], BR[j_], un_)
    R[:, ix['B_Head']] = R[:, ix['B_Head']] @ np.swapaxes(BR[ix['B_Head']][None], 1, 2) @ rz(np.radians(K_([(0, 0), (TB, 0), (1.05, 15), (TE, 17)], 1.5))) @ BR[ix['B_Head']]
    for s, k in (('L', 1), ('R', -1)): i_ = ix[f'B_{s}_Clavicle']; ax_ = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T @ np.array([0, -1., 0]); R[:, i_] = Ro.from_rotvec(ax_ * (k * np.radians(K_([(0, 0), (.2, -14), (.6, -16), (TB, -10), (TE, -9)])))[:, None]).as_matrix() @ R[:, i_]
    def headlow(R): return r.skin(R[-1:], r.fk(R[-1:], np.zeros((1, 3))), np.nonzero(r.W[:, ix['B_Head']] > .5)[0])[..., 2].min() - r.skin(R[-1:], r.fk(R[-1:], np.zeros((1, 3))), np.nonzero(SKIN & (np.maximum(ARM['L'], ARM['R']) < .3) & (r.V[:, 2] > .74) & (r.V[:, 2] < 1.42) & (np.abs(r.V[:, 0]) < .19))[0])[..., 2].min()
    nk = 0.
    for it in range(30):                                       # the back of the head comes down on the collar
        if headlow(R) < .012: break
        nk += 1.; w_ = ss(.72, 1.02, t); M = rx(-np.radians(1.) * w_)
        for x, k_ in (('B_Neck', 1.), ('B_Head', 1.)): R[:, ix[x]] = M @ R[:, ix[x]]
    print('   neck laid back by', nk, 'degrees more; head over the back mm', round(1e3 * headlow(R)))
    H0 = r.fk(R0s[None], r0s[None])[0]; h0 = (H0[ix['B_L_Thigh']] + H0[ix['B_R_Thigh']]) / 2
    hip = K_([(0, [0, 0, 0]), (.12, [-.025, .035, -.008]), (.24, [-.065, .110, -.062]), (.36, [-.090, .205, -.205]), (.47, [-.095, .300, -.395]), (.56, [-.090, .375, -.580]), (TH_, [-.085, .415, -.690]), (.72, [-.080, .440, -.708]), (TB, [-.080, .455, -.715]), (TE, [-.080, .465, -.720])], .8)
    zz = np.zeros((n, 3)); mid = lambda q: (q[:, ix['B_L_Thigh']] + q[:, ix['B_R_Thigh']]) / 2; root = h0 + hip - mid(r.fk(R, zz)); w0 = (1 - ss(0, .07, t))[:, None]; root = root * (1 - w0) + r0s * w0
    seat = np.nonzero(SKIN & (np.maximum(ARM['L'], ARM['R']) < .3) & (r.V[:, 2] > .74) & (r.V[:, 2] < 1.42) & (np.abs(r.V[:, 0]) < .19))[0]; lying = ss(TH_ - .05, TH_ + .02, t)
    X = r.skin(R, r.fk(R, root), seat)[..., 2].min(1); d_ = BACK_UP * ss(TH_, TB, t) + .004 - X; root[:, 2] += np.where(t >= TH_ - .02, d_, np.maximum(d_, 0)) * 1.; root[:, 2] = np.where(t < TH_ + .10, gaussian_filter1d(root[:, 2], .7, mode='nearest'), root[:, 2]); X = r.skin(R, r.fk(R, root), seat)[..., 2].min(1); root[:, 2] += np.maximum(.004 - X, 0)
    # feet: flat where they stood until he sits; then the heels slide out as the legs give way, toes fall up and outwards
    Q = {}; go = ss(.56, 1.02, t)
    for s, k in (('L', 1), ('R', -1)):
        end = np.array({'L': [.225, -.300, .058], 'R': [-.300, -.120, .058]}[s]); T = FOOT[s][0] * (1 - go[:, None]) + end * go[:, None]; tip = np.radians(K_({'R': [(0, 0), (.30, 0), (.46, 6), (.58, 15), (.70, 30), (.95, 54), (1.12, 62), (TE, 63)], 'L': [(0, 0), (.08, 0), (.24, 24), (.42, 44), (.60, 60), (.80, 66), (1.0, 62), (TE, 63)]}[s], 1.)); T = T if s == 'R' else K_([(0, FOOT[s][0]), (.07, FOOT[s][0]), (.18, FOOT[s][0] + [.010, -.110, .130]), (.30, FOOT[s][0] + [.015, -.270, .310]), (.44, FOOT[s][0] + [.005, -.340, .400]), (.58, FOOT[s][0] + [0, -.300, .300]), (.72, end + [0, -.060, .110]), (.84, end + [0, -.010, .004]), (.92, end + [0, 0, .022]), (1.0, end), (TE, end)], .8); out_ = np.radians(K_([(0, 0), (TH_, 0), (1.15, 20), (TE, 24)], 1.)) * k; f0_ = {x: FOOT[s][1][x] for x in ('Foot', 'Toe0')}; yaw = math.atan2(f0_['Foot'][0, 2], -f0_['Foot'][1, 2]); side = np.array([math.cos(yaw), math.sin(yaw), 0]); M = rz(out_) @ Ro.from_rotvec(np.outer(-tip, side)).as_matrix(); Q[s] = [T, M, f0_, k, yaw]
    def legs(R, root):
        R = R.copy()
        for s in 'LR':
            T, M, f0_, k, yaw = Q[s]; A = r.fk(R, root)[:, ix[f'B_{s}_Thigh']]; D = unit(T - A); g = K_([(0, FOOT[s][2] * k), (.4, FOOT[s][2] * k * 1.1), (.80, .75 * k), (1.1, (.7 if s == 'L' else 1.9) * k), (TE, (.7 if s == 'L' else 2.1) * k)], 1.); h = np.stack([g, -(1 - ss(.75, 1.05, t)) - .02, 0 * t], 1); up_ = np.where(D[:, 2] < -.30, -(h * D).sum(1) / np.minimum(D[:, 2], -.30), 0); wl = ss(.50, .75, t) if s == 'R' else ss(.10, .30, t); h[:, 2] = np.clip(up_, -1.5, 1.5) * (1 - wl) + wl * K_([(0, 1.6), (.8, 1.6), (1.1, .9), (TE, .75)], 1.); R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', T, unit(h), .999)
            for x in ('Foot', 'Toe0'): R[:, ix[f'B_{s}_{x}']] = M @ f0_[x]
        return R
    legv = {s: np.nonzero(np.isin(BASE, ('Skin', 'Legging')) & (r.W[:, kin(f'B_{s}_Thigh')].sum(1) > .5) & (r.V[:, 2] < .80))[0] for s in 'LR'}
    for it in range(8):                                        # soles, heels and calves on the floor, not in it
        Z = legs(R, root); p = r.fk(Z, root)
        for s in 'LR': z = r.skin(Z, p, legv[s])[..., 2].min(1); Q[s][0][:, 2] += np.where(z < .001, .0012 - z, np.where((t < TH_ - .10) & (s == 'R'), .001 - z, 0)) * (t > .02)
    R = legs(R, root); print('   legs lowest mm', {s: (1e3 * r.skin(R, r.fk(R, root), legv[s])[..., 2].min(1)).round().astype(int).tolist()[::3] for s in 'LR'})
    # left arm: flies up and out with the shield, comes down wide; palm up, the shield flat under the forearm
    q = r.fk(R, root); S_ = {s: q[:, ix[f'B_{s}_UpperArm']] for s in 'LR'}; La = LEN('B_L_Forearm') + LEN('B_L_Hand'); rel0 = H0[ix['B_L_Hand']] - H0[ix['B_L_UpperArm']]
    LT = S_['L'] + K_([(0, rel0), (.10, [.215, -.270, -.150]), (.20, [.205, -.300, .150]), (.32, [.215, -.170, .330]), (.44, [.260, -.030, .400]), (.58, [.380, .080, .260]), (.72, [.470, .050, .100]), (.90, [.480, .030, .0]), (TE, [.480, .030, .0])], .9); LT[:, 2] = np.where(t > .93, .085, np.maximum(LT[:, 2], .085)); LT[:, 2] = gaussian_filter1d(LT[:, 2], .8, mode='nearest'); po = K_([(0, PLs_), (.30, [.75, .30, -.6]), (.5, [.5, .4, -.75]), (.9, [0, .55, -.83]), (TE, [0, .55, -.83])], 1.); R = arm(R, root, 'L', LT, po)
    dl = K_([(0, DS['L']), (.18, [.45, -.75, .45]), (.40, [.25, -.55, .80]), (.60, [.30, .60, .40]), (.80, [.1, .55, -.75]), (.95, [0, .30, -.95]), (TE, [0, .30, -.95])], 1.); keep = 1 - ss(0, .09, t)
    def lh(Z):
        Z = hand(Z, 'L', dl, K_([(0, BK['L']), (.35, -19), (.62, -19), (.9, -10), (TE, -10)]), 0); Z = fingers(Z, 'L', curls(t, [(0, CU['L']), (.18, OPEN + 6), (.6, OPEN + 14), (1.0, CU['L'] + 4), (TE, CU['L'] + 4)], 1.))
        for j_ in kin('B_L_UpperArm'): Z[:, j_] = mix(Z[:, j_], R0s[j_], keep)
        return twists(Z)
    jb = ix['Buckler']
    def bk(R): Z = R.copy(); Z[:, jb] = Z[:, r.par[jb]] @ BR[r.par[jb]].T @ BR[jb]; return Z
    best = (-9,)
    for ph in range(-90, 91, 15):                              # elbow and hand turned together until the shield lies flat under the arm with the least roll of the wrist
        e_ = [0, math.sin(math.radians(ph)), -math.cos(math.radians(ph))]; Y = arm(R[-3:].copy(), root[-3:], 'L', LT[-3:], e_)
        for th in range(0, 360, 6):
            c_ = [0, math.cos(math.radians(th)), math.sin(math.radians(th))]; Z = twists(hand(Y.copy(), 'L', c_, -10, 0)); ro_ = float(bend_of(Z, 'L')[2][-1]); g_ = float(-bk(Z)[-1, jb][2, 2]); best = max(best, (g_ - 4e-3 * max(abs(ro_) - 60, 0), g_, ph, th, c_, ro_, e_))
    print('   shield flat at the end: share', round(best[1], 3), 'elbow', best[2], 'hand', best[3], 'roll of the wrist', round(best[5])); w_ = ss(.34, .98, t)[:, None]; dl = dl + w_ * (np.array(best[4]) - dl); po = po + w_ * (np.array(best[6]) - po); R = lh(arm(R, root, 'L', LT, po))
    # spear: thrown up at his right, laid down beside him with the point towards the feet
    kp = S_['R'] + K_([(0, KS['p'] - H0[ix['B_R_UpperArm']]), (.10, [-.300, -.190, -.330]), (.22, [-.410, -.190, .030]), (.38, [-.440, -.110, .200]), (.56, [-.480, -.060, .130]), (.74, [-.500, -.010, -.010]), (.95, [-.500, .0, .0]), (TE, [-.500, .0, .0])], .9); kz = unit(K_([(0, K0[0][:, 2]), (.12, [-.46, -.74, .48]), (.26, [-.48, -.44, .76]), (.42, [-.46, -.60, .65]), (.60, [-.38, -.86, .34]), (.78, [-.27, -.96, .03]), (.95, [-.25, -.968, .004]), (TE, [-.25, -.968, .004])], .9)); kp[:, 2] = np.where(t > .93, .030, np.maximum(kp[:, 2], .030)); kp[:, 2] = gaussian_filter1d(kp[:, 2], .7, mode='nearest')
    kpk = 1 - ss(0, .28, t)
    for it in range(7):
        Z = spear(R.copy(), root, kp, kz, [0, 0, 1.], 0., keep=kpk, side=24., wz=.12, ylim=.30, quiet=it < 6, rounds=3); p = r.fk(Z, root); j = ix['Spear']; KR, Kp = Z[:, ih] @ GR.GM, p[:, ih] + np.einsum('nab,b->na', Z[:, ih], GR.Gp); zs = (np.einsum('nab,vb->nva', KR, SPV) + Kp[:, None])[..., 2].min(1); za = r.skin(Z, p, np.r_[HV['R'], FORE['R']])[..., 2].min(1); lack = np.maximum(.001 - np.minimum(zs, za), 0) * (kpk < .9)
        if lack.max() < .001: break
        kp[:, 2] += gaussian_filter1d(lack, .8, mode='nearest') * 1.15
    R = Z; print('   spear lowest mm', (1e3 * zs[::3]).round().astype(int).tolist(), 'right arm', (1e3 * za[::3]).round().astype(int).tolist())
    for it in range(10):                                       # shield, hand and forearm on the floor and out of the body
        Z = bk(R); p = r.fk(Z, root); Y = np.einsum('nab,vb->nva', Z[:, jb], BUV) + p[:, jb][:, None]; zb = Y[..., 2].min(1); zh = r.skin(Z, p, np.r_[HV['L'], FORE['L']])[..., 2].min(1); lack = np.maximum(.001 - np.minimum(zb, zh), 0); rest = np.where(t > 1.0, np.minimum(.0015 - np.minimum(zb, zh), 0), 0); X = r.skin(Z, p); push = np.zeros((n, 3))
        for f in range(n):
            a, nn = inside(X[f], SKF, Y[f]); i_ = a.argmax()
            if a[i_] > .001: push[f] = nn[i_] * a[i_]
        m_ = max(lack.max(), np.linalg.norm(push, axis=1).max())
        if m_ < .001 and -rest.min() < .001: break
        LT = LT + gaussian_filter1d(np.outer(lack + rest, [0, 0, 1.]) + push, .8, axis=0, mode='nearest') * 1.1; R = lh(arm(R, root, 'L', LT, po))
    print('   shield lowest mm', (1e3 * zb[::3]).round().astype(int).tolist(), 'left arm', (1e3 * zh[::3]).round().astype(int).tolist(), 'shield face at the end', bk(R)[-1, jb][:, 2].round(2)); w = 1 - ss(0, .06, t)
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], w)
    root[0] = r0s; hw = ss(1.12, 1.25, t)
    report('Death', R, root, t); R = CL['Death|R']; print('   lowest mm', (1e3 * low(R, root)).round().astype(int).tolist()); hs = np.nonzero(HB['L'] * 0 + r.W[:, ix['B_Head']] > .5)[0]; print('   head over the floor at the end mm', round(1e3 * float(r.skin(R[-1:], r.fk(R[-1:], root[-1:]), hs)[..., 2].min()))); tell('Death', R, root)
    for k in ('R', 'p', 'KR', 'Kp'): CL['Dead|' + k] = np.repeat(CL['Death|' + k][-1:], 2, 0)
