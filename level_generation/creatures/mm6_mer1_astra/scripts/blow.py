"""Claude round: the attack as a true retarget. blow.py <key of work/takes_claude.json> <out.npz>
From the donor, in full: turn and lean of the chest against its first frame, directions of both upper arms and forearms, direction of the weapon. Own keys: hips, step, grip at the belt, because he is fat, wears a gown and draws the club from his belt.
Arms are then pushed out of the skinned belly. All other clips are copied from work/approved.npz untouched."""
import sys; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]
from motion import *
from play import matrices, joint as J_, scene, weights as raw_W, joints as raw_J
from scipy.spatial import cKDTree
HIT, N = 17, 44; ids_ = [name(k) for k in names]; rig, c_, sgn, top, TM = json.loads((P / 'work/takes_claude.json').read_text())[ARG[0]]
g = G('', P.parents[2] / f'anim_library/rigs/{rig}.glb'); t, WD = g.world(c_); tq = PchipInterpolator(*np.array(TM, float).T)(np.arange(N + 1)); nrm = lambda a: a / np.linalg.norm(a, axis=-1, keepdims=True)
def rotq(k): R = C @ WD[k][:, :3, :3]; R = R / np.linalg.norm(R, axis=1, keepdims=True); q = Rot.from_matrix(R).as_quat(); [q.__setitem__(i, -q[i]) for i in range(1, len(q)) if q[i] @ q[i - 1] < 0]; return Rot.from_quat(nrm(PchipInterpolator(t, q)(tq))).as_matrix()
pt = lambda k: PchipInterpolator(t, WD['Bip01 ' + k][:, :3, 3] @ C.T * 1000)(tq); dr = lambda a, b: nrm(pt(b) - pt(a)); chest = rotq('Bip01 ' + top); chest = chest @ chest[0].T; head = rotq('Bip01 Head'); head = head @ head[0].T; hl = pt('L Thigh') - pt('R Thigh'); hy = np.rad2deg(np.unwrap(np.arctan2(hl[:, 1], hl[:, 0]))); hy -= hy[0]
wk = [k for k in WD if k and k.endswith('RHand1')][0]; wdir = nrm(rotq(wk)[:, :, 1] * sgn); D = {(s, 'u'): dr(s + ' UpperArm', s + ' Forearm') for s in 'LR'} | {(s, 'f'): dr(s + ' Forearm', s + ' Hand') for s in 'LR'}
old = matrices('Attack')[0]
if (P / 'work/tmp/new_M.npz').exists(): old = np.load(P / 'work/tmp/new_M.npz')['Standing'][0].copy()      # final review 2: the ends are the stand of today, fingers and hem too
rest = {k: (old[ids_.index(name(k)), :3, 3].copy(), old[ids_.index(name(k)), :3, :3].copy()) for k in names}; OFF = np.array([37.87, 0, -65.72])
rest['Club'] = (lambda h: (h[:3, 3].copy(), h[:3, :3].copy()))(np.load(P / 'work/club_hang.npy')); old[ids_.index('Club')] = np.load(P / 'work/club_hang.npy')      # as fixclips.py hangs it in its loop
def slerp(a, b, w): v = Rot.from_matrix(axis(a, b)).as_rotvec(); return Rot.from_rotvec(v * w).as_matrix() @ a
F_ = np.arange(N + 1.); G1 = lambda a, s: gaussian_filter1d(a, s, axis=0, mode='nearest')
# final review 1: the pelvis sinks half as deep, or the knees fold the skirt
# hips: back over the right leg while the club goes up, forward and down into the blow, up again after it
HIP = np.array([curve(f, (0, 0, 0, 0), (3, 4, 0, 0), (5, -8, 12, -10), (9, -46, 42, -28), (13, -14, -20, -40), (HIT, 36, -118, -54), (21, 52, -142, -58), (26, 44, -118, -42), (34, 14, -44, -14), (40, 0, 0, 0), (44, 0, 0, 0)) for f in F_])
LEAN = .5; SLIDE = 46.; GRASP = rest['Club'][1] @ X(-90); park = rest['Club'][1][:, 2]; ON, OFF_ = 3., 40.      # frames in which the closed hand has the club; before and after it hangs in its ring
W_ = np.array([fade(f, 4.6, 10) * fade(f, OFF_ - 2, HIT + 8) for f in F_])               # share of the donor in the arms up to the hit; after it the way of the hand is an own curve
slide = lambda f: SLIDE * fade(f, ON, ON + 1.8) * fade(f, OFF_, OFF_ - 1.8)      # out of the ring downwards: the head of the club does not pass through it
PKT = Rot.from_rotvec(nrm(np.cross(park, np.array([-1, .16, 0]))) * radians(8.)).as_matrix() @ park; ws = []                                                    # the club's way: down at the belt, back and out to his side, the donor's path, across the chest to his left shoulder, upright back over the belly, down into the ring
for f in F_:
    a = slerp(PKT, nrm(np.array([-.50, .80, -.34])), fade(f, ON + 1.5, 7.2)); d = slerp(a, wdir[int(f)], fade(f, 6, 11)); d = X(float(curve(f, (0, 0), (12, 0), (15, 12), (HIT, 30), (44, 30))[0])) @ d; ws.append(d)
