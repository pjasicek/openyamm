"""His skull, own sculpt after the sprite: long face, 170 mm from the edge of the mail to the chin, wide calm cheekbones, dark sockets, mouth a straight closed slit with small worn teeth. Origin at ear height, metres, face to -Y.
Everything behind the sockets, nose and slit is solid or a dark ground. Detailed mesh with teeth, cracks and grain; game mesh laid on a plain field: skull as a mirrored half with sockets and nose cut out and pushed in, jaw as rings, one zigzag strip per tooth row. -> work/s_skull.npz (Skull, Jaw, Teeth.U, Teeth.L, Dark.mouth)."""
import os
from geo import *; from sdf import *
O = np.array([0, 0, 1.700]); OUT = Parts('skull'); ZU = lambda x: -.0385 + 5.5 * np.asarray(x) ** 2; ZL = lambda x: ZU(x) - .0045                      # the slit: dark line of 5 mm, corners rise 6 mm
def M(p, k): return [(a * k, *b) for a, *b in p]
def crack(F, pts, w, d, seed, n=30): r = np.random.default_rng(seed); F.groove(tube(spline(pts, n) + r.normal(0, .0010, (n, 3)), w), d, w * 1.8)
def arch(a, w, y0, y1): return np.array([w * math.sin(a), y1 + (y0 - y1) * max(math.cos(a), 0) ** .85])
UP = [arch(a, .0335, -.1200, -.066) for a in np.radians([-84, -66, -50, -36, -22, -7.5, 7.5, 22, 36, 50, 66, 84])]; LO = [arch(a, .0320, -.1185, -.064) for a in np.radians([-82, -64, -48, -34, -20.5, -6.8, 6.8, 20.5, 34, 48, 64, 82])]
def upper(H, plain):
    F = Field((-.090, -.150, -.075), (.090, .115, .140), H); rng = np.random.default_rng(628)
    F.add(ell((0, .012, .060), (.072, .094, .069))).add(ell((0, -.048, .064), (.057, .058, .050)), k=.03).add(ell((0, .010, .000), (.046, .060, .030)), k=.03)
    F.add(ell((0, -.058, .012), (.043, .050, .058)), k=.024).add(ell((0, -.076, -.018), (.0350, .043, .032)), k=.020)
    for k in (1, -1):
        F.groove(ell((k * .080, -.045, .048), (.018, .036, .036)), .010, .024)
        F.add(tube(M([(.004, -.1050, .0690), (.018, -.1055, .0735), (.036, -.0980, .0775), (.0520, -.0815, .0725), (.0600, -.0660, .0600)], k), [.0072, .0072, .0070, .0066, .0060], 26), k=.024)
        F.add(tube(M([(.0605, -.0670, .0620), (.0610, -.0690, .0430), (.0560, -.0800, .0240)], k), [.0056, .0050, .0066], 14), k=.012)
        F.add(tube(M([(.0170, -.1085, .0100), (.0350, -.1040, .0125), (.0530, -.0860, .0200), (.0625, -.0630, .0250)], k), [.0070, .0092, .0098, .0076], 22), k=.014)
        F.add(tube(M([(.0615, -.0640, .0250), (.0675, -.0400, .0260), (.0660, -.0060, .0230)], k), [.0074, .0060, .0066], 20, ((1, 0, 0), .75)), k=.007)
        F.add(tube(M([(.0140, -.1130, .0560), (.0110, -.1160, .0400), (.0145, -.1180, .0160), (.0135, -.1185, -.0060)], k), [.0062, .0056, .0060, .0064], 18), k=.014)
    for k in (1, -1): F.add(ell((k * .0560, -.0600, .0480), (.0065, .0230, .0230)), k=.008)
    F.add(tube([(0, -.1060, .0680), (0, -.1130, .0540), (0, -.1205, .0420), (0, -.1240, .0350)], [.0090, .0074, .0062, .0044], 16), k=.014)
    F.add(tube([(q[0] * .95, q[1] + .0050, -.0230) for q in UP], .0090, 40), k=.012)
    F.add(tube([(q[0] * .985, q[1] + .0030, ZU(q[0]) + .0150) for q in UP], .0062, 40), k=.006)
    if not plain:
        for q in UP: F.add(tube([(q[0] * .96, q[1] + .0030, -.0150), (q[0] * .985, q[1] + .0014, ZU(q[0]) + .0125)], [.0026, .0046]), k=.005)          # roots under the gum line
        F.noise(.0011, .024, 3).noise(.0004, .007, 4)
    for k in (1, -1):
        F.cut(ell((k * .0325, -.114, .0500), (.0208, .034, .0192), (0, k * 14, 0)), k=.004).cut(ell((k * .0285, -.088, .0500), (.0165, .034, .0155)), k=.006)        # closed 60 mm deep
        F.groove(ell((k * .0360, -.112, -.0080), (.012, .012, .012)), .0055, .014); F.cut(ell((k * .0052, -.128, .0085), (.0072, .036, .0150), (0, k * -13, 0)), k=.002); F.cut(ell((k * .0600, -.030, -.024), (.0130, .036, .0300)), k=.010)
    F.cut(ell((0, -.128, .0205), (.0058, .034, .0115)), k=.003); F.cut(func((-.07, -.16, -.09), (.07, .02, .0), lambda x, y, z: z - (ZU(np.clip(x, -.05, .05)) + .0085)), k=.0015)
    if not plain: crack(F, [(-.026, -.100, .096), (-.022, -.108, .086), (-.027, -.110, .078)], .0007, .0024, 1); crack(F, [(.034, -.096, .100), (.030, -.104, .090), (.036, -.106, .083), (.032, -.110, .076)], .0006, .0022, 2); crack(F, [(-.022, -.116, -.008), (-.034, -.108, -.002), (-.046, -.098, .008)], .0006, .0018, 5); crack(F, [(.024, -.116, -.014), (.027, -.114, -.004), (.022, -.116, .004)], .0005, .0016, 6)
    return F
