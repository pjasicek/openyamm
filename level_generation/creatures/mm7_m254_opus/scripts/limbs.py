"""Step 1b: arms and legs of the closed statue, left side; the right side is the mirror image. -> work/parts/*.npz (detailed mesh and a dense mesh the game mesh is thinned from).
Each limb is one skin without rims or rings; rig.py keeps the segments stiff and lets only a hand's breadth over elbow and knee give, half of the bend on the joint's own bone."""
from shapes import *
from bones import *
M = Muscle; PI = math.pi
# angles: 0 = front of the limb, + = outside. keys: s, angle, centre, thick, wide
UPPER = Limb(FR['upper'], [(-.03, .060, .058), (.05, .060, .057), (.11, .051, .048), (.16, .046, .041), (.215, .046, .044), (.255, .0430, .0430), (.30, .0440, .0440)], [
    M((.030, -24, .020, .020, .022), (.10, -20, .031, .034, .027), (.165, -17, .034, .039, .030), (.225, -12, .029, .029, .024), (.275, -4, .022, .014, .012)),          # biceps, inner head
    M((.030, 18, .020, .020, .022), (.10, 22, .031, .034, .026), (.160, 24, .034, .038, .028), (.215, 20, .029, .028, .022), (.268, 8, .022, .013, .010)),             # outer head
    M((.120, 68, .026, .010, .010), (.19, 66, .030, .024, .021), (.245, 58, .030, .021, .019), (.285, 50, .028, .015, .014)),                                       # brachialis
    M((.030, 128, .022, .018, .020), (.105, 124, .032, .036, .028), (.150, 126, .034, .034, .027), (.205, 134, .028, .021, .019), (.255, 150, .024, .012, .012)),       # triceps, outer head
    M((.020, -150, .024, .020, .022), (.110, -146, .032, .035, .031), (.165, -146, .034, .036, .030), (.225, -154, .028, .021, .020), (.262, -164, .024, .013, .012)),    # long head
    M((.090, 178, .024, .012, .016), (.17, 180, .030, .021, .022), (.235, 180, .028, .017, .019), (.285, 180, .026, .016, .016)), M((.10, -86, .024, .010, .012), (.18, -82, .029, .015, .017), (.26, -84, .029, .013, .016))], .0028)
FORE = Limb(FR['fore'], [(-.03, .0445, .0450), (.012, .0440, .0450), (.05, .043, .044), (.10, .036, .037), (.16, .031, .034), (.24, .0275, .034)], [
    M((-.030, 66, .026, .012, .012), (.020, 58, .031, .025, .022), (.065, 46, .031, .027, .023), (.115, 34, .026, .020, .018), (.170, 26, .022, .011, .011)),            # brachioradialis
    M((-.005, 108, .026, .014, .014), (.045, 104, .031, .029, .024), (.085, 102, .030, .027, .022), (.140, 98, .025, .017, .016), (.200, 92, .023, .009, .011)),         # extensors
    M((.005, 146, .025, .012, .012), (.055, 144, .030, .023, .019), (.105, 140, .027, .021, .018), (.190, 132, .022, .010, .011)),
    M((-.010, -62, .026, .014, .016), (.045, -64, .031, .031, .027), (.085, -60, .030, .029, .026), (.145, -52, .025, .017, .018), (.200, -46, .022, .010, .012)),       # flexors
    M((.0, -14, .022, .012, .013), (.055, -18, .029, .027, .020), (.100, -14, .027, .023, .018), (.170, -8, .022, .011, .011)), M((.01, -120, .026, .012, .014), (.06, -118, .030, .027, .024), (.11, -114, .027, .021, .020), (.19, -108, .022, .010, .012))], .0024)
