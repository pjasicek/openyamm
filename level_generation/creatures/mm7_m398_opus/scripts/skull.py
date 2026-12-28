"""Step 1a: his skull, own sculpt from the sprite: narrow and long, big tall sockets, sunken temples and cheeks, jaw dropped open and hanging a little to
one side, few worn teeth. Skull space: origin between the ear holes, metres, face to -Y; skel.SKULL places it. Writes work/s_skull.npz (Skull, Jaw, Teeth.up, Teeth.low, Sinew.jaw)."""
from geo import *; from sdf import *; import skel
K = np.array([1.08, 1.03, 1.08]); H = .0011 if 'fine' in sys.argv else .0014; O = skel.SKULL; OUT = Parts('skull'); rng = np.random.default_rng(398)
def M(p, k): return [(a * k, *b) for a, *b in p]
def crack(F, pts, w, d, seed, n=30): r = np.random.default_rng(seed); F.groove(tube(spline(pts, n) + r.normal(0, .0011, (n, 3)), w), d, w * 1.7)
def patch(F, c, r, size, seed, amp, thr=.05):
    """Dried skin that still clings: a thin raised sheet with a torn edge."""
    p = ell(c, r); q, e = F.ev(p, .004); n = lattice([F.ax[i][q[i]] for i in range(3)], size, seed) + .55 * lattice([F.ax[i][q[i]] for i in range(3)], size * .38, seed + 1); t = np.clip((n * .7 - thr - e / min(r) * .55) * 6, 0, 1); F.d[q] -= amp * t * t * (3 - 2 * t) * (np.abs(F.d[q]) < .010)
# ------------------------------------------------------------------ cranium and face
F = Field((-.092, -.130, -.075), (.092, .112, .150), H)
F.add(ell((0, .006, .060), (.0745, .094, .074))).add(ell((0, .044, .030), (.064, .056, .052)), k=.03).add(ell((0, -.043, .070), (.0560, .050, .044)), k=.03)          # brain case, back, forehead
F.add(ell((0, .012, .004), (.048, .064, .028)), k=.03).add(ell((0, .020, -.018), (.026, .028, .018)), k=.02)                                                     # base, down to the first vertebra
F.add(ell((0, -.054, .004), (.0375, .040, .048)), k=.022).add(ell((0, -.066, -.030), (.0270, .032, .026)), k=.022)                                                # core of the face, upper jaw
for k in (1, -1):
    F.groove(ell((k * .079, -.040, .034), (.017, .040, .040)), .012, .024)                                                                                          # sunken temple
    F.add(tube(M([(.004, -.1015, .0540), (.018, -.1025, .0580), (.034, -.0960, .0575), (.0515, -.0790, .0500), (.0595, -.0620, .0370)], k), [.0060, .0066, .0068, .0062, .0050], 26), k=.018)   # brow: one calm arch, no frown
    F.add(tube(M([(.0595, -.0630, .0430), (.0600, -.0620, .0240), (.0560, -.0680, .0050)], k), [.0048, .0044, .0062], 14), k=.012)                                   # outer rim of the socket
    F.add(tube(M([(.0150, -.0905, -.0120), (.0330, -.0860, -.0080), (.0500, -.0715, -.0055), (.0560, -.0610, -.0045)], k), [.0070, .0082, .0090, .0074], 22), k=.013)    # cheekbone
    F.add(tube(M([(.0550, -.0620, -.0045), (.0615, -.0450, -.0050), (.0635, -.0260, -.0010), (.0600, -.0060, .0050)], k), [.0072, .0050, .0046, .0060], 24, ((1, 0, 0), .72)), k=.006)                      # arch, thin, free of the skull
    F.add(tube(M([(.053, .002, -.002), (.052, .014, -.020), (.046, .020, -.034)], k), [.011, .012, .007], 10), k=.012)                                               # bone behind the ear