BODY = [(.000, -.1165, -.0785), (.0135, -.1135, -.0780), (.0265, -.0945, -.0740), (.0405, -.0640, -.0650), (.0505, -.0300, -.0520)]; RAMUS = [(.0505, -.0300, -.0520), (.0545, -.0220, -.0240), (.0560, -.0120, .0040), (.0560, -.0060, .0160)]
def lower(H, plain):
    G = Field((-.080, -.150, -.110), (.080, .040, .040), H); rng = np.random.default_rng(629)
    for k in (1, -1):
        G.add(tube(M(BODY, k), [.0110, .0108, .0100, .0092, .0095], 28, ((0, 0, 1), 1.48)), k=.008); G.add(tube(M(RAMUS, k), [.0100, .0072, .0056, .0060], 20, ((0, 1, 0), 2.35)), k=.012)
        if not plain: G.add(tube(M([(.0540, -.0360, -.0260), (.0550, -.0440, .0000)], k), [.0080, .0034], 8, ((0, 1, 0), 1.3)), k=.010)
        G.add(ell((k * .0105, -.1180, -.0850), (.0090, .0080, .0075)), k=.010).groove(ell((k * .0270, -.1080, -.0720), (.008, .008, .008)), .0025, .010)
        if not plain: G.groove(ball((k * .0240, -.1110, -.0680), .0008), .0022, .0026)
    G.add(tube([(q[0] * .97, q[1] + .0045, ZL(q[0]) - .0185) for q in LO], .0070, 40), k=.012)
    if not plain:
        for q in LO: G.add(tube([(q[0] * .97, q[1] + .0035, -.0690), (q[0] * .985, q[1] + .0018, ZL(q[0]) - .0125)], [.0024, .0046]), k=.005)
        G.noise(.0010, .020, 13).noise(.0004, .007, 14)
    G.cut(func((-.0440, -.16, -.08), (.0440, -.01, .03), lambda x, y, z: np.maximum(ZL(np.clip(x, -.05, .05)) - .0090 - z, np.abs(x) - .0440)), k=.0015)
    if not plain: crack(G, [(.010, -.128, -.062), (.013, -.126, -.074), (.009, -.126, -.086)], .0006, .0020, 9)
    return G
def teeth(A, up):
    """Detailed row: worn crowns of uneven length."""
    rng = np.random.default_rng(630 + up); T = Field((-.050, -.140, -.070), (.050, -.040, -.015), .0008); d = 1 if up else -1; e0 = ZU if up else ZL
    for i, q in enumerate(A):
        w = ((.0050, .0041, .0043, .0044, .0046, .0048) if up else (.0038, .0040, .0043, .0045, .0048, .0050))[int(abs(i - 5.5))]; e = e0(q[0]) + d * rng.uniform(-.0006, .0012); T.add(tube([(q[0] * .985, q[1] + .0022, e0(q[0]) + d * .0135), (q[0] * .990, q[1] + .0012, e0(q[0]) + d * .0070), (q[0] * .985, q[1] + .0022, e + d * .0026)], [w * .70, w * .95, w * .84]))
    T.noise(.0002, .004, 5); return T.mesh()
