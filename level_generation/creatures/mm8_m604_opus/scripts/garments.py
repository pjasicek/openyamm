"""Step 3: feathers, fur, cloth, cords. Every piece is described once and built twice: HI (strands and barbs, for the bake) and LO (the game mesh). Out: work/gear_hi.npz, work/gear_lo.npz, work/gear_at.npz (per vertex of LO: anchor xyz, chain u, v). GEAR=1 writes only LO."""
import os
from limb import *
m = Mesh.load(P / 'work/skin.npz'); v, f, _ = m.p['Skin']; T = Tree(v, tri(f)); r_ = np.load(P / 'work/body_rig.npz'); J = dict(zip(map(str, r_['bn']), r_['J'])); PI = math.pi
FEA, FUR, BONE, DARK, GREEN, YEL, CORD = (.62, .61, .60), (.66, .63, .57), (.80, .74, .60), (.10, .11, .09), (.20, .32, .10), (.72, .52, .14), (.16, .10, .07)
OUT = {'hi': Mesh(), 'lo': Mesh()}; AT = {}; rng = np.random.default_rng(616)
class Part:
    def __init__(s, name, col): s.n, s.c = name, col; s.q = {'hi': ([], [], 0), 'lo': ([], [], 0)}; s.at = []
    def add(s, k, v, f, at=None):
        V, F, o = s.q[k]; V.append(np.asarray(v, float)); F += [[int(i) + o for i in p] for p in f]; s.q[k] = (V, F, o + len(v))
        if k == 'lo': s.at.append(np.broadcast_to(at, (len(v), 5)) if at is not None else np.c_[v, np.zeros((len(v), 2))])
    def done(s):
        for k in s.q:
            V, F, o = s.q[k]
            if o: assert np.isfinite(np.vstack(V)).all(), f'{s.n} {k}: not finite'; OUT[k].add(s.n, np.vstack(V), F, s.c)
        AT[s.n] = np.vstack(s.at); assert (np.linalg.norm(AT[s.n][:, :3], axis=1) > .05).all(), f'{s.n}: a piece without an anchor would hang on the nearest foot'
def blade(part, c, up, w, th, kind='feather', anchor=None, uv=None, tw=0., curl=.22, lean=0., inner=0.):
    """one broad flat piece along the path c (k,3): a feather with shaft and barbs or a tuft of fur; the tip is blunt. up: away from the body; w: half width, th: height of its middle (m); curl: how far the edges bend back to the body"""
    c = np.asarray(c, float); up = np.broadcast_to(np.asarray(up, float), c.shape); sd = rng.random(6); q = np.array([0, .42, .82, 1.]) if kind == 'feather' else np.array([0, .45, .80, 1.]); pk = (.70, 1., .74) if kind == 'feather' else (.80, 1., .56)
    def frame(x):
        p = spline(c, 0, x); U = np.stack([np.interp(x, np.linspace(0, 1, len(c)), up[:, j]) for j in range(3)], 1); tg = un(np.gradient(p, axis=0)); U = un(U - tg * (U * tg).sum(1)[:, None]); S = np.cross(tg, U); a = tw * x; return p, S * np.cos(a)[:, None] + U * np.sin(a)[:, None], U * np.cos(a)[:, None] - S * np.sin(a)[:, None]
    p, S, U = frame(q); v_ = []
    for i in range(3): k_ = w * pk[i]; v_ += [p[i] - S[i] * k_ - U[i] * k_ * curl, p[i] + U[i] * th * (.8 if i == 2 else 1), p[i] + S[i] * k_ - U[i] * k_ * curl]
    v_.append(p[3] + S[3] * w * lean); v_ = np.array(v_); f_ = [[3 * i + j, 3 * i + j + 3, 3 * i + (j + 1) % 3 + 3, 3 * i + (j + 1) % 3] for i in range(2) for j in range(3)] + [[6 + j, 9, 6 + (j + 1) % 3] for j in range(3)] + [[0, 1, 2]]; at = np.zeros((10, 5)); xx = np.r_[np.repeat(q[:3], 3), 1.]; at[:, :3] = c[0] if anchor is None else anchor; at[:, 3] = 0 if uv is None else uv[0]; at[:, 4] = xx if uv is None else uv[1] + (uv[2] - uv[1]) * xx; part.add('lo', v_, outward(v_, f_), at)
    n, m_ = 44, 17; cx = np.linspace(-1, 1, m_); fr = .07 * np.sin(9 * cx + 6 * sd[0]) + .05 * np.sin(23 * cx + 6 * sd[1]) if kind == 'feather' else .12 * np.sin(7 * cx + 6 * sd[0]) + .10 * np.sin(17 * cx + 6 * sd[1]); g = np.zeros((n, m_, 3)); t = np.linspace(0, 1, n)
    for j, x_ in enumerate(cx):                                   # each strand has its own length: the tip is ragged
        tt = t * (1.03 - .20 * abs(x_) ** 2.2 + fr[j] * .6 * (1 - .4 * abs(x_))); p, S, U = frame(np.clip(tt, 0, 1.)); pr = np.interp(tt, [0, .42, .82, .93, 1.05], [*pk, .50 if kind == 'feather' else .34, .20]); hh = (1 - np.abs(x_) ** 1.5) * th * np.interp(tt, [0, .8, 1.02], [1, .8, .25])
        if kind == 'feather': r = th * (.13 * np.sin(7.5 * x_ + 1.8 * tt + 6 * sd[3]) + .11 * np.sin(19 * x_ - 4 * tt + 6 * sd[4]) + .05 * np.cos(120 * tt * c_len(c) / .3 + 14 * abs(x_))) * (abs(x_) > .09) + (.30 * th if abs(x_) < .09 else -.10 * th if abs(x_) < .22 else 0) * ss(1., .8, tt); nt = 1 - (.20 * np.clip(np.sin(17 * tt + 6 * sd[2] + 2 * np.sign(x_)), .55, 1) - .11) * (abs(x_) > .8)
        else: r = th * (.30 * np.sin(8.5 * x_ + 2.2 * tt + 6 * sd[3]) + .20 * np.sin(17 * x_ - 3 * tt + 6 * sd[4])); nt = 1.
        k_ = w * pr * x_ * nt; g[:, j] = p + S * (k_ + w * lean * ss(.7, 1, tt))[:, None] + U * (hh + r - w * pr * x_ * x_ * curl)[:, None]
    p, S, U = frame(np.linspace(0, 1, n)); nn = np.repeat(U[:, None], m_, 1); q_ = np.vstack([g.reshape(-1, 3), (g - nn * th * .55).reshape(-1, 3)]); I = np.arange(n * m_).reshape(n, m_); f_ = []
    for r_1 in range(n - 1):
        for j in range(m_ - 1): z_ = [I[r_1, j], I[r_1, j + 1], I[r_1 + 1, j + 1], I[r_1 + 1, j]]; f_ += [z_, [x + n * m_ for x in z_[::-1]]]
    rim = [*I[0, :-1], *I[:-1, -1], *I[-1, :0:-1], *I[:0:-1, 0]]; f_ += [[rim[i], rim[i] + n * m_, rim[(i + 1) % len(rim)] + n * m_, rim[(i + 1) % len(rim)]] for i in range(len(rim))]; part.add('hi', q_, outward(q_, f_))
