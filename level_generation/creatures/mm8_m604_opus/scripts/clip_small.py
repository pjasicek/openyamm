# hit and fidget, run from clips.py: planted feet
def close_up(name, R, root, t, a, b):
    w = np.maximum(1 - ss(0, a, t), ss(t[-1] - b, t[-1], t))
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], w)
    report(name, R, root, t); print('   feet mm', [(1e3 * low(CL[name + '|R'], root, SOLES[s])).round().astype(int).tolist()[::3] for s in 'LR'])
def beside(R, root, dp=0., dy=0., k=.85): q = r.fk(R, root)[:, ix['B_R_UpperArm']]; return K0[1] + (q - Q0[ix['B_R_UpperArm']]) * k + dp, unit(K0[0][:, 1] + dy)
CU['R'] = BL; BK['R'] = 4
if W_('Hit'):
    TE = .8; rel = Q0[ix['B_L_Hand']] - r0s
    R, root, t = oneshot('Hit', 'hit', [(0, 0), (.12, .16), (.24, .30), (TE, 1.0)], .45, .5, .5, .07, .34, shift=.5, sm=.7, lean=[(0, 0), (.10, -15), (.19, -20), (.42, -6), (TE, 0)], turn=[(0, 0), (.12, -9), (.2, -9), (.5, 0), (TE, 0)], via={'L': [(0, rel, 1), (.12, rel + [.05, -.12, .22], 1), (.22, rel + [.04, -.13, .30], 1), (.48, rel + [.01, -.03, .06], 1), (TE, rel, 1)]}, cur={'L': [(0, CU['L']), (.13, OPEN), (.3, OPEN + 6), (TE, CU['L'])]})
    u = keys(t, [(0, 0), (.14, 1), (.23, .95), (.6, 0), (TE, 0)], .9); keep = np.maximum(1 - ss(0, .05, t), ss(TE - .10, TE - .01, t)); kp, ky = beside(R, root, np.outer(u, [-.05, .05, .05]), np.outer(u, [-.20, .10, .25])); R = blade(R, root, kp, ky, KS['x'], .3, keep=keep); R = legs(R, root, keys(t, [(0, 0), (.12, 24), (.24, 26), (.40, 14), (.60, 0), (TE, 0)], .8)); close_up('Hit', R, root, t, .034, .08)
if W_('Fidget'):
    # the head tilts and turns, the left hand comes up in front of him, opens and closes, he settles back (sprite)
    TE = 2.6667; n = 81; t = np.linspace(0, TE, n); R = np.repeat(R0s[None], n, 0); K_ = lambda ks, s=2.2: keys(t, ks, s); tilt = K_([(0, 0), (.12, 0), (.55, 13), (1.25, 13), (1.72, -9), (2.05, -9), (2.45, 0), (TE, 0)], 2.4); look = K_([(0, 0), (.15, 0), (.60, 24), (1.30, 20), (1.75, -14), (2.05, -14), (2.45, 0), (TE, 0)], 2.4); nod = K_([(0, 0), (.15, 0), (.60, 10), (1.3, 9), (1.8, 0), (TE, 0)], 2.4); roll = K_([(0, 0), (.1, 0), (.7, 1), (1.5, .9), (2.3, 0), (TE, 0)], 2.8)
    for j_ in kin('B_Pelvis'):
        x = NM[j_]
        if any(q in x for q in ('Thigh', 'Calf', 'Foot', 'Toe', 'KneeGuard')): continue
        a = {'B_Pelvis': 0, 'B_Spine': .10, 'B_Head': 1., 'B_Neck': .55}.get(x, .16); b = {'B_Pelvis': .02, 'B_Spine': -.02}.get(x, -.04); R[:, j_] = rz(np.radians(look * a)) @ ry(np.radians(tilt * a) + roll * b) @ rx(np.radians(nod * a)) @ R[:, j_]
    root = r0s + np.outer(roll, [.030, .012, -.012]); root[0] = root[-1] = r0s; R = plant(R, root); q = r.fk(R, root); rl = Q0[ix['B_L_Hand']] - Q0[ix['B_L_UpperArm']]; up = K_([(0, 0), (.12, 0), (.62, 1), (1.50, .96), (2.25, 0), (TE, 0)], 2.2); grab = K_([(0, 0), (.45, 0), (.70, -1), (.92, 1), (1.12, -.8), (1.36, 1), (1.7, .2), (2.2, 0), (TE, 0)], 1.2)
    HT = q[:, ix['B_L_UpperArm']] + rl * (1 - up[:, None]) + up[:, None] * np.array([.115, -.445, -.170]) + np.outer(4 * up * (1 - up), [.03, -.03, 0]); R = arm(R, root, 'L', HT, unit(np.array(PLs_) * (1 - up[:, None]) + up[:, None] * np.array([.65, .25, -.75]))); keep = np.maximum(1 - ss(0, .30, t), ss(TE - .35, TE - .05, t)); cu = CU['L'][None] + np.maximum(grab, 0)[:, None, None] * np.array([[18, 26], [44, 52], [46, 56], [46, 56], [44, 52.]]) + np.maximum(-grab, 0)[:, None, None] * (OPEN - CU['L'])
    def lh(Q): return twists(fingers(hand(Q, 'L', unit(np.array(DS['L']) * (1 - up[:, None]) + up[:, None] * np.array([.35, -.80, -.45])), 4 + 16 * up, 0), 'L', cu))
    kp, ky = beside(R, root, np.outer(roll, [0, -.004, .012]), np.outer(roll, [.03, 0, -.10])); R = lh(R); R = blade(R, root, kp, ky, KS['x'], .3, keep=keep); R = guard(R, root, lh, keep, sides='L'); close_up('Fidget', R, root, t, .10, .13)
