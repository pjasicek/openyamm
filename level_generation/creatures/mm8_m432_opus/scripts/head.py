"""Step 1b: head and neck: the fitted face drawn in to the master's width, lids as loops on an almond measured on the master, planes and lines; detailed skin with ears, eyeballs.
Writes parts Skin, Eye.L, Eye.R and work/skin_cage.npz (base mesh loops for the game head). Method of ../mm7_m154_opus, own shapes."""
from nb import *
from scipy.spatial import cKDTree
B = np.load(W / 'body.npz'); q = np.load(W / 'cage_order.npz'); ids, F = q['ids'], [[int(i) for i in f if i >= 0] for f in q['F']]; assert ids.max() < len(B['v']); X = B['v'][ids]; inv = {int(b): a for a, b in enumerate(ids)}; J = json.loads((W / 'body_joints.json').read_text())
I = json.loads((P / 'scripts/face_ids.json').read_text()); g_ = lambda k: [inv[i] for i in I[k]]; R1, B1, R2, R3 = g_('R1'), g_('B1'), g_('R2'), g_('R3'); kd = cKDTree(X); MI = kd.query(X * [-1, 1, 1])[1]; assert (MI[MI] == np.arange(len(X))).all()
nb = [set() for _ in X]
for f in F:
    for a, b in zip(f, f[1:] + f[:1]): nb[a].add(b); nb[b].add(a)
SX, SF = 4120., 3900.; EZ0 = float(X[R1][:, 2].mean()); IR = np.array([.0290, 0, EZ0 - .0004])
# ---- width of face and head: cheeks and jaw to the master; ears and skull come in with the cheeks
FW = np.array([(430, 250), (480, 256), (540, 258), (580, 252), (640, 240), (700, 231), (760, 224), (800, 203), (840, 152), (870, 116), (890, 82), (905, 48)], float); fz, fw = EZ0 - (FW[:, 0] - 478) / SF, FW[:, 1] / SX
EW = np.load(W / 'ear_w.npy')[ids]
def narrow(v):
    v = v.copy(); z, ax = v[:, 2], np.abs(v[:, 0]); front = X[:, 1].min() + .032; f = (v[:, 1] < front + .055) & (v[:, 1] > front - .010) & (EW < .05); zz = np.arange(fz.min(), EZ0 + .045, .005); wc = np.array([max(ax[f & (np.abs(z - q) < .006)], default=0.) for q in zz]); wc = np.convolve(np.pad(wc, 1, 'edge'), [.25, .5, .25], 'valid')
    over = np.maximum(wc - np.interp(zz, fz[::-1], fw[::-1]), 0); print('face: outer parts in, mm', (1000 * over).round(1).tolist()); Wc = np.interp(z, zz, wc); d = np.interp(z, zz, over) * ss(fz.min() - .012, fz.min() + .012, z) * (1 - .75 * ss(EZ0 + .02, EZ0 + .085, z)); jaw = ss(EZ0 - .055, EZ0 - .075, z); back = jaw * ss(front + .040, front + .075, v[:, 1]); q = ax - d * (1 - back) * ss(.026, np.maximum(Wc, .032), ax); v[:, 0] = np.sign(v[:, 0]) * np.maximum(q, 0); return v
X = narrow(X)
def bony(v):                                               # long and bony like the sprite: narrower from the cheeks to the jaw and neck, a longer chin, hollows under the cheekbones, a heavy brow drawn down to the nose
    v = v.copy(); z, k, Y_ = v[:, 2] - EZ0, np.sign(v[:, 0]), v[:, 1].min(); v[:, 0] *= np.interp(z, [-.21, -.170, -.135, -.105, -.080, -.050, -.020, .015, .050], [1, .94, .87, .845, .855, .885, .915, .94, .98])
    ax, y = np.abs(v[:, 0]), v[:, 1] - Y_; fr = ss(.095, .050, y); v[:, 2] -= .0060 * ss(-.036, -.068, z) * ss(-.185, -.130, z) * fr; g = lambda x0, y0, z0, a, b, c: np.exp(-((ax - x0) / a) ** 2 - ((y - y0) / b) ** 2 - ((z - z0) / c) ** 2) * (EW < .05)
    v[:, 0] += k * (-.0050 * g(.047, .055, -.052, .016, .024, .017) + .0040 * g(.056, .050, -.016, .014, .022, .010)); v[:, 1] += .0028 * g(.036, .034, -.050, .012, .02, .015) - .0022 * g(.043, .034, -.018, .012, .02, .009)
    return v