c_len = lambda c: float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum())
def pelt(part, sec, tufts, ring, at, nh=300, relief=.004, amp=.0011, freq=95., more=()):
    """a soft piece of fur whose lower edge is ragged. sec(a, e): the section at the place a (0..1), from its hidden upper end over the crest to the edge, e metres longer there, tufts: (centre, half width, length); between two tufts the edge steps back and the fur has a shallow furrow. at(a, share): anchor and chain place of a point. One layer without an inner side: cover.py turns copies of what is seen from behind."""
    back = 0
    tf = sorted(tufts); C_ = np.array([q[0] for q in tf]); W_ = np.array([q[1] for q in tf]); L_ = np.array([q[2] for q in tf])
    def d_(a): d = a - C_; return (d + .5) % 1 - .5 if ring else d
    edge = lambda a: float((L_ * np.clip(1 - np.abs(d_(a) / W_) ** 1.5, 0, 1)).max()); hill = lambda a: float(np.clip(1 - (np.abs(d_(a)) / W_) ** 2, 0, 1).max())
    cols = list(C_) + list(more) + ([] if ring else [0., 1.])
    for i in range(len(C_) if ring else len(C_) - 1): a0, a1 = C_[i], C_[(i + 1) % len(C_)] + (1 if i == len(C_) - 1 else 0); xs = np.linspace(a0, a1, 41)[4:-4]; cols.append(float(xs[np.argmin([hill(x % 1) for x in xs])]) % 1)
    cols = np.unique(np.round(cols, 4)); cols = cols[np.r_[True, np.diff(cols) > .004]]
    def rowof(a, hi):
        q = np.asarray(sec(a, edge(a)), float); m_ = len(q) - back; n_ = (np.roll(q, -1, 0) - np.roll(q, 1, 0)); return q, m_
    G_ = [rowof(a, 0) for a in cols]; g = np.array([q for q, _ in G_]); m_ = G_[0][1]; nr = normals(g, ring); sh = np.r_[np.linspace(0, 1, m_), np.linspace(1, 0, back + 2)[1:-1]]; k = np.array([[(hill(a) - .5) * relief * ss(0, .35, s_) * (j < m_) for j, s_ in enumerate(sh)] for a in cols]); g = g + nr * k[..., None]; v_, f_ = open_grid(g, ring); A_ = [at(a, s_) for a in cols for s_ in sh]; part.add('lo', v_, f_, np.array(A_, float))
    a_ = np.linspace(0, 1, nh, endpoint=not ring); M_ = 34; ph = rng.random(6) * 6.28; rough = lambda a: .010 * abs(math.sin(freq * 1.3 * a + ph[0]) * math.sin(freq * .47 * a + ph[1])); g = []
    for a in a_: q = np.asarray(sec(a, edge(a) + rough(a) - .003), float); g.append(np.vstack([spline(q[:m_], 0, np.linspace(0, 1, M_)), q[m_:]]))
    g = np.array(g); nr = normals(g, ring); X_ = np.linspace(0, 1, M_); pn = rng.random((4, 64)); no_ = lambda k, x: np.interp(x % 1., np.linspace(0, 1, 65), np.r_[pn[k], pn[k][:1]]); q = np.zeros(g.shape[:2])
    def pull(a, x): d = d_(a); i = int(np.argmin(np.abs(d) / W_)); return a - d[i] * .45 * x ** 1.6 * max(0., 1 - abs(d[i]) / W_[i]) ** .3
    def fur(a, x):
        b = np.array([pull(a, x_) for x_ in x]); f_ = freq * .55; w_ = f_ * b + 5 * no_(0, b * 3) + 1.3 * np.sin(4 * x + 40 * b); return (.9 * np.sin(w_) + .8 * np.sin(1.83 * w_ + 6 * no_(1, b * 5) + 2 * x) + .55 * np.sin(4.3 * w_ + 9 * no_(2, b * 7))) * (.45 + 1.1 * no_(3, b * 4 + .23 * x)) + 1.6 * (no_(2, b * 1.7 + .1) - .5)
    for i, a in enumerate(a_): q[i, :M_] = (hill(a) - .5) * relief * ss(0, .35, X_) + amp * fur(a, X_) * (ss(0, .1, X_) * (1 - .6 * ss(.9, 1, X_)))
    g = g + nr * q[..., None]; g[:, 2:M_] = push(g[:, 2:M_], .0018, 1);      # the furrows stay over the skin
    v_, f_ = open_grid(g, ring); part.add('hi', v_, f_)