ws = np.array(ws); KEY = [(HIT, ws[HIT]), (19, (.34, -.90, .26)), (21, (.66, -.54, .52)), (23, (.68, -.14, .72)), (26, (.56, -.18, .81)), (29, (.40, -.42, .81)), (32, (.12, -.68, .72)), (34, (-.42, -.74, .48)), (35.4, (-.84, -.36, .06)), (36.6, (-.74, .16, -.46)), (37.6, (-.42, .20, -.85)), (38.4, PKT), (OFF_, PKT), (44, PKT)]
kd = PchipInterpolator([a for a, _ in KEY], np.array([nrm(np.array(b, float)) for _, b in KEY])); ws[HIT + 1:] = nrm(kd(F_[HIT + 1:])); ws[4:39] = nrm(G1(ws, .8))[4:39]
def swing(A, B, k):                                        # from A to B by the shortest way of the long axis, the roll about it apart: a plain blend of rotations throws the club forward and back
    a, b = A[:, 2], B[:, 2]; d = slerp(a, b, k); A0 = axis(b, a) @ B; phi = np.arctan2(A0[:, 1] @ A[:, 0], A0[:, 0] @ A[:, 0]); return Rot.from_rotvec(d * phi * (1 - k)).as_matrix() @ axis(b, d) @ B
