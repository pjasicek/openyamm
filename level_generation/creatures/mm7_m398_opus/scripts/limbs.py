"""Step 1e: his left arm and leg (the right side is mirrored in low.py). limbs.py arm|hand|leg|boot -> work/s_<name>.npz. Bones: thin shafts, big joints as on the sprite. Metres."""
from geo import *; from sdf import *; import skel
J, U = skel.J, skel.U; which = sys.argv[1]; OUT = Parts(which); H = .0014
def bound(ps, m): p = np.array(ps); return p.min(0) - m, p.max(0) + m
def frame(a, b, front): z = unit(b - a); y = -unit(np.asarray(front, float) - z * (np.asarray(front, float) @ z)); x = np.cross(y, z); return lambda p: a + x * p[0] + y * p[1] + z * p[2]
def T(f, pts): return np.array([f(p) for p in pts])
def bone(n, F, tris, cutf=None, planar=False):
    v, q = F.mesh(); q = tri(q); v, q = biggest(v, q); m = (v, q) if cutf is None else clip(v, q, cutf(v)); lv, lf = thin(*m, tris, planar=planar, border=1.0 if cutf is None else 3.0)
    if cutf is None: lv, lf = grow((v, q), lv, lf)
    else:
        for l in loops(lf):                                          # close the cut end
            c = len(lv); lv = np.vstack([lv, lv[l].mean(0)]); lf = np.concatenate([lf, [(l[(i + 1) % len(l)], l[i], c) for i in range(len(l))]])
    OUT.add(n, (v, q), (lv, lf))