def open_grid(g, ring):
    """faces of a strip of sections without its closing side, wound away from the body"""
    v_, f_ = grid(g, close_v=ring, close_u=False); t = tri(f_); n = np.cross(v_[t[:, 1]] - v_[t[:, 0]], v_[t[:, 2]] - v_[t[:, 0]]); c = v_[t].mean(1); d = np.linalg.norm(n, axis=1); _, _, q, _, m = T.near(c, 1.); return v_, f_ if ((c - q) * n).sum() > 0 else [p[::-1] for p in f_]
def normals(g, ring): v_, f_ = open_grid(g, ring); return vnorm(v_, tri(f_)).reshape(g.shape)
def lots(n, w, L, jit=.25, lj=.35, a0=0., a1=1.):
    """n tufts spread over a0..a1: uneven places, widths and lengths"""
    st = (a1 - a0) / n; return [(a0 + st * (i + .5 + rng.uniform(-jit, jit)), st * w * rng.uniform(.85, 1.25), L * rng.uniform(1 - lj, 1 + lj)) for i in range(n)]
def push(p, d, it=3):
    """moves points out of the body to at least d"""
    p = np.array(p, float); s = p.shape; p = p.reshape(-1, 3)
    for _ in range(it): g, _, q, _, n = T.near(p); sg = np.where(((p - q) * n).sum(1) < 0, -g, g); m_ = sg < d; p[m_] = q[m_] + n[m_] * np.broadcast_to(d, len(p))[m_][:, None]
    return p.reshape(s)
def sheet2(part, G, th, uvs=None, hi=None, wrap=False):
    """a cloth sheet with thickness: outer grid G (r,c,3), the inner one th behind; closed at its edges"""
    for k, g in (('lo', G), ('hi', hi if hi is not None else G)):
        R, C = g.shape[:2]; n = vnorm(g.reshape(-1, 3), tri(grid(g, close_u=wrap)[1])).reshape(g.shape); q = np.vstack([g.reshape(-1, 3), (g - n * th).reshape(-1, 3)]); a = lambda r, c, o=0: (r * C + c % C) + o * R * C; f_ = []
        for r in range(R - 1):
            for c in range(C if wrap else C - 1): f_ += [[a(r, c), a(r, c + 1), a(r + 1, c + 1), a(r + 1, c)], [a(r, c, 1), a(r + 1, c, 1), a(r + 1, c + 1, 1), a(r, c + 1, 1)]]
        for r in (0, R - 1):
            for c in range(C if wrap else C - 1): e = [a(r, c), a(r, c + 1), a(r, c + 1, 1), a(r, c, 1)]; f_.append(e[::-1] if r == 0 else e)
        if not wrap:
            for c in (0, C - 1):
                for r in range(R - 1): e = [a(r, c), a(r + 1, c), a(r + 1, c, 1), a(r, c, 1)]; f_.append(e if c == 0 else e[::-1])
        at = None
        if k == 'lo' and uvs is not None: at = np.c_[np.vstack([g.reshape(-1, 3)] * 2), np.vstack([uvs.reshape(-1, 2)] * 2)]
        part.add(k, q, f_, at)
