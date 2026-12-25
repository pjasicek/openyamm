# the attack, run from clips_set.py: hand to the waist, knife out of the waistband and up beside the head, slash from her upper right down across the front, knife back, hand home.
# Body and left arm come from the donor; the right hand is led by the knife: keys of the grip's middle, the point's direction and the edge's direction, from the pelvis's own way.
EN = lambda k, v: float(os.environ.get('AT_' + k, v)); TG, TD, TB, TE = .1333, .20, 1.0333, 1.2667                    # the fist closes on the tucked knife; blade out of the cloth; back in the waistband; end
D_, clip = don('slash'); R, root, t = D_.get(clip, [(0, 0), (.1333, .05), (.2667, .17), (.40, .29), (.4667, .35), (.60, .47), (.9, .70), (TE, .9)]); n = len(t)
R = calm(R, T0, keys(t, [(0, .6), (.2, .35), (.65, .35), (1., .75), (TE, 1)])); R = calm(R, ('B_Neck', 'B_Head'), keys(t, [(0, .8), (.2, .55), (.7, .55), (1., .8), (TE, 1)]))
R = np.stack([smoothR(R[:, j_], .8) for j_ in range(len(NM))], 1); ph = smoothR(R[:, ix['B_L_Hand']], 1.2)
turn = np.radians(keys(t, [(0, 0), (.1333, -4), (.2667, -16), (.40, EN('T1', 30)), (.4667, EN('T2', 46)), (.60, 36), (.80, 10), (1., 0), (TE, 0)], 1.)); bow = np.radians(keys(t, [(0, 0), (.1333, 4), (.2667, -5), (.40, 8), (.4667, 15), (.60, 17), (.80, 6), (1., 3), (TE, 0)], 1.))      # turn to her left and bow, on top of the donor
KIN = [j_ for j_ in range(len(NM)) if not any(x in NM[j_] for x in ('Thigh', 'Calf', 'Foot', 'Toe', 'Pelvis', 'Skirt', 'Neck', 'Head', 'Braid', 'Ear'))]
for j_ in KIN: k_ = .5 if NM[j_] == 'B_Spine' else 1; R[:, j_] = rz(turn * k_) @ rx(bow * k_) @ R[:, j_]
for x, k_ in (('B_Neck', .55), ('B_Head', .22)): R[:, ix[x]] = rz(turn * k_) @ rx(bow * k_) @ R[:, ix[x]]
R[:, ix['B_Pelvis']] = rz(turn * .35) @ R[:, ix['B_Pelvis']]
fwd = keys(t, [(0, 0), (.1333, .010), (.2667, .015), (.40, -.110), (.4667, -.165), (.60, -.170), (.80, -.095), (1.0, -.012), (1.12, 0), (TE, 0)], 1.); dip = keys(t, [(0, 0), (.2667, -.006), (.4667, -.046), (.60, -.050), (.85, -.012), (1.05, 0), (TE, 0)], 1.); side = keys(t, [(0, 0), (.25, -.020), (.4667, -.012), (.62, .004), (1., 0), (TE, 0)], 1.); rootA = r0s + np.stack([side, fwd, dip], 1)
STEP = keys(t, [(0, 0), (.20, 0), (.3667, -.230), (.78, -.230), (.9667, 0), (TE, 0)], .7); UP = keys(t, [(0, 0), (.20, 0), (.2833, .055), (.3667, 0), (.78, 0), (.8733, .030), (.9667, 0), (TE, 0)], .5)      # her right foot steps to the victim and back
HEEL = np.radians(keys(t, [(0, 0), (.30, 0), (.4667, 24), (.66, 26), (.9, 0), (TE, 0)], .8)); LFT = {'R': (np.stack([0 * STEP, STEP, UP], 1), 0 * t + np.radians(-4) * ss(.24, .33, t) * (1 - ss(.35, .42, t))), 'L': (np.stack([0 * t, -.030 * np.sin(HEEL), .098 * np.sin(HEEL)], 1), HEEL)}
wS = ends(R.copy(), rootA, t, .10, .24)[2]
for j_ in range(len(NM)): R[:, j_] = mix(R[:, j_], R0s[j_], wS)
for it in range(3): Q_ = plant(R.copy(), rootA, LFT); [LFT.__setitem__(s, (LFT[s][0] + np.outer(np.maximum(.001 - low(Q_, rootA, np.nonzero(SOLE & np.char.endswith(PT, '.' + s))[0]), 0), [0, 0, 1.]), LFT[s][1])) for s in 'LR']
R = plant(R, rootA, LFT); KRt, Kpt = tucked(R, r.fk(R, rootA)); f_ = lambda x: int(round(x * 30))
def KQ(x, y): x = unit(np.array(x, float)); y = np.array(y, float); y = unit(y - x * (x @ y)); return np.stack([x, y, np.cross(x, y)], 1)
ab = lambda f, q: KRt[f_(f)][:, 0] * -q + Kpt[f_(f)]           # the place along the blade above the tucked one
KEY = [(TG, Kpt[f_(TG)], KRt[f_(TG)]), (TD, ab(TD, .165) + [-.075, -.060, -.010], KQ(KRt[f_(TD)][:, 0] + [-.15, -.1, 0], KRt[f_(TD)][:, 1])), (.2667, [-.275, -.145, 1.330], KQ([-.62, -.05, -.70], [-.1, -.85, .40])), (.3333, [-.262, -.120, 1.500], KQ([-.80, .20, -.45], [-.15, -.45, .85])),
       (.40, [-.140, -.490, 1.395], KQ([-.55, -.75, -.10], [.40, -.50, -.40])), (.4267, [EN('X1', .04), -.650, 1.265], KQ([-.22, -.95, -.10], [.70, -.25, -.45])), (.4567, [EN('X2', .10), EN('Y2', -.725), 1.145], KQ([-.02, -.99, -.10], [.80, -.05, -.45])), (.5333, [.170, -.600, 1.030], KQ([.08, -.72, -.68], [.88, -.20, -.30])), (.60, [.200, -.430, .960], KQ([.26, -.28, -.92], [.85, -.40, -.10])),
       (.70, [.050, -.500, 1.040], KQ([.12, -.02, -.99], [.35, -.92, 0])), (.80, [-.170, -.420, 1.080], KQ([.0, .10, -.99], [-.05, -.98, -.08])), (.9333, ab(.9333, .165) + [-.062, -.050, -.010], KRt[f_(.9333)]), (TB, Kpt[f_(TB)], KRt[f_(TB)])]
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.spatial.transform import RotationSpline
kt = np.array([k[0] for k in KEY]); hold = (t > TG - .001) & (t < TB + .001); th = t[hold]; kp = np.stack([PchipInterpolator(kt, [k[1][c] for k in KEY])(th) for c in range(3)], 1); kR = RotationSpline(kt, Ro.from_matrix([k[2] for k in KEY]))(th).as_matrix()
kp[1:-1] = (.18 * kp[:-2] + .64 * kp[1:-1] + .18 * kp[2:])
HRk, Hpk = kR @ GR.GM.T, None; Hpk = kp - np.einsum('nab,b->na', HRk, GR.Gp); ih = ix['B_R_Hand']; i0, i1 = np.flatnonzero(hold)[[0, -1]]
H0 = r.fk(R, rootA)[:, ih]; HT = H0.copy(); HO = R[:, ih].copy(); HT[hold] = Hpk; HO[hold] = HRk; ha = keys(t, [(0, 0), (TG, 1)], 0); hb = keys(t, [(0, 0), (TB, 1), (TE, 0)], 0)
for f in range(i0): u = ss(0, TG, t[f]); HT[f] = H0[0] * (1 - u) + Hpk[0] * u + np.array([-.055, -.030, .0]) * math.sin(math.pi * u); HO[f] = mix(R0s[ih][None], HRk[0], np.array([u]))[0]
for f in range(i1 + 1, n): u = 1 - ss(TB, TE, t[f]); HT[f] = r0s @ np.eye(3) * 0 + r.fk(R0s[None], r0s[None])[0, ih] * (1 - u) + Hpk[-1] * u + np.array([-.055, -.030, .0]) * math.sin(math.pi * u); HO[f] = mix(R0s[ih][None], HRk[-1], np.array([u]))[0]
def swivel(R, HT, HO, fixed):
    """the elbow goes where the wrist bends least, a steady path over the clip"""
    A = np.radians(np.arange(0, 360, 5)); S = r.fk(R, rootA)[:, ix['B_R_UpperArm']]; d = unit(HT - S); a = unit(np.cross(d, [0, 0, 1.])); b = np.cross(d, a); C = []; Es = []
    c0 = r.par[ix['B_R_UpperArm']]; tw = BR[c0].T @ BR[ix['B_R_UpperArm']]
    for q in A:
        pl = a * math.cos(q) + b * math.sin(q); Q = arm(R.copy(), rootA, 'R', HT, pl); E = r.fk(Q, rootA)[:, ix['B_R_Forearm']]; Q[:, ih] = HO; bk, sd_, ro_ = bend_of(Q, 'R'); X_ = np.einsum('nba,nb->na', R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T, E - S)
        C.append((bk / 45) ** 4 + (sd_ / 28) ** 2 + (np.maximum(np.abs(ro_) - 40, 0) / 40) ** 2 + np.maximum(X_[:, 0] + .02, 0) * 40 + np.maximum(X_[:, 2] - .06, 0) * 25); Es.append(pl)
    C, Es = np.array(C).T, np.array(Es).transpose(1, 0, 2); m = len(A); dA = np.abs((np.arange(m)[:, None] - np.arange(m)[None] + m // 2) % m - m // 2) * 5.; J = C[0] + 0; B = []
    for f in range(1, len(C)): G = J[:, None] + (dA / 26) ** 2; k = G.argmin(0); B.append(k); J = G[k, np.arange(m)] + C[f]
    k = [int(J.argmin())]; [k.append(int(b_[k[-1]])) for b_ in B[::-1]]; k = np.array(k[::-1]); po = Es[np.arange(len(k)), k]; return gaussian_filter1d(po, 1., axis=0, mode='nearest')
WB = ss(.32, .39, t) * (1 - ss(.55, .62, t))                     # at the blow forearm, hand and knife are close to one line
def ease(v, lo, hi, k=6.): m, h = (lo + hi) / 2, (hi - lo) / 2; u = np.abs(v - m); return m + np.sign(v - m) * np.where(u < h - k, u, h - k + k * np.tanh((u - h + k) / k))
def limited(R, HO, wide=0.):
    """the hand no further from the forearm than a wrist goes; the blade follows the hand"""
    Q = R.copy(); Q[:, ih] = HO; b, c, _ = bend_of(Q, 'R'); e = -Q[:, ix['B_R_Forearm']][:, :, 0]; m = HO[:, :, 2]; g = -unit(m - e * (m * e).sum(1)[:, None]); b, c = np.radians(ease(b, -34 + 18 * WB, 40 - 10 * WB + wide))[:, None], np.radians(ease(c, -32 + EN('C', 4) * WB, 32 - 14 * WB + wide))[:, None]; eh = np.cos(b) * e + np.sin(b) * g; m = -(np.cos(b) * g - np.sin(b) * e); eh = np.cos(c) * eh + np.sin(c) * np.cross(m, eh); return set_hand(Q, 'R', eh, m)[:, ih]
HK = HO.copy(); wt = np.maximum(1 - ss(TG, TG + .05, t), ss(TB - .08, TB, t))
def near_tuck(Q_):
    """at the waistband the hand comes to the knife as it lies there, but the wrist stays within its limits"""
    H_ = mix(Q_, HK, wt); return mix(limited(arm(R.copy(), rootA, 'R', HT, po), H_, 3.), HK, np.maximum(1 - ss(TG, TG + .03, t), ss(TB - .03, TB, t)))
for it in range(4): po = swivel(R, HT, HO, None); Q_ = limited(arm(R.copy(), rootA, 'R', HT, po), HK); Q_ = smoothR(Q_, .7); HO = near_tuck(Q_)
po0 = pole_of(np.repeat(R0s[None], n, 0), np.repeat(r0s[None], n, 0), 'R'); wP = np.maximum(1 - ss(0, .12, t), ss(TB + .03, TE, t)); po = unit(po) * (1 - wP[:, None]) + unit(po0) * wP[:, None]
closed = ss(TG - .14, TG + .01, t) * (1 - ss(TB, TB + .15, t)); reach = ss(.02, .09, t) * (1 - ss(TB + .06, TB + .16, t))
def solveA(R):
    k_ = keys(t, [(0, 0), (.25, .5), (.95, .5), (TE, 0)])[:, None]; dr = unit(-ph[:, :, 2] * k_ + unit(np.array(DS['L'], float)) * (1 - k_)); R = hand(R, 'L', dr, BK['L'], 0); R = fingers(R, 'L', curls(t, [(0, CU['L']), (.3, OPEN + 6), (.6, OPEN), (1.1, CU['L'])]))
    R = arm(R, rootA, 'R', HT, po); R[:, ih] = HO; R = fingers(R, 'R', CU['R'] + (OPEN - CU['R']) * reach[:, None, None]); GR.fist(R, closed); return twists(R)
wL = np.maximum(1 - ss(0, .3, t), ss(.85, TE - .03, t)); HL = r.fk(R, rootA)[:, ix['B_L_Hand']]
R = solveA(R); wG = np.maximum(1 - ss(TG + .05, TG + .13, t), ss(TB - .09, TB - .03, t))
for it in range(14):                                            # the knife hand and its forearm keep off the body between draw and sheathing
    dh, nh = depth(R, rootA, 'R', HV['R'], CORE, .010); df, nf = depth(R, rootA, 'R', FORE['R'], CORE, .006); dv = gaussian_filter1d((nh * dh[:, None] + nf * df[:, None]) * (1 - wG)[:, None], 1.6, axis=0, mode='nearest') * 1.5 * (1 - wG)[:, None]
    if max((dh * (wG < .5)).max(), (df * (wG < .5)).max()) < .0015: break
    HT = HT + dv; po = swivel(R, HT, HO, None); Q_ = smoothR(limited(arm(R.copy(), rootA, 'R', HT, po), HK), .7); HO = near_tuck(Q_); po = unit(po) * (1 - wP[:, None]) + unit(po0) * wP[:, None]; R = solveA(R)
print('   knife hand / forearm still short of clear mm', round(1000 * float((dh * (wG < .5)).max()), 1), round(1000 * float((df * (wG < .5)).max()), 1), 'after', it, 'rounds'); R = guard(R, rootA, solveA, wL, sides='L')
for j_ in range(len(NM)):
    if NM[j_].startswith('B_L_') and not any(x in NM[j_] for x in ('Thigh', 'Calf', 'Foot', 'Toe')): R[:, j_] = mix(R[:, j_], R0s[j_], np.maximum(1 - ss(0, .10, t), ss(TE - .12, TE, t)))
exec((P / 'scripts/clip_attack_end.py').read_text())
p = r.fk(R, rootA); KRa, Kpa = tucked(R, p); g_ = GR.in_hand(R, p); KE = knife_end(g_); KRa[hold], Kpa[hold] = KE[0][hold], KE[1][hold]; report('Attack', R, rootA, t); CL['Attack|KR'], CL['Attack|Kp'] = KRa, Kpa; CL['Attack|hold'] = np.array([TG, TB])
bk, sd_, ro_ = bend_of(R, 'R'); tip = Kpa + KRa[:, :, 0] * KN.parts(False)['Blade'][0][:, 0].max(); v_ = np.gradient(tip, axis=0) * 30
j0 = np.abs(g_[1][i0] - tucked(R, p)[1][i0]).max() * 1000, np.abs(g_[1][i1] - tucked(R, p)[1][i1]).max() * 1000; print('   knife jump at the grab / at the sheathing mm', np.round(j0, 2), 'deg', [round(float(np.degrees(np.linalg.norm(Ro.from_matrix(g_[0][k].T @ tucked(R, p)[0][k]).as_rotvec()))), 2) for k in (i0, i1)])
for f in range(n): print(f'   {f:2} {t[f]:.2f}s wrist {bk[f]:4.0f} {sd_[f]:4.0f} {ro_[f]:4.0f}  blade against ahead {np.degrees(np.arccos(np.clip(-KRa[f, 1, 0], -1, 1))):4.0f}  tip x {tip[f, 0]:5.2f} ahead {-tip[f, 1]:5.2f} z {tip[f, 2]:4.2f}  m/s ahead {-v_[f, 1]:5.1f} left {v_[f, 0]:5.1f} up {v_[f, 2]:5.1f}  hand misses {1000 * np.linalg.norm(p[f, ih] - HT[f]):3.0f} mm')