def torso(j):
    M = np.array([np.block([[j[k][1], j[k][0][:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]) if k in j else np.eye(4) for k in names]); M[:, :3, 3] -= np.einsum('iab,ib->ia', M[:, :3, :3], np.array(list(pos.values()))); return skin(M)
tor_f = F[np.isin(lab[F[:, 0]], ['Doublet', 'Belt', 'Robe'])]; tor_f = tor_f[~np.char.endswith(lab[tor_f], 'Sleeve').any(1)]
BU = {b: np.linalg.norm(pos[b + 'Forearm'] - pos[b + 'UpperArm']) for b in ('R_', 'L_')}; BL = {b: np.linalg.norm(pos[b + 'Hand'] - pos[b + 'Forearm']) for b in ('R_', 'L_')}
def body(i):
    f = float(i); pel = rest['Pelvis'][0] + HIP[i]; yaw0 = np.degrees(np.arctan2(chest[i][1, 0], chest[i][0, 0])); k_ = fade(f, ON - 1, 7) * fade(f, OFF_ - 1, OFF_ - 9); tilt = Rot.from_matrix(Z(-yaw0) @ chest[i]).as_rotvec() * LEAN * k_; yaw_ = (yaw0 * 1.06 + float(curve(f, (0, 0), (13, 0), (HIT, 4), (21, 12), (26, 8), (34, 0), (44, 0))[0])) * k_; r = Z(yaw_) @ Rot.from_rotvec(tilt).as_matrix()      # final review 1: half the bow, the belly stays in front, trunk and hips turn more
    lean_ = np.degrees(np.arctan2(-r[2, 1] * -1, r[2, 2]))
    hip = float(curve(f, (0, 0), (3, -2), (5, -9), (9, -29), (12, -22), (15, 12), (HIT, 28), (21, 35), (28, 22), (38, 1), (40, 0), (44, 0))[0]); pR = Z(hip) @ X(lean_ * .14); j = {'Pelvis': (pel, pR)}; belly = Z(hip * .62 + yaw_ * .38) @ X(lean_ * .5)
    for k, a in (('Spine', .28), ('Spine1', .81), ('Spine2', 1), ('Neck', 1), ('Head', 1)):
        p0, m0 = j[par[k]]; p = p0 + m0 @ (pos[k] - pos[par[k]]); j[k] = (p, turn(pR, r, a) if k not in ('Neck', 'Head') else turn(I, r, .55 if k == 'Neck' else .22))
    p, m = j['Head']; j['Cheeks'] = (p + m @ (pos['Cheeks'] - pos['Head']), m); j['Belly'] = (pel + belly @ (pos['Belly'] - pos['Pelvis']), belly)
    for k in ('Satchel', 'BeltEnd', 'Loop'): j[k] = (pel + pR @ (pos[k] - pos['Pelvis']), pR)
    return f, j, r, pel, pR
def orient(d, w, lim=34.):                                 # hand on the forearm direction d that holds the club along w; the wrist gives at most lim degrees
    des = aim(d, w); hm = axis(des @ np.array([0, -1., 0]), w) @ des; loc = hm.T @ d; bend = np.degrees(np.arctan2(loc[1], -loc[2]))
    if abs(bend) > lim: q = [hm @ X(a * np.sign(bend) * (abs(bend) - lim)) for a in (1, -1)]; hm = min(q, key=lambda m: np.linalg.norm(m.T @ d - [0, 0, -1]))
    return hm
wlim = lambda f: 34. + 16. * (1 - fade(f, ON + 1, 7) * fade(f, OFF_ - 1, OFF_ - 5)); GP = nrm(np.array([-.80, .60, .25]))      # at the belt he reaches down with the elbow out behind
LPm = np.load(P / 'work/loop.npy') * 1000; TAX = nrm(np.cross(park, np.array([-1, .16, 0])))      # the closing hand draws the club a little off the skirt, the ring is the pivot: there is room for the fingers
def tilted(f): R = Rot.from_rotvec(TAX * radians(TILT) * fade(f, 1., ON) * fade(f, OFF_ + 2, OFF_)).as_matrix(); return R @ rest['Club'][1], LPm + R @ (rest['Club'][0] - LPm)
TILT = 8.
def grasp_at(S, h, f=3.):                                        # wrist from which the closed hand has the club as it hangs, h mm lower than in the ring
    Rt, ct = tilted(f); pk = Rt[:, 2]; c = ct + pk * h; H = c - Rt @ X(-90) @ OFF
    for _ in range(40): dst = np.linalg.norm(H - S); H = S + (H - S) * min(1, (BU['R_'] + BL['R_'] - 5) / dst); E = hinge(S, BU['R_'], BL['R_'], H, GP); H = .5 * H + .5 * (c - orient(nrm(H - E), pk, 50.) @ OFF)
    return H
def arms(b, B0):
    """Shoulder, elbow and wrist of one arm over the clip."""
    s = -1 if b == 'R_' else 1; q = 'R' if s < 0 else 'L'; E, H, S, PO = [], [], [], []
    for i, (f, j, r, pel, pR) in enumerate(B0):
        sp = j['Spine2'][0]; sh = sp + r @ (pos[b + 'UpperArm'] - pos['Spine2']); u, d = D[q, 'u'][i], D[q, 'f'][i]; el = sh + u * BU[b]; wr = el + d * BL[b]; w = W_[i] if s < 0 else fade(f, 2.6, 9.5) * fade(f, 41.4, 31); r0 = rest[b + 'Forearm'][0] - (rest[b + 'UpperArm'][0] + rest[b + 'Hand'][0]) / 2; lo = rest[b + 'Hand'][0] + HIP[i] * (1 if s > 0 else fade(f, 0, 3)); p0 = nrm(r0)
        if s < 0: k_ = fade(f, 0, ON) * fade(f, N, OFF_); g_ = grasp_at(sh - HIP[i], slide(f), f) + HIP[i]; lo = blend(rest[b + 'Hand'][0], g_, k_) + np.array([-26, -16, 0]) * sin(pi * k_); p0 = nrm(blend(nrm(r0), GP, k_))
        wr = blend(lo, wr, w); dst = np.linalg.norm(wr - sh); wr = sh + (wr - sh) * min(1, (BU[b] + BL[b] - 5) / dst); po = nrm(p0 * (1 - w) + nrm(el - (sh + wr) / 2) * w); el = hinge(sh, BU[b], BL[b], wr, po); S.append(sh); E.append(el); H.append(wr); PO.append(po)
    S, E, H = map(np.array, (S, E, H))
    if s < 0:                                              # final review 1: after the hit the club sweeps on: across the chest to his left shoulder and in one arc back to the belt, the speed falls by a fifth a frame and never to nothing
        end = int(OFF_ - 2); g_ = np.array([grasp_at(S[i] - HIP[i], slide(float(i)), float(i)) + HIP[i] for i in range(N + 1)]); v0 = H[HIT] - H[HIT - 1]; WAY = [H[HIT] - v0, H[HIT], H[HIT] + v0 * .30 + [6, 4, 0]] + [np.array(q, float) for q in SWEEP] + [g_[end] + [-40, -70, 60], g_[end]]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(WAY, axis=0), axis=1) ** .7)]; cv = CubicSpline(L, WAY); tt = np.linspace(L[1], L[-1], 1500); pp = cv(tt); al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))]
        st = steps(al[-1], end - HIT)
        print('S at', [(i, S[i].round().astype(int).tolist()) for i in (17, 19, 21, 24, 28, 32, 36)], 'hit wrist', H[HIT].round()); print('reach', [int(np.linalg.norm(q - S[min(N, 18 + 2 * k)])) for k, q in enumerate(WAY[2:])]); print('way after the hit mm', al[-1].round(), 'steps', st.round().astype(int).tolist()); s_ = np.cumsum(st) * al[-1] / st.sum(); H[HIT + 1:end + 1] = np.array([np.interp(s_, al, pp[:, c]) for c in range(3)]).T; H[end + 1:int(OFF_) + 1] = g_[end + 1:int(OFF_) + 1]; ph = B0[HIT][2].T @ PO[HIT]
        for i in range(HIT + 1, N + 1): f = float(i); m_ = np.linalg.norm(H[i] - S[i]); H[i] = S[i] + (H[i] - S[i]) * min(1, (BU[b] + BL[b] - 5) / m_); po = nrm(blend(B0[i][2] @ ph, B0[i][2] @ np.array([-.88, -.05, -.38]), fade(f, HIT, 22))); po = nrm(blend(po, PO[i], fade(f, 31, end))); E[i] = hinge(S[i], BU[b], BL[b], H[i], po)
    ho_ = np.array([fade(f, 4, 8) * fade(f, 38, 34) if s < 0 else fade(f, 3, 7) * fade(f, N - 3, N - 7) for f in F_])[:, None]; E, H = E + (G1(E, .7) - E) * ho_, H + (G1(H, .7) - H) * ho_
    return S, E, H