# ---- cape
HB = [[(0, .085, 1.468), (.085, .066, 1.468), (.150, .012, 1.452)], [(0, .150, 1.405), (.125, .135, 1.408), (.200, .062, 1.416)], [(0, .196, 1.290), (.135, .182, 1.290), (.222, .112, 1.290)], [(0, .214, 1.150), (.130, .203, 1.150), (.220, .145, 1.150)], [(0, .205, .955), (.115, .195, .960), (.196, .150, .985)]]
KP = np.array([spline(np.array([[-x, y, z] for x, y, z in r[:0:-1]] + r), 41) for r in HB])
def cape(u, t):
    """u -1..1 from his right shoulder round the back to his left one, t 0 collar .. 1 hem"""
    i = (u + 1) * 20; a = int(np.clip(math.floor(i), 0, 39)); q = KP[:, a] * (1 - i + a) + KP[:, a + 1] * (i - a); return spline(q, 0, [min(max(t, 0), 1.0)])[0] + (0 if t <= 1 else (t - 1) * (q[-1] - q[-2]) * 4) + (0 if t >= 0 else t * (q[1] - q[0]) * 4)
gu, gt = np.linspace(-1, 1, 61), np.linspace(-.10, 1.30, 71); CG = np.array([[cape(u, t) for t in gt] for u in gu]); nn_ = np.cross(np.gradient(CG, axis=0), np.gradient(CG, axis=1)); nn_ = un(nn_ * np.sign((nn_[30, 30] @ [0, 1, 0])))
samp = lambda G_, u, t: np.array([map_coordinates(G_[..., k], [np.array([(np.clip(u, -1, 1) + 1) * 30]), np.array([(np.clip(t, -.1, 1.3) + .1) / 1.4 * 70])])[0] for k in range(3)])
cn = lambda u, t: un(samp(nn_, u, t)); on = lambda u, t, d: push(samp(CG, u, t)[None], .010)[0] + cn(u, t) * d
us, ts = np.linspace(-.93, .93, 8), np.linspace(.03, .74, 6); us_, G_u = np.linspace(-.93, .93, 90), lambda U_, n_: np.array([[on(u, t * (1 + ss(.3, .74, t) * (.10 * math.sin(11 * u + 1) + .07 * math.sin(23 * u) - .16 * u * u)), -.010) + cn(u, t) * .004 * math.sin(19 * u) * t for u in U_] for t in n_]); G = G_u(us, ts); und = Part('CapeUnder', (.17, .16, .15)); sheet2(und, G[:, ::-1], .005, np.array([[(u, t) for u in us] for t in ts])[:, ::-1], G_u(us_, np.linspace(.03, .74, 40))[:, ::-1]); und.done()
cp = Part('Cape', FEA)                                              # three rows of broad feathers, each lying on the next, and over them the pelt they grow from
for t0, n, L, lift, w in ((.70, 10, .36, .000, .0265), (.47, 11, .39, .007, .0290), (.24, 11, .41, .014, .0300)):
    for i in range(n):
        u = -1 + 2 * (i + .5 + rng.uniform(-.16, .16)) / n; u = float(np.clip(u, -.93, .93)); l = L * rng.uniform(.80, 1.18); sp = u * abs(u) * .10 + rng.uniform(-.045, .045); fl = (.004 + .026 * rng.random() ** 2 + .016 * abs(u) ** 3) * (1 if t0 < .6 else .6); X_ = (0, .33, .66, 1.); clump_ = [on(u + sp * x * x, t0 + l * x, lift + .007 * math.sin(PI * min(x * 1.1, 1)) + fl * x ** 2.2) for x in X_]; ed_ = ss(.80, 1.02, abs(u)) * np.sign(u); clump_ = [q + np.array([ed_ * .022 * x ** 1.5, 0, 0]) for q, x in zip(clump_, X_)]
        blade(cp, clump_, [cn(u, min(t0 + l * x, 1)) for x in X_], w * rng.uniform(.82, 1.18), .0052, uv=(u, t0, min(t0 + l, 1.12)), tw=rng.uniform(-.22, .22), lean=rng.uniform(-.35, .35))
def topsec(a, e):
    u = -1 + 2 * a; h = .021 + .006 * math.sin(9 * u); T_ = .235 + e; out = [on(u, -.05, .006), on(u, .03, h), on(u, T_ * .50, h + .004), on(u, T_ * .80, h + .002), on(u, T_, h - .002 + .010 * abs(u) ** 3)]; return out