THIGH = Limb(FR['thigh'], [(-.05, .080, .076), (.06, .078, .072), (.18, .066, .060), (.28, .059, .055), (.335, .057, .0565), (.40, .059, .0585)], [
    M((-.02, 16, .040, .030, .024), (.07, 12, .052, .042, .030), (.165, 8, .058, .044, .033), (.245, 4, .053, .034, .027), (.325, 1, .043, .021, .020)),                  # rectus femoris
    M((-.01, 74, .040, .032, .034), (.08, 66, .050, .040, .040), (.175, 58, .054, .043, .042), (.255, 48, .050, .036, .034), (.345, 36, .042, .023, .022)),              # vastus lateralis
    M((.110, -46, .038, .018, .020), (.200, -46, .048, .032, .030), (.275, -44, .050, .036, .032), (.325, -42, .046, .029, .026), (.362, -38, .042, .018, .018)),        # vastus medialis, the teardrop
    M((-.02, 40, .058, .018, .020), (.06, -4, .074, .013, .022), (.13, -46, .062, .017, .020), (.22, -80, .054, .017, .016), (.33, -100, .046, .014, .014)),             # sartorius
    M((-.05, -84, .044, .040, .046), (.05, -86, .050, .043, .044), (.14, -92, .046, .032, .034), (.24, -98, .040, .020, .022)),                                         # adductors
    M((-.02, 106, .046, .034, .030), (.10, 102, .056, .024, .024), (.22, 98, .052, .017, .018), (.35, 92, .044, .014, .014)),                                          # outer band
    M((-.03, 148, .040, .040, .038), (.09, 146, .050, .042, .034), (.18, 143, .052, .040, .032), (.265, 136, .047, .029, .024), (.365, 118, .045, .015, .014)),          # hamstrings
    M((-.03, -152, .040, .040, .036), (.09, -150, .050, .042, .033), (.18, -147, .051, .039, .031), (.265, -140, .046, .027, .023), (.365, -118, .045, .014, .013))], .0036)
SHIN = Limb(FR['shin'], [(-.03, .059, .0585), (.022, .0575, .0565), (.06, .049, .048), (.11, .043, .042), (.20, .039, .037), (.29, .034, .032), (.40, .035, .033)], [
    M((-.020, -146, .036, .022, .020), (.045, -138, .042, .040, .036), (.105, -132, .045, .043, .041), (.160, -134, .041, .032, .034), (.215, -144, .034, .015, .018)),   # calf, inner head
    M((-.020, 150, .036, .022, .020), (.040, 144, .041, .038, .034), (.095, 138, .043, .040, .037), (.145, 140, .039, .029, .030), (.195, 148, .034, .014, .016)),       # calf, outer head
    M((.060, 106, .034, .014, .016), (.140, 110, .038, .026, .022), (.200, 116, .035, .023, .020), (.290, 136, .030, .013, .013)), M((.060, -100, .034, .014, .016), (.150, -104, .038, .027, .023), (.215, -112, .035, .022, .020), (.295, -136, .030, .013, .013)),
    M((.012, 34, .036, .016, .014), (.070, 32, .038, .025, .020), (.120, 30, .036, .024, .019), (.200, 20, .032, .016, .014), (.300, 2, .029, .011, .010)),               # shin muscle
    M((.012, 72, .036, .016, .016), (.080, 74, .038, .025, .020), (.150, 78, .035, .022, .018), (.260, 92, .031, .012, .012)),
    M((.000, -6, .040, .020, .016), (.045, -10, .040, .021, .014), (.150, -18, .034, .016, .012), (.250, -20, .030, .014, .012), (.360, -20, .028, .014, .012)),          # edge of the shin bone
    M((.150, 180, .030, .010, .014), (.230, 180, .034, .015, .015), (.310, 180, .035, .014, .013), (.390, 180, .036, .013, .012))], .0028)
def on(L, a=None, b=None):
    for m in L.m:
        k = np.c_[m.f.x, m.f(m.f.x)]
        if b and k[-1, 0] > b[0]: k = np.vstack([k, np.r_[b[1], k[-1, 1:]]])
        if a and k[0, 0] < a[0]: k = np.vstack([np.r_[a[1], k[0, 1:]], k])
        m.f = PchipInterpolator(k[:, 0], k[:, 1:]); m.a, m.b = k[0, 0], k[-1, 0]
from scipy.interpolate import PchipInterpolator
def grow(L, keys):
    x, y = np.array(keys).T
    for m in L.m: k = np.c_[m.f.x, m.f(m.f.x)]; k[:, 2:] *= np.interp(k[:, 0], x, y)[:, None]; m.f = PchipInterpolator(k[:, 0], k[:, 1:])
    k = np.c_[L.core.x, L.core(L.core.x)]; k[:, 1:] *= np.interp(k[:, 0], x, y)[:, None]; L.core = PchipInterpolator(k[:, 0], k[:, 1:], extrapolate=True)
