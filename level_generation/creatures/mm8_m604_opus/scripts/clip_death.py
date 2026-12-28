# the fall, run from clips.py: thrown on his back (sprite da-dd, xa): the blow lifts his feet from under him, the sword flies out of the hand, he lands on seat and back with the legs in the air, they come down with the knees up; the sword drops flat beside him
import anim as _A; _arm = _A._arm
if W_('Death'):
    TE = 1.4667; n = 45; t = np.linspace(0, TE, n); D_, clip = don('death'); Rd, rd, _ = D_.get(clip, [(0, 0), (.20, .25), (.50, .54), (.72, .72), (1.02, 1.05), (1.22, 1.32), (TE, 1.46)]); K_ = lambda ks, s=1.: keys(t, ks, s); go = ss(0, .24, t)
    R = np.repeat(R0s[None], n, 0)
    for j_ in UP + [ix[f'B_{s}_{x}'] for s in 'LR' for x in ('Thigh', 'Calf', 'Foot', 'Toe0')]:
        if any(q in NM[j_] for q in ('Finger', 'Sword')): continue
        R[:, j_] = mix(R[:, j_], smoothR(Rd[:, j_], .6), go)
    # nobody lies as straight as a board: the head falls a little to one side
    R[:, ix['B_Head']] = R[:, ix['B_Head']] @ BR[ix['B_Head']].T @ rz(np.radians(K_([(0, 0), (.7, 0), (1.05, 14), (TE, 16)], 1.5))) @ BR[ix['B_Head']]
    # the donor presses the chin into the collar when the back lands and lets the head tip 20 degrees back at the end (a long bare throat); the native corpse lies level
    R[:, ix['B_Head']] = R[:, ix['B_Head']] @ BR[ix['B_Head']].T @ rx(np.radians(K_([(0, 0), (.33, 0), (.5, -5), (.67, -7), (.8, -4), (1.0, -1), (1.13, 1), (1.22, 4), (TE, 6)], 1.5))) @ BR[ix['B_Head']]
    R[:, ix['B_Neck']] = R[:, ix['B_Neck']] @ BR[ix['B_Neck']].T @ rx(np.radians(K_([(0, 0), (.3, 0), (.5, -8), (.72, -14), (1.0, -16), (1.22, -22), (TE, -24)], 1.5))) @ BR[ix['B_Neck']]  # his bent neck lies back, or the head hangs 10 cm over the floor; more than this puckers the throat
    root = r0s + (rd - rd[0]) * [1, 1, 0]; y_ = K_([(0, 0), (.12, .03), (.3, .12), (.5, .24), (.72, .33), (1.0, .36), (TE, .365)], 1.); root[:, 1] = r0s[1] + y_; root[:, 0] = r0s[0] + (root[:, 0] - r0s[0]) * .5
    leg = {}; dn = ss(.98, 1.24, t)
    for s, k in (('L', 1), ('R', -1)):                          # the legs come down on their soles, the knees stay up, one higher than the other
        A = r.fk(R, root)[:, ix[f'B_{s}_Foot']]; leg[s] = (A, np.array({'L': [.20, -.50, 0], 'R': [-.13, -.60, 0]}[s]))
    BODYV = np.nonzero(np.isin(BASE, ('Skin', 'Head')) & (_arm < .3) & (r.W[:, [i for i, x in enumerate(NM) if x[4:] in ('Calf', 'Foot', 'Toe0')]].sum(1) < .3))[0]
    # hips: only downwards; from the landing on the back carries him
    zk = K_([(0, r0s[2]), (.10, r0s[2] + .005), (.22, r0s[2] - .010), (.36, .83), (.48, .56), (.60, .30), (.68, .16), (TE, .16)], .8); root[:, 2] = zk; lowb = r.skin(R, r.fk(R, root), BODYV)[..., 2].min(1); lift = np.where(t > .60, .009 - lowb, np.maximum(.009 - lowb, 0)); root[:, 2] += gaussian_filter1d(lift, .8, mode='nearest'); lowb = r.skin(R, r.fk(R, root), BODYV)[..., 2].min(1); root[:, 2] += np.maximum(.008 - lowb, 0); print('   back over the floor mm (the mantle lies under him)', (1e3 * r.skin(R, r.fk(R, root), BODYV)[..., 2].min(1)).round().astype(int).tolist()[::3])
    p = r.fk(R, root)
    for s, k in (('L', 1), ('R', -1)):
        i_ = ix[f'B_{s}_Foot']; A = p[:, i_]; e_ = p[-1, ix[f'B_{s}_Thigh']] * [1, 1, 0] + leg[s][1] + [0, 0, Bp[i_][2] + .003]; dT = dn[:, None]; T = A * (1 - dT) + e_ * dT + np.outer(4 * dn * (1 - dn), [0, 0, .06]); po = pole_of(R, root, s, 'leg'); po = unit(unit(po) * (1 - dT) + np.array([k * .10, -.25, 1.]) * dT); R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', T, po, .999); yaw = k * .22; f = np.array([math.sin(yaw), -math.cos(yaw), 0]); G1 = np.c_[(0, 0, 1), np.cross(f, (0, 0, 1)), f]; G2 = np.c_[-f, np.cross(f, (0, 0, 1)), (0, 0, 1)]; R[:, i_] = mix(R[:, i_], G1, ss(1.02, 1.28, t)); R[:, ix[f'B_{s}_Toe0']] = mix(R[:, i_] @ BR[i_].T @ BR[ix[f'B_{s}_Toe0']], G2, ss(1.05, 1.28, t))
    # arms: thrown up with the blow, they fall beside him, palms up
    p = r.fk(R, root); keep = 1 - ss(0, .10, t)
    for s, k in (('L', 1), ('R', -1)):
        S = p[:, ix[f'B_{s}_UpperArm']]; r0_ = Q0[ix[f'B_{s}_Hand']] - Q0[ix[f'B_{s}_UpperArm']]; HT = S + K_([(0, r0_), (.10, r0_ + [k * .05, -.05, .20]), (.24, [k * .22, -.46, .22]), (.42, [k * .24, -.28, .46]), (.62, [k * .26, -.12, .52]), (.80, [k * .30, -.24, .44]), (.98, [k * .30, -.44, .16]), (1.10, [k * .27, -.51, 0]), (TE, [k * .27, -.51, 0])], 1.); fl = ss(.92, 1.06, t); HT[:, 2] = np.maximum(HT[:, 2] * (1 - fl) + .050 * fl, .050); po = K_([(0, np.array(PLs_) * [k, 1, 1]), (.3, [k * .8, .2, -.5]), (.8, [k * .8, .1, -.5]), (TE, [k * .9, .1, -.25])], 1.5); R = arm(R, root, s, HT, po)
        dr = K_([(0, np.array(DS['L']) * [k, 1, 1]), (.2, [k * .2, .7, -.4]), (.6, [k * .3, .3, -.8]), (.95, [0, 0, -1.]), (TE, [0, 0, -1.])], 1.); R = hand(R, s, dr, K_([(0, 4), (.2, -14), (.6, 18), (1., 6), (TE, 6)]), 0); R = fingers(R, s, curls(t, [(0, CU['L']), (.12, OPEN), (.7, OPEN + 6), (1.1, BL + 6), (TE, BL + 6)], 1.))
    fw_ = 1 - ss(.02, .13, t); Rg = GR.fist(R.copy(), np.ones(n))
    for j_ in GR.FIST: R[:, j_] = R[:, r.par[j_]] @ mix(R[:, r.par[j_]].transpose(0, 2, 1) @ R[:, j_], Rg[:, r.par[j_]].transpose(0, 2, 1) @ Rg[:, j_], fw_)
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], 1 - ss(0, .10, t))
    R = twists(R)
    for it in range(12):                                       # hands and forearms on the floor, not in it, and out of the trunk
        p = r.fk(R, root); ok = True
        for s in 'LR':
            z = r.skin(R, p, np.r_[HV[s], FORE[s]])[..., 2].min(1); lack = np.maximum(.002 - z, 0) * (t > .3); rest = np.where(t > 1.12, np.minimum(.004 - z, 0), 0); dh, nh = depth(R, root, s, HV[s], CORE, .008); mv = np.outer(gaussian_filter1d(lack + rest, .8, mode='nearest'), [0, 0, 1.2]) + gaussian_filter1d(nh * (dh * (t > .3))[:, None], 1., axis=0, mode='nearest') * 1.2
            if np.abs(mv).max() > .001: ok = False; H_ = R[:, ix[f'B_{s}_Hand']].copy(); fk_ = {j_: R[:, ix[f'B_{s}_Hand']].transpose(0, 2, 1) @ R[:, j_] for j_ in kin(f'B_{s}_Hand')}; R = arm(R, root, s, p[:, ix[f'B_{s}_Hand']] + mv, pole_of(R, root, s) + 1e-6); [R.__setitem__((slice(None), j_), H_ @ q) for j_, q in fk_.items()]
        if ok: break
    R = twists(R)
    zl = r.skin(R, r.fk(R, root))[..., 2]; zl = zl[:, ~np.isin(BASE, ('Mantle', 'LoinF', 'LoinB', 'Belt', 'Stone', 'Chain', 'Hair'))].min(1); j_ = ix['B_Spine1']; mv_ = r.V[(BASE == 'Mantle') & (r.W[:, j_] > .5)]; zm = (np.einsum('na,va->nv', (R[:, j_] @ BR[j_].T)[:, 2], mv_ - Bp[j_]) + r.fk(R, root)[:, j_, 2][:, None]).min(1); up_ = np.maximum(np.maximum(.0015 - zl, 0), -.045 - zm); root[:, 2] += np.maximum(gaussian_filter1d(up_, .7, mode='nearest'), up_)
    # the sword: out of the opening hand at TR, a free flight, one half turn, flat on the floor at TL with a small bounce
    TR, TL = .10, .80; fr = int(round(TR * 30)); q = r.fk(R, root); KR, Kp = R[:, ih] @ GR.GM, q[:, ih] + np.einsum('nab,b->na', R[:, ih], GR.Gp); vx = p[-1, ix['B_Spine1']]; end = np.array([vx[0] - .82, vx[1] - .62, .024]); y1 = unit(np.array([.10, 1., -.012])); E1 = dirs(y1[None], [-1., .1, 0])[0]; u = np.clip((t - TR) / (TL - TR), 0, 1); a0 = Kp[fr]; vz = (end[2] - a0[2]) / (TL - TR) + 4.905 * (TL - TR); fly = a0 + np.outer(u, end - a0); fly[:, 0] = a0[0] + (end[0] - a0[0]) * (1 - (1 - u) ** 4.5); fly[:, 2] = a0[2] + vz * (u * (TL - TR)) - 4.905 * (u * (TL - TR)) ** 2; tb = np.clip((t - TL) / .16, 0, 1); fly[:, 2] += .035 * 4 * tb * (1 - tb)
    d0 = KR[fr]; rv = Ro.from_matrix(E1 @ d0.T).as_rotvec(); a_ = np.linalg.norm(rv); print('   sword: turn in the air', round(math.degrees(a_)), 'deg, apex', fly[:, 2].max().round(2), 'thrown up with', round(vz, 1), 'm/s'); SR = Ro.from_rotvec(np.outer(u, rv)).as_matrix() @ d0; m_ = t > TR + 1e-6; SR[~m_] = KR[~m_]; Sp = np.where(m_[:, None], fly, Kp); wob = np.radians(3.) * 4 * tb * (1 - tb); SR = np.where((t > TL)[:, None, None], rx(-wob) @ SR, SR)
    for it in range(3): zs = (np.einsum('nab,vb->nva', SR, SWV) + Sp[:, None])[..., 2].min(1); Sp[:, 2] += np.where(m_, np.maximum(.002 - zs, 0), 0)
    report('Death', R, root, t); put('Death', R, root, t, (SR, Sp)); X = r.skin(CL['Death|R'][-1:], CL['Death|p'][-1:])[0]; print('   lying: lowest mm', {b: round(1e3 * float(X[BASE == b][:, 2].min())) for b in ('Skin', 'Head', 'Belt', 'Knee')}, 'top', round(float(X[:, 2].max()), 2), 'sword lowest', (1e3 * zs).round().astype(int).tolist()[::3], 'hands lowest', {s: round(1e3 * float(X[HV[s]][:, 2].min())) for s in 'LR'})
    for k in 'Rp': CL['Dead|' + k] = np.repeat(CL['Death|' + k][-1:], 2, 0)
    CL['Dead|s'] = np.array([0, 1.])