pelt(cp, topsec, lots(11, .62, .20, .22, .40), False, lambda a, s_: (*np.asarray(topsec(a, 0.), float)[0], -1 + 2 * a, .02 + .36 * s_), nh=420, relief=.0055, freq=210.)
cp.done()
# ---- collar: a broad flap of pelt folded over, wide at the shoulders, tied in front
#      place, hidden inner end, crest, middle, edge (his left half; x mirrored)
CS = [(.50, (0, .038, 1.452), (0, .058, 1.488), (0, .116, 1.486), (0, .164, 1.440)), (.60, (.046, .034, 1.456), (.060, .054, 1.488), (.112, .096, 1.482), (.158, .116, 1.440)), (.69, (.076, .010, 1.450), (.092, .018, 1.488), (.146, .040, 1.486), (.196, .062, 1.460)), (.77, (.080, -.030, 1.436), (.100, -.030, 1.474), (.146, -.018, 1.466), (.186, -.008, 1.446)), (.85, (.070, -.074, 1.404), (.090, -.082, 1.432), (.124, -.082, 1.418), (.146, -.074, 1.398)), (.93, (.040, -.110, 1.366), (.052, -.124, 1.384), (.076, -.126, 1.368), (.088, -.118, 1.350)), (1., (.008, -.122, 1.338), (.014, -.138, 1.352), (.026, -.140, 1.338), (.032, -.130, 1.322))]
cs_x = np.array([q[0] for q in CS]); cs_p = np.array([q[1:] for q in CS])
def colsec(a, e):
    m_ = abs(a - .5) + .5; q = np.array([[np.interp(m_, cs_x, cs_p[:, j, k]) for k in range(3)] for j in range(4)]); q[:, 0] *= 1 if a >= .5 else -1; na_ = math.exp(-((a - .5) / .13) ** 4); q[1, 2] += na_ * (.0055 * math.sin(61 * a) + .0045 * math.sin(107 * a + 1)); q[2, 2] += na_ * .004 * math.sin(83 * a); q = push(q, np.array([.002, .018 - .013 * na_, .017, .008])); d = un(q[3] - q[2]); q[3] = q[3] + d * e; q[3] = push(q[3][None], .010)[0]; return list(q)
co = Part('Collar', FEA); wd = lambda a: 1 - .72 * ss(.24, .42, abs(a - .5)); tf = [(a, w, l * wd(a) * (1 + .9 * math.exp(-((abs(a - .5) - .185) / .035) ** 2))) for a, w, l in lots(17, .60, .030, .2, .45)]
pelt(co, colsec, tf, False, lambda a, s_: (*np.array(colsec(a, 0.))[0], 0, 0), nh=420, relief=.0050, freq=190., amp=.0010, more=(.40, .425, .45, .475, .50, .525, .55, .575, .60))
kn = push(np.array([[0, -.135, 1.338]]), .017)[0]
for k, (nr, S) in (('lo', (4, 7)), ('hi', (40, 48))):
    th_, ph = np.meshgrid(np.linspace(.35, PI - .35, nr), np.linspace(0, 2 * PI, S, endpoint=False), indexing='ij'); q = np.stack([np.sin(th_) * np.cos(ph) * .024, np.sin(th_) * np.sin(ph) * .017, np.cos(th_) * .022], -1) * (1 + .13 * np.sin(3 * ph + 5 * th_)[..., None] + (.05 * np.sin(22 * ph + 9 * th_)[..., None] if k == 'hi' else 0)) + kn; v_, f_ = grid(q, cap0=True, cap1=True); co.add(k, v_, outward(v_, f_), np.r_[kn, 0, 0])
for s, l in ((1, .072), (-1, .084)): a = kn + [s * .010, -.004, -.004]; b = push((a + [s * l * .5, .004, -.012])[None], .016)[0]; d = push((a + [s * l, .010, -.036])[None], .012)[0]; blade(co, [a, b, d], (0, -1, .2), .0135, .007, 'fur', anchor=kn)
co.done()
# ---- necklace: a bib of four rows of thin bone rods and beads on cords, from the collar down to the lower edge of the chest
ne = Part('Necklace', BONE); nc = Part('NecklaceCord', CORD); front = lambda x, z, d: push(np.array([[x, T.ray([[x, -1., z]], (0, 1, 0), 3.)[0][0] - 1. - .02, z]]), d)[0] * [1, 0, 1] + [0, T.ray([[x, -1., z]], (0, 1, 0), 3.)[0][0] - 1. - d, 0]
for row, (z0, zs, xw, n, L) in enumerate(((1.306, 1.376, .132, 18, .031), (1.274, 1.352, .134, 19, .030), (1.243, 1.322, .128, 18, .029), (1.214, 1.284, .108, 15, .032))):
    arc = lambda x: z0 + (zs - z0) * abs(x / xw) ** 2.5
    c = np.array([front(x, arc(x), .0045 + .0012 * row) for x in np.linspace(-xw, xw, 11) + 2e-4])      # not exactly on the centre line: a ray along the mesh's middle edge finds nothing
    for k, n_, S in (('lo', 9, 3), ('hi', 80, 8)): v_, f_ = tube(spline(c, n_), .0019, S, up=(0, -1, .3), caps=False); nc.add(k, v_, f_)
    for i in range(n):
        x = xw * (-.97 + 1.94 * (i + rng.uniform(-.18, .18)) / (n - 1)); z = arc(x); l = L * rng.uniform(.72, 1.18); sx = x - .05 * x + rng.uniform(-.002, .002); a, b = front(x, z + .002, .0075), front(sx, z - l, .0070); ax = un(b - a); rd = .0030 * rng.uniform(.85, 1.2)
        for k in ('lo', 'hi'):
            if k == 'lo': u_ = un(np.cross(ax, [0, -1, 0])); o_ = np.array([0, -1., 0]); s_ = [o_ * rd * 1.2, -o_ * rd * .8 + u_ * rd * 1.15, -o_ * rd * .8 - u_ * rd * 1.15]; v_ = np.array([a + q for q in s_] + [b + q * .75 for q in s_]); f_ = [[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5], [3, 4, 5]]; f_ = f_ if np.cross(v_[1] - v_[0], v_[4] - v_[0]) @ (v_[0] + v_[1] - v_[2] * 2) > 0 else [q[::-1] for q in f_]
            else: v_, f_ = tube(np.linspace(a, b, 14), rd * (1 + (.35 * np.sign(np.sin(np.linspace(0, 22, 14))) if i % 3 == 1 else .12 * np.cos(np.linspace(0, 6.3, 14)))), 10, up=(0, -1, 0)); f_ = outward(v_, f_)
            ne.add(k, v_, f_, np.r_[a, 0, 0])