grow(THIGH, [(-.05, 1.04), (.05, 1.07), (.20, 1.08), (.30, 1.05), (.36, 1.04)]); grow(UPPER, [(0, 1.), (.10, 1.05), (.18, 1.07), (.26, 1.0)]); grow(FORE, [(0, .98), (.06, .96), (.12, .97), (.2, 1.)]); grow(SHIN, [(-.02, 1.04), (.05, 1.06), (.12, 1.07), (.2, 1.05), (.3, 1.04), (.4, 1.02)])
on(UPPER, b=(.25, .36)); on(FORE, a=(.02, -.07)); on(THIGH, a=(.0, -.14), b=(.32, .46)); on(SHIN, a=(.02, -.10), b=(.29, .46))
from scipy.ndimage import gaussian_filter1d, map_coordinates
def soften(L, deg, m, k=None):
    """One closed skin instead of a man without skin: the radius is taken from a table blurred by `deg` degrees round the limb and m metres along it; what the blur takes off the top of a belly is given back all round, so the limb keeps its girth."""
    if k: L.k = k
    s, th = np.linspace(-.14, .50, 641), np.arange(360) / 360 * TAU; T_ = np.broadcast_to(th, (len(s), 360)); r0 = L.r(T_, s[:, None]); r = gaussian_filter1d(gaussian_filter1d(r0, deg, axis=1, mode='wrap'), m / .001, axis=0, mode='nearest'); r = r + gaussian_filter1d((np.percentile(r0, 85, axis=1) - np.percentile(r, 85, axis=1)), 20, mode='nearest')[:, None] * .8
    def f(th, x): th, x = np.broadcast_arrays(np.asarray(th, float), np.asarray(x, float)); return map_coordinates(np.c_[r, r[:, :1]], [np.clip((x + .14) / .001, 0, 640).ravel(), (th.ravel() / TAU % 1) * 360], order=1).reshape(th.shape)
    L.r = f
soften(THIGH, 6.5, .010, .007); soften(SHIN, 6.5, .010, .006); soften(UPPER, 3.5, .006, .0035); soften(FORE, 5., .008, .005)
def slerp(A, B, w): from_ = A; v = Rot.from_matrix(A.T @ B).as_rotvec(); return A @ Rot.from_rotvec(np.outer(w, v)).as_matrix()
from scipy.spatial.transform import Rotation as Rot
class Chain:
    """Two bones under one skin. u: metres along the pair, 0 at the joint; the middle line is rounded over +-w, the frames turn over smoothly, the two radius tables pass into each other. bump(th, u): what the joint itself adds (kneecap, point of the elbow)."""
    def __init__(s, A, B, J, la, w, mix, bump): s.A, s.B, s.J, s.la, s.w, s.m, s.bump = A, B, J, la, w, mix, bump
    def mid(s, u):
        u = np.asarray(u, float); a, b = s.A.R[:, 0], s.B.R[:, 0]; t = np.clip((u + s.w) / (2 * s.w), 0, 1)[..., None]; q = s.J + s.w * (-a * (1 - t) ** 2 + b * t ** 2); return np.where((u < -s.w)[..., None], s.J + u[..., None] * a, np.where((u > s.w)[..., None], s.J + u[..., None] * b, q))
    def frames(s, u): return slerp(s.A.R, s.B.R, ss(-s.w, s.w, u))
    def r(s, th, u): k = ss(-s.m, s.m, u); return s.A.r(th, s.la + u) * (1 - k) + s.B.r(th, u) * k + s.bump(th, u)
    def skin(s, th, u):
        """rows u, columns th"""
        c, F = s.mid(u), s.frames(u); T_, U = np.meshgrid(th, u); r = s.r(T_, U); return c[:, None] + (r * np.cos(T_))[..., None] * F[:, None, :, 1] + (r * np.sin(T_))[..., None] * F[:, None, :, 2]
    def where(s, v):
        """u of any point: the nearest place of the middle line whose cross plane holds it; and its angle round the limb"""
        u = np.linspace(-.45, .45, 1801); c = s.mid(u); from scipy.spatial import cKDTree; _, i = cKDTree(c).query(v); F = s.frames(u[i]); d = v - c[i]; return u[i], np.arctan2((d * F[:, :, 2]).sum(1), (d * F[:, :, 1]).sum(1))
