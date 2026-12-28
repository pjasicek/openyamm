"""Step 1d: what stands inside the plate: ribs that run down and forward to the breastbone, the column with its processes, neck, collar bones and shoulder blades. Pixel units as in cuirass.py."""
from geo import *; from sdf import *; import skel
OUT = Parts('trunk'); U = skel.U
world = lambda v: np.c_[v[:, 0] * U, -v[:, 1] * U, (v[:, 2] + skel.WAIST) * U]; turn = lambda m: (m[0], m[1][:, ::-1]); H = .17
def field(P_, m): p = np.asarray(P_, float)[:, :3]; F = Field(p.min(0) - m, p.max(0) + m, H); F.d[:] = 5; return F
def add(F, *a, k=0.):
    for p in a: F.d = smin(F.d, p.fn(F.ax[0][:, None, None], F.ax[1][None, :, None], F.ax[2][None, None, :]).astype('f4'), k)
def out(n, F, lo): v, f = F.mesh(); OUT.add(n, turn((world(v), tri(f))), turn((world(lo[0]), lo[1])))
SP = np.array([(0, -5.0, -8), (0, -3.6, 0), (0, -3.8, 8), (0, -6.0, 18), (0, -7.6, 28), (0, -6.8, 36), (0, -4.2, 43), (0, -1.6, 48), (0, .6, 52.6), (0, 1.6, 56.0), (0, 2.3, 60.5)], float); sp = spline(SP, 400); hz = lambda h: np.array([np.interp(h, sp[:, 2], sp[:, i]) for i in range(3)])
# column: bodies with waists between them, a spine at the back of each
VH = np.r_[np.arange(-6, 12, 4.2), np.arange(14.6, 41, 3.3), [43.2, 45.7, 48.1, 50.6, 53.0, 55.4, 57.8]]; F = field(SP, 6); lo = []
for i, h in enumerate(VH):
    c = hz(h); t = unit(hz(h + .5) - hz(h - .5)); b = np.cross(t, [1, 0, 0]); b = b * -np.sign(b[1]); nk = h > 42; r = 1.75 if nk else 2.0 if h > 13 else 2.4; hh = 1.0 if nk else 1.35 if h > 13 else 1.7
    add(F, tube([c - t * hh, c - t * hh * .3, c + t * hh * .3, c + t * hh], [r, r * .82, r * .82, r]), k=.35); q = c + b * (2.35 if nk else 3.6) - t * (1.2 if not nk else .8); add(F, tube([c + b * 1.2, q], [1.0, .85 if nk else .55], flat=((1, 0, 0), .62)), k=.5); [add(F, tube([c + b * .7, c + b * 1.2 + np.array([k * (2.5 if nk else 3.0), 0, 0])], [.8, .55]), k=.5) for k in (1, -1)]
    if h > 13: lo.append(turn_ := None)
F.d += .16 * lattice(F.ax, 1.6, 2); hs = np.r_[-8, 0, 8, 16, 26, 36, 42]; c = np.array([hz(h) for h in hs]); body_ = rings([[c_ + np.array([r * math.sin(t), r * math.cos(t), 0]) for t in 2 * math.pi * (np.arange(5) + .5) / 5] for c_, r in zip(c, (2.5, 2.4, 2.3, 2.1, 2.0, 2.0, 1.9))])
nh = [42, 43.2, 44.5, 45.7, 46.9, 48.1, 49.3, 50.4, 51.5, 52.8, 54.0, 55.2, 56.5, 59.4]; nr = [1.35, 1.95] * 7; nb = rings([[hz(h) + np.array([r * math.sin(t), r * math.cos(t), 0]) for t in 2 * math.pi * (np.arange(6) + .5) / 6] for h, r in zip(nh, nr)])
sps = []
for h in (43.2, 45.7, 48.1, 50.4, 52.8, 55.2): c_ = hz(h); sps.append(outward(rings([[c_ + [math.sin(t) * w, -y, math.cos(t) * z - d] for t in 2 * math.pi * np.arange(3) / 3] for y, w, z, d in ((1.2, .95, .95, 0), (2.95, .70, .75, .45))], caps=(True, True))))
sps = [(v, f[1:]) for v, f in sps]
v, f = F.mesh(); cut = 41.0; low = v[tri(f)].mean(1)[:, 2] < cut; T = tri(f); OUT.add('Bone.spine', turn((world(v), T[low])), turn((world(body_[0]), outward(body_)[1]))); OUT.add('Bone.neck', turn((world(v), T[~low])), turn(join(*[(world(m[0]), m[1]) for m in [outward(nb)] + sps])))
# ribs
WR = [6.4, 9.2, 11.2, 12.5, 13.1, 13.2, 12.8, 12.0]; HB = np.array([44.0, 41.2, 38.0, 34.6, 31.0, 27.4, 23.8, 20.2]); FF = [7.6, 9.4, 10.6, 11.3, 11.5, 11.3, 10.6, 9.4]
for k in (1, -1):
    F = None; L = []; R = []
    for i in range(8):
        w, h, ff = WR[i], HB[i], FF[i]; b = hz(h); drop = 5.5 + 1.2 * i if i < 5 else 11 - .2 * i; j = np.sin(i * 3.1 + k) * .5; e = [(1.6, b[1] - .6, h + .4), (w * .50, b[1] - 2.6, h - .3), (w * .90, b[1] * .52 - .5, h - drop * .30), (w, 1.6, h - drop * .62 + j), (w * .86, ff * .66, h - drop * .92 + j), (w * .52, ff * .95, h - drop)]; 
        if i < 7: e.append((1.6, ff + .6, h - drop + (1.0 + .5 * i if i > 2 else .2)))
        e = np.array(e, float) * [k, 1, 1]; R.append((e, [.85] + [.92] * (len(e) - 3) + [.80, .85 if i < 7 else .3]))
    F = field(np.concatenate([e for e, r in R]), 3)
    for e, r in R: add(F, tube(e, r, 40, ((0, 0, 1), 1.35)))
    F.d += .10 * lattice(F.ax, 1.5, 8)
    for e, r in R: L.append(band(spline(e, 60), np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(r)), r) * .95, 3, 6, False, up=(0, 0, 1)))
    out(f'Bone.ribs.{"L" if k > 0 else "R"}', F, join(*L))