if which == 'arm':
    s, e, w = J['shoulder'], J['elbow'], J['wrist']; L = np.linalg.norm(e - s); f = frame(s, e, (0, -1, 0))
    F = Field(*bound([s, e], .07), H); F.add(ball(f((-.007, .003, .004)), .0265)); F.add(ell(f((.018, -.004, .014)), (.021, .022, .024)), k=.012)
    F.add(tube(T(f, [(0, 0, .02), (.003, 0, .06), (.002, .001, .12), (0, .001, .19), (0, 0, L - .062), (0, 0, L - .018)]), [.0258, .0232, .0222, .0212, .0228, .0245], 30), k=.016).add(tube(T(f, [(.014, -.003, .05), (.017, -.005, .10), (.010, -.002, .15)]), [.007, .0095, .005], 12), k=.012)
    F.add(tube(T(f, [(-.0265, .002, L - .004), (-.011, -.002, L + .002), (.007, 0, L + .001), (.0235, -.002, L)]), [.0180, .0160, .0170, .0175], 16), k=.009)                     # pulley and head
    F.add(ell(f((-.0310, .003, L - .014)), (.0140, .0165, .0210)), k=.018).add(ell(f((.0290, .001, L - .016)), (.0130, .0155, .0210)), k=.018)
    F.cut(ell(f((-.002, .033, L - .018)), (.014, .014, .017)), k=.006).groove(ell(f((-.002, -.026, L - .022)), (.014, .008, .012)), .0035, .009)
    F.noise(.0011, .022, 1).noise(.0005, .007, 2).groove(tube(T(f, [(.012, -.016, .10), (.004, -.020, .14), (.010, -.017, .19)]), .0008, 16), .0016, .0018); bone('Bone.humerus.L', F, 244)
    M_ = np.linalg.norm(w - e); g = frame(e, w, (0, -1, 0)); F = Field(*bound([e, w], .06), H)                                                             # ulna with the elbow hook, radius with its round head
    F.add(tube(T(g, [(-.008, .0215, -.017), (-.009, .0245, .004), (-.012, .0130, .034), (-.015, .006, .09), (-.015, .003, .17), (-.013, .004, M_ - .018)]), [.0150, .0175, .0180, .0120, .0090, .0080], 30)); F.cut(tube(T(g, [(-.045, 0, -.004), (.014, 0, -.004)]), .0180), k=.004); F.noise(.0008, .02, 3).noise(.0004, .007, 4); z = lambda v: .078 - (v - e) @ unit(w - e); bone('Bone.ulna.L', F, 104, z)
    F = Field(*bound([e, w], .06), H); F.add(tube(T(g, [(.019, -.002, .026), (.018, -.002, .050), (.020, -.003, .10), (.020, -.004, .17), (.013, -.002, M_ - .030), (.011, -.002, M_ - .008)]), [.0125, .0105, .0095, .0098, .0125, .0150], 30)); F.add(tube(T(g, [(.019, -.002, .018), (.019, -.002, .028)]), [.0160, .0160]), k=.004); F.noise(.0008, .02, 5).noise(.0004, .007, 6); bone('Bone.radius.L', F, 46, z)
    F = Field(*bound([s, e, w], .07), H); S_ = []                 # dried sinew across the elbow
    for q, r in (([f((-.036, .010, L - .030)), f((-.044, .014, L - .012)), g((-.030, .024, .022)), g((-.024, .014, .060))], [.0030, .0060, .0062, .0030]), ([f((.034, -.006, L - .032)), f((.041, -.010, L - .015)), g((.032, -.006, .024)), g((.026, -.003, .060))], [.0028, .0060, .0062, .0030]), ([f((-.006, -.022, L - .030)), f((-.004, -.028, L - .012)), g((.004, -.018, .026)), g((.010, -.012, .060))], [.0024, .0052, .0050, .0026])): F.add(tube(q, r, 24), k=.003); S_.append(band(spline(np.array(q), 5), np.interp(np.linspace(0, 1, 5), np.linspace(0, 1, 4), np.array(r) * .8), 3, 4, False))
    # the cords across the elbow stood out over the cuff as splinters: left away
    # the steel cuff: stands off the bones, widens to the elbow, flared rolled rim
    o = lambda t: g((-.001, .003, M_ * t)); D = [(.200, .0585, .0580), (.30, .0530, .0525), (.45, .0490, .0480), (.62, .0450, .0440), (.80, .0405, .0390), (.93, .0385, .0365), (1.02, .0400, .0370)]; ts = [d[0] for d in D]
    G = Field(*bound([o(.1), o(1.1)], .085), .0015); x_, y_, z_ = unit(g((1, 0, 0)) - e), unit(g((0, 1, 0)) - e), unit(w - e)
    def cuff(x, y, z): X = [x - e[0], y - e[1], z - e[2]]; a, b, c = [sum(X[i] * d[i] for i in range(3)) for d in (x_, y_, z_)]; t = c / M_; ra, rb = np.interp(t, ts, [d[1] for d in D]), np.interp(t, ts, [d[2] for d in D]); return np.maximum((np.sqrt(((a + .001) / ra) ** 2 + ((b - .003) / rb) ** 2) - 1) * rb, np.maximum(.10 - t, t - 1.02) * M_)
    G.d = cuff(G.ax[0][:, None, None], G.ax[1][None, :, None], G.ax[2][None, None, :]).astype('f4')
    for t, a_, r, d in ((.42, .4, .022, .0032), (.62, 2.3, .024, .0034), (.52, 4.2, .020, .0028), (.80, 5.2, .018, .0024)): G.groove(ball(o(t) + (x_ * math.cos(a_) + y_ * math.sin(a_)) * .049, r * .35), d, r * .8)
    G.noise(.0013, .030, 5).noise(.0004, .010, 6)
    for t in (.80, .92): a_ = np.linspace(0, 2 * math.pi, 40); G.add(tube([o(t) + x_ * math.cos(b) * np.interp(t, ts, [d[1] for d in D]) + y_ * math.sin(b) * np.interp(t, ts, [d[2] for d in D]) for b in a_], .0034), k=.003)       # two turned edges at the wrist plates
    v, q = G.mesh(); q = tri(q); tt = ((v - e) @ z_) / M_; v, q = clip(v, q, tt - .200); tt = ((v - e) @ z_) / M_; m = 12
    lo = rings([[o(t) + (x_ * math.cos(a) * ra + y_ * math.sin(a) * rb) * 1.012 for a in 2 * math.pi * np.arange(m) / m] for t, ra, rb in (D[0], D[1], D[2], D[4], D[6])], caps=(False, True)); lo = outward(lo); OUT.add('Cuff.plate.L', (v, q), lo)
    li = rings([[o(t) + (x_ * math.cos(a) * ra + y_ * math.sin(a) * rb) for a in 2 * math.pi * np.arange(8) / 8] for t, ra, rb in ((.20, .0545, .0540), (.40, .0400, .0390))], caps=(False, True)); li = flip(outward(li)); OUT.add('Lining.cuff.L', li, li)
    a = np.linspace(0, 2 * math.pi, 61)[:-1]; ring = np.array([o(.195) + x_ * math.cos(b) * .0562 + y_ * math.sin(b) * .0557 for b in a]); G = Field(*bound(ring, .02), .0015).add(tube(np.vstack([ring, ring[:1]]), .0092)); G.noise(.0007, .014, 3).noise(.0004, .005, 4); b = band(ring, .0092, 5, 16); OUT.add('Rim.cuff.L', G.mesh(), b)