SWEEP = [(125, -700, 960), (240, -575, 905), (292, -470, 1010), (275, -470, 1150), (195, -535, 1240), (60, -605, 1235), (-90, -620, 1150), (-235, -545, 1040), (-355, -380, 930), (-395, -170, 865)]; KEEP = np.cumprod([.80, .79, .77, .75, .73, .72] + [.70] * 30)
def clear(b, S, E, H, B0, skins):
    """Sleeve and hand out of the belly: sample points along the arm against the skinned trunk; the push is smoothed over time, so nothing jumps."""
    E, H = E.copy(), H.copy(); rad = lambda q: np.interp(q, [0, .5, 1, 1.4], [72, 62, 56, 46]); worst = 0
    for it in range(14):
        dE, dH = np.zeros_like(E), np.zeros_like(H)
        for i in range(N + 1):
            v = skins[i]; T = tor_f; c = v[T].mean(1); n = nrm(np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]])); tr = cKDTree(c)
            for q in (-.45, -.2, 0, .25, .5, .75, 1, 1.35):
                p = E[i] + (H[i] - E[i]) * q if q >= 0 else E[i] + (S[i] - E[i]) * -q; dd, k = tr.query(p, 6); nn = nrm(n[k].mean(0)); sd = ((p - c[k]) * n[k]).sum(1).mean(); need = rad(max(q, 0)) + 6 - sd + (48 * fade(i, 18, 21.5) * fade(i, 38, 34) * min(1, max(q, 0)) if b == 'R_' else 0)      # room for the butt of the club on the way back
               
                if need > 0 and dd[0] < 260: nh = nrm(nn * [1, 1, .35]); a = min(max(q, 0), 1); dE[i] = max((dE[i], nh * need * (1 - .6 * a)), key=np.linalg.norm); dH[i] = max((dH[i], nh * need * (.25 + .75 * a)), key=np.linalg.norm); worst = max(worst, need) if it == 13 else worst
        hold = np.array([(fade(f, 4, 8) * fade(f, 38, 34)) if b == 'R_' else fade(f, 0, 3) * fade(f, N, N - 6) for f in F_])[:, None]; dE, dH = G1(dE, 1.1) * hold, G1(dH, 1.1) * hold; E += dE * .6; H += dH * .6
        for i in range(N + 1): l = np.linalg.norm(H[i] - S[i]); H[i] = S[i] + (H[i] - S[i]) * min(1, (BU[b] + BL[b] - 5) / l); E[i] = hinge(S[i], BU[b], BL[b], H[i], nrm(E[i] - (S[i] + H[i]) / 2))
    if b == 'R_':                                          # the pushes changed the speed: the same way again, in the wanted steps
        e_ = int(OFF_ - 2); kk = np.array([fade(f, 24, 28) * fade(f, e_, e_ - 2) for f in F_])[:, None]; H, E = H + (G1(H, 1.8) - H) * kk, E + (G1(E, 1.8) - E) * kk; f0 = np.arange(HIT, e_ + 1.); tf = np.linspace(HIT, e_, 1200); pp = CubicSpline(f0, H[HIT:e_ + 1])(tf); el_ = CubicSpline(f0, E[HIT:e_ + 1])(tf); al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))]; st = steps(al[-1], e_ - HIT); s_ = np.cumsum(st) * al[-1] / st.sum(); print('after the pushes: way', al[-1].round(), 'steps', st.round().astype(int).tolist())
        for i, x in zip(range(HIT + 1, e_ + 1), s_): H[i] = [np.interp(x, al, pp[:, c]) for c in range(3)]; el = np.array([np.interp(x, al, el_[:, c]) for c in range(3)]); H[i] = S[i] + (H[i] - S[i]) * min(1, (BU[b] + BL[b] - 5) / np.linalg.norm(H[i] - S[i])); E[i] = hinge(S[i], BU[b], BL[b], H[i], nrm(el - (S[i] + H[i]) / 2))
    print(b, 'left inside the belly margin, mm', round(worst, 1)); return E, H
