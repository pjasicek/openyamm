"""Bare form of trunk, neck, arms, hands, legs, feet and tail as distance fields (symmetric, sculpted on his left side x > 0). q = (|x|, forward, z)."""
from sdf import *
from joints import J, L, TAIL
qf = lambda v: np.array([v[0], -v[1], v[2]], float)        # joint (Blender axes) -> (x, forward, z)
j = {k: qf(v) for k, v in J.items()}; l = {k: qf(v) for k, v in L.items()}
sp = lambda p: np.c_[np.abs(p[:, 0]), -p[:, 1], p[:, 2]]
BACK = (0, -1, .55)
# forward, z, half width, towards the back, towards the belly, power
TRUNK = Tube([(0, -.122, .845, .118, .085, .085, 2.3), (0, -.122, .905, .134, .100, .092, 2.3), (0, -.122, .985, .120, .098, .082, 2.2), (0, -.096, 1.085, .132, .114, .098, 2.2), (0, -.040, 1.195, .150, .140, .110, 2.25),
              (0, .035, 1.285, .153, .150, .108, 2.3), (0, .115, 1.345, .128, .134, .100, 2.2), (0, .190, 1.375, .102, .110, .096, 2.1), (0, .260, 1.392, .087, .092, .090, 2.1), (0, .315, 1.400, .080, .080, .086, 2.1)], BACK)


def trunk(q):
    d = TRUNK(q)
    x, y, z = q.T
    d = smin(d, egg(q, (.070, .098, 1.232), (.072, .026, .060), [[1, .10, .10], [-.25, .68, -.72], [0, 0, 1]]), .060)          # flat chest plate
    d = smin(d, egg(q, (.088, -.062, 1.352), (.054, .032, .085), [[1, -.30, .25], [.35, -.66, .72], [0, 0, 1]]), .060)              # shoulder blade
    d = smin(d, cone(q, (.060, .075, 1.405), (.215, .085, 1.375), .044, .040), .060)                                          # trapezius to the shoulder
    d = smin(d, cone(q, (.030, .165, 1.345), (.050, .275, 1.345), .030, .026), .040)                                          # neck muscles down to the breast bone
    d = cut(d, cone(q, (0, .205, 1.262), (0, .235, 1.325), .008, .012), .030)                                                  # pit of the throat
    d = cut(d, cone(q, (.022, .150, 1.352 - .075), (.150, .130, 1.352 - .020), .004, .003), .025)                              # under the collar bone
    d = smin(d, egg(q, (.070, -.190, .885), (.062, .055, .072)), .040)                                                          # seat
    return d


ARMUP = (0, .35, 1)
S_, E_, H_ = l['UpperArm'], l['Forearm'], l['Hand']
ua, fa = unit(E_ - S_), unit(H_ - E_)
Ap = lambda t: S_ + (E_ - S_) * t
Fp = lambda t: E_ + (H_ - E_) * t
# the bend of the elbow is rounded on the inside; radii: thin and sinewy
out = unit(np.cross(ua, fa))                                                                                                   # axis of the elbow
ARM = Tube([(*Ap(-.02), .052, .054, .054), (*Ap(.18), .050, .052, .050), (*Ap(.42), .042, .046, .044), (*Ap(.70), .037, .041, .040), (*Ap(.95), .035, .038, .038), (*(E_ + .012 * unit(fa - ua)), .034, .036, .038), (*Fp(.06), .035, .037, .038),
           (*Fp(.22), .038, .038, .037), (*Fp(.45), .034, .033, .033), (*Fp(.72), .027, .0255, .0255), (*Fp(.93), .0255, .0215, .0215), (*Fp(1.02), .0255, .0215, .0215)], out, n=220)
ARM.w, ARM.u, ARM.d = ARM.w * 1.07, ARM.u * 1.07, ARM.d * 1.07      # measured against the sprite
# hand: X along the fingers, Z back of the hand, Y to the thumb
HX = unit(fa + np.array([-.06, .05, -.10])); HZ = unit(np.array([.86, .05, .50]) - np.array([.86, .05, .50]) @ HX * HX); HY = np.cross(HZ, HX) * -1      # left hand, (x, forward, z) is a left-handed set
if HY[2] < 0: HY = -HY
HAND = np.stack([HX, HY, HZ])
hw = lambda p: H_ + np.asarray(p, float) @ HAND                                                                                # hand -> body
def finger(base, spread, curl, seg):
    """points of a finger in the hand's frame: base, joints, tip"""
    p, a = [np.asarray(base, float)], 0.
    for c, s in zip(curl, seg):
        a += np.radians(c); d = np.array([np.cos(a) * np.cos(spread), np.cos(a) * np.sin(spread), -np.sin(a)]); p.append(p[-1] + d * s)
    return np.array(p)