F.add(tube([(0, -.0985, .046), (0, -.1070, .030), (0, -.1125, .0175)], [.0070, .0056, .0036], 14, ((1, 0, 0), .8)), k=.010)                                          # bridge of the nose
for k in (1, -1): F.add(tube(M([(.0055, -.1030, .0300), (.0130, -.1000, .0080), (.0140, -.0980, -.0140)], k), [.0042, .0044, .0050], 14), k=.007)                     # rim of the nose hole
def arch(a, w, y0, y1): return np.array([w * math.sin(a), y1 + (y0 - y1) * max(math.cos(a), 0) ** .9])
UP = [arch(a, .0268, -.1020, -.058) for a in np.radians([-80, -63, -47.5, -34, -21.5, -7.8, 7.8, 21.5, 34, 47.5, 63, 80])]; LO = [arch(a, .0245, -.0985, -.056) for a in np.radians([-78, -60, -45, -31.5, -19.5, -6.5, 6.5, 19.5, 31.5, 45, 60, 78])]
F.add(tube([(q[0] * .94, q[1] + .0060, -.0375) for q in UP], .0085, 40), k=.014)                                                                                     # tooth ridge along the arch
for i, q in enumerate(UP): F.add(tube([(q[0] * .92, q[1] * .985 + .004, -.020), (q[0], q[1] + .0005, -.0460)], [.0030, .0050]), k=.004)                                 # the roots show through the bone
for k in (1, -1): F.add(tube(M([(.0345, -.0760, .0238), (.0290, -.0560, .0238), (.0200, -.0300, .0250)], k), [.0262, .0245, .0170], 30), k=.005)      # the wall of the socket: closed towards the temple and behind
F.noise(.0013, .022, 3).noise(.0005, .007, 4)
for k in (1, -1):                                          # sockets: tall, wide open, a little lower at the outside; closed behind
    F.cut(ell((k * .0325, -.098, .0245), (.0205, .034, .0232), (0, k * 9, 0)), k=.006).cut(tube(M([(.0320, -.092, .0235), (.0270, -.062, .0235), (.0190, -.030, .0250), (.0150, -.018, .0255)], k), [.0190, .0175, .0110, .0030], 60), k=.007)
    F.cut(ell((k * .0600, -.026, -.030), (.0120, .034, .0260)), k=.008).groove(ell((k * .0300, -.098, -.0225), (.010, .012, .010)), .0060, .012)                        # hollow under the arch, sunken cheek
    F.cut(ell((k * .0056, -.108, .0010), (.0070, .040, .0180), (0, k * -17, 0)), k=.003)                                                                               # nose hole: narrow and high
F.cut(ell((0, -.108, .0105), (.0044, .032, .0090)), k=.004).cut(ell((0, -.052, -.0560), (.0165, .042, .022)), k=.006).cut(box((0, -.09, -.0830), (.05, .06, .034)), k=.004)
F.add(ell((0, -.0660, .0270), (.0042, .034, .0230)), k=.003).add(tube([(0, -.0900, .0470), (0, -.0985, .0340), (0, -.0995, .0230), (0, -.0950, .0110), (0, -.0880, .0020)], [.0050, .0052, .0044, .0046, .0036], 22, ((1, 0, 0), .85)), k=.003)      # the wall between the sockets
LOW = F.d.copy()
crack(F, [(-.030, -.090, .078), (-.024, -.100, .066), (-.028, -.103, .056), (-.022, -.106, .048)], .0009, .0034, 1); crack(F, [(.052, -.052, .070), (.062, -.030, .062), (.066, -.008, .050), (.068, .016, .046)], .0006, .0022, 2); crack(F, [(-.018, -.100, -.022), (-.030, -.092, -.016), (-.042, -.083, -.008)], .0006, .0020, 5); crack(F, [(.062, -.030, .030), (.066, -.008, .024), (.064, .016, .030), (.056, .044, .022)], .0006, .0016, 6)
for q in (((.020, -.104, .062), (.034, .020, .014), .016, 21, .0021), ((.050, -.074, .000), (.022, .024, .018), .015, 23, .0020), ((-.054, -.055, .046), (.016, .030, .026), .017, 25, .0019), ((-.026, -.098, -.020), (.016, .014, .016), .013, 27, .0017), ((.060, .010, .012), (.016, .034, .024), .018, 29, .0018), ((-.052, .030, .010), (.020, .034, .022), .018, 31, .0018), ((.012, -.106, -.026), (.012, .010, .012), .011, 33, .0014)): patch(F, *q[:3], q[3], q[4])
# ------------------------------------------------------------------ jaw: modelled closed, then dropped about its joints and twisted a little to his left
G = Field((-.075, -.125, -.130), (.075, .035, .020), H)
for k in (1, -1):
    G.add(tube(M([(.002, -.0975, -.0870), (.0165, -.0945, -.0870), (.0320, -.0730, -.0840), (.0450, -.0420, -.0785), (.0510, -.0150, -.0690)], k), [.0078, .0080, .0080, .0086, .0100], 26, ((0, 0, 1), 1.55)), k=.006)
    G.add(tube(M([(.0510, -.0140, -.0720), (.0550, -.0130, -.0460), (.0570, -.0090, -.0240), (.0560, -.0020, -.0060)], k), [.0112, .0104, .0096, .0098], 20, ((0, 1, 0), 1.55)), k=.010).add(tube(M([(.0540, -.0230, -.0480), (.0555, -.0310, -.0220)], k), [.0088, .0056], 6, ((0, 1, 0), 1.3)), k=.010).add(ell((k * .0560, -.0010, -.0040), (.0125, .0092, .0085)), k=.006)
    G.groove(ell((k * .0480, -.040, -.066), (.008, .020, .010)), .0030, .010).add(ell((k * .0095, -.1000, -.0955), (.0060, .0050, .0046)), k=.009)
