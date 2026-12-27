# hit and fidget, run from clips.py: planted feet, the spear goes with the shoulder
def beside(R, root, dp=0., dz=0., k=.8):
    q = r.fk(R, root)[:, ix['B_R_UpperArm']]; q0 = r.fk(R0s[None], r0s[None])[0, ix['B_R_UpperArm']]; return KS['p'] + (q - q0) * k + dp, unit(K0[0][:, 2] + dz)
def close_up(name, R, root, t, a, b):
    w = np.maximum(1 - ss(0, a, t), ss(t[-1] - b, t[-1], t))
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], w)
    report(name, R, root, t); tell(name, CL[name + '|R'], root); print('   feet mm', [(1e3 * low(CL[name + '|R'], root, SOLES[s])).round().astype(int).tolist()[::3] for s in 'LR'])
if W_('Hit'):
    TE = .5; R, root, t = oneshot('Hit', 'hit', [(0, 0), (.10, .16), (.20, .30), (TE, .80)], .55, .6, .5, .06, .20, shift=.4, sm=.6, lean=[(0, 0), (.09, -14), (.16, -17), (.32, -4), (TE, 0)], turn=[(0, 0), (.10, -7), (.18, -7), (.38, 0), (TE, 0)], via={'L': [(0, LS - r0s, 1), (.10, LS - r0s + [-.030, -.110, .090], 1), (.18, LS - r0s + [-.045, -.140, .120], 1), (.34, LS - r0s + [-.010, -.040, .030], 1), (TE, LS - r0s, 1)]}, dors={'L': [(0, DS['L'], 1), (.16, [.75, -.25, .45], 1), (TE, DS['L'], 1)]}, cur={'L': [(0, CU['L']), (.12, OPEN + 6), (.26, OPEN + 10), (TE, CU['L'])]})
    u = keys(t, [(0, 0), (.13, 1), (.20, .9), (.42, 0), (TE, 0)], .8); keep = np.maximum(1 - ss(0, .05, t), ss(TE - .08, TE - .01, t)); kp, kz = beside(R, root, np.outer(u, [-.015, .035, .035]), np.outer(u, [.10, .02, .16])); R = spear(R, root, kp, kz, [0, 0, 1.], 0., keep=keep, side=22., wz=-.10); close_up('Hit', R, root, t, .034, .067)
if W_('Fidget'):
    # he shifts his weight to the right leg, looks to his left over the shield, then to his right, and settles the spear in his hand
    TE = 2.6667; n = 81; t = np.linspace(0, TE, n); R = np.repeat(R0s[None], n, 0); K_ = lambda ks, s=2.2: keys(t, ks, s)
    look = K_([(0, 0), (.15, 0), (.62, 50), (1.18, 50), (1.66, -30), (2.02, -30), (2.42, 0), (TE, 0)], 2.2); roll = K_([(0, 0), (.1, 0), (.65, 1), (1.75, .95), (2.35, 0), (TE, 0)], 2.6); br = np.sin(np.linspace(0, 2 * math.pi, n)) ** 2
    for j_ in kin('B_Pelvis'):
        x = NM[j_]
        if any(q in x for q in ('Thigh', 'Calf', 'Foot', 'Toe')): continue
        a = .10 if x == 'B_Pelvis' else .18 if x == 'B_Spine' else .84 if x == 'B_Head' else .58 if x == 'B_Neck' else .20; b = {'B_Pelvis': .085, 'B_Spine': .015}.get(x, -.055); R[:, j_] = rz(np.radians(look * a)) @ ry(roll * b) @ rx(.012 * br * (x != 'B_Pelvis')) @ R[:, j_]
    root = r0s + np.outer(roll, [-.068, .010, -.020]); root[0] = root[-1] = r0s; R = plant(R, root); S0 = r.fk(R0s[None], r0s[None])[0]; q = r.fk(R, root); rl = S0[ix['B_L_Hand']] - S0[ix['B_L_UpperArm']]
    R = arm(R, root, 'L', q[:, ix['B_L_UpperArm']] + rl + np.outer(K_([(0, 0), (.12, 0), (.62, 1), (.86, .95), (1.0, 1.25), (1.14, .62), (1.27, .90), (1.40, .66), (1.95, 0), (TE, 0)], 1.3), [-.020, -.115, .115]), PLs_); keep = np.maximum(1 - ss(0, .35, t), ss(TE - .4, TE - .05, t)); lh = lambda Q: twists(fingers(hand(Q, 'L', DS['L'], BK['L'], 0), 'L', CU['L'] + 8 * np.sin(np.linspace(0, 3 * math.pi, n))[:, None, None] ** 2 * (1 - keep)[:, None, None]))
    u = K_([(0, 0), (.9, 0), (1.35, 1), (1.75, 1), (2.3, 0), (TE, 0)], 2.4); kp, kz = beside(R, root, np.outer(u, [.0, -.010, .035]), np.outer(u, [.06, 0, .20])); R = lh(R); R = spear(R, root, kp, kz, [0, 0, 1.], 0., keep=keep, side=22., wz=-.10); R = guard(R, root, lh, keep, sides='L'); close_up('Fidget', R, root, t, .10, .13)