X = bony(X)
def ring_from(r, prev): p = set(prev) | set(r); return [min(b for b in nb[v] if b not in p) for v in r]
R20 = ring_from(R1, B1); R19 = ring_from(R20, R1); R24 = ring_from(R2, B1)
r_ = .0128; FY = X[R1][:, 1].mean() - .0038; ball = lambda x, z, ex=0.: FY + r_ - np.sqrt(np.maximum((r_ + ex) ** 2 - (x - IR[0]) ** 2 - (z - IR[2]) ** 2, 1e-7))
p1 = X[R1]; i0, i1 = int(p1[:, 0].argmin()), int(p1[:, 0].argmax()); n = 28; ordr = [(i0 + k) % n for k in range(n)]; ju = ordr.index(i1); up_first = p1[ordr[ju // 2], 2] > p1[ordr[(ju + n) // 2], 2]; T = np.zeros(n); UP = np.zeros(n, bool)
for k, i in enumerate(ordr):
    if k <= ju: T[i] = k / ju; UP[i] = up_first
    else: T[i] = 1 - (k - ju) / (n - ju); UP[i] = not up_first
t = .5 - .5 * np.cos(np.pi * T) * .5 - (.5 - T) * .5; xi, zi, xo, zo = -.0130, -.0036, .0126, .0004; bx, bz = xi + (xo - xi) * t, zi + (zo - zi) * t; fu = np.sin(np.pi * np.clip(t, 0, 1) ** (np.log(.5) / np.log(.60))) ** .95; fl = np.sin(np.pi * np.clip(t, 0, 1) ** (np.log(.5) / np.log(.56))) ** .88
fu, fl = np.nan_to_num(np.clip(fu, 0, 1)), np.nan_to_num(np.clip(fl, 0, 1)); q2 = np.c_[bx, bz + np.where(UP, .0036 * fu, -.0025 * fl)] + IR[[0, 2]]
o2 = q2[ordr]; d = np.roll(o2, -1, 0) - np.roll(o2, 1, 0); nn = unit(np.c_[-d[:, 1], d[:, 0]]); nn = np.where((((o2 - o2.mean(0)) * nn).sum(1) < 0)[:, None], -nn, nn); NN = np.zeros((n, 2)); NN[ordr] = nn; mid = np.clip(np.sin(np.pi * np.clip(t, 0, 1)), 0, 1) ** .7; Wd = lambda a, b: np.where(UP, a, b); fix = {}
def setr(R, off, yf, sel=None):
    p = q2 + NN * off[:, None]; y = yf(p)
    for i, v in enumerate(R):
        if sel is None or sel[i]: fix[v] = np.array([p[i, 0], y[i], p[i, 1]])
one = np.ones(n); bl = lambda ex: (lambda p: ball(p[:, 0], p[:, 1], ex)); add = lambda ex, k: (lambda p: ball(p[:, 0], p[:, 1], ex) + k)
setr(R1, 0 * one, add(0, -Wd(.0014, .0010) * (.35 + .65 * mid))); setr(R20, -.0002 * one, add(0, .0012)); setr(R19, .0010 * one, add(0, .0040)); setr(B1, Wd(.0007, .0005) * (.4 + .6 * mid), add(.0004, -Wd(.0018, .0013) * (.35 + .65 * mid)))
setr(R2, Wd(.0022, .0018) * (.45 + .55 * mid), add(.0005, -Wd(.0021, .0012) * (.35 + .65 * mid))); setr(R24, .0035 * (.5 + .5 * mid), add(.0006, -.0015 * (.4 + .6 * mid)), UP & (mid > .05)); setr(R3, .0044 * (.55 + .45 * mid), add(.0008, .0004 * mid), UP & (mid > .05))
SO = set(R19) | set(R20); st = list(R19); deep = set()
while st:
    for b in nb[st.pop()]:
        if b not in SO and b not in deep and b not in R1: deep.add(b); st.append(b)
for v in deep: fix[v] = np.array([IR[0] + (X[v][0] - IR[0]) * .8, max(X[v][1] + .002, FY + .006), IR[2] + (X[v][2] - IR[2]) * .8])
fix |= {int(MI[v]): p * [-1, 1, 1] for v, p in list(fix.items())}
def spread(v, fixed, free, it=500):
    d = np.zeros_like(v); fx = np.array(list(fixed)); d[fx] = np.array([fixed[i] for i in fx]) - v[fx]; fr = np.array([i for i in np.nonzero(free)[0] if i not in fixed]); a, b = np.array([(j, b) for j, i in enumerate(fr) for b in nb[i]]).T; c = np.bincount(a, minlength=len(fr))[:, None]
    for _ in range(it): m = np.zeros((len(fr), 3)); np.add.at(m, a, d[b]); d[fr] = m / c
    return v + d
dist = np.min([np.linalg.norm((X - IR * [k, 0, 1] - [0, FY + .012, 0]) * [1, .8, 1], axis=1) for k in (1, -1)], axis=0); X = spread(X, fix, dist < .030)
for k in (1, -1): c0 = np.array([k * IR[0], FY + r_, IR[2]]); w = X - c0; d = np.linalg.norm(w, axis=1); m = np.array([i not in fix for i in range(len(X))]) & (w[:, 1] < 0) & (d < r_ + .0016) & (d > r_ - .006); X[m] = c0 + w[m] / d[m][:, None] * (r_ + .0016)
# ---- the lips meet on one line
HA = g_('HALF'); up_, lo_ = HA[1:15], HA[15:19]; zc = X[HA[14]][2]; zm = (X[HA[0]][2] + X[HA[19]][2]) / 2; xc = X[HA[14]][0]; seam = lambda x: zm + (zc - .0012 - zm) * (np.abs(x) / xc) ** 2.2; fx = {}
for L, e_ in (([HA[0]] + up_, 1), ([HA[19]] + lo_, -1)):
    for v_ in L: fx[v_] = np.array([X[v_][0], X[v_][1], seam(X[v_][0]) - e_ * .0005]); fx[int(MI[v_])] = fx[v_] * [-1, 1, 1]
MC = np.array([0, X[HA[0]][1], zm]); cav = {inv[i] for i in I['MOUTH_IN']}; st = list(cav | {int(MI[i]) for i in cav}); inn = set(st)
while st:
    for b in nb[st.pop()]:
        if b not in inn and b not in fx: inn.add(b); st.append(b)
    if len(inn) > 900: inn = set(); break
print('mouth cavity', len(inn)); X = spread(X, fx, (np.linalg.norm((X - MC) * [.7, .5, 1.2], axis=1) < .024) & (X[:, 1] < MC[1] + .02), 200)
for v_ in inn: X[v_][1] += .002
# ---- planes and lines
v, Fh, mh = subdiv(X, F, ['skin'] * len(F), None, 3); nrm = normals(v, Fh); EZ = IR[2]; x, z = np.abs(v[:, 0]), v[:, 2] - EZ; Y0 = v[:, 1].min(); front = ss(Y0 + .095, Y0 + .062, v[:, 1]) * (z > -.14); gs = lambda d, s: np.exp(-(d / s) ** 2); mc, wing, lip = X[inv[I['HALF'][14]]] - [0, 0, EZ], X[inv[I['WING']]] - [0, 0, EZ], X[inv[I['HALF'][0]]][2] - EZ; ex = IR[0]; print('mouth corner', mc.round(4), 'wing', wing.round(4), 'lip line', round(lip, 4), 'nose', Y0.round(4))
def line(pts, s, a=1.0): p = spline(np.c_[np.array(pts), np.zeros(len(pts))], 40)[:, :2]; d = np.hypot(x[:, None] - p[:, 0], z[:, None] - p[:, 1]); i = d.argmin(1); return a * gs(d.min(1), s) * np.sin(np.pi * np.clip((i + 3) / 45, 0, 1)) ** .5
BROW = [(.0078, .0030), (.0150, .0070), (.0250, .0118), (.0365, .0172), (.0470, .0200)]
h = line([(.0046, .003), (.0056, .011), (.0048, .022)], .0019, -1.2) + 2.6 * np.exp(-((x - .0115) / .0055) ** 2 - ((z - .0060) / .0050) ** 2) + line(BROW, .0058, 5.2) - line([(.012, .022), (.026, .028), (.044, .034)], .0060, 1.2)                       # frown over the nose, the ridge of the brows
h += -1.5 * np.exp(-((x - .0140) / .0040) ** 2 - ((z - .0030) / .0050) ** 2) + line([(ex + .004, .0105), (ex + .013, .0110), (ex + .019, .0080)], .0028, -.8)
h += line([(ex - .012, .0020), (ex - .002, .0060), (ex + .008, .0082), (ex + .0150, .0070)], .0015, -1.2) + line([(ex - .012, -.0100), (ex - .001, -.0160), (ex + .013, -.0130)], .0026, -.55) + line([(ex - .010, -.0080), (ex + .001, -.0108), (ex + .011, -.0082)], .0022, .45)      # crease of the lid, bag under the eye
for a_, b_ in (((.0165, .0010), (.0225, .0042)), ((.0170, -.0030), (.0235, -.0035)), ((.0160, -.0070), (.0215, -.0100))): h += line([(ex + a_[0], a_[1]), (ex + (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2 + .0004), (ex + b_[0], b_[1])], .0011, -.45)      # crow's feet of a man of forty
h += line([(.0, .006), (.0, -.008), (.0, -.024)], .0034, 1.0) + line([(.0085, .000), (.0090, -.012), (.0120, -.024)], .0032, -1.2) + 1.0 * np.exp(-(x / .0070) ** 2 - ((z + .0290) / .0055) ** 2)
h += line([(wing[0] - .0040, wing[2] + .0100), (wing[0] + .0010, wing[2] + .0068), (wing[0] + .0028, wing[2] - .0005)], .0015, -1.6)
h += line([(wing[0] + .003, wing[2] + .003), ((wing[0] + mc[0]) / 2 + .006, (wing[2] + mc[2]) / 2 + .002), (mc[0] + .008, mc[2] + .002), (mc[0] + .0095, mc[2] - .012)], .0028, -1.7) + line([(wing[0] + .010, wing[2] + .004), ((wing[0] + mc[0]) / 2 + .0135, (wing[2] + mc[2]) / 2 + .002), (mc[0] + .015, mc[2] + .001)], .0060, 1.3)      # fold from the nose to the mouth, the cheek beside it
h += -3.4 * np.exp(-(((x - .045) * .85 + (z + .056) * .35) / .0100) ** 2 - (((z + .056) * .85 - (x - .045) * .35) / .0170) ** 2) + line([(.0330, -.0260), (.0440, -.0205), (.0540, -.0115), (.0600, -.0050)], .0070, 3.4)      # hollow cheek under the cheekbone
h += -.8 * gs(np.hypot(x - mc[0] - .0015, z - mc[2]), .0034) - 1.9 * np.exp(-(x / .016) ** 2 - ((z - lip + .0165) / .0040) ** 2) - .6 * np.exp(-(x / .0026) ** 2 - ((z - lip - .0150) / .0050) ** 2)
LIPU, LIPL = [(.0, lip + .0060), (.0050, lip + .0076), (.0130, lip + .0052), (.0225, lip + .0004)], [(.0, lip - .0085), (.010, lip - .0078), (.020, lip - .0034)]
h += line(LIPU, .0012, 1.0) + line(LIPL, .0014, .9) + line([(0, lip), (.012, lip + .0003), (.0225, lip - .0002)], .0010, -.9)
h += 1.9 * np.exp(-((x - .0140) / .0085) ** 2 - ((z - lip + .0300) / .0085) ** 2) - .5 * np.exp(-(x / .0022) ** 2 - ((z - lip + .0310) / .0070) ** 2) + line([(.0210, lip - .0390), (.0370, lip - .0300), (.0490, lip - .0140), (.0555, lip + .0020)], .0060, 2.0)      # square chin with a slight cleft, edge of the jaw
for z0_, a0_ in ((.0290, 1.0), (.0365, .9), (.0440, .6)): h += -.75 * a0_ * gs(z - z0_ - .0016 * np.sin(x * 130 + z0_ * 300) + .25 * np.maximum(x - .030, 0), .0013) * ss(.052, .036, x) + .35 * a0_ * gs(z - z0_ - .0032, .0020) * ss(.052, .036, x)      # lines on the forehead
h += line([(.0420, -.0190), (.0480, -.0330), (.0450, -.0480)], .0022, -.6) + line([(ex - .008, -.0180), (ex + .004, -.0215), (ex + .016, -.0190)], .0020, -.5)
E = edges(Fh); keep = np.clip(gs(np.hypot((x - ex) * .75, z), .0130) + gs(np.hypot(x * .45, z - lip), .0080) + .8 * gs(np.hypot((x - wing[0] * .7) * .8, z - wing[2] - .002), .0085), 0, 1); earz = np.interp(v[:, 1], [Y0 + .078, Y0 + .088], [0, 1]) * (x > .055) * (np.abs(z + .014) < .045); soft = (1 - ss(.15, .6, keep)) * (1 - earz)
h = lap(h, E, 14, .5, soft)[:, 0]
for _ in range(10): v = lap(v, E, 1, .5, soft); v = lap(v, E, 1, -.52, soft)
v += nrm * (h * front * .001)[:, None]
a_, b_ = np.array([.056, Y0 + .115, -.085]), np.array([.014, Y0 + .062, -.190]); w = np.c_[x, v[:, 1], z]; t_ = np.clip((w - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1); d = np.linalg.norm((w - a_ - np.outer(t_, b_ - a_)) * [1, .35, 1], axis=1); v += nrm * (.0036 * gs(d, .0085) * ss(-.080, -.110, z) * (v[:, 1] < Y0 + .18))[:, None]      # the long neck muscle
q2o = q2[ordr]
for k in (1, -1):                                          # nowhere does the ball come through the skin round the lids
    c0 = np.array([k * IR[0], FY + r_, IR[2]]); w = v - c0; d = np.linalg.norm(w, axis=1); m = (w[:, 1] < 0) & (d < r_ + .0009) & (d > r_ - .007) & ~inpoly(np.c_[v[:, 0] * k, v[:, 2]], q2o) & (np.hypot(w[:, 0], w[:, 2]) < r_ + .004); m &= ~np.isin(np.arange(len(v)), list(fix)); m &= (nrm * w).sum(1) > 0; v[m] = c0 + w[m] / d[m][:, None] * (r_ + .0009); print('kept off the ball', m.sum())
np.savez(W / 'skin_cage.npz', X=v[:len(X)], F=np.array([(f + [-1])[:4] for f in F]), EZ=EZ, iris=IR, front=FY, r=r_, Y0=Y0, brow=np.array(BROW), mc=mc, lip=lip, wing=wing)
sk = Part('Skin', v, Fh, mh); C2 = lambda L: spline(np.c_[np.array(L), np.zeros(len(L))], 60)[:, :2]
def near_line(p, L, wd): q_ = C2(L); d = np.hypot(np.abs(p[:, 0])[:, None] - q_[:, 0], (p[:, 2] - EZ)[:, None] - q_[:, 1]); i = d.argmin(1); return wd(i / 59) - d.min(1)
fr_ = lambda p: p[:, 1] < Y0 + .062
split_at(sk, lambda p: near_line(p, [(a, b + .0010) for a, b in BROW], lambda t: .0044 * ss(-.08, .20, t) * (1 - .6 * ss(.55, 1.0, t))), fr_, 'brow')
def lips(p): x_, z_ = np.abs(p[:, 0]), p[:, 2] - EZ; U_, L_ = C2(LIPU), C2(LIPL + [(mc[0] + .0005, lip - .0005)]); return np.minimum(np.minimum(np.interp(x_, U_[:, 0], U_[:, 1]) - z_, z_ - np.interp(x_, L_[:, 0], L_[:, 1])), mc[0] - x_)
split_at(sk, lips, fr_, 'lip'); sk.save()
for s, k in (('.L', 1), ('.R', -1)):
    th = np.linspace(0, math.pi, 25); a = np.linspace(0, TAU, 40, endpoint=False); c0 = np.array([k * IR[0], FY + r_, IR[2]]); C = Cage(); i = C.grid(np.array([c0 + np.c_[np.cos(a) * math.sin(u) * r_, np.full(40, -math.cos(u) * r_), np.sin(a) * math.sin(u) * r_] for u in th[1:-1]]), 'eye'); C.cap(i[0], 'eye', flip=True); C.cap(i[-1], 'eye'); f = pad(C.f); f = f if volume(C.v, f) > 0 else flip(f); T_ = Part('Eye' + s, C.v, f, C.m); cen = np.array([np.mean([C.v[j] for j in q], 0) for q in C.f]); an = np.degrees(np.arccos(np.clip(-(cen[:, 1] - c0[1]) / np.linalg.norm(cen - c0, axis=1), -1, 1))); T_.m = np.where(an < 11, 'pupil', np.where(an < 26, 'iris', 'eye'))
    cc = np.array([k * (IR[0] - .0118), ball(IR[0] - .0105, IR[2]) + .0022, IR[2] - .0030]); u_ = unit(C.v - c0); T_ = Part('Eye' + s, np.vstack([T_.v, cc + u_ * [.0030, .0020, .0026]]), np.vstack([f, f + len(T_.v)]), np.r_[T_.m, np.full(len(f), 'lip')]); T_.save()      # the red corner of the eye
print('HEAD', len(X), len(sk.f))
if '--pic' in sys.argv:
    import shot; ms = shot.parts(['Skin', 'Eye.L', 'Eye.R']); shot.save(shot.hcat([shot.small(shot.view(ms, shot.DIR[d], center=(0, -.05, EZ - .02), wide=.24, h=1600)) for d in ('front', 'q', 'left')]), W / 'tmp/head.png'); shot.save(shot.hcat([shot.small(shot.view(ms, shot.DIR[d], center=(k, -.05, EZ - o_), wide=.09, h=1500)) for d, k, o_ in (('front', .02, .0), ('q', .02, 0), ('front', 0, .06))]), W / 'tmp/head_eye.png')