FING = {'1': finger((.088, .0250, .0005), np.radians(9), (12, 24, 20), (.047, .034, .024)), '2': finger((.092, .0010, .0030), np.radians(0), (12, 26, 20), (.051, .037, .025)), '4': finger((.084, -.0235, -.0005), np.radians(-10), (14, 26, 20), (.044, .032, .023))}
TH = np.array([[.024, .024, -.010], [.055, .050, -.024], [.081, .066, -.034], [.101, .074, -.043]]); FING['0'] = TH
FR = {'1': (.0123, .0108, .0095, .0082), '2': (.0127, .0112, .0099, .0086), '4': (.0119, .0105, .0092, .0079), '0': (.0146, .0122, .0107, .0093)}
def hand(q):
    h = (q - H_) @ HAND.T
    X, Y, Z = h.T
    PALM = [(-.012, 0, 0, .0245, .0205, .0205, 2.2), (.012, .001, -.001, .0270, .0190, .0205, 2.3), (.040, .002, -.001, .0340, .0165, .0205, 2.5), (.068, .001, .000, .0365, .0140, .0180, 2.6), (.090, .000, .001, .0350, .0115, .0140, 2.6), (.100, 0, 0, .0300, .0085, .0105, 2.4)]
    global _PT
    if _PT is None: _PT = Tube(PALM, (0, 0, 1))
    d = _PT(h)
    d = smin(d, egg(h, (.040, .024, -.013), (.032, .0165, .0150), [[.80, .55, -.22], [-.55, .83, 0], [.2, .1, 1]]), .014)       # ball of the thumb
    d = smin(d, egg(h, (.034, -.021, -.012), (.034, .0125, .0130)), .012)                                                       # little-finger side
    for k in '1240':
        P, r = FING[k], FR[k]
        for i in range(3):
            a, b = P[i], P[i + 1]
            seg = cone(h, a, b, r[i], r[i + 1] * .97)
            m = (a + b) / 2
            seg = smin(seg, egg(h, m + [0, 0, -.35 * r[i]], (np.linalg.norm(b - a) * .40, r[i] * .86, r[i] * .80), frame_of(b - a)), .006)          # pads on the palm side
            d = smin(d, seg, .012 if i == 0 else .0045)
            if i < 3: d = smin(d, egg(h, a + up_of(b - a) * r[i] * .42, (r[i] * .95, r[i] * .98, r[i] * .80), frame_of(b - a)), .0060)                   # knuckles
    for k in '124':                                                                                                             # sinews on the back of the hand
        d = smin(d, cone(h, (.012, FING[k][0][1] * .35, .0145), FING[k][0] + [-.004, 0, .0075], .0028, .0038), .0085)
    for a, b in (('1', '2'), ('2', '4')):                                                                                       # hollows between them, a little web between the fingers
        m0, m1 = (FING[a][0] + FING[b][0]) / 2, (FING[a][1] + FING[b][1]) / 2
        d = cut(d, cone(h, m0 + [-.040, 0, .0185], m0 + [.004, 0, .0125], .0030, .0042), .010)
        d = smin(d, cone(h, m0 + [-.006, 0, -.002], m0 + (m1 - m0) * .18 + [0, 0, -.004], .0072, .0056), .012)
    d = smin(d, cone(h, (.052, .028, -.010), (.066, .044, -.018), .0065, .0055), .012)                                           # web of the thumb
    d = cut(d, cone(h, (.030, -.004, -.0290), (.078, .006, -.0240), .0075, .0065), .014)                                         # hollow of the palm
    for k in '1240':                                                                                                             # folds over the joints
        for i in (1, 2):
            a, t = FING[k][i], unit(FING[k][i + 1] - FING[k][i - 1]); u = up_of(t)
            for s in (-.0028, .0026):
                w = (h - a) @ t - s; d = d + .00075 * np.exp(-(w / .0011) ** 2) * ss(.2, .8, ((h - a) @ u) / FR[k][i]) * (np.linalg.norm(h - a, axis=1) < .018)
    return d
_PT = None
def frame_of(t):
    t = unit(t); y = unit(np.cross([0, 0, 1.], t)); return np.stack([t, y, np.cross(t, y)])
def up_of(t):
    return frame_of(t)[2]
