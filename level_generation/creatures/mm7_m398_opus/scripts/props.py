"""Step 1g: sword and the two arrows as their own files. Sword: +z the blade, x the edges, y the flat, origin in the middle of the fist (glTF: +y blade). Arrows: origin where the shaft enters the plate, axes of the bind pose."""
from geo import *; from sdf import *; import skel
U = skel.U; OUT = Parts('sword'); H = .0011
G0, TIP = .056, .056 + 61 * U
prof = [(G0 - .004, .0295, .0064), (G0 + .16, .0262, .0060), (G0 + .32, .0228, .0054), (TIP - .110, .0186, .0046), (TIP - .036, .0112, .0034), (TIP, .0005, .0006)]; zz, ww, tt = np.array(prof).T
F = Field((-.034, -.012, G0 - .01), (.034, .012, TIP + .004), H); X, Y, Z = np.meshgrid(*F.ax, indexing='ij'); w, t = np.interp(Z, zz, ww), np.interp(Z, zz, tt); d = np.maximum(np.maximum((np.abs(X) / w + np.abs(Y) / t - 1) * t * .96, np.abs(Y) - t * .74), np.maximum(G0 - .004 - Z, Z - TIP))
nick = 0 * d
for z, s, r in ((.17, 1, .0030), (.29, -1, .0036), (.36, 1, .0026), (.45, 1, .0040), (.52, -1, .0030), (.235, -1, .0022)): d = np.maximum(d, -(np.hypot(X - s * np.interp(z, zz, ww), Z - z) - r))
F.d = d.astype('f4'); F.groove(tube([(0, -.0064, G0 + .01), (0, -.0060, G0 + .33)], .0028), .0012, .003).groove(tube([(0, .0064, G0 + .01), (0, .0060, G0 + .33)], .0028), .0012, .003); F.noise(.0003, .010, 3)
def sec(z, w, t): return [(w, 0, z), (w * .30, -t * .74, z), (-w * .30, -t * .74, z), (-w, 0, z), (-w * .30, t * .74, z), (w * .30, t * .74, z)]
V, T = rings([sec(*p) for p in prof[:-1]]); k = len(V); V = np.vstack([V, [(0, 0, TIP)]]); T = np.concatenate([T, [((len(prof) - 2) * 6 + j, (len(prof) - 2) * 6 + (j + 1) % 6, k) for j in range(6)]]); OUT.add('Blade', F.mesh(), outward((V, T)))
F = Field((-.135, -.02, G0 - .025), (.135, .02, G0 + .02), H).add(tube([(-.121, 0, G0), (-.06, 0, G0), (0, 0, G0), (.06, 0, G0), (.121, 0, G0)], [.0092, .0080, .0105, .0080, .0092], 30)); F.add(box((0, 0, G0), (.030, .0125, .0105), r=.004), k=.004); F.noise(.0005, .012, 4)
s = lambda x, r: [(x, r * 1.1, G0 + r * 1.1), (x, -r * 1.1, G0 + r * 1.1), (x, -r * 1.1, G0 - r * 1.1), (x, r * 1.1, G0 - r * 1.1)]; m = rings([s(x, r) for x, r in ((-.129, .0078), (-.045, .0078), (0, .0118), (.045, .0078), (.129, .0078))], caps=(True, True)); OUT.add('Guard', F.mesh(), outward(m))
F = Field((-.022, -.022, -.115), (.022, .022, .05), H).add(tube([(0, 0, G0 - .008), (0, 0, 0), (0, 0, -.060), (0, 0, -.108)], [.0125, .0135, .0130, .0115], 20))
for i in range(13): z = .040 - i * .0112; F.groove(tube([(.0145 * math.cos(a), .0145 * math.sin(a), z - .0112 * a / 2 / math.pi) for a in np.linspace(0, 2 * math.pi, 18)], .0010), .0013, .0022)
F.noise(.0004, .007, 6); m = rings([[(r * math.cos(a), r * math.sin(a), z) for a in 2 * math.pi * np.arange(6) / 6] for z, r in ((G0 - .008, .0135), (-.02, .0145), (-.108, .0125))]); OUT.add('Grip', F.mesh(), outward(m))
a = np.linspace(0, 2 * math.pi, 61)[:-1]; ring = np.c_[.0270 * np.sin(a), 0 * a, -.139 + .0270 * np.cos(a)]; F = Field((-.045, -.018, -.185), (.045, .018, -.095), H).add(tube(np.vstack([ring, ring[:1]]), .0072)).add(tube([(0, 0, -.104), (0, 0, -.115)], [.0135, .0120]), k=.004); F.noise(.0004, .009, 7); OUT.add('Ring.pommel', F.mesh(), band(ring, .0072, 5, 14)); OUT.save()
px = json.load(open(P / 'work/arrow_px.json')); from barrel import body                       # the entry points lie on the plate
info = {}
for n, (x, h), dr, L, seed in (('high', px['high'], (12, -29, 28), 51, 1), ('flank', px['flank'], (-10, -30, 3.5), 34, 2)):
    f = np.linspace(-20, -5, 600); f0 = float(np.interp(0, -body(np.full(600, x), f, np.full(600, h)), f)); d = unit(np.array(dr, float) * [1, -1, 1]); up = unit(np.cross(d, np.cross([0, 0, 1.], d))); sd = np.cross(d, up); OUT = Parts('arrow_' + n); L *= U; a0 = -.050                                      # the head is deep inside
    F = Field(np.minimum(d * a0, d * L) - .02, np.maximum(d * a0, d * L) + .02, .0012).add(tube([d * a0, d * L * .5 + up * .0015, d * L], .0062, 20)); F.add(tube([d * (L - .006), d * (L + .004)], .0072), k=.002); F.noise(.0004, .012, seed); V, T = rings([[c + (up * math.cos(b) + sd * math.sin(b)) * r * 1.2 for b in 2 * math.pi * (np.arange(4) + .5) / 4] for c, r in ((d * a0, .0062), (d * L * .5 + up * .0015, .0062), (d * (L + .004), .0062))], caps=(False, True)); OUT.add('Shaft', F.mesh(), outward((V, T))); M = []; Hh = []
    for i in range(3):
        b = 2 * math.pi * i / 3 + .4; o = up * math.cos(b) + sd * math.sin(b); s_ = np.cross(d, o); hi = [(L - .006, .034), (L - .030, .0375), (L - .085, .034), (L - .128, .012), (L - .140, .004)]
        def vane(pr, th): v = [d * a - o * -.004 + s_ * th for a, _ in pr] + [d * (a + (.016 if j < 3 else 0)) + o * q + s_ * th * .4 for j, (a, q) in enumerate(pr)]; n_ = len(pr); return np.array(v), np.array([t for j in range(n_ - 1) for t in ((j, j + 1, n_ + j + 1), (j, n_ + j + 1, n_ + j))])
        lo = [hi[0], hi[2], hi[4]]
        for q, B in ((lo, M), (hi, Hh)):
            for th in (.0006, -.0006): v, t = vane(q, th); nn = np.cross(v[t[0][1]] - v[t[0][0]], v[t[0][2]] - v[t[0][0]]); B.append((v, t if nn @ s_ * th > 0 else t[:, ::-1]))
    OUT.add('Feather', join(*Hh), join(*M)); OUT.save(); info[n] = dict(at=[x * U, -f0 * U, (h + skel.WAIST) * U], dir=d.tolist(), length=L); print(n, 'enters at f', round(f0, 1))
json.dump(info, open(P / 'work/arrows.json', 'w'))
