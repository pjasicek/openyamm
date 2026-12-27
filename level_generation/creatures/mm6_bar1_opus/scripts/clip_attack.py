# the attack, run from clips.py: a trained cut from her upper right down across the middle to her left. Weight back and sword up beside the head, a breath of tension, then hips, chest, shoulder and hand one after the other while the front foot lunges; the blade runs on low to her left and the body brakes it; back into the stand (sprite ATa-ATf).
import os
WA, WB, BK0, BK1, OFF, F1, BX, BY, BZ, VT, *VIA = [float(x) for x in os.environ.get('ATT', '200,300,.66,1.14,10,.48,-.08,-.12,-.22,.92,.30,-.93,.10').split(',')]
TH, TE = .50, 1.2667                                          # the blow; the end
if W_('Attack'):
    KZL, WE_ = [.82, -.50, -.22], [(0, .3), (.3, .2), (.42, WA), (.5, WA), (.6, WB), (.8, WB), (1.05, WB), (1.2667, WB)]; WARP = [(0, .0), (.2333, .155), (.3667, .200), (TH, .3333), (.60, .430), (.7333, .50), (TE, .60)]; D_, clip = don('cut'); LEAD = {'Pelvis': .055, 'Thigh': .055, 'Calf': .055, 'Foot': .055, 'Toe': .055, 'Spine1': .015, 'Spine': .035, 'Clavicle': .008}
    R, root, t = chain(D_, clip, WARP, LEAD); n = len(t); A0, ra0, _ = D_.get(clip, WARP); q0 = r.fk(A0, ra0); SKR, SKp = GR.in_hand(A0, q0); gr = SKp - q0[:, ix['B_R_UpperArm']]      # the grip as the donor carries it, from his shoulder
    creep = ss(.22, .37, t) * (1 - ss(.385, .455, t))          # the tension stays alive: chest and hand still draw back while the weight already goes forward
    act = keys(t, [(0, 0), (.20, 1), (.74, 1), (1.14, 0), (TE, 0)], 1.); act = act * act * (3 - 2 * act)
    for x, k in (('B_Pelvis', .30), ('B_Spine', .15), ('B_Spine1', .06), ('B_L_Clavicle', .4), ('B_R_Clavicle', .25)): R = calm(R, (x,), 1 - act * (1 - k))
    LB_ = float(os.environ.get('LB', 11)); R[:, ix['B_Spine']] = rx(-np.radians(LB_ * .5) * creep) @ R[:, ix['B_Spine']]; [R.__setitem__((slice(None), j_), rx(-np.radians(LB_) * creep) @ R[:, j_]) for j_ in kin('B_Spine1')]      # the chest leans on back against the hips
    yw = lambda x: (lambda D: np.unwrap(np.arctan2(D[:, 1, 0] - D[:, 0, 1], D[:, 0, 0] + D[:, 1, 1])))(R[:, ix[x]] @ R0s[ix[x]].T); turn = yw('B_Spine1'); bow = np.radians(keys(t, [(0, 0), (.23, -7), (.36, -7), (TH, 11), (.62, 16), (.8, 10), (1.12, 0), (TE, 0)], 1.))
    R[:, ix['B_Neck']] = rz(turn * .40) @ rx(bow * .7) @ np.repeat(R0s[None, ix['B_Neck']], n, 0); R[:, ix['B_Head']] = rz(turn * .10) @ rx(bow * .30) @ np.repeat(R0s[None, ix['B_Head']], n, 0)      # the look stays on the victim
    rA = r0s + np.stack([keys(t, [(0, 0), (.25, -.040), (.35, -.036), (TH, .012), (.62, .028), (1.1, 0), (TE, 0)], 1.), keys(t, [(0, 0), (.20, .086), (.25, .084), (.33, .062), (.40, -.026), (TH, -.205), (.60, -.255), (.74, -.235), (.94, -.09), (1.13, 0), (TE, 0)], .8), keys(t, [(0, 0), (.25, -.030), (.35, -.040), (TH, -.095), (.60, -.125), (.74, -.100), (.97, -.030), (1.13, 0), (TE, 0)], .8)], 1)
    ST = keys(t, [(0, 0), (.30, 0), (.4667, -.300), (.80, -.300), (1.04, 0), (TE, 0)], .5); UP = keys(t, [(0, 0), (.2667, 0), (.3667, .075), (.4667, 0), (.80, 0), (.92, .042), (1.04, 0), (TE, 0)], .5); HE = np.radians(keys(t, [(0, 0), (.33, 0), (TH, 33), (.60, 40), (.76, 33), (1.0, 0), (TE, 0)], .8))      # her front foot lunges at the victim and lands with the blow; the right heel follows the hips
    LFT = {'L': (np.stack([0 * t, ST, UP], 1), 0 * t), 'R': (np.stack([0 * t, -.034 * np.sin(HE), .098 * np.sin(HE)], 1), HE)}
    for it in range(4): Q_ = plant(R.copy(), rA, LFT); [LFT.__setitem__(s, (LFT[s][0] + np.outer(np.maximum(.001 - low(Q_, rA, np.nonzero(SOLE & np.char.endswith(PT, '.' + s))[0]), 0), [0, 0, 1.]), LFT[s][1])) for s in 'LR']
    R = plant(R, rA, LFT)
    # the left arm: forward for the aim, then thrown back and out against the cut; the elbow stays below its shoulder
    LT = keys(t, [(0, LS - r0s), (.23, [.215, -.440, .120]), (.35, [.235, -.425, .110]), (TH, [.440, -.030, .040]), (.60, [.445, .160, .030]), (.74, [.420, .130, -.010]), (1.10, LS - r0s), (TE, LS - r0s)], .9) + rA; R = arm(R, rA, 'L', LT, keys(t, [(0, PLs_), (.22, [.75, .35, -.55]), (TH, [.35, .75, -.55]), (.7, [.2, .9, -.35]), (1.08, PLs_), (TE, PLs_)], 1.))
    def lh(R): return twists(fingers(hand(R, 'L', keys(t, [(0, DS['L']), (.22, [.75, -.15, .65]), (TH, [.85, .1, .5]), (1.05, DS['L']), (TE, DS['L'])], 1.), keys(t, [(0, 4), (.22, 14), (TH, 6), (1.05, 4), (TE, 4)]), 0), 'L', CU['L']))
    sh = r.fk(R, rA)[:, ix['B_R_UpperArm']]; w = ss(0, .25, t) * (1 - ss(.70, 1.14, t)); cut = np.nonzero((t > .39) & (t < F1))[0]; late = ss(.50, .62, t)[:, None]
    gr = gr + np.outer(creep, [-.012, float(os.environ.get('CR', .035)), .022])
    rel = gr * (1 - late) + (gr + [-.10, .02, -.04]) * late; kz = unit(SKR[:, :, 2] + np.outer(ss(.40, .50, t), [0, 0, -.22])); kz = unit(kz * (1 - late) + np.array(KZL) * late)      # the donor's path of the sword to the hit, then low to her left
    v = np.gradient(sh + rel + kz * SW.TIP[2], axis=0); v = unit(v - kz * (v * kz).sum(1)[:, None]); ed = v.copy(); f0, f1 = cut[0], cut[-1]      # the edge leads through the cut; before and after it is carried along with the blade, so the sword does not spin in the hand
    for f in range(f0 - 1, -1, -1): ed[f] = unit(ed[f + 1] - kz[f] * (ed[f + 1] @ kz[f]))
    for f in range(f1 + 1, n): ed[f] = unit(ed[f - 1] - kz[f] * (ed[f - 1] @ kz[f]))
    of = np.radians(OFF) * ss(.40, .52, t)[:, None]; ed = ed * np.cos(of) - np.cross(kz, ed) * np.sin(of)      # a little off the plane of the cut towards the stand: less to turn home
    K1 = dirs(kz, ed); K = mix(np.repeat(K0[0][None], n, 0), K1, w); fb = int(np.argmin(np.abs(t - .60))); zh = unit(keys(t, [(0, K1[fb][:, 2]), (.60, K1[fb][:, 2]), (.68, K1[fb][:, 2]), (VT, VIA), (BK1, K0[0][:, 2]), (TE, K0[0][:, 2])], 1.))      # home with the point low past her front: on this way the edge hardly has to turn
    for f in range(fb + 1, n): zh[f] = unit(K1[f][:, 2] * (1 - (q_ := float(ss(.60, .72, t[f:f+1])[0]))) + zh[f] * q_); a_ = np.cross(zh[f - 1], zh[f]); c_ = zh[f - 1] @ zh[f]; e_ = K[f - 1][:, 0]; e_ = e_ * c_ + np.cross(a_, e_) + a_ * (a_ @ e_) / (1 + c_); K[f] = dirs(zh[f][None], unit(e_ - zh[f] * (e_ @ zh[f]))[None])[0]
    y_ = np.cross(zh[-1], K[-1][:, 0]); re_ = np.arctan2(K0[0][:, 0] @ y_, K0[0][:, 0] @ K[-1][:, 0]) * ss(.58, BK1, t); print('  sword: edge turned back over the way home deg', round(float(np.degrees(re_[-1])), 1))
    for f in range(fb + 1, n): e_ = K[f][:, 0] * np.cos(re_[f]) + np.cross(zh[f], K[f][:, 0]) * np.sin(re_[f]); K[f] = dirs(zh[f][None], e_[None])[0]
    kp = (KS['p'] + (rA - r0s)) * (1 - w[:, None]) + (sh + rel) * w[:, None] + np.outer(np.exp(-((t - .87) / .085) ** 2), [BX, BY, BZ])
    keep = np.maximum(1 - ss(0, .10, t), ss(.96, 1.22, t)); R = sword(lh(R), rA, kp, K[:, :, 2], K[:, :, 0], keys(t, WE_, .8), sm=.45, keep=keep, side=24., ylim=.16)
    def lh2(Q):
        Q = lh(Q); w_ = np.maximum(1 - ss(0, .10, t), ss(.96, 1.22, t))
        for j_ in kin('B_L_UpperArm'): Q[:, j_] = mix(Q[:, j_], R0s[j_], w_)
        return twists(Q)
    R = guard(lh2(R), rA, lh2, keep, sides='L')
    w = np.maximum(1 - ss(0, .06, t), ss(TE - .08, TE, t))
    for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], w)
    report('Attack', R, rA, t); trace('Attack', 'R', TH)