def claw_pts(k, n=26, length=.044):
    """Curved claw of finger k in the hand's frame: centres and radii; it starts inside the last finger member."""
    P = FING[k]; t = unit(P[3] - P[2]); u = up_of(t); L_ = length * (.72 if k == '0' else 1.)
    s = np.linspace(0, 1, n); an = np.radians(48) * s; c = np.cumsum(np.r_[[np.zeros(3)], (np.cos(an)[:, None] * t - np.sin(an)[:, None] * u)[:-1] * (L_ + .010) / (n - 1)], 0) + P[3] - t * .008 + u * .0022
    return c, s
def arm(q):
    d = ARM(q)
    d = smin(d, egg(q, Ap(.06) + [.010, .004, .004], (.050, .054, .066), [out, unit(np.cross(ua, out)), ua]), .035)               # shoulder cap
    inn = unit(np.cross(out, ua)); inn = inn * np.sign(inn @ fa)                                                                   # towards the bend of the arm
    d = smin(d, egg(q, Ap(.52) + inn * .016, (.026, .024, .075), [out, inn, ua]), .022)                                            # biceps
    d = smin(d, egg(q, Ap(.45) - inn * .016, (.030, .022, .085), [out, inn, ua]), .022)                                            # triceps
    d = smin(d, cone(q, E_ - inn * .026 - ua * .012 + .0 * fa, E_ - inn * .024 + fa * .02, .0125, .0115), .016)                     # point of the elbow
    d = smin(d, cone(q, Ap(.90) + out * .024, Fp(.40) + out * .012, .014, .013), .018)                                             # muscle on the thumb side
    d = smin(d, cone(q, Fp(.10) - inn * .0, Fp(.98) + HAND[2] * .010 - HAND[1] * .012, .012, .0095), .014)                          # ulna, ends in the wrist bone
    return d


H0, K0, A0 = l['Thigh'], l['Calf'], l['Foot']
tq = lambda t: H0 + (K0 - H0) * t
cq = lambda t: K0 + (A0 - K0) * t
LEG = Tube([(*tq(-.02), .072, .078, .075), (*tq(.25), .068, .072, .070), (*tq(.6), .055, .060, .056), (*tq(.92), .046, .050, .046), (*(K0 + [0, .004, 0]), .046, .048, .048), (*cq(.12), .044, .044, .050), (*cq(.32), .044, .038, .052), (*cq(.6), .035, .032, .038), (*cq(.9), .029, .030, .031), (*cq(1.0), .030, .031, .032)], (0, 1, .1), n=200)
FY = np.radians(13); FD = np.array([np.sin(FY), np.cos(FY), 0.]); FS = np.array([np.cos(FY), -np.sin(FY), 0.])                 # foot: forward, to the outside
fw = lambda a, s, z: np.array([A0[0], A0[1], 0]) + FD * a + FS * s + np.array([0, 0, z])
# toes: base, middle, tip (along, sideways, height) and radii; three ahead, a smaller one on the outside
TOES = {'a': ([(.072, -.033, .046), (.115, -.042, .0455), (.157, -.049, .0215)], (.0250, .0275, .0205)), 'b': ([(.078, .001, .049), (.127, .003, .0480), (.176, .004, .0225)], (.0255, .0285, .0212)),
        'c': ([(.070, .034, .045), (.110, .046, .0445), (.152, .056, .0210)], (.0245, .0265, .0198)), 'd': ([(.028, .049, .034), (.060, .073, .0330), (.090, .090, .0170)], (.0190, .0190, .0158))}      # thick toes, knuckles high, pads flat on the ground
FOOT = Tube([(*fw(-.046, 0, .034), .027, .031, .034, 2.1), (*fw(-.015, 0, .044), .034, .046, .044, 2.25), (*fw(.030, .001, .046), .040, .042, .044, 2.6), (*fw(.066, .002, .040), .045, .034, .038, 2.6), (*fw(.092, .003, .036), .042, .026, .034, 2.5)], (0, 0, 1))
def foot(q, toes=True):
    d = smin(FOOT(q), cone(q, A0, fw(-.03, 0, .05), .031, .030), .035)
    d = smin(d, cone(q, fw(-.004, .030, .100), fw(-.006, .027, .092), .012, .010), .014); d = smin(d, cone(q, fw(.002, -.030, .106), fw(.0, -.028, .096), .013, .011), .014)      # ankle bones
    if toes:
        for k, (P_, r) in TOES.items():
            P = np.array([fw(*x) for x in P_])
            t = smin(cone(q, P[0], P[1], r[0], r[1]), cone(q, P[1], P[2], r[1] * .97, r[2]), .006)
            t = smin(t, egg(q, P[1] + [0, 0, .004], (r[1] * 1.10, r[1] * 1.12, r[1] * .98), [FS, FD, [0, 0, 1]]), .008)                            # knuckle
            t = smin(t, egg(q, P[2] - [0, 0, .010] - FD * .004, (r[2] * 1.02, r[2] * 1.30, r[2] * .85), [FS, FD, [0, 0, 1]]), .010)               # pad on the ground
            v = unit(P[2] - P[0])
            for s in (-.010, -.003, .005):                                                                                                       # folds over the knuckle
                w = (q - P[1]) @ v - s; t = t + .0011 * np.exp(-(w / .0016) ** 2) * ss(.35, .9, (q[:, 2] - P[1][2]) / r[1])
            d = smin(d, t, .010)
    return smax(d, -(q[:, 2] - .0015), .008)