ne.done(); nc.done()
# ---- hip fur
TR = Trunk(T, .72, 1.20, rmax=.24)
class Hip:
    """the hip as cloth sees it: below the crotch the width of the thighs, without the gap between them"""
    def pt(s, a, z, off=0.):
        a, z, off = np.broadcast_arrays(np.asarray(a, float), z, off); r = TR.R(a, np.maximum(z, .872)); r2 = np.minimum(TR.R(a, z), r + .02); g = np.abs(np.sin(a)); r = np.where(g > .62, np.maximum(r2, r * .96), r) + off; y = np.interp(np.maximum(z, .872), TR.z, TR.yc); return np.stack([np.sin(a) * r, y - np.cos(a) * r, z], -1)
HP = Hip(); fu = Part('HipFur', FUR); wrap_ = lambda a: (np.asarray(a) + PI) % (2 * PI) - PI; zt = lambda a: .958 + .022 * np.abs(np.sin(a)) - .072 * np.exp(-np.abs(wrap_(a) / .50) ** 2.2)      # a deep V in front
lump_ = lambda a: .0055 * math.sin(5 * a + .7) + .004 * math.sin(11 * a + 2.1); hump = lambda a: math.exp(-((abs(float(wrap_(a))) - 1.05) / .38) ** 2); Ls = lambda a: .082 + .022 * math.exp(-(float(wrap_(a)) / .5) ** 2) + .014 * (math.cos(a) < -.4)
jag = lambda a: .006 * math.sin(9 * a + .4) + .005 * math.sin(17 * a + 2.) + .004 * math.sin(29 * a + 1.)      # the upper edge is as ragged as the lower one
def Mf(a): w = float(wrap_(a)); return .010 * math.exp(-(w / .42) ** 2) + .010 * math.exp(-((abs(w) - PI) / .5) ** 2)
def hiplow(x, e):                                    # the long fur below, its tips stand off the thigh
    a = 2 * PI * x; z = float(zt(a)); L0 = .074 + .012 * math.exp(-(float(wrap_(a)) / .5) ** 2) + .012 * (math.cos(a) < -.4); L = L0 + e; h = hump(a) + 60 * lump_(a); P_ = lambda dz, o_: HP.pt(a, z + dz, o_ + Mf(a)); return [P_(-.010, .008 + .004 * h), P_(-.040, .014 + .005 * h), P_(-L * .72, .015 + .005 * h + .03 * e), P_(-L, .011 + .07 * e)]
def hiptop(x, e):                                    # the short fur turned over the edge
    a = 2 * PI * x; z = float(zt(a)); L = .036 + .010 * math.exp(-(float(wrap_(a)) / .5) ** 2) + e; h = hump(a) + 90 * lump_(a); P_ = lambda dz, o_: HP.pt(a, z + dz, o_ + Mf(a)); return [HP.pt(a, z - .006, -.004), P_(.006 + jag(a), .010 + .006 * h), P_(-.016, .023 + .010 * h), P_(-L, .021 + .008 * h + .09 * e)]
low_t = [(a, w, l) for a, w, l in lots(19, .60, .046, .28, .75) if min(a, 1 - a) > .055] + [(.004, .026, .115), (.032, .015, .066), (.966, .017, .056), (.055, .012, .024), (.945, .012, .030)]
pelt(fu, hiplow, low_t, True, lambda x, s_: (*HP.pt(2 * PI * x, float(zt(2 * PI * x))), 0, .15 + .85 * s_), nh=520, relief=.0095, freq=230., amp=.0017)
pelt(fu, hiptop, lots(15, .60, .030, .3, .75, .02, 1.02), True, lambda x, s_: (*HP.pt(2 * PI * x, float(zt(2 * PI * x))), 0, .45 * s_), nh=520, relief=.0100, freq=230., amp=.0017)
fu.done()
# ---- cords with beads at the hips
hc = Part('HipCord', CORD); hb = Part('HipBead', BONE)
for s in (1, -1):
    for i, (a, l) in enumerate(((.98, .205), (1.34, .165))):
        a *= s; z = .90; c = push(np.array([HP.pt(a, z - l * x, .024 + .004 * i) for x in (0, .35, .7, 1)]), .010); uvc = lambda n: np.c_[np.repeat(c[:1], n, 0), np.full(n, i), np.linspace(0, 1, n)]
        for k, n_, S in (('lo', 4, 3), ('hi', 30, 8)): v_, f_ = tube(spline(c, n_), .0028, S, up=(s, 0, 0)); at = np.zeros((len(v_), 5)); at[:, :3] = c[0]; at[:, 3] = i; at[:, 4] = np.clip((z - v_[:, 2]) / l, 0, 1); hc.add(k, v_, f_, at)
        for x, r in ((.30, .0062), (.60, .0066), (.98, .0085)):
            p = spline(c, 0, [x])[0]
            for k in ('lo', 'hi'):
                if k == 'lo': v_ = p + r * np.array([[0, 0, 1.3], [1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0], [0, 0, -1.5]]); f_ = [[0, 1 + j, 1 + (j + 1) % 4] for j in range(4)] + [[5, 1 + (j + 1) % 4, 1 + j] for j in range(4)]
                else: v_, f_ = tube(np.linspace(p + [0, 0, 1.2 * r], p - [0, 0, 1.3 * r], 10), r * np.sin(np.linspace(.45, PI - .45, 10)), 14)
                hb.add(k, v_, outward(v_, f_), np.r_[c[0], i, x])
