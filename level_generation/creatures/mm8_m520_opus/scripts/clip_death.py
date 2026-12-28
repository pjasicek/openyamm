# the fall, run from clips.py (sprite DEa-DEd, DIe): struck in the chest he bends back, the feet stay on the floor while the hips sink behind them; seat, back and head land one after the other, both legs are thrown up and drop, the right one with its knee up; the right forearm stands up, then falls
if W_('Death'):
    TS, TB_, TE = .60, .74, 1.8; n = 55; t = np.linspace(0, TE, n); K_ = lambda ks, s=1.: keys(t, ks, s); UP = .016
    PIT = {'B_Pelvis': [(0, 0), (.12, -7), (.26, -22), (.42, -46), (.56, -70), (TB_, -88), (.92, -92), (1.2, -88), (TE, -88)], 'B_Spine': [(0, 0), (.12, -18), (.26, -38), (.42, -58), (.56, -74), (TB_, -87), (.92, -90), (TE, -90)], 'B_Spine1': [(0, 0), (.12, -29), (.26, -50), (.42, -66), (.56, -77), (TB_, -89), (.92, -93), (TE, -93)], 'B_Neck': [(0, 0), (.12, -34), (.26, -46), (.42, -54), (.56, -64), (TB_, -80), (.86, -92), (TE, -90)], 'B_Head': [(0, 0), (.12, -40), (.26, -44), (.42, -48), (.56, -56), (TB_, -76), (.86, -96), (1.0, -88), (TE, -88)]}
    TW = {b: [(0, 0), (.14, -16 * k), (.36, -14 * k), (.60, -5 * k), (.8, 0), (TE, 0)] for b, k in (('B_Pelvis', .3), ('B_Spine', .7), ('B_Spine1', 1.), ('B_Neck', 1.), ('B_Head', 1.))}
    R = np.repeat(R0s[None], n, 0); un_ = ss(.15, TB_, t)
    for b, ks in PIT.items():
        a, y = np.radians(K_(ks)), np.radians(K_(TW[b], 1.2))
        for j_ in [ix[b]] + ([ix[f'B_{s}_Clavicle'] for s in 'LR'] if b == 'B_Spine1' else []): R[:, j_] = rx(a) @ rz(y) @ mix(R[:, j_], BR[j_], un_)
    R[:, ix['B_Head']] = rz(np.radians(K_([(0, 0), (TB_, 0), (1.0, -10), (TE, -14)], 1.5))) @ R[:, ix['B_Head']]      # the head rolls to one side
    seat = np.nonzero(SKIN & (np.maximum(ARM['L'], ARM['R']) < .3) & (r.V[:, 2] > .84) & (r.V[:, 2] < 1.44) & (np.abs(r.V[:, 0]) < .22) & (_j('B_L_Thigh', 'B_R_Thigh') < .4))[0]; hs = np.nonzero((r.W[:, ix['B_Head']] > .5) & np.isin(BASE, ('Skin',)))[0]
    def over(R, a, b): q = r.fk(R[-1:], np.zeros((1, 3))); return r.skin(R[-1:], q, a)[..., 2].min() - r.skin(R[-1:], q, b)[..., 2].min()
    nk = 0.
    for it in range(40):                                       # neck and head turned back or up until the skull lies on its hair on the floor
        g_ = over(R, hs, seat) - .026
        if abs(g_) < .004: break
        q_ = float(np.clip(g_ / .006, -2, 2)); nk += q_; w_ = ss(.66, .90, t); M = rx(-np.radians(q_) * w_); R[:, ix['B_Neck']] = M @ R[:, ix['B_Neck']]; R[:, ix['B_Head']] = M @ R[:, ix['B_Head']]
    print('   neck laid back by', round(nk, 1), 'degrees more; skull over the back mm', round(1e3 * float(over(R, hs, seat))))
    mid = lambda q: (q[:, ix['B_L_Thigh']] + q[:, ix['B_R_Thigh']]) / 2; h0 = mid(H0[None])[0]
    hip = K_([(0, [0, 0, 0]), (.10, [0, .045, -.010]), (.22, [-.010, .130, -.075]), (.34, [-.015, .230, -.215]), (.45, [-.015, .320, -.400]), (.54, [-.010, .385, -.570]), (TS, [-.005, .420, -.665]), (.70, [0, .445, -.690]), (TB_, [0, .450, -.690]), (TE, [0, .455, -.690])], .8); zz = np.zeros((n, 3)); root = h0 + hip - mid(r.fk(R, zz)); w0 = (1 - ss(0, .07, t))[:, None]; root = root * (1 - w0) + r0s * w0
    X = r.skin(R, r.fk(R, root), seat)[..., 2].min(1); d_ = UP * ss(TS, TB_, t) + .003 - X; root[:, 2] += np.where(t >= TS - .02, d_, np.maximum(d_, 0)); root[:, 2] = np.where(t < TS + .10, gaussian_filter1d(root[:, 2], .7, mode='nearest'), root[:, 2]) + .014 * np.exp(-((t - .90) / .055) ** 2); X = r.skin(R, r.fk(R, root), seat)[..., 2].min(1); root[:, 2] += np.maximum(.003 - X, 0)
    HP = mid(r.fk(R, root)); A0 = {s: FOOT[s][0] for s in 'LR'}; HE = HP[-1] * [1, 1, 0]
    AN = {'R': [(0, A0['R']), (.44, A0['R']), (.56, A0['R'] + [0, -.050, .085]), (.72, HE + [-.150, -.640, .430]), (.88, HE + [-.150, -.560, .650]), (1.00, HE + [-.155, -.570, .600]), (1.16, HE + [-.160, -.540, .300]), (1.28, HE + [-.165, -.500, .103]), (1.36, HE + [-.165, -.500, .110]), (1.44, HE + [-.165, -.500, .092]), (TE, HE + [-.165, -.500, .092])],
          'L': [(0, A0['L']), (.30, A0['L']), (.42, A0['L'] + [0, -.060, .120]), (.58, A0['L'] + [-.02, -.130, .380]), (.74, HE + [.150, -.690, .520]), (.88, HE + [.160, -.690, .560]), (1.02, HE + [.170, -.730, .430]), (1.18, HE + [.185, -.765, .150]), (1.26, HE + [.190, -.775, .080]), (1.34, HE + [.190, -.775, .100]), (1.42, HE + [.190, -.775, .078]), (TE, HE + [.190, -.775, .078])]}
    TIP = {'R': [(0, 0), (.42, 0), (.56, 22), (.74, 62), (.90, 72), (1.05, 48), (1.20, 12), (1.28, 0), (TE, 0)], 'L': [(0, 0), (.28, 0), (.44, 24), (.62, 50), (.80, 70), (1.0, 72), (1.2, 70), (1.4, 74), (TE, 74)]}; OUTW = {'R': [(0, 0), (.6, 0), (1.25, -4), (TE, -4)], 'L': [(0, 0), (.6, 0), (1.2, 14), (1.5, 24), (TE, 24)]}
    Q = {s: K_(AN[s], .9) for s in 'LR'}; Q['R'][t < .43] = A0['R']; Q['L'][t < .29] = A0['L']; FM = {}
    for s in 'LR': f0 = FOOT[s][1]; yaw = math.atan2(f0['Foot'][0, 2], -f0['Foot'][1, 2]); FM[s] = rz(np.radians(K_(OUTW[s]))) @ Ro.from_rotvec(np.outer(-np.radians(K_(TIP[s])), [math.cos(yaw), math.sin(yaw), 0])).as_matrix()
    def legs(R, root):
        R = R.copy()
        for s, k in (('L', 1), ('R', -1)):
            T_ = Q[s]; D = unit(T_ - r.fk(R, root)[:, ix[f'B_{s}_Thigh']]); h0_ = np.array([k * FOOT[s][2], -1., 0]); h = np.repeat(h0_[None], n, 0); h[:, 2] = np.clip(-(h * D).sum(1) / np.minimum(D[:, 2], -.25), -2, 2); w_ = ss(.30, .62, t)[:, None]; h = unit(h) * (1 - w_) + unit(np.array([k * (.10 if s == 'R' else .45), -.25, 1.])) * w_; R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', T_, unit(h), .999)
            for x in ('Foot', 'Toe0'): R[:, ix[f'B_{s}_{x}']] = FM[s] @ FOOT[s][1][x]
        return R
    legv = {s: np.nonzero(np.isin(BASE, ('Skin', 'Boot', 'BootCuff', 'Strap', 'Sole')) & (r.W[:, kin(f'B_{s}_Thigh')].sum(1) > .5) & (r.V[:, 2] < .70))[0] for s in 'LR'}; lying = t > 1.40
    for it in range(12):                                       # soles, heels and calves on the floor, not in it
        Z = legs(R, root); p = r.fk(Z, root); w = 0
        for s in 'LR': z = r.skin(Z, p, legv[s])[..., 2].min(1); up = np.where(z < .001, .0012 - z, np.where(lying, .0012 - z, 0)); Q[s][:, 2] += up * 1.; w = max(w, np.abs(up).max())
        if w < .001: break
    R = legs(R, root); print('   legs lowest mm', {s: (1e3 * r.skin(R, r.fk(R, root), legv[s])[..., 2].min(1)).round().astype(int).tolist()[::3] for s in 'LR'})
    q = r.fk(R, root); S_ = {s: q[:, ix[f'B_{s}_UpperArm']] for s in 'LR'}; keep = 1 - ss(0, .09, t); B0_ = {s: O0_ for s, O0_ in ((s, H0[ix[f'B_{s}_Hand']] - H0[ix[f'B_{s}_UpperArm']]) for s in 'LR')}
    HT = {'R': [(0, B0_['R']), (.10, B0_['R'] + [-.06, -.14, .16]), (.22, [-.28, -.36, -.02]), (.38, [-.24, -.34, .20]), (.56, [-.20, -.26, .32]), (TB_, [-.17, -.20, .40]), (.92, [-.17, -.15, .42]), (1.05, [-.18, -.20, .37]), (1.20, [-.24, -.33, .16]), (1.32, [-.27, -.38, -.06]), (TE, [-.27, -.38, -.08])], 'L': [(0, B0_['L']), (.10, B0_['L'] + [.08, -.12, .18]), (.22, [.36, -.26, .06]), (.38, [.42, -.10, .22]), (.56, [.45, .02, .18]), (TB_, [.455, .04, .02]), (.90, [.46, .05, -.06]), (TE, [.46, .05, -.08])]}
    PLD = {'R': [(0, PO['R']), (.25, [-.6, .6, -.5]), (.6, [-.35, .5, -.8]), (1.0, [-.25, .3, -.9]), (1.3, [-.75, .1, -.6]), (TE, [-.75, .1, -.6])], 'L': [(0, PO['L']), (.25, [.4, .8, -.4]), (.6, [.1, .7, -.7]), (.9, [.0, .8, -.6]), (TE, [.0, .8, -.6])]}; DOR = {'R': [(0, DS['R']), (.25, [-.5, .75, .4]), (.6, [-.5, .85, .1]), (1.0, [-.6, .75, .2]), (1.3, [-.55, .1, .85]), (TE, [-.55, .1, .85])], 'L': [(0, DS['L']), (.22, [.35, .85, .3]), (.45, [.1, .95, .1]), (.8, [.0, .55, -.85]), (TE, [.0, .45, -.9])]}
    T_ = {s: S_[s] + K_(HT[s], .9) for s in 'LR'}; armv = {s: np.r_[HV[s], FORE[s], np.nonzero(np.isin(BASE, ('WrapCord',)) & (AW[s] > .5))[0]] for s in 'LR'}; down = {'R': 1.36, 'L': .92}
    def arms(R):
        for s in 'LR':
            R = arm(R, root, s, T_[s], K_(PLD[s])); R = fingers(hand(R, s, unit(K_(DOR[s], 1.2)), K_([(0, BK[s]), (.2, 18), (.6, 8), (1., 0), (TE, 0)]), 0), s, curls(t, [(0, LOOSE), (.16, LOOSE * .2), (.6, LOOSE * .8), (1.0, LOOSE + 8), (TE, LOOSE + 8)], 1.))
            for j_ in kin(f'B_{s}_UpperArm'): R[:, j_] = mix(R[:, j_], R0s[j_], keep)
        return twists(R)
    for it in range(14):                                       # hands and forearms on the floor and beside the body
        R = arms(R); p = r.fk(R, root); w = 0
        for s in 'LR':
            z = r.skin(R, p, armv[s])[..., 2].min(1); dz = np.where(z < .001, .0015 - z, np.where(t > down[s], .0015 - z, 0)); a, nn = depth(R, root, s, HV[s], CORE, .008); a2, n2 = depth(R, root, s, FORE[s], CORE, .004); free = (keep < .5)[:, None]; T_[s] = T_[s] + gaussian_filter1d(np.outer(dz, [0, 0, 1.]) + (nn * a[:, None] + n2 * a2[:, None]) * free, .7, axis=0, mode='nearest') * 1.05; w = max(w, np.abs(dz).max(), (a[:, None] * free).max(), (a2[:, None] * free).max())
        if w < .0015: break
    print('   arms short of clear or of the floor mm', round(1e3 * w, 1), 'after', it + 1, 'rounds'); root[0] = r0s
    for j_ in range(len(NM)): R[0, j_] = R0s[j_]
    report('Death', R, root, t); R = CL['Death|R']; print('   lowest mm', (1e3 * low(R, root)).round().astype(int).tolist()[::2]); hq = hs; print('   skull over the floor at the end mm', round(1e3 * float(r.skin(R[-1:], r.fk(R[-1:], root[-1:]), hs)[..., 2].min())))
    for k in ('R', 'p'): CL['Dead|' + k] = np.repeat(CL['Death|' + k][-1:], 2, 0)
    CL['Dead|s'] = np.array([0, 1 / 30]); CL['Dead|vis'] = np.zeros(2)