for i, q in enumerate(LO): G.add(tube([(q[0], q[1] * .985, -.0870), (q[0], q[1], -.0740)], [.0036, .0043]), k=.006)
G.noise(.0011, .018, 13); LOWJ = G.d.copy(); G.noise(.0004, .006, 14); crack(G, [(.012, -.100, -.074), (.016, -.098, -.086), (.013, -.096, -.100)], .0006, .0022, 9); patch(G, (.040, -.044, -.080), (.020, .034, .016), .015, 41, .0019); patch(G, (-.052, -.012, -.050), (.012, .020, .026), .014, 43, .0019)
HINGE = np.array([0, -.004, -.006]); Rj = euler(5.3, 0, 0) @ euler(0, -3.5, 2.5)
jw = lambda p: (np.asarray(p, float) - HINGE) @ Rj.T + HINGE + [.0012, -.0015, -.0032]
# ------------------------------------------------------------------ teeth: long, worn, gaps
def tooth(q, z0, z1, w, seed, point):
    r = np.random.default_rng(seed); a = math.atan2(q[0], -q[1] - .040); n = np.array([math.sin(a), -math.cos(a), 0]); c = np.array([[*q, z0], [q[0] + r.uniform(-.0006, .0006), q[1], z0 * .45 + z1 * .55], [q[0] + r.uniform(-.0012, .0012) - n[0] * .0015, q[1] - n[1] * .0015, z1]]); return c, [w * .84, w, w * point], n
def row(Q, z0, tip, lens, wid, gone, seed, fn, lost=()):
    T = Field((-.05, -.12, min(z0, z0 + tip * .03) - .006), (.05, 0, max(z0, z0 + tip * .03) + .006), .0008); L = []
    for i, q in enumerate(Q):
        if i in lost: continue
        a = int(abs(i - 5.5)); l = lens[a] * (1 + .16 * math.sin(i * 7.3 + seed)); l = .0060 if i in gone else l; c, w, n = tooth(q, z0, z0 + tip * (l + .004), wid[a], seed + i, .45 if a == 2 else .86 if i in gone else .70); T.add(tube(c, w, 8, (n, .62)), k=.0010); s = np.cross(n, [0, 0, 1.]); ro = c[0] - (c[2] - c[0]) * .12; sec = ((1.05, 0), (.10, -1.05), (-.95, 0), (.10, 1.05)); R = [[ro + (n * x * .62 + s * y) * w[0] * .80 for x, y in sec], [c[0] * .55 + c[2] * .45 + (n * x * .66 + s * y) * w[1] * 1.18 for x, y in sec], [c[2] + (n * x * .40 + s * (y + .12 * math.sin(i * 2.7 + seed))) * w[2] * 1.05 for x, y in sec]]; m = rings(R, caps=(False, True)); L.append(m if volume(*rings(R, caps=(True, True))) > 0 else flip(m))
    v, f = T.noise(.0004, .005, seed).mesh(); lv, lf = join(*L); return (fn(v) * K + O, f), (fn(lv) * K + O, lf)
