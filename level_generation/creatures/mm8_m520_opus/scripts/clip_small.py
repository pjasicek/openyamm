# hit and fidget, run from clips.py: keyed on planted feet after the sprite (HIa-e, FIa-e)
CL_ = ('B_L_Clavicle', 'B_R_Clavicle')
def body_keys(t, PIT, YAW=None, ROLL=None, sm=1.):
    """his standing pose with trunk, neck and head pitched (degrees, + forward), turned (+ = to his left) and rolled over time"""
    R = np.repeat(R0s[None], len(t), 0)
    for b, ks in PIT.items():
        a = np.radians(keys(t, ks, sm)); y = np.radians(keys(t, YAW[b], sm)) if YAW and b in YAW else 0 * t; o = np.radians(keys(t, ROLL[b], sm)) if ROLL and b in ROLL else 0 * t
        for j_ in [ix[b]] + ([ix[x] for x in CL_] if b == 'B_Spine1' else []): R[:, j_] = rz(y) @ ry(o) @ rx(a) @ R[:, j_]
    return R
def arms_to(R, root, t, HT, PL_, DO, BA, CU_, keep, core=True):
    """hands to offsets from their shoulders; dors, back-bend and curls keyed; keep: share of the standing pose"""
    for s in 'LR':
        if s in HT: R = arm(R, root, s, r.fk(R, root)[:, ix[f'B_{s}_UpperArm']] + keys(t, HT[s], 1.), keys(t, PL_[s], 1.))
    def solve(Q):
        for s in HT:
            Q = fingers(hand(Q, s, unit(keys(t, DO[s], 1.2)), keys(t, BA[s], 1.), 0), s, curls(t, CU_[s], 1.))
            for j_ in kin(f'B_{s}_UpperArm'): Q[:, j_] = mix(Q[:, j_], R0s[j_], keep)
        return twists(Q)
    R = solve(R); return guard(R, root, solve, keep, sides=''.join(HT)) if core else R
def close_up(name, R, root, t):
    for j_ in range(len(NM)): R[0, j_] = R0s[j_]; R[-1, j_] = R0s[j_]
    report(name, R, root, t); print('   feet mm', [(1e3 * low(CL[name + '|R'], root, SOLES[s])).round().astype(int).tolist()[::3] for s in 'LR'], 'fastest turn of a trunk joint deg a frame', {b[2:]: round(float(np.degrees(np.linalg.norm((Ro.from_matrix(R[1:, ix[b]]) * Ro.from_matrix(R[:-1, ix[b]]).inv()).as_rotvec(), axis=1)).max()), 1) for b in ('B_Pelvis', 'B_Spine1', 'B_Head')})
O0 = {s: H0[ix[f'B_{s}_Hand']] - H0[ix[f'B_{s}_UpperArm']] for s in 'LR'}
if W_('Hit'):
    TE = .6333; n = 20; t = np.linspace(0, TE, n); K = lambda a, b, c: [(0, 0), (.10, a), (.18, b), (.30, c), (.42, c * .35), (.56, 0), (TE, 0)]
    R = body_keys(t, {'B_Pelvis': K(-7, -9, -7), 'B_Spine': K(-15, -21, -17), 'B_Spine1': K(-22, -33, -27), 'B_Neck': K(-24, -42, -35), 'B_Head': K(-24, -50, -42)}, {'B_Spine1': K(-6, -9, -5), 'B_Neck': K(-5, -8, -4), 'B_Head': K(-4, -6, -3)}, sm=.7)
    root = r0s + keys(t, [(0, [0, 0, 0]), (.10, [0, .020, -.018]), (.18, [-.004, .030, -.034]), (.30, [-.004, .022, -.028]), (.46, [0, .006, -.006]), (.58, [0, 0, 0]), (TE, [0, 0, 0])], .7); root[0] = root[-1] = r0s; R = plant(R, root); keep = np.maximum(1 - ss(0, .06, t), ss(TE - .10, TE, t))
    R = arms_to(R, root, t, {'L': [(0, O0['L']), (.10, O0['L'] + [.10, -.10, .13]), (.18, [.40, -.17, -.19]), (.28, [.38, -.20, -.18]), (.42, [.31, -.17, -.33]), (.56, O0['L']), (TE, O0['L'])], 'R': [(0, O0['R']), (.10, O0['R'] + [-.10, -.10, .14]), (.18, [-.41, -.14, -.16]), (.28, [-.36, -.25, -.08]), (.42, [-.31, -.22, -.27]), (.56, O0['R']), (TE, O0['R'])]},
                {'L': [(0, PO['L']), (.18, [.3, .8, -.5]), (.4, [.3, .9, -.2]), (TE, PO['L'])], 'R': [(0, PO['R']), (.18, [-.3, .8, -.5]), (.4, [-.3, .9, -.2]), (TE, PO['R'])]}, {'L': [(0, DS['L']), (.18, [.45, .85, .0]), (.32, [.6, .75, .15]), (.54, DS['L']), (TE, DS['L'])], 'R': [(0, DS['R']), (.18, [-.45, .85, .0]), (.32, [-.7, .60, .2]), (.54, DS['R']), (TE, DS['R'])]},
                {s: [(0, BK[s]), (.16, 20), (.32, 10), (TE, BK[s])] for s in 'LR'}, {s: [(0, LOOSE), (.14, LOOSE * .2 - 4), (.30, LOOSE + 14), (.50, LOOSE), (TE, LOOSE)] for s in 'LR'}, keep); close_up('Hit', R, root, t)