if which == 'hand':
    w, pm = J['wrist'], J['palm']; al = unit(pm - w); pal = np.array([-1, .0, -.35]); pal = unit(pal - al * (pal @ al)); side = np.cross(al, pal); side = side * np.sign(-side[1]); f = lambda p: w + side * p[0] - pal * p[1] + al * p[2]; H = .0012      # x towards the thumb, y the back of the hand, z to the finger tips
    np.savez(P / 'work/hand_frame.npz', o=w, along=al, palm=pal, side=side); F = Field(*bound([w, pm], .085), H)
    def plate(z0, z1, wa, ta, wb, tb, c=0., n=3.0):                # a rounded steel box between two sections, z along the hand
        lo_, hi_ = bound([f((0, 0, z0)), f((0, 0, z1))], .07)
        def fn(x, y, z): X = [x - w[0], y - w[1], z - w[2]]; a, b, d = sum(X[i] * side[i] for i in range(3)), -sum(X[i] * pal[i] for i in range(3)), sum(X[i] * al[i] for i in range(3)); t = np.clip((d - z0) / (z1 - z0), 0, 1); A, B = wa + (wb - wa) * t, ta + (tb - ta) * t; return np.maximum(((np.abs(a / A) ** n + np.abs((b - c) / B) ** n) ** (1 / n) - 1) * B, np.maximum(z0 - d, d - z1))
        return func(lo_, hi_, fn)
    PL = [(-.006, .016, .0360, .0300, .0370, .0285), (.012, .034, .0385, .0290, .0400, .0270), (.030, .052, .0410, .0270, .0425, .0250), (.048, .072, .0430, .0252, .0440, .0215)]
    for q in PL: F.add(plate(*q), k=.0012)
    F.groove(ell(f((0, -.030, .045)), (.030, .010, .026)), .0040, .010)                                                                         # hollow of the hand
    F.add(tube([f((.026, -.012, .012)), f((.040, -.018, .032)), f((.047, -.020, .044))], [.0170, .0165, .0140], 12), k=.006); F.noise(.0008, .018, 1).noise(.0003, .006, 2)
    BK = 10; sec = lambda z, a, b, c0: [f((a * np.sign(math.sin(t)) * abs(math.sin(t)) ** .80, c0 + b * np.sign(math.cos(t)) * abs(math.cos(t)) ** (.95 if math.cos(t) > 0 else .70), z)) for t in 2 * math.pi * np.arange(BK) / BK]      # round back that starts under the cuff, flat palm
    m_ = outward(rings([sec(*q) for q in ((-.022, .0305, .0270, 0), (.006, .0365, .0290, 0), (.032, .0415, .0272, .001), (.056, .0435, .0240, .002), (.0735, .0415, .0180, .002))], caps=(True, True)))
    TB = np.array([f((.016, -.010, .004)), f((.034, -.017, .022)), f((.0455, -.0195, .042))]); tb = band(TB, np.array([.0150, .0168, .0142]), 6, 3, False, up=f((0, 1, 0)) - w); OUT.add('Hand.plate.L', F.mesh(), join(m_, tb))
    FI = {'Thumb': ((.040, -.018, .036), (.064, -.030, .066), [.034, .032], .0132), 'Index': ((.0315, 0, .066), (.0345, .002, .108), [.040, .030, .027], .0118), 'Middle': ((.0105, .003, .069), (.0115, .006, .114), [.045, .033, .029], .0122), 'Ring': ((-.0105, .002, .067), (-.0120, .004, .109), [.041, .031, .028], .0117), 'Pinky': ((-.0310, -.002, .062), (-.0350, -.001, .096), [.034, .025, .024], .0108)}
    CURL = {'Thumb': (0, 14, 16), 'Index': (8, 22, 20), 'Middle': (10, 24, 22), 'Ring': (12, 25, 22), 'Pinky': (14, 26, 22)}; JO = {}
    for n, (b, k_, Ls, r) in FI.items():
        b, k_ = np.array(b), np.array(k_); d = unit(k_ - b); q = b; pts = [b]; ax = np.array([1., 0, 0]) if n != 'Thumb' else unit([.35, .94, 0]); 
        seg = [np.linalg.norm(k_ - b)] + Ls if n == 'Thumb' else Ls
        for i, l in enumerate(seg): a_ = -math.radians(CURL[n][i]); d = unit(d * math.cos(a_) + np.cross(ax, d) * math.sin(a_) + ax * (ax @ d) * (1 - math.cos(a_))); q = q + d * l; pts.append(q)
        JO[n] = np.array([f(p) for p in pts])
        for i in range(3):
            A, B = np.array(pts[i]), np.array(pts[i + 1]); dd = unit(B - A); up = unit(np.array([0, 1., 0]) - dd * dd[1]) if n != 'Thumb' else unit(np.cross(ax, dd) * -1); sd = np.cross(up, dd); l = np.linalg.norm(B - A); r_ = r * (1.0, .95, .90)[i]; last = i == 2; G = Field(*bound([f(A), f(B)], .03), .0010 if 'fine' in sys.argv else .0012)
            K_ = [(-.0030, .80), (.0015, 1.06), (l * .30, 1.02), (l * .72, .92), (l * (1.0 if last else 1.02), .62 if last else .88)]; G.add(tube([f(A + dd * t) for t, _ in K_], [r_ * k for _, k in K_]))
            G.add(ell(f(A + dd * .002 + up * r_ * .30), r_ * .98), k=.002)
            if not last: G.groove(tube([f(A + dd * l * .62 + sd * r_ * math.cos(a) * 1.0 + up * r_ * math.sin(a) * 1.0) for a in np.linspace(-.3, math.pi + .3, 14)], .0008), .0014, .0016)
            else: G.groove(tube([f(A + dd * l * .52 + sd * r_ * math.cos(a) + up * r_ * math.sin(a)) for a in np.linspace(-.3, math.pi + .3, 14)], .0008), .0014, .0016)
            G.noise(.0005, .010, i).noise(.0002, .004, 9); m = 5; V, T_ = rings([[f(A + dd * t + (sd * math.sin(a) + up * math.cos(a)) * r_ * k * 1.10 + up * r_ * .12 * (j == 0)) for a in 2 * math.pi * np.arange(m) / m] for j, (t, k) in enumerate(((.0005, 1.05), (l * .42, 1.0), (l * (.93 if last else 1.0), .74 if last else .86)))], caps=(False, True)); k = len(V); V = np.vstack([V, f(A - dd * r_ * .62)]); T_ = np.concatenate([T_, [(( j + 1) % m, j, k) for j in range(m)]]); OUT.add(f'Finger.{n}{i or ""}.L', G.mesh(), outward((V, T_)))
    np.savez(P / 'work/finger_joints.npz', **JO)