def steps(total, n):                                       # hand steps a frame after the hit: falling by a fifth, then the even way back
    n_ = np.arange(1, n + 1); dec = 9.6 / .03 * KEEP[:n]; hump = np.sin(np.pi * np.clip((n_ - 5.) / (n - 4.), 0, 1)); lo_, hi_ = 0., 400.
    for _ in range(60): c_ = (lo_ + hi_) / 2; st = (dec ** 3 + (c_ * hump) ** 3) ** (1 / 3); lo_, hi_ = (c_, hi_) if st.sum() < total else (lo_, c_)
    return st
def jiggle(p, hz=3.4, z=.38, lim=26):                      # soft belly: a mass on a spring behind its place
    x = p[0].copy(); v = np.zeros(3); w = 2 * pi * hz; o = [np.zeros(3)]; h = 1 / 30 / 8
    for i in range(1, len(p)):
        for s in range(8): q = p[i - 1] + (p[i] - p[i - 1]) * (s + 1) / 8; v += h * (w * w * (q - x) - 2 * z * w * v); x += h * v
        d = x - p[i]; o.append(d * min(1, lim / max(1e-6, np.linalg.norm(d))))
    return np.array(o) * np.array([fade(f, 0, 2) * fade(f, N, N - 6) for f in F_])[:, None]
