# the air missile, run from clips.py: the free left hand draws back over the shoulder with the chest, holds the glow for a breath, then hips and a half step throw the open hand at the victim; the sword arm swings back as the counterweight.
def beside(R, root, dp=0., dz=0., k=.8):
    """the sword goes with the right shoulder: standing place plus the shoulder's own way"""
    q = r.fk(R, root)[:, ix['B_R_UpperArm']]; q0 = r.fk(R0s[None], r0s[None])[0, ix['B_R_UpperArm']]; return KS['p'] + (q - q0) * k + dp, unit(K0[0][:, 2] + dz)
from scipy.interpolate import PchipInterpolator
if W_('Cast'):
    TR_, TE = .50, 1.20; WARP = [(0, .0), (.2333, .245), (.3667, .285), (.5333, .450), (.70, .53), (.90, .70), (TE, .90)]; D_, clip = don('throw'); LEAD = {'Pelvis': .055, 'Thigh': .055, 'Calf': .055, 'Foot': .055, 'Toe': .055, 'Spine1': .015, 'Spine': .035, 'Clavicle': .008}
    R, root, t = chain(D_, clip, WARP, LEAD); n = len(t); A0, ra0, _ = D_.get(clip, WARP); q0 = r.fk(A0, ra0); hr = q0[:, ix['B_L_Hand']] - q0[:, ix['B_L_UpperArm']]
    act = keys(t, [(0, 0), (.20, 1), (.68, 1), (1.06, 0), (TE, 0)], 1.); act = act * act * (3 - 2 * act)
    for x, k in (('B_Pelvis', 0.), ('B_Spine', .10), ('B_Spine1', .22), ('B_L_Clavicle', .35), ('B_R_Clavicle', .45)): R = calm(R, (x,), 1 - act * (1 - k))
    hip = np.radians(keys(t, [(0, 0), (.25, 8), (.33, 8), (.46, -14), (.60, -17), (1.05, 0), (TE, 0)], .8)); bow = np.radians(keys(t, [(0, 0), (.25, -8), (.36, -8), (TR_, 9), (.62, 14), (.78, 9), (1.05, 0), (TE, 0)], 1.))
    for j_ in kin('B_Pelvis'):
        if any(x in NM[j_] for x in ('Thigh', 'Calf', 'Foot', 'Toe', 'Neck', 'Head', 'Hair')): continue
        k_ = .15 if NM[j_] == 'B_Pelvis' else .5 if NM[j_] == 'B_Spine' else .8; R[:, j_] = (rz(hip) if NM[j_] == 'B_Pelvis' else rz(hip * .3)) @ rx(bow * k_) @ R[:, j_]
    D = R[:, ix['B_Spine1']] @ R0s[ix['B_Spine1']].T; turn = np.unwrap(np.arctan2(D[:, 1, 0] - D[:, 0, 1], D[:, 0, 0] + D[:, 1, 1]))
    R[:, ix['B_Neck']] = rz(turn * .35) @ rx(bow * .6) @ np.repeat(R0s[None, ix['B_Neck']], n, 0); R[:, ix['B_Head']] = rz(turn * .08) @ rx(bow * .25) @ np.repeat(R0s[None, ix['B_Head']], n, 0)
    rA = r0s + np.stack([keys(t, [(0, 0), (.25, .014), (.35, .012), (TR_, .004), (.62, .004), (1.05, 0), (TE, 0)], 1.), keys(t, [(0, 0), (.25, .085), (.33, .080), (.40, .000), (TR_, -.150), (.60, -.195), (.72, -.180), (.90, -.07), (1.08, 0), (TE, 0)], .8), keys(t, [(0, 0), (.25, -.022), (.35, -.030), (TR_, -.070), (.60, -.090), (.72, -.075), (.95, -.02), (1.08, 0), (TE, 0)], .8)], 1)
    ST = keys(t, [(0, 0), (.30, 0), (.4667, -.200), (.76, -.200), (.98, 0), (TE, 0)], .5); UP = keys(t, [(0, 0), (.2667, 0), (.3667, .055), (.4667, 0), (.76, 0), (.87, .034), (.98, 0), (TE, 0)], .5); HE = np.radians(keys(t, [(0, 0), (.34, 0), (TR_, 27), (.60, 33), (.74, 26), (.96, 0), (TE, 0)], .8)); LFT = {'L': (np.stack([0 * t, ST, UP], 1), 0 * t), 'R': (np.stack([0 * t, -.034 * np.sin(HE), .098 * np.sin(HE)], 1), HE)}
    for it in range(4): Q_ = plant(R.copy(), rA, LFT); [LFT.__setitem__(s, (LFT[s][0] + np.outer(np.maximum(.001 - low(Q_, rA, np.nonzero(SOLE & np.char.endswith(PT, '.' + s))[0]), 0), [0, 0, 1.]), LFT[s][1])) for s in 'LR']
    R = plant(R, rA, LFT); q1 = r.fk(R, rA); S_ = q1[:, ix['B_L_UpperArm']]; rel0 = r.fk(R0s[None], r0s[None])[0]; rel0 = rel0[ix['B_L_Hand']] - rel0[ix['B_L_UpperArm']]; w = ss(-.02, .29, t) * (1 - ss(.66, 1.06, t)); w3 = w[:, None]
    HT = S_ + rel0 * (1 - w3) + (hr + np.outer(ss(.40, .52, t), [.05, 0, -.02])) * w3
    # drawn back in one wide swing past her side, hand from the shoulder and elbow direction for frames 0 to 12, solved for an even turn of the upper arm (at most 14 degrees a frame); with the elbow at the waist the arm would only spin about itself
    HTAB = np.array([[.1365, -.0580, -.3443], [.1641, -.0781, -.2960], [.1979, -.0902, -.2406], [.2309, -.0913, -.1823], [.2582, -.0824, -.1260], [.2797, -.0645, -.0727], [.2955, -.0384, -.0233], [.3055, -.0049, .0214], [.3095, .0346, .0602], [.3086, .0755, .0918], [.3055, .1120, .1172], [.3035, .1397, .1400], [.3031, .1611, .1626]])
    ETAB = np.array([[.391, .435, -.811], [.452, .450, -.771], [.496, .452, -.741], [.537, .441, -.719], [.584, .421, -.694], [.634, .395, -.665], [.687, .367, -.627], [.742, .339, -.579], [.797, .313, -.516], [.849, .295, -.438], [.891, .296, -.344], [.916, .320, -.243], [.923, .358, -.138]])
    PO = keys(t, [(0, PLs_), (.41, [.88, .30, -.30]), (TR_, [.80, .10, -.60]), (.70, [.70, .35, -.60]), (1.0, PLs_), (TE, PLs_)], .9); PO[:13] = ETAB; HT[:13] = S_[:13] + HTAB
    R = arm(R, rA, 'L', HT, PO)
    def lh(Q):
        Q = hand(Q, 'L', keys(t, [(0, DS['L']), (.22, [.25, .85, .35]), (.38, [.15, .85, .5]), (TR_, [.0, .25, 1.]), (.70, [.1, .0, 1.]), (1.0, DS['L']), (TE, DS['L'])], .8), keys(t, [(0, 4), (.22, 34), (.40, 42), (TR_, 26), (.60, 2), (.75, 0), (.95, 4), (TE, 4)], .7), 0); Q = fingers(Q, 'L', curls(t, [(0, CU['L']), (.20, OPEN + 18), (.36, OPEN + 14), (TR_, OPEN), (.70, OPEN + 6), (1.0, CU['L']), (TE, CU['L'])], .8)); w_ = np.maximum(1 - ss(0, .03, t), ss(.92, 1.16, t))
        for j_ in kin('B_L_UpperArm'): Q[:, j_] = mix(Q[:, j_], R0s[j_], w_)
        return twists(Q)
    keep = np.maximum(1 - ss(0, .10, t), ss(.92, 1.16, t)); sh = q1[:, ix['B_R_UpperArm']]; s0 = r.fk(R0s[None], r0s[None])[0, ix['B_R_UpperArm']]; g0 = KS['p'] - s0; z0 = K0[0][:, 2]
    kp = sh + keys(t, [(0, g0), (.25, [-.06, -.33, -.20]), (.36, [-.05, -.35, -.19]), (TR_, [-.17, .08, -.33]), (.60, [-.18, .16, -.33]), (.74, [-.18, .12, -.33]), (1.04, g0), (TE, g0)], .9); kz = unit(keys(t, [(0, z0), (.25, [.10, -.72, .68]), (.36, [.08, -.70, .70]), (TR_, [-.18, -.92, -.10]), (.60, [-.22, -.88, -.40]), (.76, [-.16, -.90, -.36]), (1.04, z0), (TE, z0)], .9))
    R = sword(lh(R), rA, kp, kz, KS['x'], .15, sm=1.3, keep=keep, wide=6., ylim=.16); R = guard(R, rA, lh, keep, sides='L'); w = np.maximum(1 - ss(0, .06, t), ss(TE - .08, TE, t))
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], np.where(t < .03, 1, np.where(t < .5, 0, w)) if j_ in kin('B_L_UpperArm') else w)
    report('Cast', R, rA, t); trace('Cast', 'L', TR_)
