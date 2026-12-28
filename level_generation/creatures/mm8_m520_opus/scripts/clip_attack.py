# the attack, run from clips.py: down on the right knee, both hands to the ground, tears the rock out, rises with it before the belly, swings it up and behind the head with the body bent back, hurls it with both arms (sprite ATa-ATh). Release at TR.
TR, TE = .9667, 1.6
def palm_of(s):
    """a point on his palm in the hand's own axes, with the fingers laid flat"""
    h = ix[f'B_{s}_Hand']; c = Bp[h] * .30 + Bp[ix[f'B_{s}_Finger31']] * .70; z = BR[h][:, 2]; d = Tree(r.V, F[(BASE[F[:, 0]] == 'Skin') & (HB[s][F].min(1) > .5)]).ray([c], z, .2)[0][0]; return BR[h].T @ (c + z * d - Bp[h]), d
PALM = {s: palm_of(s) for s in 'LR'}; ROCK = None
if (P / 'work/boulder.npz').exists():
    from geo import Mesh, tri
    _q = Mesh.load(P / 'work/boulder.npz').p['Boulder']; ROCK = (_q[0], tri(_q[1])); RT = Tree(*ROCK)
    def _sg(p):                                                # inside or out by counting faces: the broken rock has too many sharp edges for the nearest normal
        p = np.asarray(p, float); d = RT.near(p, 9.)[0]; o = np.where(d < .06, d, d); m_ = d < .20; ins = np.zeros(len(p), bool); ins[m_] = RT.inside(p[m_]); return np.where(ins, -d, d)
    RT.signed = _sg
PSI0 = -35.; GRIP = {}
for s, k in (('L', 1), ('R', -1)):                             # where the palms lie on the rock, and its face there
    o_ = np.array([k * .6, .085, -.050]); t_, i_, *_ = RT.ray([o_], (-k, 0, 0), 1.); g_ = [o_ + np.array([-k, 0, 0]) * t_[0]]; nn = [RT.fn[i_[0]]]
    for dy, dz in ((-.04, 0), (-.08, .02), (-.08, -.04), (-.12, .0), (-.12, -.05), (-.15, -.02), (-.05, .03), (-.05, -.04), (.03, 0)): t2, i2, *_ = RT.ray([o_ + [0, dy, dz]], (-k, 0, 0), 1.); nn.append(RT.fn[i2[0]])
    GRIP[s] = (g_[0], unit(np.mean(nn, 0)))