hc.done(); hb.done()
# ---- the long cloth, front and back
lo_ = Part('Loin', DARK)
def hug(g): k = 1 - ss(.30, .55, np.linspace(0, 1, len(g)))[:, None, None]; return g + (push(g, .008) - g) * k
for sd, z0, z1 in ((-1, .879, .283), (1, .915, .290)):
    def cl(nr, nc_, hi):
        g = np.zeros((nr, nc_, 3)); ang = 0 if sd < 0 else PI; top = HP.pt(ang, z0, .008); mid = HP.pt(ang, .80, .017)
        for r, t in enumerate(np.linspace(0, 1, nr)):
            z = z0 + (z1 - z0) * t; hw = (.046 + .032 * ss(.05, .36, t) + .038 * t ** .8) if sd < 0 else (.045 + .032 * ss(.05, .36, t) + .034 * t ** .8); y = (top[1] * (1 - ss(0, .2, t)) + mid[1] * ss(0, .2, t)) + sd * (.012 * t - .030 * ss(.35, 1., t) * (1 if sd > 0 else 1))
            for c, x in enumerate(np.linspace(-1, 1, nc_)): fo = (.017 * math.sin(5.4 * x + .8 * sd + 1.1 * t) + .006 * math.sin(9.5 * x + 1.6 * t)) * (.06 + .94 * ss(.08, .60, t)) + (.0014 * math.sin(26 * x + 9 * t) + .001 * math.sin(60 * z + 7 * x) if hi else 0); g[r, c] = (x * hw * (1 + .05 * math.sin(7 * t)) + .008 * math.sin(2.6 * t + sd), y + sd * fo + sd * -.018 * x * x * (1 - t), z + (.010 * math.sin(5 * x + sd) + .006 * math.sin(13 * x)) * ss(.8, 1, t) + .0 * x)
        return g if sd < 0 else g[:, ::-1]
    g = cl(10, 9, 0); uvs = np.array([[(x * (1 if sd < 0 else -1), t + (2 if sd > 0 else 0)) for x in np.linspace(-1, 1, 9)] for t in np.linspace(0, 1, 10)]); g = hug(g); h = cl(80, 80, 1); h = hug(h); sheet2(lo_, g, .005, uvs, h)