if which == 'leg':
    h, kn, an = J['hip'], J['knee'], J['ankle']; H = .0017; L = np.linalg.norm(kn - h); f = frame(h, kn, (0, -1, 0))
    F = Field(*bound([h, kn], .080), H); F.add(ball(f((-.010, 0, -.002)), .0290)); F.add(tube(T(f, [(-.006, 0, .002), (.020, .002, .012), (.034, .004, .020)]), [.0205, .0185, .0210], 12), k=.012).add(ell(f((.040, .006, .006)), (.0195, .0230, .0265)), k=.016)
    F.add(tube(T(f, [(.034, .004, .020), (.026, .000, .075), (.018, -.009, .15), (.011, -.012, .23), (.005, -.008, .31), (.001, 0, L - .058), (0, .002, L - .022)]), [.0290, .0260, .0235, .0225, .0245, .0320, .0350], 40), k=.018)
    for k_, r_ in ((1, .0275), (-1, .0285)): F.add(ell(f((k_ * .0265, .008, L - .012)), (r_, .0385, .0320)), k=.012)
    F.add(ell(f((0, -.016, L - .024)), (.0260, .0190, .0260)), k=.014); F.cut(ell(f((0, .044, L + .002)), (.0110, .022, .030)), k=.008).groove(ell(f((0, -.040, L - .012)), (.010, .011, .028)), .004, .010); F.noise(.0013, .028, 11).noise(.0005, .009, 12)
    for q in ([(.024, -.026, .16), (.016, -.032, .20), (.020, -.030, .24), (.010, -.034, .28)], [(-.006, -.030, L - .10), (.004, -.036, L - .07), (-.004, -.040, L - .045)]): F.groove(tube(T(f, q), .0011, 18), .0022, .0026)
    bone('Bone.femur.L', F, 190, lambda v: (v - h) @ unit(kn - h) - .115)
    M_ = np.linalg.norm(an - kn); g = frame(kn, an, (0, -1, 0)); F = Field(*bound([kn, an], .075), H); F.add(ell(g((-.024, .006, .029)), (.0290, .0315, .0185))).add(ell(g((.024, .006, .029)), (.0285, .0310, .0185)), k=.008)
    F.add(tube(T(g, [(0, .004, .036), (-.003, .000, .068), (-.006, -.005, .12), (-.006, -.004, .20), (-.005, 0, .30), (-.004, .002, M_ - .01)]), [.0330, .0265, .0205, .0180, .0165, .0190], 34, ((1, 0, 0), .92)), k=.014).add(ell(g((0, -.025, .062)), (.0110, .0095, .0170)), k=.012); F.noise(.0011, .026, 13).noise(.0005, .009, 14); z = lambda v: .285 - (v - kn) @ unit(an - kn); bone('Bone.tibia.L', F, 112, z)
    F = Field(*bound([kn, an], .075), H); F.add(tube(T(g, [(.046, .020, .038), (.0430, .020, .064), (.0360, .015, .14), (.028, .012, .24), (.022, .010, M_ - .01)]), [.0150, .0110, .0092, .0085, .0085], 26)); F.noise(.0008, .02, 15); bone('Bone.fibula.L', F, 46, z)
    F = Field(*bound([kn], .07), H); F.add(ell(f((0, -.046, L - .008)), (.0245, .0130, .0265))).add(ell(f((0, -.041, L + .016)), (.0130, .0100, .0130)), k=.010); F.noise(.0010, .014, 16).noise(.0005, .006, 17); bone('Bone.patella.L', F, 40)
    F = Field(*bound([h, kn, an], .08), H); S_ = []
    for q, r in (([f((.002, -.052, L - .012)), f((.001, -.053, L - .004)), g((0, -.046, .022)), g((0, -.034, .072))], [.0040, .0080, .0072, .0060]), ([f((.046, .002, L - .040)), f((.052, .004, L - .018)), g((.050, .010, .020)), g((.047, .016, .070))], [.0030, .0068, .0068, .0036]), ([f((-.046, .004, L - .040)), f((-.052, .008, L - .018)), g((-.048, .010, .024)), g((-.026, .002, .090))], [.0030, .0068, .0068, .0036])): F.add(tube(q, r, 24), k=.003); S_.append(band(spline(np.array(q), 5), np.interp(np.linspace(0, 1, 5), np.linspace(0, 1, 4), np.array(r) * .8), 3, 4, False))
    v, q = F.noise(.0009, .009, 7).mesh(); OUT.add('Sinew.knee.L', (v, q), join(*S_))