def frame_of(e, m): e = unit(e); m = unit(m - e * (e @ m)); return np.stack([-e, np.cross(m, -e), m], -1)
EG = np.array([0, -math.cos(math.radians(PSI0)), math.sin(math.radians(PSI0))]); HG = {s: frame_of(EG, -GRIP[s][1]) for s in 'LR'}      # the hands in the rock's axes
GF = {}
def lay(s):
    """palm on the stone, then every finger closed until it touches"""
    hj = ix[f'B_{s}_Hand']; own = {k: HV[s][r.W[HV[s]][:, [ix[f'B_{s}_Finger{k + 1}{j}'] for j in ((1, 2) if k == 0 else (1, 2, 3))]].sum(1) > .6] for k in range(5)}; pal = np.setdiff1d(HV[s], np.concatenate(list(own.values())))
    def pts(cu, sel): n_ = len(cu); Q = np.repeat(R0s[None], n_, 0); Q[:, hj] = HG[s]; Q = fingers(Q, s, cu); p = r.fk(Q, np.repeat(r0s[None], n_, 0)); return r.skin(Q, p, sel) - p[:, hj][:, None] + (GRIP[s][0] - HG[s] @ PALM[s][0])
    sg = RT.signed(pts(FLAT[None], pal)[0]); out = max(0., -float(sg.min()) + .001); GRIP[s] = (GRIP[s][0] + GRIP[s][1] * out, GRIP[s][1]); cu = FLAT.copy(); rep = []
    for k in (0, 2, 1, 3, 4):
        g = [(a, b) for a in np.arange(*((-76, 33, 4.) if k == 0 else (-28, 33, 4.))) for b in np.arange(*((-40, 31, 5.) if k == 0 else (-16, 45, 5.)))]; C_ = np.repeat(cu[None], len(g), 0); C_[:, k] = g; X = pts(C_, own[k]); sd = RT.signed(X.reshape(-1, 3)).reshape(len(g), -1); lo_ = sd.min(1); near = np.sort(sd, 1)[:, : max(6, sd.shape[1] // 2)].mean(1); c = 60 * np.maximum(-.0008 - lo_, 0) + near + 2.5e-5 * np.abs(np.array(g)[:, 1] - 8) + (8e-5 * np.abs(np.array(g) - cu[2 if k in (1, 3) else 3]).sum(1) if k in (1, 3, 4) else 0) + 1e-5 * np.abs(np.array(g)[:, 0]); i = c.argmin(); cu[k] = g[i]; rep.append(((int(g[i][0]), int(g[i][1])), round(1e3 * float(lo_[i]), 1), round(1e3 * float(near[i]), 1)))
    GF[s] = cu; print('   hand', s, 'on the stone: palm moved out mm', round(1e3 * out, 1), 'fingers (curl), deepest, inner side off it mm', rep)
print('   palms on the rock', {s: (GRIP[s][0].round(3).tolist(), GRIP[s][1].round(2).tolist()) for s in 'LR'}, 'palm depth mm', {s: round(1e3 * PALM[s][1], 1) for s in 'LR'})
if ROCK is not None: lay('L'); lay('R')
if W_('Attack'):
    n = 49; t = np.arange(n) / 30; WT = lambda x: np.interp(x, [0, .07, .20, .28, .40, .50, .62, TE], [0, .095, .250, .318, .425, .508, .62, TE]); K_ = lambda ks, sm=.9: keys(t, [(float(WT(k[0])), k[1]) for k in ks], sm); R = np.repeat(R0s[None], n, 0)
    BEND = {'B_Pelvis': [(0, 0), (.07, 20), (.20, 46), (.28, 42), (.40, 12), (.50, 0), (.62, -7), (.69, -3), (.79, 15), (.9, 30), (1., 39), (1.10, 39), (1.25, 24), (1.42, 5), (1.54, 0), (TE, 0)],
            'B_Spine': [(0, 0), (.07, 32), (.20, 66), (.28, 61), (.40, 17), (.50, -4), (.62, -20), (.71, -25), (.79, -7), (.9, 23), (1., 47), (1.09, 60), (1.25, 38), (1.42, 9), (1.54, 0), (TE, 0)],
            'B_Spine1': [(0, 0), (.07, 38), (.20, 80), (.28, 75), (.40, 20), (.50, -8), (.62, -32), (.72, -42), (.80, -25), (.9, 12), (1., 47), (1.11, 74), (1.25, 48), (1.42, 11), (1.54, 0), (TE, 0)],
            'B_Neck': [(0, 0), (.07, 30), (.20, 62), (.28, 58), (.40, 12), (.50, -8), (.63, -30), (.73, -38), (.80, -28), (.9, 0), (1., 32), (1.11, 63), (1.25, 40), (1.42, 8), (1.54, 0), (TE, 0)],
            'B_Head': [(0, 0), (.07, 24), (.20, 46), (.28, 40), (.40, 8), (.50, -5), (.63, -20), (.73, -24), (.80, -16), (.9, -4), (1., 18), (1.10, 34), (1.25, 22), (1.42, 5), (1.54, 0), (TE, 0)]}
    square = 1 - K_([(0, 0), (.15, 1), (1.2, 1), (1.5, 0), (TE, 0)], 1.2)      # hips and chest square to the victim while he has the rock
    TURN = K_([(0, 0), (.12, -5), (.22, -7), (.31, -9), (.42, -6), (.54, 2), (.65, -9), (.74, -14), (.84, -9), (.92, -2), (.9667, 1), (1.04, 9), (1.13, 14), (1.27, 9), (1.45, 1), (TE, 0)], 1.); LEAN = K_([(0, 0), (.12, -4), (.24, -6), (.33, -6), (.43, -5), (.52, 0), (.64, 5), (.74, 6), (.85, 3), (.94, 0), (1.06, 3), (1.16, 5), (1.3, 2), (1.46, 0), (TE, 0)], 1.)
    for b, ks in BEND.items():
        a = np.radians(K_(ks, 1.)); yw = {'B_Pelvis': 5, 'B_Spine': 9, 'B_Spine1': 12, 'B_Neck': 13.5, 'B_Head': 13.5}[b]
        kb = {'B_Pelvis': .35, 'B_Spine': .65, 'B_Spine1': 1., 'B_Neck': .85, 'B_Head': .65}[b]      # one shoulder leads: he turns away with the rock and comes round with it, square on the victim at the release
        for j_ in [ix[b]] + ([ix[f'B_{s}_Clavicle'] for s in 'LR'] if b == 'B_Spine1' else []): R[:, j_] = rz(np.radians(TURN * kb)) @ ry(np.radians(LEAN * kb)) @ rx(a) @ rz(-np.radians(yw * .8) * (1 - square) * (0 if b == 'B_Head' else 1)) @ R[:, j_]
    C1 = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; up_, fo_ = K_([(0, 0), (.20, 0), (.45, 0), (.60, 22), (.72, 26), (.86, 24), (.97, 12), (1.1, 0), (TE, 0)]), K_([(0, 0), (.20, 16), (.30, 12), (.45, 4), (.60, 0), (.72, -8), (.86, 0), (.97, 16), (1.08, 20), (1.3, 8), (1.5, 0), (TE, 0)])
    for s, k in (('L', 1), ('R', -1)): i_ = ix[f'B_{s}_Clavicle']; Q_ = C1 @ rz(-k * np.radians(fo_)) @ ry(-k * np.radians(up_)) @ C1.transpose(0, 2, 1); R[:, i_] = Q_ @ R[:, i_]
    rA = r0s + K_([(0, [0, 0, 0]), (.07, [-.010, -.040, -.110]), (.20, [-.045, -.170, -.300]), (.28, [-.050, -.165, -.285]), (.40, [-.045, -.085, -.090]), (.50, [-.030, -.045, -.035]), (.62, [-.022, -.050, -.040]), (.72, [.005, -.120, -.060]), (.82, [.042, -.185, -.070]), (.92, [.060, -.220, -.085]), (1.02, [.064, -.230, -.115]), (1.14, [.055, -.215, -.120]), (1.28, [.015, -.130, -.075]), (1.44, [0, -.020, -.018]), (1.54, [0, 0, 0]), (TE, [0, 0, 0])], .9); rA[0] = rA[-1] = r0s
    # feet: the left one steps forward as he goes down and back at the end; the right one stays on its toes and lifts the heel
    stp = K_([(0, [0, 0, 0]), (.04, [0, -.015, .015]), (.10, [.0, -.095, .050]), (.17, [-.030, -.150, .004]), (.20, [-.030, -.154, 0]), (1.26, [-.030, -.154, 0]), (1.32, [-.026, -.138, .020]), (1.41, [0, -.070, .045]), (1.50, [0, -.006, .006]), (1.54, [0, 0, 0]), (TE, [0, 0, 0])], .6); on = (t >= WT(.19)) & (t <= 1.27) | (t >= 1.53) | (t == 0); stp[(t >= WT(.19)) & (t <= 1.27)] = [-.030, -.154, 0]; stp[(t >= 1.53) | (t == 0)] = 0
    heel = np.radians(K_([(0, 0), (.07, 22), (.20, 66), (.28, 62), (.40, 18), (.48, 2), (.55, 0), (.70, 0), (.80, 14), (.92, 36), (1.02, 46), (1.14, 42), (1.28, 18), (1.40, 0), (TE, 0)], .8))
    KIN = K_([(0, 0), (.08, .02), (.17, .34), (.42, .34), (.56, 0), (TE, 0)])      # the left knee goes a little inward while the arms are beside it
    def legs(R, root):
        R = R.copy()
        for s in 'LR':
            f0 = FOOT[s][1]; q = 1 if s == 'L' else -1; a0 = FOOT[s][0]
            if s == 'L': A = a0 + stp; Mf = np.repeat(np.eye(3)[None], n, 0)
            else: ax = f0['Foot'] @ BR[ix['B_R_Foot']].T @ np.array([1., 0, 0]); ax[2] = 0; Mf = Ro.from_rotvec(np.outer(heel, unit(ax))).as_matrix(); to = a0 + f0['Foot'] @ loc[ix['B_R_Toe0']]; A = to + np.einsum('nab,b->na', Mf, a0 - to)
            D = unit(A - r.fk(R, root)[:, ix[f'B_{s}_Thigh']]); h = np.repeat(unit(np.array([q * FOOT[s][2], -1., 0]))[None], n, 0); h = unit(h + np.outer(KIN if s == 'L' else 0 * t, [-1., 0, 0])); h[:, 2] = np.clip(-(h * D).sum(1) / np.minimum(D[:, 2], -.15), -3, 3); R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', A, unit(h), .999); R[:, ix[f'B_{s}_Foot']] = Mf @ f0['Foot']; R[:, ix[f'B_{s}_Toe0']] = f0['Toe0']
        return R
    shank = np.nonzero(np.isin(BASE, ('Skin', 'Boot', 'BootCuff', 'Strap')) & (_j('B_R_Thigh', 'B_R_Calf') > .5) & (r.V[:, 2] < .60))[0]
    kn_ = K_([(0, 0), (.09, .0), (.19, 1), (.28, 1), (.40, 0), (TE, 0)], .6)
    for it in range(12):                                       # the knee comes down on the floor, not into it
        R = legs(R, rA); kz = r.skin(R, r.fk(R, rA), shank)[..., 2].min(1); lack = np.maximum(.004 - kz, 0) - np.maximum(kz - .006, 0) * kn_ * .75; rA[:, 1] += np.minimum(lack, 0) * .30
        if np.abs(lack).max() < .002: break
        rA[:, 2] += gaussian_filter1d(lack, 1., mode='nearest') * 1.1
    print('   right knee and boot over the floor mm', (1e3 * kz).round().astype(int).tolist()[:16], 'soles L', (1e3 * low(R, rA, SOLES['L'])).round().astype(int).tolist()[::4], 'R', (1e3 * low(R, rA, SOLES['R'])).round().astype(int).tolist()[::4])
    p = r.fk(R, rA); S_ = {s: p[:, ix[f'B_{s}_UpperArm']] for s in 'LR'}; Sm = (S_['L'] + S_['R']) / 2; fB = 8
    # the rock: from the ground (world) to the belly, over the head, behind it, and out (from the shoulders)
    off = K_([(0, [0, -.30, -.50]), (.30, [0, -.30, -.50]), (.40, [0, -.405, -.42]), (.48, [0, -.44, -.18]), (.55, [0, -.47, .20]), (.595, [0, -.34, .505]), (.638, [0, -.03, .615]), (.68, [0, .22, .52]), (.735, [0, .37, .34]), (.775, [0, .325, .41]), (.82, [0, .13, .585]), (.865, [0, -.09, .62]), (.915, [0, -.26, .56]), (.9667, [0, -.41, .46]), (1.02, [0, -.54, .24]), (1.08, [0, -.53, -.06]), (1.18, [0, -.36, -.37]), (TE, [0, -.3, -.5])], .75); off[:, 2] += .006 * ss(.50, .58, t) * ss(.90, .80, t); off[:, 1] -= .016 * ss(.50, .56, t) * ss(.64, .60, t); pb = Sm + off; pb[:, 0] = K_([(0, -.03), (.30, -.030), (.40, -.032), (.50, -.030), (.60, .0), (.70, .045), (.75, .048), (.81, .022), (.85, .005), (.88, 0), (.93, 0), (.9667, 0), (TE, .0)])
    gr = np.array([-.030, Sm[fB, 1] - .170, .184]); w_g = 1 - ss(.275, .39, t); pb = pb * (1 - w_g[:, None]) + gr * w_g[:, None]; has = None
    POL = {s: K_([(0, PO[s]), (.10, .5 * np.array(PO[s]) + .5 * np.array([q * .95, .42, .1])), (.22, [q * .95, .20, .1]), (.33, [q * .95, .22, .1]), (.41, [0.96, 0.94, -0.25] if s == 'L' else [-1.1, 0.77, -0.95]), (.50, [0.72, 0.25, -0.54] if s == 'L' else [-0.87, 0.3, -0.79]), (.58, [1.02, -0.07, -1.03] if s == 'L' else [-0.85, -0.15, -0.47]), (.65, [0.79, -0.47, -0.16] if s == 'L' else [-1.04, -0.36, -0.7]), (.73, [0.66, -0.86, -0.08] if s == 'L' else [-0.71, -0.54, 0.39]), (.80, [0.54, -0.36, 0.3] if s == 'L' else [-0.35, -0.51, 0.15]), (.88, [q * .75, -.60, -.2]), (.95, [q * .85, -.1, -.5]), (1.05, [q * .8, .45, -.35]), (1.2, [q * .7, .7, 0]), (1.5, PO[s]), (TE, PO[s])], 1.) for s, q in (('L', 1), ('R', -1))}
    # from .41 to .80 s each arm has elbow targets of its own: the arms swing up over the shoulders instead of turning in them (spin.py)
    psi = K_([(0, -60), (.20, -75), (.40, -30), (.50, 15), (.60, 75), (.70, 150), (.77, 175), (.85, 120), (.95, 40), (1.05, -10), (1.2, -45), (TE, -60)])
    ROLL = K_([(0, 0), (.24, 0), (.31, -5), (.39, -13), (.48, -7), (.58, 4), (.68, 10), (.76, 9), (.85, 4), (.93, 0), (.9667, 0), (TE, 0)], 1.); YAW = K_([(0, 0), (.24, 0), (.32, -6), (.42, -5), (.54, 1), (.65, -5), (.75, -7), (.85, -5), (.93, -1), (.9667, 0), (TE, 0)], 1.)      # torn out askew, one hand first; level and straight again when it leaves
    def on_rock(psi):
        RB = rz(np.radians(YAW)) @ ry(np.radians(ROLL)) @ rx(-np.radians(psi - PSI0)); H = {}
        for s in 'LR': Rh = RB @ HG[s]; H[s] = (pb + np.einsum('nab,b->na', RB, GRIP[s][0]) - np.einsum('nab,b->na', Rh, PALM[s][0] + np.array([0, 0, -.001])), Rh)
        return RB, H
    for it in range(14):                                       # the rock turns with the forearms: the wrists stay straight
        RB, H = on_rock(psi); Q = R.copy(); ps = []
        for s in 'LR': Q = arm(Q, rA, s, H[s][0], POL[s]); e_ = -Q[:, ix[f'B_{s}_Forearm']][:, :, 0]; ps.append(np.degrees(np.unwrap(np.arctan2(e_[:, 2], -e_[:, 1]))))
        a_ = np.stack(ps); a_ = a_ - 360 * np.round((a_ - psi) / 360); want = a_.mean(0) + K_([(0, 0), (.25, 6), (.45, 14), (.60, 24), (.75, 26), (.86, 12), (.95, -12), (1.05, 0), (TE, 0)]); new = gaussian_filter1d(psi * .45 + want * .55, .8, mode='nearest'); psi = new
    # free hands: before the rock is there they go down open, afterwards they fly on, sink and swing back
    keep = np.maximum(1 - ss(0, .20, t), ss(1.24, 1.54, t)); T1 = {}; free = ss(TR + .005, TR + .10, t); q0 = r.fk(R0s[None], r0s[None])[0]; q1 = r.fk(R, rA)
    for s, q in (('L', 1), ('R', -1)):
        rel = q0[ix[f'B_{s}_Hand']] - q0[ix[f'B_{s}_UpperArm']]; follow = S_[s] + K_([(0, [q * .06, -.46, .28]), (.9667, [q * .04, -.38, .38]), (1.01, [q * .02, -.48, .28]), (1.05, [q * .00, -.54, .14]), (1.11, [-q * .01, -.53, -.09]), (1.19, [q * .01, -.36, -.35]), (1.27, [q * .09, -.17, -.455]), (1.38, [q * .20, -.10, -.455]), (TE, rel)], .8); follow = follow + np.outer(np.exp(-((t - 1.16) / .10) ** 2), [.055, .035, .070] if s == 'L' else [.035, -.030, -.045]); X = H[s][0] * (1 - free[:, None]) + follow * free[:, None]; sd = S_[s] + rel; X = X + np.outer(np.interp(t, [0, .10, .2667, .2999, TE], [0, .05, .05, 0, 0]), [q, 0, 0]) + (np.outer(ss(.03, .12, t) * (1 - ss(.15, .24, t)), [.09, -.05, .02]) if s == 'L' else 0); T1[s] = X * (1 - keep[:, None]) + sd * keep[:, None]; d_ = T1[s] - S_[s]; l_ = np.linalg.norm(d_, axis=1); la = np.linalg.norm(q0[ix[f'B_{s}_Forearm']] - q0[ix[f'B_{s}_UpperArm']]) + np.linalg.norm(q0[ix[f'B_{s}_Hand']] - q0[ix[f'B_{s}_Forearm']]); lc = np.minimum(l_, np.linalg.norm(rel) + (.93 * la - np.linalg.norm(rel)) * ss(0, .08, t)); lc = lc * (1 - ss(.02, .06, t)) + gaussian_filter1d(lc, 1.3, mode='nearest') * ss(.02, .06, t); w_l = 1 - ss(.20, .2667, t); T1[s] = S_[s] + d_ / l_[:, None] * (lc * w_l + l_ * (1 - w_l))[:, None]; print('   arm', s, 'length', round(la, 3), 'hand from shoulder', l_[:12].round(3).tolist(), lc[:12].round(3).tolist()); Q = arm(Q, rA, s, T1[s], POL[s])
    grip_w = ss(.06, .25, t) * (1 - ss(TR - .001, TR + .10, t)); DO = {s: K_([(0, DS[s]), (.12, [q * .9, 0, .4]), (.95, [q * .85, .1, .5]), (1.04, [q * .55, .2, .8]), (1.12, [q * .55, -.5, .65]), (1.3, [q * .75, -.25, .6]), (1.52, DS[s]), (TE, DS[s])], 1.) for s, q in (('L', 1), ('R', -1))}
    def hands(Z):
        for s in 'LR':
            Z = hand(Z, s, DO[s], K_([(0, BK[s]), (.12, 4), (.97, 4), (1.03, -14), (1.12, -22), (1.25, -4), (1.45, BK[s]), (TE, BK[s])]), 0); i_ = ix[f'B_{s}_Hand']; Z[:, i_] = mix(Z[:, i_], H[s][1], grip_w); cu = LOOSE + (GF[s] - LOOSE) * grip_w[:, None, None]; Z = fingers(Z, s, cu)
            for j_ in kin(f'B_{s}_UpperArm'): Z[:, j_] = mix(Z[:, j_], R0s[j_], np.where(keep > .98, 1, 0) * 1.)
        return twists(Z)
    Q = hands(Q); w = np.maximum(1 - ss(0, .034, t), ss(TE - .05, TE, t))
    for j_ in range(len(NM)): Q[:, j_] = mix(Q[:, j_], R0s[j_], w)
    vis = ((t >= .22) & (t < TR - .001)).astype(float); rise = K_([(0, -.34)], 0) if 0 else np.interp(t, [0, .2333, .2667, .3, TE], [-.36, -.36, -.11, 0, 0]); pbv = pb + np.outer(rise, [0, 0, 1.]); report('Attack', Q, rA, t, RB, pbv, vis); R = CL['Attack|R']; p = CL['Attack|p']
    # checks: palms on the rock, fingers and body in the rock
    X = r.skin(R, p); fl = np.nonzero((t >= .295) & (t < TR - .001))[0]; gp = {s: [] for s in 'LR'}; fi = {s: [] for s in 'LR'}; bo = []; other = np.nonzero(np.isin(BASE, ('Skin', 'Hair', 'Whisker', 'Brow', 'Disc', 'Rope', 'Hide', 'Wrap', 'WrapCord', 'Boot')) & (np.maximum(HB['L'], HB['R']) < .4))[0]
    for f in fl:
        Y = np.einsum('ab,vb->va', RB[f].T, (X[f] - pbv[f]))      # in the rock's axes
        for s in 'LR':
            c_ = RB[f].T @ (p[f, ix[f'B_{s}_Hand']] + R[f, ix[f'B_{s}_Hand']] @ PALM[s][0] - pbv[f]); gp[s].append(1e3 * float(np.linalg.norm(c_ - GRIP[s][0]))); fi[s].append(1e3 * float(-RT.signed(Y[HV[s]]).min()))
        sg = RT.signed(Y[other]); bo.append((round(-1e3 * float(sg.min())), str(PT[other[sg.argmin()]])))
    print('   rock from frame', fl[0], 'to', fl[-1], '; palm off its place mm', {s: np.round(gp[s]).astype(int).tolist() for s in 'LR'}, '\n   hand deepest in the rock mm', {s: np.round(fi[s]).astype(int).tolist() for s in 'LR'}, '\n   body deepest in the rock mm', bo); print('   wrist back', {s: bend_of(R, s)[0].round().astype(int).tolist() for s in 'LR'}, 'side', {s: bend_of(R, s)[1].round().astype(int).tolist() for s in 'LR'}, '\n   rock pitch', psi.round().astype(int).tolist(), '\n   rock m/s', (np.linalg.norm(np.diff(pbv, axis=0), axis=1) * 30 * 1.4).round(1).tolist())