st = np.array([(0, 8.4, 40.5), (0, 10.4, 36.5), (0, 11.8, 31), (0, 12.2, 25), (0, 11.5, 21)]); F = field(st, 4); add(F, tube(st, [1.9, 2.2, 1.7, 1.8, .8], 30, ((0, 1, 0), .45))); F.d += .14 * lattice(F.ax, 1.7, 9); out('Bone.breast', F, band(st, np.array([1.9, 2.2, 1.7, 1.8, .8]) * .9, 4, 5, False, up=(0, 1, 0), flat=.45))
# collar bone and shoulder blade, his left; the joint ball sits in the blade's socket
sh = skel.J['shoulder'] / U; sh = np.array([sh[0], -sh[1], sh[2] - skel.WAIST]); cl = np.array([(2.0, 8.0, 40.6), (6, 8.2, 42.2), (10, 5.0, 43.4), (sh[0] - .6, sh[1] + 1.0, sh[2] + 3.0)]); F = field(np.vstack([cl, sh]), 7); add(F, tube(cl, [1.25, .95, .95, 1.35], 40)); F.d += .10 * lattice(F.ax, 1.4, 5); out('Bone.collar.L', F, band(spline(cl, 30), np.interp(np.linspace(0, 1, 30), [0, .3, .7, 1], [1.2, .95, .95, 1.3]), 4, 6, False, up=(0, 0, 1)))
A = np.array([(sh[0] - 2.4, sh[1] - .6, sh[2] + .4), (sh[0] - 6.5, sh[1] - 6.0, sh[2] + 1.6), (sh[0] - 8.6, sh[1] - 8.6, sh[2] - 12.5), (sh[0] - 4.6, sh[1] - 4.6, sh[2] - 5.4)]); F = field(np.vstack([A, cl]), 4)
nA = unit(np.cross(A[2] - A[0], A[1] - A[0])); u1 = unit(A[1] - A[0]); u2 = np.cross(nA, u1); q2 = [((a - A[0]) @ u1, (a - A[0]) @ u2) for a in A]; X = [F.ax[0][:, None, None] - A[0][0], F.ax[1][None, :, None] - A[0][1], F.ax[2][None, None, :] - A[0][2]]; a_, b_, n_ = [sum(X[i] * d[i] for i in range(3)) for d in (u1, u2, nA)]; F.d = np.minimum(F.d, smin(poly2(q2, a_, b_) * .8, np.abs(n_) - .42, 0) * 0 + np.maximum(poly2(q2, a_, b_), np.abs(n_) - .50)).astype('f4')
ac = [A[1] * .55 + A[0] * .45 + [0, -1, 1.2], A[0] + [.6, -.6, 2.0], cl[-1] + [.8, -.6, .2]]; add(F, tube(ac, [.8, 1.0, 1.2], 16), k=.6); add(F, ell(A[0] + [.2, 0, -.2], (1.5, 2.0, 2.4)), k=1.0); F.cut(ball(sh, 2.75), k=.4); F.d += .10 * lattice(F.ax, 1.5, 6); v, f = F.mesh(); f = tri(f); v, f = biggest(v, f); out('Bone.blade.L', F, thin(v, f, 78)); OUT.save()