if W_('Fidget'):
    # he lifts the right hand open before his chest, looks at it, clenches it before his face, holds, and lets the arm swing down
    TE = 2.8; n = 85; t = np.linspace(0, TE, n); K = lambda m, e=0.: [(0, 0), (.45, m * .5), (.95, m), (1.75, m), (2.15, e), (2.5, 0), (TE, 0)]
    R = body_keys(t, {'B_Pelvis': K(2), 'B_Spine': K(4), 'B_Spine1': K(6), 'B_Neck': [(0, 0), (.35, 7), (.80, 12), (1.55, 10), (1.95, 2), (2.4, 0), (TE, 0)], 'B_Head': [(0, 0), (.35, 10), (.80, 15), (1.25, 10), (1.65, 9), (2.0, 0), (2.4, 0), (TE, 0)]}, {'B_Pelvis': K(2), 'B_Spine': K(4), 'B_Spine1': K(8, -3), 'B_Neck': K(3, 0), 'B_Head': K(-3, 2)}, {'B_Pelvis': K(-2), 'B_Spine1': K(2), 'B_Head': K(3)}, 2.6)
    root = r0s + keys(t, [(0, [0, 0, 0]), (.5, [.022, .0, -.006]), (1.0, [.040, -.006, -.012]), (1.7, [.040, -.006, -.012]), (2.25, [.008, 0, -.002]), (2.6, [0, 0, 0]), (TE, [0, 0, 0])], 3.); root[0] = root[-1] = r0s; R = plant(R, root); keep = np.maximum(1 - ss(0, .22, t), ss(TE - .30, TE - .02, t)); OPEN = LOOSE * .25 - 3
    R = arms_to(R, root, t, {'R': [(0, O0['R']), (.18, O0['R'] + [.0, -.06, .03]), (.45, [-.07, -.33, -.27]), (.72, [.08, -.395, -.16]), (1.02, [.115, -.360, -.055]), (1.25, [.115, -.335, -.020]), (1.65, [.112, -.335, -.022]), (1.90, [-.02, -.36, -.13]), (2.12, [-.20, -.30, -.28]), (2.36, [-.31, -.10, -.41]), (2.6, O0['R']), (TE, O0['R'])]}, {'R': [(0, PO['R']), (.45, [-.6, .75, -.3]), (.9, [-.75, .25, -.65]), (1.7, [-.75, .25, -.65]), (2.1, [-.7, .6, -.3]), (2.5, PO['R']), (TE, PO['R'])]},
                {'R': [(0, DS['R']), (.35, [-.75, -.45, .30]), (.72, [-.35, -.85, -.35]), (1.1, [-.10, -.98, -.05]), (1.7, [-.12, -.97, .05]), (2.05, [-.75, -.50, .40]), (2.45, DS['R']), (TE, DS['R'])]}, {'R': [(0, BK['R']), (.7, 8), (1.1, -8), (1.7, -10), (2.1, 4), (TE, BK['R'])]}, {'R': [(0, LOOSE), (.45, OPEN), (.95, OPEN), (1.18, FIST), (1.72, FIST), (2.10, LOOSE), (TE, LOOSE)]}, keep, core=True); 
    keepL = 0 * t + 1.; R = arm(R, root, 'L', r.fk(R, root)[:, ix['B_L_UpperArm']] + O0['L'], PO['L']); R = twists(rest(R, 'L')); close_up('Fidget', R, root, t)