PIW = lambda a: (a + PI) % TAU - PI
pad_ = lambda th, u, a, c, wt, wu, h, p=2.: h * np.exp(-(np.abs(PIW(th - math.radians(a)) / math.radians(wt)) ** p + np.abs((u - c) / wu) ** p))
def ring(th, u, a, c, rt, ru, w, h): d = np.hypot(PIW(th - math.radians(a)) / math.radians(rt), (u - c) / ru); return -h * np.exp(-((d - 1) / w) ** 2)
# knee: a soft square kneecap, the tendon under it on the head of the shin, a shallow furrow at its sides; the hollow behind
KNEE = lambda th, u: pad_(th, u, 0, -.004, 33, .027, .0078, 3.) + pad_(th, u, 0, .046, 17, .020, .0050) + pad_(th, u, 78, .004, 30, .030, .0030) + pad_(th, u, -78, .004, 30, .030, .0040) - pad_(th, u, 180, .0, 40, .030, .0040) + pad_(th, u, 0, -.050, 20, .034, .0036) + ring(th, u, 0, -.004, 50, .040, .18, .0011) * ss(-.030, .010, u)
# elbow: the point of the ulna behind, the two knobs at the hinge
ELBOW = lambda th, u: pad_(th, u, 180, .000, 24, .017, .0062) + pad_(th, u, 88, -.012, 26, .018, .0022) + pad_(th, u, -88, -.010, 28, .018, .0050) + ring(th, u, 180, .0, 42, .030, .20, .0010)
LEG_ = Chain(THIGH, SHIN, S['knee'], TH, .050, .045, KNEE); ARM_ = Chain(UPPER, FORE, S['elbow'], UA, .040, .035, ELBOW)
FEND = .198
def stations(a, b, n, w=.055, dense=2.2):                  # rows along the chain, closer together over the joint
    x = np.linspace(a, b, 4000); d = 1 + (dense - 1) * np.exp(-(x / w) ** 4); c = np.r_[0, np.cumsum((d[1:] + d[:-1]) / 2)]; return np.interp(np.linspace(0, c[-1], n), c, x)
def dome(L, rows, n, s0):
    C = rows.shape[1]; th = np.arange(C) / C * TAU; r = L.r(th, s0); a = np.linspace(.18, PI / 2, n + 1)[:-1, None]; R = .088 + (r - .088) * ss(.5, 1.5, a); d = -np.cos(a)[..., None] * L.R[:, 0] + (np.sin(a) * np.cos(th))[..., None] * L.R[:, 1] + (np.sin(a) * np.sin(th))[..., None] * L.R[:, 2]; return np.concatenate([L.o + L.R[:, 0] * s0 + d * R[..., None], rows])
def capped(rows, m, first=None, last=None):
    v, f = grid(rows); C = rows.shape[1]; v = list(v); f = [tuple(x) for x in f]
    if first is not None: v.append(first); f += [(len(v) - 1, (j + 1) % C, j) for j in range(C)]
    if last is not None: v.append(last); b = (len(rows) - 1) * C; f += [(len(v) - 1, b + j, b + (j + 1) % C) for j in range(C)]
    return np.array(v), pad(f), m
def build(q):
    n = lambda x: int(round(x * q / 2) * 2); o = {}; Uo, UR = FR['upper']; To, TR = FR['thigh']; th = lambda C: np.arange(C) / C * TAU
    A_ = ARM_.skin(th(n(40)), stations(-UA - .012, FEND, n(92))); o['Arm'] = capped(A_, 'gold', first=Uo - UR[:, 0] * .030)
    B_ = LEG_.skin(th(n(48)), stations(-TH + .004, .285, n(108))); o['Leg'] = capped(dome(THIGH, B_, n(12), .004), 'gold', first=To - TR[:, 0] * .088); return o
if __name__ == '__main__':
    D, L_ = build(2.5), build(1.)
    for k in D:
        v, f, m = D[k]; lv, lf, lm = L_[k]; c = v.mean(0); f, lf = outward(v, f, c), outward(lv, lf, c)
        for s in (1, -1):
            a, b = (v, f) if s > 0 else mirror(v, f); la, lb = (lv, lf) if s > 0 else mirror(lv, lf); Part(k + ('.L' if s > 0 else '.R'), a, b, np.full(len(b), m), la, lb, np.full(len(lb), m)).save()
        print(k, len(tris(f)[0]), len(tris(lf)[0]))
