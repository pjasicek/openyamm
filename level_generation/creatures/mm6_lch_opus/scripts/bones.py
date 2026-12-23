"""Step 1b: his left arm and leg bones, hand, neck and pelvis, sculpted in place on skel.J. The right side is mirrored later.
bones.py arm|leg|hand|neck -> work/s_<name>.npz. Every bone is its own piece (rigid on one joint); dried sinew is separate."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sdf import *; import skel
P = Path(__file__).resolve().parents[1]; J = skel.J; which = sys.argv[1]; out = {}; un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def bound(ps, m): p = np.array(ps); return p.min(0) - m, p.max(0) + m
def save(n, F):
    out[n] = F.mesh(); print(n, len(out[n][1]))
    if n.startswith('Sinew'): PO[n] = list(PATHS)
    PATHS.clear()
def frame(a, b, front):
    """Origin a, z from a to b, y towards -front (so local -y is the front), x to his left side."""
    z = un(b - a); y = -un(np.asarray(front, float) - z * (np.asarray(front, float) @ z)); x = np.cross(y, z); return lambda p: a + x * p[0] + y * p[1] + z * p[2]
def T(f, pts): return np.array([f(p) for p in pts])
PATHS, PO = [], {}
def strand(F, pts, w, k=.003, flat=None, n=22): PATHS.append({'p': np.asarray(pts, float).tolist(), 'w': [float(x) for x in w]}); F.add(tube(pts, w, n, flat), k=k)
if which == 'arm':
    s, e, w = J['shoulder'], J['elbow'], J['wrist']; L = np.linalg.norm(e - s); f = frame(s, e, (0, -1, 0)); H = .0014       # local z runs down the bone
    F = Field(*bound([s, e], .055), H); F.add(ball(f((-.012, .004, .004)), .0265)); F.add(ell(f((.013, -.004, .012)), (.020, .021, .022)), k=.012)
    F.add(tube(T(f, [(0, 0, .02), (.002, 0, .07), (.001, .001, .14), (0, .001, .21), (0, 0, L - .04), (0, 0, L - .012)]), [.0215, .0165, .0150, .0152, .0190, .0190], 30), k=.016)
    F.add(tube(T(f, [(.012, -.002, .06), (.014, -.004, .11), (.009, -.002, .15)]), [.006, .0085, .005], 12), k=.012)                             # rough ridge
    F.add(tube(T(f, [(-.024, .002, L - .004), (-.010, -.002, L + .002), (.006, 0, L + .001), (.020, -.002, L)]), [.0150, .0125, .0140, .0155], 16), k=.008)     # pulley and head
    F.add(ell(f((-.034, .004, L - .014)), (.0125, .0115, .0130)), k=.010).add(ell(f((.029, .002, L - .018)), (.0095, .0100, .0125)), k=.010)
    F.cut(ell(f((-.002, .024, L - .014)), (.013, .011, .014)), k=.006).groove(ell(f((-.002, -.018, L - .018)), (.012, .007, .010)), .003, .008)
    for k_ in (-.007, .009): F.groove(tube(T(f, [(k_, -.02, L + .004), (k_, 0, L + .016), (k_, .02, L + .004)]), .002), .0022, .004)
    F.noise(.0009, .022, 1).noise(.0004, .007, 2).groove(tube(T(f, [(.012, -.012, .10), (.004, -.016, .14), (.010, -.013, .19)]), .0008, 16), .0016, .0018); save('Bone.humerus.L', F)
    M_ = np.linalg.norm(w - e); g = frame(e, w, (0, -1, 0)); F = Field(*bound([e, w], .055), H)                                                         # ulna: inner side, with the elbow hook
    F.add(tube(T(g, [(-.012, .020, -.020), (-.012, .021, .006), (-.013, .009, .032), (-.014, .004, .09), (-.015, .003, .17), (-.013, .004, M_ - .018)]), [.0125, .0135, .0135, .0098, .0078, .0072], 30))
    F.add(ell(g((-.011, -.012, .020)), (.0085, .0095, .0070)), k=.008).add(ell(g((-.014, .003, M_ - .010)), (.0098, .0098, .0105)), k=.006); F.cut(tube(T(g, [(-.035, 0, -.004), (.012, 0, -.004)]), .0135), k=.004); F.noise(.0008, .02, 3).noise(.0004, .007, 4); save('Bone.ulna.L', F)
    F = Field(*bound([e, w], .055), H); F.add(tube(T(g, [(.014, -.002, .020), (.0135, -.002, .044), (.017, -.003, .10), (.019, -.004, .17), (.013, -.002, M_ - .030), (.011, -.002, M_ - .008)]), [.0100, .0090, .0082, .0092, .0125, .0158], 30, ((0, 1, 0), .92)))
    F.add(tube(T(g, [(.014, -.002, .012), (.014, -.002, .021)]), [.0125, .0125]), k=.004).add(ell(g((.0095, -.004, .052)), (.007, .007, .010)), k=.008); F.noise(.0008, .02, 5).noise(.0004, .007, 6); save('Bone.radius.L', F)
    F = Field(*bound([s, e, w], .06), H)                    # dried tendons: upper arm to elbow, and between the forearm bones
    strand(F, T(f, [(.006, -.018, .10), (.004, -.024, .18), (.004, -.0265, L - .035), (.006, -.018, L - .004)]), [.0025, .0040, .0034, .0060], .004)
    strand(F, T(f, [(.0, .018, .12), (-.002, .023, .20), (-.004, .027, L - .03), (-.006, .026, L - .006)]), [.0022, .0042, .0050, .0085], .004); strand(F, T(f, [(.012, -.012, .16), (.018, -.018, .23), (.022, -.017, L - .02)]), [.002, .003, .0045], .003)
    save('Sinew.upperarm.L', F.noise(.0008, .008, 7))
    F = Field(*bound([e, w], .06), H); strand(F, T(g, [(.004, -.016, .012), (.006, -.0175, .05), (.010, -.013, .11)]), [.0055, .0045, .0022], .003); strand(F, T(g, [(-.030, .004, .004), (-.026, -.002, .05), (-.018, -.004, .11)]), [.0060, .0040, .0020], .003)
    strand(F, T(g, [(.026, .002, .012), (.027, .001, .05), (.022, -.004, .12)]), [.0055, .0040, .0020], .003); strand(F, T(g, [(-.010, .001, .06), (.002, .002, .10), (.015, -.002, .15)]), [.0035, .0024, .0030], .003); save('Sinew.forearm.L', F.noise(.0008, .008, 8))
if which == 'leg':
    h, kn, an = J['hip'], J['knee'], J['ankle']; H = .0017; L = np.linalg.norm(kn - h); f = frame(h, kn, (0, -1, 0))
    F = Field(*bound([h, kn], .075), H); F.add(ball(f((-.010, 0, -.002)), .0290)); F.add(tube(T(f, [(-.006, 0, .002), (.020, .002, .012), (.034, .004, .020)]), [.0205, .0185, .0210], 12), k=.012)
    F.add(ell(f((.042, .006, .006)), (.0195, .0230, .0265)), k=.016).add(ell(f((.012, .018, .056)), (.0120, .0110, .0150)), k=.014)                        # trochanters
    F.add(tube(T(f, [(.036, .004, .020), (.029, .000, .075), (.022, -.009, .16), (.016, -.012, .25), (.008, -.007, .34), (.002, 0, L - .045), (0, .002, L - .018)]), [.0275, .0240, .0207, .0202, .0215, .0285, .0305], 40), k=.018)
    for k_, r_ in ((1, .0230), (-1, .0240)): F.add(ell(f((k_ * .0245, .008, L - .012)), (r_, .0325, .0265)), k=.012)
    F.add(ell(f((0, -.014, L - .020)), (.0230, .0170, .0230)), k=.014); F.cut(ell(f((0, .036, L + .002)), (.0095, .020, .026)), k=.008).groove(ell(f((0, -.034, L - .012)), (.009, .010, .026)), .004, .010)
    F.add(tube(T(f, [(.016, .014, .10), (.011, .010, .20), (.006, .012, .30)]), [.004, .0065, .004], 16), k=.012)                                             # ridge at the back
    F.noise(.0012, .028, 11).noise(.0005, .009, 12)
    for q, sd in (([(.028, -.022, .12), (.020, -.028, .17), (.024, -.026, .22), (.014, -.030, .27)], 0), ([(-.006, -.026, L - .10), (.004, -.032, L - .07), (-.004, -.036, L - .045)], 1)): F.groove(tube(T(f, q), .0011, 18), .0022, .0026)
    save('Bone.femur.L', F)
    M_ = np.linalg.norm(an - kn); g = frame(kn, an, (0, -1, 0)); F = Field(*bound([kn, an], .07), H); F.add(ell(g((-.021, .006, .026)), (.0250, .0270, .0165))).add(ell(g((.021, .006, .026)), (.0245, .0265, .0165)), k=.008)
    F.add(tube(T(g, [(0, .004, .032), (-.002, .000, .065), (-.004, -.005, .12), (-.004, -.004, .20), (-.004, 0, .30), (-.004, .002, M_ - .01)]), [.0295, .0245, .0195, .0178, .0165, .0190], 34, ((1, 0, 0), .92)), k=.014)
    F.add(ell(g((0, -.021, .060)), (.0100, .0090, .0160)), k=.012).add(tube(T(g, [(-.002, -.020, .07), (-.006, -.022, .14), (-.006, -.018, .24)]), [.006, .0055, .004], 16), k=.012)       # shin edge
    F.noise(.0011, .026, 13).noise(.0005, .009, 14).groove(tube(T(g, [(-.012, -.016, .15), (-.004, -.021, .19), (-.010, -.018, .24)]), .001, 16), .002, .0024); save('Bone.tibia.L', F)
    F = Field(*bound([kn, an], .07), H); F.add(tube(T(g, [(.040, .018, .036), (.0370, .018, .062), (.0320, .014, .14), (.026, .012, .24), (.022, .010, M_ - .01)]), [.0128, .0088, .0074, .0070, .0085], 26)); F.noise(.0008, .02, 15); save('Bone.fibula.L', F)
    F = Field(*bound([kn], .07), H); c = f((0, -.040, L - .006)); F.add(ell(c, (.0205, .0110, .0225))).add(ell(f((0, -.036, L + .014)), (.0110, .0085, .0110)), k=.010); F.noise(.0010, .014, 16).noise(.0005, .006, 17); save('Bone.patella.L', F)
    F = Field(*bound([h, kn], .08), H)
    strand(F, T(f, [(.020, -.030, .17), (.014, -.036, .25), (.006, -.040, .34), (.002, -.043, L - .030)]), [.0030, .0060, .0072, .0110], .004, None); strand(F, T(f, [(.040, .002, .24), (.040, .002, .32), (.044, .004, L - .05), (.045, .010, L - .010)]), [.0022, .0038, .0040, .0080], .004)
    strand(F, T(f, [(-.004, .024, .20), (-.016, .032, .30), (-.030, .036, L - .045), (-.034, .034, L - .012)]), [.0022, .0045, .0050, .0085], .004); strand(F, T(f, [(.012, .026, .22), (.022, .034, .32), (.032, .038, L - .02)]), [.0022, .0045, .0075], .004); save('Sinew.thigh.L', F.noise(.0010, .010, 18))
    F = Field(*bound([kn, an], .08), H)
    strand(F, T(g, [(0, -.041, .002), (0, -.036, .030), (0, -.0315, .066)]), [.0090, .0062, .0075], .004); strand(F, T(g, [(-.030, .034, -.004), (-.032, .028, .040), (-.020, .012, .12)]), [.0065, .0044, .0024], .004); strand(F, T(g, [(.042, .022, .0), (.044, .020, .040), (.036, .016, .11)]), [.0062, .0042, .0022], .004)
    strand(F, T(g, [(.034, .008, .10), (.018, .002, .15), (.006, 0, .20)]), [.0038, .0026, .0036], .004); strand(F, T(g, [(.030, .010, .17), (.014, .004, .23), (.006, .002, .28)]), [.0036, .0024, .0034], .004); strand(F, T(g, [(.008, .030, .02), (.014, .030, .10), (.012, .026, .20), (.006, .024, .30)]), [.0050, .0072, .0050, .0060], .004); save('Sinew.shin.L', F.noise(.0010, .010, 19))
if which == 'hand':
    w, pm = J['wrist'], J['palm']; along = un(pm - w); pal = un(np.array([-1, .0, -.35]) - along * (np.array([-1, .0, -.35]) @ along)); side = np.cross(along, pal); side = side * np.sign(-side[1])      # palm to the thigh, thumb side forward
    np.savez(P / 'work/hand_frame.npz', o=w, along=along, palm=pal, side=side); f = lambda p: w + side * p[0] - pal * p[1] + along * p[2]; H = .0011            # x towards the thumb, y the back of the hand, z to the finger tips
    F = Field(*bound([w, pm], .055), H)
    for c, r in (((.013, .000, .012), .0105), ((.001, .001, .010), .0100), ((-.011, .000, .013), .0090), ((.018, -.002, .026), .0100), ((.007, .001, .027), .0098), ((-.004, .001, .027), .0100), ((-.015, -.001, .026), .0092)): F.add(ell(f(c), r), k=.0025)
    F.noise(.0006, .008, 1); save('Hand.carpus.L', F)
    FI = {1: ((.021, -.004, .030), (.060, -.014, .066), [.034, .036], .0074), 2: ((.017, 0, .036), (.0255, .004, .098), [.046, .030, .031], .0064), 3: ((.005, .001, .037), (.0065, .005, .102), [.051, .034, .033], .0066), 4: ((-.006, .001, .036), (-.0125, .004, .096), [.047, .032, .031], .0062), 5: ((-.017, -.001, .034), (-.0305, .001, .086), [.036, .024, .028], .0056)}
    CURL = {1: (4, 16, 20), 2: (10, 22, 20), 3: (12, 24, 22), 4: (14, 25, 22), 5: (15, 26, 22)}; JO = {}
    for n, (b, k_, Ls, r) in FI.items():
        b, k_ = np.array(b), np.array(k_); d = un(k_ - b); pts = [b, k_]; ax = np.array([1., 0, 0]) if n > 1 else un([.45, .9, -.1]); q = k_; dirs = []
        for i, l in enumerate(Ls):
            a_ = -math.radians(CURL[n][i]); d = d * math.cos(a_) + np.cross(ax, d) * math.sin(a_) + ax * (ax @ d) * (1 - math.cos(a_)); pull = .86 if i == 0 and n > 1 else 1; d = un(d * [pull, 1, 1]); q = q + d * l; pts.append(q); dirs.append(d)
        JO[n] = np.array([f(p) for p in pts])
        for i in range(len(pts) - 1):
            a_, c_ = np.array(pts[i]), np.array(pts[i + 1]); dd = un(c_ - a_); last = i == len(pts) - 2; r_ = r * (1.0, .92, .84, .78)[i]; a_ = a_ + dd * (.0012 if i else 0); l = np.linalg.norm(c_ - a_); F = Field(*bound([f(a_), f(c_)], .024), H)
            if last:                                       # claw: thick root, hooked sharp tip
                up = un(np.cross(ax, dd)); up = up * np.sign(up[1] if abs(up[1]) > .2 else 1); F.add(tube([f(a_ + dd * .002), f(a_ + dd * l * .30 + up * .0010), f(a_ + dd * l * .62 + up * .0012), f(c_ - up * .0050 + dd * .004)], [r_ * 1.12, r_ * .86, r_ * .66, .0009], 20))
            else:
                F.add(tube([f(a_), f(a_ + dd * l * .22), f(a_ + dd * l * .5), f(a_ + dd * l * .80), f(c_ - dd * .003)], [r_ * 1.14, r_ * .78, r_ * .64, r_ * .78, r_ * 1.16], 22)); pr = un(np.cross(dd, ax))
                for k in (1, -1): F.add(ball(f(c_ - dd * .003 + ax * k * r_ * .42), r_ * .86), k=.002)
            save(f'Hand.f{n}{i}.L', F.noise(.00035, .006, n * 7 + i))
    np.savez(P / 'work/hand_joints.npz', **{str(k): v for k, v in JO.items()}, w=w)
    F = Field(*bound([w, pm], .07), H)                      # tendons on the back of the hand
    for n in (2, 3, 4, 5): b, k_ = np.array(FI[n][0]), np.array(FI[n][1]); strand(F, [f(b * [.7, 1, .15] + [0, .0105, 0]), f(b * .6 + k_ * .4 + [0, .0095, 0]), f(k_ + [0, .0068, -.004])], [.0024, .0016, .0026], .002)
    save('Sinew.hand.L', F.noise(.0004, .006, 3))
if which == 'neck':
    n0, h0 = J['neck'], J['head']; H = .0013; C = spline([(0, .050, 1.395), (0, .046, 1.450), (0, .036, 1.510), (0, .024, 1.565), (0, .020, 1.622), (0, .021, 1.652)], 10); t = np.gradient(C, axis=0)
    for i, (c, d) in enumerate(zip(C, t)):
        d = un(d); r = np.interp(i, [0, 8], [.0215, .0185]); F = Field(*bound([c], .068), H); b = un([0, 1, 0] - d * d[1]); F.add(tube([c - d * .0085, c + d * .0085], r, 0, (b, .82))); F.groove(tube([c - [.0, 0, 0] + b * 0 + np.array([math.cos(a), 0, 0]) * r + b * math.sin(a) * r * .82 for a in np.linspace(math.pi, 2 * math.pi, 14)], .0025), .0035, .005)
        F.add(tube([c + b * .012, c + b * .034 - d * .006, c + b * np.interp(i, [0, 8], [.056, .044]) - d * .016], [.0085, .0055, .0062], 10, ((1, 0, 0), .75)), k=.006)              # spine
        for k in (1, -1): F.add(tube([c + b * .010 + [k * .010, 0, 0], c + b * .010 + [k * .030, 0, 0] - d * .004], [.0085, .0062]), k=.006); F.add(ell(c + b * .018 + [k * .018, 0, 0], .0085), k=.005)
        F.cut(tube([c + b * .019 - d * .03, c + b * .019 + d * .03], .0045), k=.002); save(f'Neck.v{i}', F.noise(.0009, .010, i).noise(.0004, .005, 20 + i))
    from scipy.spatial import ConvexHull                   # the same bones for the game: a drum, a spine and two side processes, all solid
    def solid(p): p = np.asarray(p); h = ConvexHull(p); f = h.simplices.copy(); g_ = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); m = (g_ * h.equations[:, :3]).sum(1) < 0; f[m] = f[m][:, ::-1]; return p, f
    for i, (c, d) in enumerate(zip(C, t)):
        d = un(d); r = np.interp(i, [0, 8], [.0232, .0200]); b = un([0, 1, 0] - d * d[1]); x = np.array([1., 0, 0]); L_ = np.interp(i, [0, 7, 9], [.060, .050, .040])
        S_ = [solid([c + x * math.sin(a) * r + b * math.cos(a) * r * .84 + d * z for z in (-.0105, .0105) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False) + math.pi / 6]), solid([c + b * .010 + d * .008, c + b * .010 + x * .010 - d * .008, c + b * .010 - x * .010 - d * .008, c + b * L_ * .92 - d * .019, c + b * L_ * .90 + x * .0052 - d * .028, c + b * L_ * .90 - x * .0052 - d * .028]), solid([c + b * .008 + x * s_ * .034 + d * z for s_ in (1, -1) for z in (-.008, .003)] + [c + b * .020 + x * s_ * .028 - d * .003 for s_ in (1, -1)])]
        o_ = np.cumsum([0] + [len(q[0]) for q in S_]); PO[f'Neck.v{i}'] = [np.concatenate([q[0] for q in S_]).tolist(), np.concatenate([q[1] + a for q, a in zip(S_, o_)]).tolist()]
    F = Field(*bound([C[0], C[-1]], .115), .0015); r = np.random.default_rng(5)
    for a0, a1, w_, wide in ((-2.55, -2.35, .0040, .092), (-.60, -.80, .0040, .092), (-2.15, -2.05, .0028, .070), (-1.0, -1.1, .0028, .070), (.30, .05, .0036, .085), (2.84, 3.09, .0036, .085), (-2.75, -2.75, .0026, .110), (-.40, -.40, .0026, .110), (-1.45, -1.40, .0020, .040)):       # cords from the skull, fanning out to the collar bones
        p = [C[i] + np.array([math.cos(a) * rr, math.sin(a) * rr * .95, 0]) for i, a, rr in zip((8, 6, 4, 2, 0), np.linspace(a0, a1, 5), (.036, .034, .036, .046, wide * .8))]; strand(F, p, [w_ * 1.7, w_, w_ * .8, w_, w_ * 1.6], .003, None, 26)
    save('Sinew.neck', F.noise(.0007, .008, 9))
    for k in (1,):                                         # collar bones, first ribs, breast bone: seen through the neck opening
        F = Field((-.17, -.13, 1.36), (.17, .10, 1.52), .0018)
        for k in (1, -1):
            F.add(tube([(k * .014, -.052, 1.456), (k * .055, -.062, 1.468), (k * .105, -.026, 1.480), (k * .150, .008, 1.486)], [.0110, .0082, .0082, .0105], 24), k=.006)
            for z, r_ in ((1.440, .062), (1.412, .078)): F.add(tube([(k * r_ * math.sin(a), .040 - r_ * 1.25 * math.cos(a) * -1 * -1 if False else .035 + r_ * 1.15 * math.cos(a), z + .012 * math.cos(a)) for a in np.linspace(.35, 2.95, 9)], .0062, 26, ((0, 0, 1), 1.35)), k=.004)
        F.add(box((0, -.050, 1.420), (.022, .0065, .036), (14, 0, 0), .005), k=.008); save('Neck.collar', F.noise(.0008, .014, 4))
import json; json.dump(PO, open(P / f'work/p_{which}.json', 'w')); np.savez_compressed(P / f'work/s_{which}.npz', names=np.array(list(out)), **{n + '_v': v for n, (v, f_) in out.items()}, **{n + '_f': f_ for n, (v, f_) in out.items()})