B0 = [body(i) for i in range(N + 1)]; jig = jiggle(np.array([b[1]['Belly'][0] for b in B0]))
for i, b in enumerate(B0): p, m = b[1]['Belly']; b[1]['Belly'] = (p + jig[i] * [.7, 1, .8], m)
feet_ = []
for f, j, r, pel, pR in B0:
    for s, b in ((-1, 'R_'), (1, 'L_')):
        foot = pos[b + 'Foot'].copy(); fm = rest[b + 'Foot'][1].copy(); foot = rest[b + 'Foot'][0].copy()
        if s > 0: step = fade(f, 7, 15) * fade(f, 38, 29); foot += np.array([26, -205, 0]) * step; foot[2] += 60 * sin(pi * step) ** 1.2      # the left foot lands two frames before the hit
        else:
            pitch = 25 * fade(f, 11, 18) * fade(f, 33, 24); m0 = fm; fm = fm @ X(pitch); foot = foot + m0 @ (I - X(pitch)) @ np.array([0, -170, -104]); foot[2] = sole(b, fm)
        thigh = pel + pR @ (pos[b + 'Thigh'] - pos['Pelvis']); fwd = -fm[:, 1]; knee = hinge(thigh, np.linalg.norm(pos[b + 'Calf'] - pos[b + 'Thigh']), np.linalg.norm(pos[b + 'Foot'] - pos[b + 'Calf']), foot, nrm(fwd * [1, 1, 0])); j[b + 'Thigh'] = (thigh, axis(pos[b + 'Calf'] - pos[b + 'Thigh'], knee - thigh)); j[b + 'Calf'] = (knee, axis(pos[b + 'Foot'] - pos[b + 'Calf'], foot - knee)); j[b + 'Foot'] = (foot, fm); j[b + 'Toe0'] = (foot + fm @ (pos[b + 'Toe0'] - pos[b + 'Foot']), fm)
    cloth(j, pel, pR, 0, 0, False); kb_ = fade(f, 1, 7) * fade(f, N - 1, N - 8)
    for k in range(12):                                    # final review 1: behind, the skirt hangs from the seat; it bent in behind the knees
        for l in range(3): q_ = f'Skirt{k}_{l}'; t_, R_, w_ = newbones.seat(pel, pR, k, l, pos); j[q_] = (blend(j[q_][0], t_, w_ * kb_), turn(j[q_][1], R_, w_ * kb_))
SK = [k for k in names if k.startswith('Skirt')]; si = np.array([names.index(k) for k in SK]); Jr, Wr = np.array(raw_J), np.array(raw_W); robe_f = F[lab[F[:, 0]] == 'Robe']; bootv = np.flatnonzero(np.isin(lab, ['R_Boot', 'L_Boot']) & (V[:, 2] > 150))
def leg_clear(gap=16, r=74, once=1.):                      # each joint of the skirt lies outside the convex outline of both legs at its height; what lacks already in the stand is let be
    def need(j):
        o = []
        for k in SK:
            a, l = k[5:].split('_'); a = int(a) * pi / 6; dv = np.array([sin(a), -cos(a), 0]); p = j[k][0]; h = -1e9
            for b in ('L_', 'R_'):
                pts = [j[b + 'Thigh'][0], j[b + 'Calf'][0], j[b + 'Foot'][0]]; rr = [120, 92, 78]
                for (A_, B_), (r0, r1) in zip(zip(pts, pts[1:]), zip(rr, rr[1:])):
                    for q in np.linspace(0, 1, 9): c = A_ + (B_ - A_) * q; h = max(h, c @ dv + r0 + (r1 - r0) * q) if p[2] - 95 < c[2] < p[2] + 70 else h
            o.append(h + gap - p @ dv)
        return np.array(o)
    n0 = np.maximum(need(B0[0][1]), 0); n = np.array([np.maximum(need(b[1]) - n0, 0) for b in B0]); n = n.reshape(len(n), 12, 3); n[:, :, 2] = np.maximum(n[:, :, 2], .97 * n[:, :, 1]); n[:, :, 1] = np.maximum(n[:, :, 1], .5 * n[:, :, 0]); n = n.reshape(len(n), 36); n = np.maximum(G1(n, 1.2), 0) * np.array([fade(f, 0, 3) * fade(f, N, N - 6) for f in F_])[:, None]; print('skirt joints moved out by at most mm', n.max().round(1), 'in frame', n.max(1).argmax())
    for i, b in enumerate(B0):
        for a_, k in enumerate(SK): a = int(k[5:].split('_')[0]) * pi / 6; b[1][k] = (b[1][k][0] + np.array([sin(a), -cos(a), 0]) * n[i, a_], b[1][k][1])