if which == 'boot':
    kn, an = J['knee'], J['ankle']; H = .0020; c0 = lambda z: kn + (an - kn) * (kn[2] - z) / (kn[2] - an[2]); D = [(31.5, 7.15, 9.0), (29, 6.6, 8.2), (24, 5.95, 7.1), (18, 5.35, 6.1), (12.5, 4.75, 5.4), (8.5, 4.6, 5.3), (6, 4.6, 5.2)]; zs = np.array([d[0] for d in D])[::-1] * U; ra = np.array([d[1] for d in D])[::-1] * U; rb = np.array([d[2] for d in D])[::-1] * U; F = Field((an[0] - .10, -.20, -.02), (an[0] + .10, .13, 32.5 * U), H); X, Y, Z = np.meshgrid(*F.ax, indexing='ij')
    sl = (an - kn) / (an[2] - kn[2]); cx, cy = kn[0] + sl[0] * (Z - kn[2]), kn[1] + sl[1] * (Z - kn[2]); A, B = np.interp(Z, zs, ra), np.interp(Z, zs, rb); F.d = np.maximum((np.sqrt(((X - cx) / A) ** 2 + ((Y - cy) / B) ** 2) - 1) * A, 5 * U - Z).astype('f4')
    o = np.array([an[0], an[1], 0]); d = unit(np.array([.09, -1, 0])); s = np.cross(d, [0, 0, 1.]); s = s * np.sign(s[0]); q = lambda f_, x, z: o + d * f_ * U + s * x * U + np.array([0, 0, z * U])
    foot = [(-1.6, 0, 4.6, 4.8), (3, 0, 5.0, 4.8), (8, .1, 3.9, 4.9), (12, .3, 2.9, 5.0), (15.6, .5, 2.2, 4.3)]; F.add(tube([q(a, x, z) for a, x, z, r in foot], [r * U for *_, r in foot], 26, ((0, 0, 1), .88)), k=.020)
    F.add(ell(q(-2.4, 0, 2.6), (4.7 * U, 4.6 * U, 4.2 * U)), k=.012); F.cut(half((0, 0, 1), .0005), k=.004)
    F.add(func(q(-8, -7, 0) - .02, q(21, 7, 2) + .02, lambda x, y, z: np.maximum(np.maximum(poly2([(-6.9, -3.0), (-7.1, 0), (-6.9, 3.0), (-3, 4.7), (6, 5.0), (12, 5.7), (16.5, 5.2), (19.2, 2.8), (19.8, .4), (19.0, -2.4), (16, -4.6), (11, -5.3), (4, -4.4), (-3, -4.6)], (((x - o[0]) * d[0] + (y - o[1]) * d[1]) / U + 0 * z), (((x - o[0]) * s[0] + (y - o[1]) * s[1]) / U + 0 * z)) * U, z - 1.25 * U), .0005 - z)), k=.003)       # the sole's edge
    for c, r, dp in ((c0(.24) + [.055, -.03, 0], .030, .0045), (c0(.17) + [-.050, -.025, 0], .028, .0040), (c0(.20) + [.0, .066, 0], .030, .0040), (q(8, 3.5, 6.5), .020, .0028), (c0(.13) + [.03, -.05, 0], .022, .0030)): F.groove(ball(c, r * .35), dp, r * .8)
    LOW = F.d.copy(); F.noise(.0010, .040, 21).noise(.0005, .012, 22); F.groove(tube([c0(.27) + [.02, -.075, 0], c0(.21) + [.035, -.062, 0]], .001), .002, .002); a = np.linspace(0, 2 * math.pi, 50)
    v, t = F.mesh(); t = tri(t); hv, hf = clip(v, t, 31.0 * U - v[:, 2]); F.d = LOW; v, t = F.mesh(); t = tri(t); v, t = biggest(*clip(v, t, 31.0 * U - v[:, 2])); lv, lf = thin(v, t, 330, None, border=3, planar=False); lv[:, 2] = np.where(lv[:, 2] < .0035, 0, lv[:, 2]); OUT.add('Boot.L', (hv, hf), (lv, lf))
    c = c0(31.0 * U); ring = np.array([c + [math.sin(b) * 7.25 * U, -math.cos(b) * 9.1 * U, 0] for b in np.linspace(0, 2 * math.pi, 61)[:-1]]); G = Field(*bound(ring, .022), .0016).add(tube(np.vstack([ring, ring[:1]]), .0125)); G.noise(.0008, .016, 3).noise(.0004, .006, 4); OUT.add('Rim.boot.L', G.mesh(), band(ring, .0125, 5, 16))
    li = rings([[c0(z * U) + [math.sin(b) * x * U, -math.cos(b) * y * U, 0] for b in 2 * math.pi * np.arange(9) / 9] for z, x, y in ((31, 6.6, 8.4), (24, 5.3, 6.4), (19.5, 4.4, 5.2))], caps=(False, True)); li = flip(outward(li)); OUT.add('Lining.boot.L', li, li)
OUT.save()