lo_.done()
# ---- arm bands and leggings
ab = Part('ArmBand', GREEN); le = Part('Legging', FUR)
for k in 'LR':
    s_ = 1 if k == 'L' else -1; s, e, w = (J[b + '.' + k] for b in ('upperarm01', 'lowerarm01', 'wrist')); A = Limb([s, (s + e) / 2, e, (e + w) / 2, w], (0, -1, 0), T, rmax=.08, blur=(1, 1.5)); x0 = .56 * np.linalg.norm(e - s)
    for q, n_, nx in (('lo', 14, 2), ('hi', 140, 16)):
        a = np.linspace(0, 2 * PI, n_, endpoint=False); xs = np.linspace(-.5, .5, nx) * .032; R = np.array([[A.R(np.array([x0 + x]), np.array([y]))[0] for y in a] for x in xs]); R = R.max(0)[None] * .5 + R * .5; pr = [(xs[0], -.004)] + [(x, .0062 + (.0009 * math.cos(x * 900) if q == 'hi' else 0)) for x in xs] + [(xs[-1], -.004)]; RR = np.vstack([R[:1], R, R[-1:]]); g = np.array([A.point(np.full(n_, x0 + x + 0), a, RR[i] + d) for i, (x, d) in enumerate(pr)]); v_, f_ = grid(g); t = tri(f_); q_ = v_[t].mean(1); n = np.cross(v_[t[:, 1]] - v_[t[:, 0]], v_[t[:, 2]] - v_[t[:, 0]]); f_ = f_ if ((q_ - A.at(np.full(len(q_), x0))) * n).sum() > 0 else [p[::-1] for p in f_]; ab.add(q, v_, f_)
    for i, l in ((0, .055), (1, .042)): a = np.radians(150 + 14 * i) * s_; p = [A.point(np.array([x0 + .004 + l * x]), np.array([a]), A.R(np.array([x0 + l * x]), np.array([a])) + .009 + .010 * x)[0] for x in (0, .5, 1)]; blade(ab, p, un(p[0] - A.at(np.array([x0]))[0]), .009, .004, 'fur')
    s, e = J['lowerleg01.' + k], J['foot.' + k]; B = Limb([s, (s + e) / 2 + (0, .004, 0), e], (0, -1, 0), T, rmax=.10, blur=(2, 3)); LL = B.len; xt = lambda a: LL * (.215 + .10 * math.cos(a / 2) ** 4 - .02 * math.sin(a) * s_)
    pt = lambda x, a, d: push(B.point(np.array([x]), np.array([a]), B.R(np.array([x]), np.array([a])) + d), max(d * .9, .0015))[0]
    def low_(x, a, d):                                   # below the ankle on over the foot
        if x <= LL * .97: return pt(x, a, d)
        p = pt(LL * .97, a, d); q = p + un(p - pt(LL * .90, a, d - .004)) * (x - LL * .97); q = push(q[None], d)[0]; q[2] = max(q[2], .018); return q
    b1 = lambda a, q: .5 + .5 * math.sin(q * a + 1.7 * q + s_)
    def ring_(x0, x1, h0, h1, st):                       # one row of hanging fur: hidden upper end, belly, hem; the longer a tuft, the further its tip stands off
        def f_(x, e): a = 2 * PI * x; hh = h1 + .003 * math.sin(3 * a + s_ + 40 * x0); w = x1 - x0; return [low_(x0, a, h0), low_(x0 + .38 * w, a, hh), low_(x0 + .78 * w, a, hh + .001), low_(x1 + e, a, hh - .001 + st * e)]
        return f_
    A_ = lambda x, s_1: (*pt(xt(2 * PI * x), 2 * PI * x, 0), 0, 0)
    pelt(le, ring_(LL * .60, LL * .915, .0050, .0078, .10), lots(10, .60, .052, .28, .7), True, A_, nh=300, relief=.0085, freq=120., amp=.0016)
    pelt(le, ring_(LL * .30, LL * .640, .0100, .0112, .12), lots(9, .60, .066, .28, .7, .04, 1.04), True, A_, nh=300, relief=.0095, freq=120., amp=.0016)
    def cuff(x, e):                                      # the fur turned down below the knee: thick curls at both sides, long tufts in front
        a = 2 * PI * x; x0 = xt(a) + LL * (.012 * math.sin(7 * a + s_) + .010 * math.sin(12 * a)); sd = abs(math.sin(a)); L = .030 + .012 * math.cos(a / 2) ** 2; h = .013 + .007 * sd + .004 * math.sin(5 * a + 1); return [pt(xt(a) + .012, a, .001), pt(x0 - .006, a, .009 + .004 * sd), pt(x0 + .012, a, h + .005), pt(x0 + L * .8, a, h + .001), pt(x0 + L + e, a, h - .006 + .16 * e)]
    pelt(le, cuff, [(a, w, l * (1 + .7 * math.cos(PI * a) ** 2)) for a, w, l in lots(10, .60, .044, .28, .7)], True, A_, nh=300, relief=.0095, freq=120., amp=.0016)
ab.done(); le.done()
for k in OUT: OUT[k].save(P / f'work/gear_{k}.npz'); print(k, sum(len(tri(q[1])) for q in OUT[k].p.values()), {n: len(tri(q[1])) for n, q in OUT[k].p.items()})
np.savez_compressed(P / 'work/gear_at.npz', **AT)
# ---- where the chains run: the joints of skel.py
ch = {}
CT = (.04, .30, .56, .80, 1.06); CU_ = (-.86, -.43, 0., .43, .86)
for n, u in zip('ABCDE', CU_): ch['B_Cape' + n] = ['B_Spine1', [cape(u, t).tolist() for t in CT]]
LV_, LU_ = (.10, .32, .55, .78, 1.), (-.85, 0., .85)
for nm, o, sg_ in (('B_LoinF', 0, 1), ('B_LoinB', 2, -1)):
    a = AT['Loin']; vv = OUT['lo'].p['Loin'][0]
    for n, u in zip('ABC', LU_):
        pts = []
        for t in LV_: d = np.abs(a[:, 3] - u) * .3 + np.abs(a[:, 4] - o - t); i = np.argsort(d)[:6]; g_ = 1 / (d[i] + .02); pts.append((vv[i] * g_[:, None]).sum(0) / g_.sum())
        ch[nm + n] = ['B_Pelvis', np.array(pts).tolist()]
for s, q in (('L', 1), ('R', -1)): ch['B_Cord' + s] = [f'B_{s}_Thigh', [HP.pt(1.16 * q, .90 - x, .026).tolist() for x in (0, .095, .19)]]
(P / 'work/chains.json').write_text(json.dumps(dict(ch=ch, CT=CT, CU=CU_, LV=LV_, LU=LU_)))