leg_clear(); skins = [torso(b[1]) for b in B0]; ARM = {}
for b in ('R_', 'L_'): S, E, H = arms(b, B0); E, H = clear(b, S, E, H, B0, skins); ARM[b] = (S, E, H)
def spread(S, E, H, a=12, z=21, rounds=500):              # final review 2: the elbow went 36 cm to the side between two keys while the hand went on evenly. It takes its way on frames a to z in even steps, always on the circle shoulder and wrist leave it
    E = E.copy()
    for _ in range(rounds):
        for i in range(a + 1, z): E[i] = hinge(S[i], BU['R_'], BL['R_'], H[i], nrm(.5 * (E[i - 1] + E[i + 1]) - (S[i] + H[i]) / 2))
    print('elbow steps after spreading, mm', np.linalg.norm(np.diff(E, axis=0), axis=1)[a - 2:z + 2].round().astype(int).tolist()); return E
def rounded(H, ws, a=18, z=36, keep=.010):                 # final review 2: the tip of the club goes round the bottom and back without corners: least bending of its way, near the old directions
    from scipy.optimize import least_squares
    Lt = 508.; w0 = ws.copy(); fr = np.arange(a, z)
    def tip(x): w = w0.copy(); w[a:z] = nrm(w0[a:z] + x.reshape(-1, 3)); return H + w * Lt, w
    def res(x): t, w = tip(x); d2 = np.diff(t[a - 3:z + 3], 2, axis=0); d3 = np.diff(t[a - 3:z + 3], 3, axis=0); return np.r_[(d2 * .010).ravel(), (d3 * .012).ravel(), x * 508 * keep * np.repeat(1 + 3 * np.exp(-(fr - a) / .8), 3)]
    o = least_squares(res, np.zeros(3 * (z - a)), max_nfev=60); return tip(o.x)[1]