def zigzag(w0, y0, y1, ang, up):
    """Game row: every tooth a face with its own lower corners, the gaps between them drawn back and shorter."""
    d = 1 if up else -1; e0 = ZU if up else ZL; ang = np.radians(ang); mid = np.r_[ang[0] - (ang[1] - ang[0]) / 2, (ang[1:] + ang[:-1]) / 2, ang[-1] + (ang[-1] - ang[-2]) / 2]; pt = lambda a: arch(a, w0, y0, y1)
    def at(a, inn, z): q = pt(a); t = unit(pt(a + .02) - pt(a - .02)); n = np.array([t[1], -t[0]]); return [*(q - n * inn), e0(q[0]) + d * z]
    V, F = [], []; n = len(ang); a_ = lambda *q: (V.append(at(*q)), len(V) - 1)[1]; T = [a_(m, .0008, .0135) for m in mid]; G_ = [a_(m, .0022, .0040) for m in mid]; I = [a_(m, .0085, .0030) for m in mid]; L, R = [], []
    for i, a in enumerate(ang): h = (mid[i + 1] - mid[i]) / 2 * .74; L.append(a_(a - h, -.0016, (0, .0008, .0003)[i % 3])); R.append(a_(a + h, -.0016, (.0004, 0, .0009)[i % 3]))
    for i in range(n): F += [(T[i], L[i], R[i]), (T[i], R[i], T[i + 1]), (T[i], G_[i], L[i]), (T[i + 1], R[i], G_[i + 1]), (G_[i], I[i], L[i]), (R[i], I[i + 1], G_[i + 1]), (L[i], I[i], R[i]), (R[i], I[i], I[i + 1])]
    V, F = np.array(V), np.array(F); c = V.mean(0) + [0, .03, 0]; nn = np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]]); return (V, F) if nn @ (V[F[0]].mean(0) - c) > 0 else (V, F[:, ::-1])
S = lambda m: (np.asarray(m[0]) + O, m[1])
TIP = 1.0; EDGE = lambda x: .0950 - 3.2 * x ** 2                                                  # the mail's edge over the brows
sv, sf = upper(.0016, True).mesh(); sf = tri(sf); sv, sf = biggest(*clip(sv, sf, .004 - sv[:, 1])); sv, sf = biggest(*clip(sv, sf, .114 - sv[:, 2])); sv, sf = clip(sv, sf, sv[:, 0] - 1e-6); sv[np.abs(sv[:, 0]) < 2e-5, 0] = 0
SO = np.array([.0325, .0500]); ca, sa = math.cos(math.radians(14)), math.sin(math.radians(14))
def rim_s(v): x, z = v[:, 0] - SO[0], v[:, 2] - SO[1]; x, z = x * ca - z * sa, x * sa + z * ca; return np.where(v[:, 1] < -.045, (np.hypot(x / .0200, z / .0184) - 1) * .019, .05)      # the outer corner hangs
def rim_n(v): z = v[:, 2]; w = np.interp(z, [-.0075, -.0045, .002, .010, .020, .028, .0325], [.0040, .0085, .0110, .0100, .0068, .0042, .0010]); return np.where(v[:, 1] < -.085, np.maximum(v[:, 0] - w, np.maximum(-.0065 - z, z - .0315)), .05)
def even_(v, f, rounds=6):                                         # hole edges evened out, the middle line stays
    e = edges1(f); nx = {}; [nx.setdefault(a, []).append(b) or nx.setdefault(b, []).append(a) for a, b in e]; v = v.copy(); I = np.array([a for a, n in nx.items() if len(n) == 2 and v[a, 0] > 0]); A, B = np.array([nx[a] for a in I]).T
    for _ in range(rounds): v[I] = .5 * v[I] + .25 * (v[A] + v[B])
    return v
sv, sf = biggest(*clip(sv, sf, rim_s(sv))); sv, sf = biggest(*clip(sv, sf, rim_n(sv)))
q = .12 + .88 * ss(-.030, -.072, sv[:, 1]) * (1 - .75 * ss(.088, .098, sv[:, 2])) * (1 - .45 * ss(-.100, -.080, sv[:, 1]) * ss(.020, .034, sv[:, 2]) * (np.abs(sv[:, 0]) < .046))
lv, lf = thin(even_(sv, sf), sf, 500, q, border=.15, planar=False, keep=False); b_ = np.unique(edges1(lf)); m = b_[(np.abs(lv[b_, 0]) < .0030) & (rim_s(lv[b_]) > .004) & ((np.abs(rim_n(lv[b_])) > .0025) | (lv[b_, 0] < .0008))]; lv[m, 0] = 0; lf = lf[~(lv[lf][:, :, 0] == 0).all(1)]