def toe_claw(k, n=26):
    P_, r = TOES[k]; P = np.array([fw(*x) for x in P_]); t = unit((P[2] - P[1]) * [1, 1, 0]); u = np.array([0, 0, 1.]); L_ = .066 if k != 'd' else .050; s = np.linspace(0, 1, n); c = None; lo, hi = 20., 120.
    for _ in range(24):                                       # bent just as far as its point needs to touch the ground
        e = (lo + hi) / 2; an = np.radians(-10 + (e + 10) * s); c = np.cumsum(np.r_[[np.zeros(3)], (np.cos(an)[:, None] * t - np.sin(an)[:, None] * u)[:-1] * L_ / (n - 1)], 0) + P[2] + u * r[2] * .42 + t * r[2] * .10
        if c[-1, 2] > .0025: lo = e
        else: hi = e
    return c, s


TJ = np.array([qf(v) for v in TAIL]); TT = np.vstack([[0, -.150, .945], TJ, [0, -.840, .590], [0, -.905, .640]])
TR = [.060, .046, .0385, .0325, .0275, .0225, .0180, .0140, .0100, .0045]
TAILT = Tube([(*p, r, r * .95, r * .95) for p, r in zip(TT, TR)], (0, .3, 1), n=260)
def tail(q, rings=True):
    d = TAILT(q)
    if rings:                                                                                                                   # segments get shorter towards the tip
        s, a = TAILT.param(q); s = s + 0 * a; ph = 46 * s ** .92; g = np.abs(ph - np.round(ph)) * 2; i = np.clip((s * (len(TAILT.w) - 1)).astype(int), 0, len(TAILT.w) - 1)
        d = d - TAILT.w[i] * (.070 * (1 - g ** 3.0) - .045) * ss(.05, .16, s)
    return d
def bare(p, legs=True):
    """everything that carries cloth, without tail and toes: for the cloth"""
    q = sp(p); d = smin(trunk(q), arm(q), .045)
    if legs: d = smin(d, LEG(q), .050)
    return d
if __name__ == '__main__':
    import shot, head
    from nb import W
    full = lambda p: smin(np.minimum(smin(smin(trunk(sp(p)), arm(sp(p)), .045), LEG(sp(p)), .05), foot(sp(p))), np.minimum(hand(sp(p)), tail(sp(p))), .012)
    allf = lambda p: smin(full(p), head.field(p), .04)
    V, F = surface(allf, [-.60, -.70, -.01], [.60, .95, 1.60], .004, sym=True, verbose='body'); V = relax(V, F, 2)
    np.savez(W / 'tmp/body_try.npz', v=V, f=F); ms = [(V, F, 'skin')]; kw = dict(h=1700, box=None)
    A = [shot.small(shot.view(ms, d, h=1700)) for d in ((0, -1, 0), (-1, 0, 0), (0, 1, 0), (.7, -.72, .15))]; shot.save(shot.hcat(A), W / 'tmp/body.png')
    q2w = lambda v: v * [1, -1, 1]
    c = q2w(H_ + HAND[0] * .08); X = q2w(HAND[0]); Y = q2w(HAND[1]); Z = q2w(HAND[2])
    a = [shot.small(shot.view(ms, d, up=X, h=1000, center=c, wide=.27)) for d in (Z, -Z, Y, unit(Z - Y))]; c = q2w(fw(.05, .01, .05)); a2 = [shot.small(shot.view(ms, d, h=1000, center=c, wide=.30)) for d in (q2w(FD), q2w(FS), q2w(FD + FS + [0, 0, .5]), (0, -.01, 1))]
    shot.save(shot.vcat([shot.hcat(a), shot.hcat(a2)]), W / 'tmp/ends.png')