UL, UW = [.0125, .0112, .0150, .0100, .0086, .0076], [.0050, .0042, .0043, .0044, .0048, .0048]; LL, LW = [.0092, .0096, .0122, .0086, .0070, .0064], [.0038, .0038, .0040, .0041, .0046, .0046]
OUT.add('Teeth.up', *row(UP, -.0450, -1, UL, UW, (7,), 60, lambda p: p, (3, 10))); OUT.add('Teeth.low', *row(LO, -.0750, 1, LL, LW, (4,), 80, jw, (1, 8, 11)))
# ------------------------------------------------------------------ torn dried flesh between cheekbone and jaw: one sheet a side, sunken in front, lying over the jaw's branch behind, with holes and a ragged mouth corner
TOP_ = [(.0470, -.0735, -.0100), (.0570, -.0620, -.0090), (.0622, -.0440, -.0075), (.0640, -.0250, -.0030), (.0625, -.0060, .0030)]; BOT_ = [(.0345, -.0690, -.0770), (.0450, -.0500, -.0760), (.0570, -.0310, -.0700), (.0652, -.0160, -.0600), (.0650, -.0020, -.0440)]
def edge(a, c, x, y): an = np.arctan2(y, x); return .22 * np.sin(3 * an + a * 40) + .13 * np.sin(5 * an + c * 30)
def flesh(k, nu, nv, seed, holes, fine):
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); r = np.random.default_rng(seed); wv = lambda x, n, m: sum(r.uniform(.4, 1) * np.sin(x * f * 6.28 + r.uniform(0, 6.28)) for f in np.linspace(n, m, 4)) / 4
    e0 = .06 + .24 * np.sin(math.pi * v) ** 1.4 + .035 * wv(v, 2, 7); e1 = .95 - .10 * np.sin(math.pi * v) + .035 * wv(v, 2, 6); cell = []
    if not fine:                                           # game mesh: a grid between the two ragged edges, one cell per hole, its corners on the hole's rim
        u = e0 + (e1 - e0) * u
        for a, c, ra, rc in holes:
            uu = (u[:-1, :-1] + u[1:, 1:]) / 2; vv = (v[:-1, :-1] + v[1:, 1:]) / 2; i, j = np.unravel_index((((uu - a) / ra) ** 2 + ((vv - c) / rc) ** 2).argmin(), uu.shape); cell.append((i, j))
            for di, dj, x, y in ((0, 0, -.30, -1.35), (1, 0, 1.05, -.45), (1, 1, .35, 1.35), (0, 1, -1.05, .40)): h = .80 * (1 + edge(a, c, x, y)); u[i + di, j + dj], v[i + di, j + dj] = a + ra * x * h, c + rc * y * h
    t = spline(TOP_, 201); b = spline(BOT_, 201); at = lambda c: np.stack([np.interp(u, np.linspace(0, 1, 201), c[:, i]) for i in range(3)], -1); A, B = at(t), at(b); A[..., 0] *= k; B[..., 0] *= k; B = jw(B)
    q = A * (1 - v[..., None]) + B * v[..., None]; q[..., 0] -= k * np.sin(math.pi * v) * (.0050 * (1 - ss(.35, .75, u)) - .0052 * ss(.42, .75, u))
    if not fine: T = np.array([w for i in range(nu - 1) for j in range(nv - 1) if (i, j) not in cell for w in ((i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1), (i * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1))]); V = q.reshape(-1, 3); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]).sum(0); return clean(V, T if n[0] * k > 0 else T[:, ::-1])
    g = np.minimum(u - e0, e1 - u)
    for a, c, ra, rc in holes: x, y = (u - a) / ra, (v - c) / rc; g = np.minimum(g, (np.hypot(x, y) - 1 - edge(a, c, x, y)) * ra)
    q[..., 0] += k * (.0010 * wv(u + .07 * np.sin(5 * v) + .03 * np.sin(13 * v + 9 * u), 5, 19) + .0008 * wv(u * .6 + v, 2, 7)) + k * .0012 * np.exp(-np.maximum(g, 0) / .025)                  # strands from cheekbone to jaw, curled edges
    f = np.array([w for i in range(nu - 1) for j in range(nv - 1) for w in ((i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1), (i * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1))]); V, T = clip(np.c_[q.reshape(-1, 3), v.ravel()][:, :3], f, g.ravel() + 1e-6)
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]).sum(0); return biggest(V, T if n[0] * k > 0 else T[:, ::-1])
HO = {1: [(.47, .66, .085, .15), (.70, .30, .055, .10)], -1: [(.40, .36, .070, .12), (.62, .70, .080, .13)]}; HI_, LO_ = [], []
for k in (1, -1): v, f = flesh(k, 110, 90, 50 + k, HO[k], True); m, _ = thick(v, f, .0021); HI_.append(m); v, f = flesh(k, 7, 7, 50 + k, HO[k], False); n = normals(v, f); LO_ += [(v, f), (v - n * .0016, f[:, ::-1])]
hv, hf = join(*HI_); lv, lf = join(*LO_); OUT.add('Sinew.jaw', (hv * K + O, hf), (lv * K + O, lf))
# ------------------------------------------------------------------ game mesh: dense in face and sockets, nothing under the helmet
hv, hf = F.mesh(); hj, hjf = G.mesh(); F.d = LOW; G.d = LOWJ; sv, sf = F.mesh(); sf = tri(sf); jv, jf = G.mesh(); jf = tri(jf)
def dens(v): return .05 + .95 * ((v[:, 1] < -.045) & (v[:, 2] < .062)) + .5 * ((v[:, 1] < -.080) & (v[:, 2] < .056)) + .30 * ((v[:, 2] < .012) & (v[:, 1] > -.055) & (np.abs(v[:, 0]) > .035))
lv, lf = thin(sv, sf, 1395, dens(sv), planar=False); c_ = np.array([0, .010, .050]); lv = lv - unit(lv - c_) * (.0055 * ss(.030, .050, lv[:, 2] + .25 * lv[:, 1]) * ss(-.080, -.055, lv[:, 1]))[:, None]; # the coarse brain case stays inside the bowl
OUT.add('Skull', (hv * K + O, hf), (lv * K + O, lf)); lv, lf = thin(jv, jf, 356, .7 + .3 * (jv[:, 1] < -.06)); OUT.add('Jaw', (jw(hj) * K + O, hjf), (jw(lv) * K + O, lf)); np.save(P / 'work/jaw_hinge.npy', HINGE * K + O); OUT.save()