S_, E_, H_ = ARM['R_']; ARM['R_'] = (S_, spread(S_, E_, H_), H_); ws = rounded(H_, ws)
out = []
for i, (f, j, r, pel, pR) in enumerate(B0):
    for s, b in ((-1, 'R_'), (1, 'L_')):
        S, E, H = (a[i] for a in ARM[b]); d = nrm(H - E); E = H - d * BL[b]; S = E + (S - E) / np.linalg.norm(S - E) * BU[b]; clav = j['Spine2'][0] + r @ (pos[b + 'Clavicle'] - pos['Spine2']); up = fade((r.T @ (E - S))[2], -165, 75); j[b + 'Clavicle'] = (clav, r @ Y(-s * 10 * up)); bu, bf = nrm(pos[b + 'Forearm'] - pos[b + 'UpperArm']), nrm(pos[b + 'Hand'] - pos[b + 'Forearm']); um = r @ axis(bu, r.T @ nrm(E - S)); fm = axis(um @ bf, d) @ um; hm = axis(down, d)
        if s < 0:
            k_ = fade(f, 0, ON) * fade(f, N, OFF_); hm = orient(d, ws[i], wlim(f)); held = hm; hm = turn(rest['R_Hand'][1], hm, k_)
        else: hm = turn(rest['L_Hand'][1], turn(hm, fm @ (rest['L_Forearm'][1].T @ rest['L_Hand'][1]), 1.), fade(f, 0, 4) * fade(f, N, N - 4))
        for k in ('UpperArmRoll', 'Elbow', 'ForearmRoll', 'ForearmMid'): j[b + k] = (E, fm)
        j[b + 'UpperArm'] = (S, um); j[b + 'Forearm'] = (E, fm); tw = Rot.from_matrix(hm @ fm.T).as_rotvec(); j[b + 'ForearmTwist'] = ((E + H) / 2, Rot.from_rotvec(d * (d @ tw) * .78).as_matrix() @ fm); j[b + 'Hand'] = (H, hm)
        fingers(j, b, fade(f, .8, ON) * fade(f, N - 1, OFF_) if s < 0 else .25 * fade(f, 3, 9) * fade(f, 40, 32), 0)
        if s < 0:
            Rt, ct = tilted(f); c0 = ct + HIP[i] + Rt[:, 2] * slide(f); in_hand = fade(f, ON - 1, ON + .5) * fade(f, OFF_ + 1, OFF_ - .5); kc = fade(f, ON + 1.2, ON + 3.6) * fade(f, OFF_ - 1.2, OFF_ - 3.4); j['Club'] = (blend(c0, H + held @ OFF, in_hand), swing(Rt, held @ X(90), kc))      # the club stays in its ring until the closed hand has it
    out.append(np.array([np.block([[j[k][1], j[k][0][:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]) for k in names]))
M = np.array(out); sleeve_roll(M); 
for a_, w_ in ((0, [fade(f, 7, 0) for f in F_]), (N, [fade(f, N - 7, N) for f in F_])):      # what the solved legs differ from the stand is given back over 7 frames, or the knees jump at both ends
    dp = old[:, :3, 3] - M[a_, :, :3, 3]; dr = Rot.from_matrix(old[:, :3, :3] @ M[a_, :, :3, :3].transpose(0, 2, 1)).as_rotvec(); print('stand minus solved, mm', np.linalg.norm(dp, axis=1).max().round(1), names[np.linalg.norm(dp, axis=1).argmax()])
    for i in range(N + 1): M[i, :, :3, 3] += dp * w_[i]; M[i, :, :3, :3] = Rot.from_rotvec(dr * w_[i]).as_matrix() @ M[i, :, :3, :3]
M[0] = M[-1] = old
# ---- to local channels, in the order of accepted.py
def local(M):
    gl = np.tile(np.eye(4), (len(M), len(names), 1, 1)); gl[:, :, :3, :3] = np.einsum('ab,fnbc,cd->fnad', C.T, M[:, :, :3, :3], C); gl[:, :, :3, 3] = M[:, :, :3, 3] @ C * .001; o = []
    for i, k in enumerate(names):
        L = gl[:, i] if par[k] is None else np.linalg.inv(gl[:, names.index(par[k])]) @ gl[:, i]; q = Rot.from_matrix(L[:, :3, :3]).as_quat(); [q.__setitem__(a, -q[a]) for a in range(1, len(q)) if q[a] @ q[a - 1] < 0]; o += [L[:, :3, 3], q]
    return o
src = np.load(P / 'work/approved.npz'); now = np.load(P / 'work/clips_claude.npz') if (P / 'work/clips_claude.npz').exists() else src; chk = local(matrices('Hit')); err = max(np.abs(a - now[f'Hit_{i}']).max() if i % 2 == 0 else (1 - np.abs((a * now[f'Hit_{i}']).sum(1))).max() for i, a in enumerate(chk) if f'Hit_{i}' in now.files); assert err < 1e-5, err; print('conversion checked on the clip Hit, largest difference', err)
new = {k: src[k] for k in src.files if not k.startswith('Attack_')} | {f'Attack_{i}': a.astype('f4') for i, a in enumerate(local(M))}; keep = {k: new[k] for k in src.files}; np.savez_compressed(ARG[1], **keep); np.save(str(ARG[1])[:-4] + '_M.npy', M); print('written', ARG[1], 'frames', N + 1)