def push(lv, lf, g, tol, steps, end):
    """Hole edge drawn inwards: rings (depth, scale towards the hole's middle), closed by a fan."""
    e = edges1(lf); e = e[(np.abs(g(lv[e[:, 0]])) < tol) & (np.abs(g(lv[e[:, 1]])) < tol) & ~((lv[e[:, 0], 0] == 0) & (lv[e[:, 1], 0] == 0))]; r = np.unique(e); print('   hole edge of', len(e)); ix_ = {a: i for i, a in enumerate(r)}; base = lv[r]; c = base.mean(0); c[0] = 0 if (base[:, 0] == 0).any() else c[0]; prev = r; lv = list(lv); lf = lf.tolist(); y = base[:, 1]
    for d, k in steps: new = np.arange(len(r)) + len(lv); w = c + (base - c) * [k, 0, k]; w[:, 1] = y * (1 - ss(0, end, d)) + (y.mean()) * ss(0, end, d) + d; lv += list(w); lf += [t for a, b in e for t in ((prev[ix_[b]], prev[ix_[a]], new[ix_[a]]), (prev[ix_[b]], new[ix_[a]], new[ix_[b]]))]; prev = new
    lv.append(np.array([c[0], y.mean() + end, c[2]])); lf += [(prev[ix_[b]], prev[ix_[a]], len(lv) - 1) for a, b in e]; return np.array(lv), np.array(lf)
def fewer(lv, lf, g, tol, n):
    """Shortest edges along a hole are collapsed until n are left."""
    lv, lf = lv.copy(), lf.copy()
    while True:
        e = edges1(lf); e = e[(np.abs(g(lv[e[:, 0]])) < tol) & (np.abs(g(lv[e[:, 1]])) < tol) & ~((lv[e[:, 0], 0] == 0) & (lv[e[:, 1], 0] == 0))]
        if len(e) <= n: return clean(lv, lf)
        a, b = e[np.linalg.norm(lv[e[:, 0]] - lv[e[:, 1]], axis=1).argmin()]; a, b = (b, a) if lv[b, 0] == 0 else (a, b); lv[a] = lv[a] if lv[a, 0] == 0 else (lv[a] + lv[b]) / 2; lf[lf == b] = a; lf = lf[(lf[:, 0] != lf[:, 1]) & (lf[:, 1] != lf[:, 2]) & (lf[:, 0] != lf[:, 2])]
lv, lf = fewer(lv, lf, rim_s, .0045, 16); lv, lf = fewer(lv, lf, rim_n, .0040, 9); print('   half', len(lf))
lv, lf = push(lv, lf, rim_s, .0045, [(.012, .90), (.030, .62)], .034); lv, lf = push(lv, lf, rim_n, .0040, [(.012, .86)], .026)
k = len(lv); m = np.abs(lv[:, 0]) < 1e-9; idx = np.arange(k) + k; idx[m] = np.nonzero(m)[0]; low = clean(np.vstack([lv, lv * [-1, 1, 1]]), np.concatenate([lf, idx[lf][:, ::-1]])); w = low[0]
m = (w[:, 2] > EDGE(w[:, 0]) + .004) & (np.abs(w[:, 0]) < .07); w[m] += (np.array([0, 0, .055]) - w[m]) * .06; print('slivers', slivers(*low).sum(), 'open', len(edges1(low[1]))); hv, hf = upper(.0013, False).mesh(); OUT.add('Skull', S(biggest(hv, tri(hf))), S(low))
line = np.array(RAMUS[::-1] + BODY[::-1][1:]); line = np.vstack([line, (line * [-1, 1, 1])[::-1][1:]]); half_ = [.0, .10, .20, .255, .305, .355, .40, .440, .478]; T = half_ + [1 - t for t in half_[::-1]]
jl = loft(lower(.0016, True), line, T, 8, front=(0, -.8, .3), rmax=.05)
print('slivers', slivers(*jl).sum()); hv, hf = lower(.0013, False).mesh(); OUT.add('Jaw', S(biggest(hv, tri(hf))), S(jl))
OUT.add('Teeth.U', S(teeth(UP, True)), S(zigzag(.0338, -.1200, -.066, [-83, -66, -50, -36, -22, -7.5, 7.5, 22, 36, 50, 66, 83], True))); OUT.add('Teeth.L', S(teeth(LO, False)), S(zigzag(.0322, -.1185, -.064, [-81, -64, -48, -34, -20.5, -6.8, 6.8, 20.5, 34, 48, 64, 81], False)))
d = Field((-.05, -.13, -.09), (.05, .02, .0), .002).add(ell((0, -.066, -.044), (.0315, .0440, .0260))); dv, df = d.mesh(); OUT.add('Dark.mouth', S((dv, df)), S(thin(dv, tri(df), 44))); OUT.save()
