"""Claude round, head step 2: the detailed skin of head and neck. The fitted features (facefit.py) stay; cheeks, jowls, double chin, throat, nape and skull are laid on cross-sections measured on the native
sprite (review/lead_native/head.png, .8154 mm per pixel); lids and lips as loops; then the lines of a well-fed man of fifty. Writes parts Skin, Eye.L, Eye.R and work/skin_cage.npz (cage loops for the game mesh).
Eye, lip and line method of ../mm8_m456_opus/scripts/head.py; own shapes."""
from nb import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
B = np.load(W / 'body_head.npz'); q = np.load(W / 'cage_order.npz'); ids, F = q['ids'], [[int(i) for i in f if i >= 0] for f in q['F']]; X = B['v'][ids]; inv = {int(b): a for a, b in enumerate(ids)}
I = json.loads((P / 'scripts/face_ids.json').read_text()); g_ = lambda k: [inv[i] for i in I[k]]; R1, B1, R2, R3 = g_('R1'), g_('B1'), g_('R2'), g_('R3'); MI = cKDTree(X).query(X * [-1, 1, 1])[1]; assert (MI[MI] == np.arange(len(X))).all()
X = (X + X[MI] * [-1, 1, 1]) / 2; nb = [set() for _ in X]
for f in F:
    for a, b in zip(f, f[1:] + f[:1]): nb[a].add(b); nb[b].add(a)
EZ0 = float(X[R1][:, 2].mean()); IR = np.array([float(X[R1][:, 0].mean()) - .0004, 0, EZ0 - .0002]); print('eye', IR.round(4)); gs = lambda d, s: np.exp(-(d / s) ** 2); YC = -.032
from sections import *
ed = np.load(W / 'base.npz'); tn = ed['tn'].tolist(); earm = np.linalg.norm(ed['T'][tn.index('l-ear-trans-up')][:13380] + ed['T'][tn.index('r-ear-trans-up')][:13380], axis=1)[ids]; print('ear mask', (earm > 1e-5).sum(), 'of them the ear itself', (earm > .55 * earm.max()).sum()); earm = earm > .55 * earm.max()      # the target also shifts a broad patch of cheek a little: with all of it exempt the cheeks stayed 17 mm too narrow
def polar(v): return np.arctan2(np.abs(v[:, 0]), -(v[:, 1] - YC)), np.hypot(v[:, 0], v[:, 1] - YC)
seen = set(); st = [int(X[:, 2].argmin())]; LIPS = {i for i in g_('HALF')} | {int(MI[i]) for i in g_('HALF')}; seen.add(st[0])      # the skin seen from outside, walked from the chest: it ends at the seam of the lips; what stays unseen is the inside of the mouth
while st:
    for b in nb[st.pop()]:
        if b not in seen and b not in LIPS: seen.add(b); st.append(b)
INM = np.ones(len(X), bool); INM[list(seen | LIPS)] = False; print('unseen by the walk', INM.sum())
a_, r_0 = polar(X); shoulder = np.maximum(0, r_0 - target_r(a_, X[:, 2]) - .004) * (X[:, 2] < 1.535) * (~earm); X[:, 2] -= 1.25 * shoulder      # the shoulders hang down as a longer neck, inside the collar
a_, r_0 = polar(X); z_ = X[:, 2]; ec_ = {}      # the cage's open lower edge lies higher at the back than in front: the neck is stretched so that it ends on one ring at z 1.380
for f in F:
    for p_, q_ in zip(f, f[1:] + f[:1]): ec_[min(p_, q_), max(p_, q_)] = ec_.get((min(p_, q_), max(p_, q_)), 0) + 1
rim_ = np.array(sorted({i for e, c in ec_.items() if c == 1 for i in e if X[i, 2] < 1.52})); a_, r_0 = polar(X); o_ = np.argsort(a_[rim_]); zb = np.interp(a_, a_[rim_][o_], X[rim_, 2][o_]); print('open edge', len(rim_), 'z', X[rim_, 2].min().round(3), X[rim_, 2].max().round(3)); zt = 1.515; k_ = np.clip((zt - X[:, 2]) / np.maximum(zt - zb, .01), 0, 1); X[:, 2] = np.where(X[:, 2] < zt, zt - k_ * (zt - 1.380), X[:, 2]); X[rim_, 2] = 1.380
a_, r_0 = polar(X); z_ = X[:, 2]; keep = ss(.030, .076, np.abs(X[:, 0]) + .35 * np.maximum(X[:, 1] - YC + .06, 0)); low = ss(1.527, 1.500, z_); s_ = np.maximum(keep, low); s_[X[:, 1] > -.06] = 1; s_ = np.where((z_ > 1.76) | INM, 0, s_)
E_ = np.array([(a, b) for a in range(len(X)) for b in nb[a] if a < b]); dr = (target_r(a_, z_) - r_0) * s_; ok = z_ > 1.42; print('sections move the skin by mm', (1000 * dr[ok & ~earm]).min().round(1), (1000 * dr[ok & ~earm]).max().round(1)); dv = unit(np.c_[X[:, 0], X[:, 1] - YC, 0 * a_]) * dr[:, None]; dv[earm] = 0
rim = earm & np.array([any(not earm[b] for b in nb[i]) for i in range(len(X))]); c_ = np.bincount(E_.ravel(), minlength=len(X))[:, None]
for it in range(900): a = np.zeros_like(dv); np.add.at(a, E_[:, 0], dv[E_[:, 1]]); np.add.at(a, E_[:, 1], dv[E_[:, 0]]); dv[earm] = (a / c_)[earm]      # the ear rides on the skin round it, its own shape stays
X = X + dv
free = np.maximum(ss(-.102, -.078, X[:, 1]), ss(1.506, 1.490, X[:, 2])) * (~earm) * ss(1.379, 1.384, X[:, 2]) * ss(1.735, 1.71, X[:, 2]) * (~INM)      # the underside of the old jaw lies folded over itself once it is pushed out to a fat neck: unfold the cage along the section
free[rim_] = 0
for it in range(900):
    X = lap(X, E_, 1, .5, free); a_, r_1 = polar(X); X += unit(np.c_[X[:, 0], X[:, 1] - YC, 0 * a_]) * ((target_r(a_, X[:, 2]) - r_1) * free * s_)[:, None]
ec = X[earm & (X[:, 0] > 0)].mean(0); print('ear', ec.round(4))
for k in (1, -1): m = earm & (X[:, 0] * k > 0); c = ec * [k, 1, 1]; hinge = c - [k * .010, 0, 0]; X[m] = hinge + (X[m] - hinge) * [1.05, 1.12, 1.16]      # the sprite's ears are large and stand off a little
side = np.maximum(ss(.040, .070, np.abs(X[:, 0])), ss(1.512, 1.495, X[:, 2])) * (~earm) * (X[:, 2] < 1.75); side[rim_] = 0; X = lap(X, E_, 6, .5, side)      # soft fat, no planes of the old jaw
near_ear = (~earm) & (cKDTree(X[earm]).query(X)[0] < .012); X = lap(X, E_, 6, .5, near_ear * 1.)
X = (X + X[MI] * [-1, 1, 1]) / 2
# ---- lids: an almond on the ball, measured on the master
def ring_from(r, prev): p = set(prev) | set(r); return [min(b for b in nb[v] if b not in p) for v in r]
R20 = ring_from(R1, B1); R19 = ring_from(R20, R1); R24 = ring_from(R2, B1)
r_ = .0146; FY = X[R1][:, 1].mean() - .0042; ball = lambda x, z, ex=0.: FY + r_ - np.sqrt(np.maximum((r_ + ex) ** 2 - (x - IR[0]) ** 2 - (z - IR[2]) ** 2, 1e-7))
p1 = X[R1]; i0, i1 = int(p1[:, 0].argmin()), int(p1[:, 0].argmax()); n = 28; ordr = [(i0 + k) % n for k in range(n)]; ju = ordr.index(i1); up_first = p1[ordr[ju // 2], 2] > p1[ordr[(ju + n) // 2], 2]; T = np.zeros(n); UP = np.zeros(n, bool)
for k, i in enumerate(ordr):
    if k <= ju: T[i] = k / ju; UP[i] = up_first
    else: T[i] = 1 - (k - ju) / (n - ju); UP[i] = not up_first
t = .5 - .5 * np.cos(np.pi * T) * .5 - (.5 - T) * .5; xi, zi, xo, zo = -.0150, -.0028, .0146, -.0012; bx, bz = xi + (xo - xi) * t, zi + (zo - zi) * t; fu = np.sin(np.pi * np.clip(t, 0, 1) ** (np.log(.5) / np.log(.47))) ** .78; fl = np.sin(np.pi * np.clip(t, 0, 1) ** (np.log(.5) / np.log(.56))) ** .86
fu, fl = np.nan_to_num(np.clip(fu, 0, 1)), np.nan_to_num(np.clip(fl, 0, 1)); q2 = np.c_[bx, bz + np.where(UP, .0074 * fu, -.0036 * fl)] + IR[[0, 2]]
o2 = q2[ordr]; d = np.roll(o2, -1, 0) - np.roll(o2, 1, 0); nn = unit(np.c_[-d[:, 1], d[:, 0]]); nn = np.where((((o2 - o2.mean(0)) * nn).sum(1) < 0)[:, None], -nn, nn); NN = np.zeros((n, 2)); NN[ordr] = nn; mid = np.clip(np.sin(np.pi * np.clip(t, 0, 1)), 0, 1) ** .7; Wd = lambda a, b: np.where(UP, a, b); fix = {}
def setr(R, off, yf, sel=None):
    p = q2 + NN * off[:, None]; y = yf(p)
    for i, v in enumerate(R):
        if sel is None or sel[i]: fix[v] = np.array([p[i, 0], y[i], p[i, 1]])
one = np.ones(n); add = lambda ex, k: (lambda p: ball(p[:, 0], p[:, 1], ex) + k)
setr(R1, 0 * one, add(0, -Wd(.0016, .0012) * (.35 + .65 * mid))); setr(R20, -.0002 * one, add(0, .0012)); setr(R19, .0010 * one, add(0, .0040)); setr(B1, Wd(.0009, .0006) * (.4 + .6 * mid), add(.0004, -Wd(.0021, .0016) * (.35 + .65 * mid)))
setr(R2, Wd(.0026, .0020) * (.45 + .55 * mid), add(.0005, -Wd(.0025, .0016) * (.35 + .65 * mid))); setr(R24, .0040 * (.5 + .5 * mid), add(.0006, -.0019 * (.4 + .6 * mid)), UP & (mid > .05)); setr(R3, .0050 * (.55 + .45 * mid), add(.0008, .0002 * mid), UP & (mid > .05))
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
dist = np.min([np.linalg.norm((X - IR * [k, 0, 1] - [0, FY + .012, 0]) * [1, .8, 1], axis=1) for k in (1, -1)], axis=0); X = spread(X, fix, dist < .034)
for k in (1, -1): c0 = np.array([k * IR[0], FY + r_, IR[2]]); w = X - c0; d = np.linalg.norm(w, axis=1); m = np.array([i not in fix for i in range(len(X))]) & (w[:, 1] < 0) & (d < r_ + .0018) & (d > r_ - .007); X[m] = c0 + w[m] / d[m][:, None] * (r_ + .0018)
# ---- the lips meet on one line
HA = g_('HALF'); up_, lo_ = HA[1:15], HA[15:19]; zc = X[HA[14]][2] + .0014; zm = (X[HA[0]][2] + X[HA[19]][2]) / 2; xc = X[HA[14]][0]; seam = lambda x: zm + (zc + .0002 - zm) * (np.abs(x) / xc) ** 2.2; fx = {}
for L, e_ in (([HA[0]] + up_, 1), ([HA[19]] + lo_, -1)):
    for v_ in L: fx[v_] = np.array([X[v_][0], X[v_][1], seam(X[v_][0]) - e_ * .0005]); fx[int(MI[v_])] = fx[v_] * [-1, 1, 1]
MC = np.array([0, X[HA[0]][1], zm]); cav = {inv[i] for i in I['MOUTH_IN']}; st = list(cav | {int(MI[i]) for i in cav}); inn = set(st)
while st:
    for b in nb[st.pop()]:
        if b not in inn and b not in fx: inn.add(b); st.append(b)
    if len(inn) > 900: inn = set(); break
print('mouth cavity', len(inn)); X = spread(X, fx, (np.linalg.norm((X - MC) * [.7, .5, 1.2], axis=1) < .027) & (X[:, 1] < MC[1] + .02), 200)
for v_ in inn: X[v_][1] += .002
wz_ = X[inv[I['WING']]][2]; X[:, 0] *= 1 - .15 * np.exp(-((X[:, 2] - wz_ - .004) / .020) ** 4) * ss(.034, .019, np.abs(X[:, 0])) * ss(-.110, -.124, X[:, 1])      # the sprite's nose is slim: 45 mm broad made him coarse and old
# ---- planes and lines, millimetres along the normal, on the subdivided skin (x sideways, z from the eyes)
v, Fh, mh = subdiv(X, F, ['skin'] * len(F), None, 3); eart = Tree(X, [f for f in F if earm[f].all()]).near(v)[2]; keep = ss(.030, .076, np.abs(v[:, 0]) + .35 * np.maximum(v[:, 1] - YC + .06, 0)); sv = np.maximum(keep, ss(1.527, 1.500, v[:, 2])); sv[v[:, 1] > -.06] = 1
a_, r_1 = polar(v); ins = subdiv(np.c_[INM, INM, INM] * 1., F, ['skin'] * len(F), None, 3)[0][:, 0]; on = lap(sv * ss(.5, .05, ins) * ss(.001, .009, eart) * ss(1.74, 1.69, v[:, 2]), edges(Fh), 30, .5)[:, 0]; v += unit(np.c_[v[:, 0], v[:, 1] - YC, 0 * a_]) * ((target_r(a_, v[:, 2]) - r_1) * on)[:, None]; v = lap(v, edges(Fh), 6, .5, on); band = lap(np.clip(ss(.030, .046, np.abs(v[:, 0])) * ss(.054, .062, np.abs(v[:, 0]) + 9 * (np.abs(v[:, 2] - EZ0) > .022)) + ss(.036, .046, np.abs(v[:, 0])) * ss(1.548, 1.535, v[:, 2]), 0, 1) * ss(-.050, -.066, v[:, 1]) * ss(1.70, 1.68, v[:, 2]) * ss(1.462, 1.475, v[:, 2]) * ss(.5, .05, ins) * ss(.004, .016, eart), edges(Fh), 20, .5)[:, 0]; v = lap(v, edges(Fh), 160, .5, band)      # coarse quads shrink more than fine ones: a ledge along the old jaw unless the fine skin is laid on the section too
EE = edges(Fh); ax_ = np.abs(v[:, 0]); ear_ = ss(.002, .010, eart) * ss(.5, .05, ins) * ss(1.70, 1.67, v[:, 2]) * ss(1.44, 1.46, v[:, 2])
side_ = lap(ss(.044, .062, ax_) * ss(-.122, -.092, v[:, 1]) * ss(.01, -.02, v[:, 1]) * ear_ * ss(.034, .044, np.hypot(ax_ - IR[0], v[:, 2] - IR[2])), EE, 60, .5)[:, 0]; v = lap(v, EE, 420, .5, side_)      # ledge in front of the ear and under its lobe, where the exempt patches meet the sections
under = lap(ss(1.612, 1.600, v[:, 2]) * ss(1.548, 1.562, v[:, 2]) * ss(.060, .070, ax_) * ss(.5, .05, ins) * ss(.0005, .003, eart), EE, 20, .5)[:, 0]; v = lap(v, EE, 500, .5, under)
fo = np.minimum(1, sum(np.exp(-((ax_ - a) ** 2 + (v[:, 2] - b) ** 2) / .011 ** 2) for a, b in ((.030, 1.585), (.034, 1.572), (.038, 1.560), (.040, 1.547), (.041, 1.534), (.040, 1.522)))) * ss(-.06, -.09, v[:, 1]) * ss(.027, .034, np.hypot(ax_ * .9, (v[:, 2] - MC[2]) * 1.6)); fo = lap(fo, EE, 20, .5)[:, 0]; v = lap(v, EE, 260, .5, fo * .9)      # the hard edge between muzzle and cheek made him old; the fold is drawn again below, softly
nrm = normals(v, Fh); EZ = IR[2]; x, z = np.abs(v[:, 0]), v[:, 2] - EZ; Y0 = v[:, 1].min(); front = ss(Y0 + .110, Y0 + .075, v[:, 1]) * (z > -.24); mc, wing, lip = X[inv[I['HALF'][14]]] - [0, 0, EZ], X[inv[I['WING']]] - [0, 0, EZ], X[inv[I['HALF'][0]]][2] - EZ; ex = IR[0]; print('mouth corner', mc.round(4), 'wing', wing.round(4), 'lip line', round(lip, 4), 'nose', Y0.round(4))
def line(pts, s, a=1.0, ends=.5):                          # blobs along the curve, summed: smooth on both sides (a taper by the nearest point jumps across the curve's middle axis and cuts scratches into the cheek)
    p = spline(np.c_[np.array(pts), np.zeros(len(pts))], 81)[:, :2]; w = np.sin(np.pi * np.clip((np.arange(81) + 3) / 87, 0, 1)) ** ends; L = np.linalg.norm(np.diff(p, axis=0), axis=1).sum() / 80; o = np.zeros(len(x)); m = np.nonzero((x > p[:, 0].min() - 3 * s) & (x < p[:, 0].max() + 3 * s) & (z > p[:, 1].min() - 3 * s) & (z < p[:, 1].max() + 3 * s))[0]
    for i in range(0, len(m), 60000): j = m[i:i + 60000]; o[j] = (np.exp(-((x[j, None] - p[:, 0]) ** 2 + (z[j, None] - p[:, 1]) ** 2) / s ** 2) * w).sum(1) * L / (s * 1.7725)
    return a * o
BROW = [(.0125, .0224), (.0225, .0232), (.0345, .0226), (.0480, .0192), (.0580, .0118)]      # measured on the master, calm: the inner end lower than the arch
h = line(BROW, .0066, 1.6) + .15 * np.exp(-(x / .0100) ** 2 - ((z - .0190) / .0060) ** 2)       # ridge of the brows, a faint upright line, one line of the forehead under the cap
h += .9 * np.exp(-((x - .0165) / .0075) ** 2 - ((z - .0085) / .0050) ** 2) + line([(ex + .000, .0135), (ex + .012, .0118), (ex + .021, .0050)], .0036, .5)      # hollow at the inner corner, heavy skin over the outer half of the lid
h += line([(ex - .013, .0050), (ex - .002, .0098), (ex + .008, .0092), (ex + .0170, .0030)], .0016, -1.1)      # crease of the lid
h += line([(ex - .013, -.0085), (ex + .001, -.0118), (ex + .013, -.0080)], .0036, .55) + line([(ex - .015, -.0095), (ex - .008, -.0165), (ex + .004, -.0190), (ex + .016, -.0140)], .0032, -.45) + line([(ex - .004, -.0060), (ex + .006, -.0068), (ex + .014, -.0035)], .0010, -.35)      # bag under the eye and its lower edge
for a_, b_ in (((.0180, .0010), (.0260, .0050)), ((.0185, -.0030), (.0270, -.0034)), ((.0175, -.0070), (.0245, -.0108))): h += line([(ex + a_[0], a_[1]), (ex + (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2 + .0004), (ex + b_[0], b_[1])], .0014, -.10)
h += line([(.0, .008), (.0, -.010), (.0, -.028)], .0042, .8) + line([(.0100, .000), (.0108, -.014), (.0135, -.028)], .0034, -.8) + 1.3 * np.exp(-(x / .0085) ** 2 - ((z + .0365) / .0070) ** 2)      # bridge and full tip
h += line([(wing[0] - .0050, wing[2] + .0115), (wing[0] + .0008, wing[2] + .0080), (wing[0] + .0030, wing[2] - .0010)], .0017, -1.7) + 1.0 * np.exp(-((x - wing[0] + .0040) / .0042) ** 2 - ((z - wing[2] - .0020) / .0055) ** 2)      # wings of the nose
NF = [(wing[0] + .0030, wing[2] + .0040), (wing[0] + .0085, wing[2] - .0140), (mc[0] + .0095, mc[2] + .0085), (mc[0] + .0105, mc[2] - .0050)]
h += line(NF, .0044, -.55) + line([(a + .0130, b + .0030) for a, b in NF], .0120, .8) + 2.0 * np.exp(-((x - .0480) / .0190) ** 2 - ((z + .0400) / .0210) ** 2)      # fold from nose to mouth, the full cheek beside and above it
JW = [(mc[0] + .0050, mc[2] - .0085), (.0345, -.0960), (.0375, -.1050), (.0385, -.1120)]; h += line(JW, .0060, -.35) + line([(.0560, -.0800), (.0580, -.0980), (.0540, -.1130)], .0160, 1.8)      # line from the corner of the mouth down, jowl outside it
h += -.9 * gs(np.hypot(x - mc[0] - .0018, z - mc[2]), .0036) - 2.0 * np.exp(-(x / .020) ** 2 - ((z - lip + .0190) / .0046) ** 2) - .7 * np.exp(-(x / .0030) ** 2 - ((z - lip - .0175) / .0060) ** 2) + line([(.0045, lip + .024), (.0050, lip + .0145)], .0014, .5)      # corners, dent under the lip, groove above it
LIPU, LIPL = [(.0, lip + .0088), (.0060, lip + .0108), (.0145, lip + .0076), (mc[0], lip + .0005)], [(.0, lip - .0124), (.0110, lip - .0113), (.0200, lip - .0054)]
h += line(LIPU, .0013, .9) + line(LIPL, .0016, .7) + 1.9 * np.exp(-(x / .0165) ** 2 - ((z - lip + .0060) / .0044) ** 2) + 1.1 * np.exp(-(x / .0145) ** 2 - ((z - lip - .0050) / .0036) ** 2) + line([(0, lip), (.012, lip + .0003), (mc[0] - .001, lip)], .0013, -1.8)
CH = [(.0, -.1300), (.0150, -.1296), (.0300, -.1255), (.0420, -.1170), (.0500, -.1070)]; h += 2.6 * np.exp(-(x / .0220) ** 2 - ((z + .1080) / .0120) ** 2) - .5 * np.exp(-(x / .0026) ** 2 - ((z + .1070) / .0080) ** 2) + line(CH, .0046, -1.9, .8)      # ball of the chin, the crease under it
h += 2.4 * np.exp(-(x / .0560) ** 4 - ((z + .1490) / .0125) ** 2) * front + line([(.0, -.1710), (.020, -.1695), (.042, -.1620), (.058, -.1490)], .0024, -.9, .8)      # second chin and one thin line on the throat
E = edges(Fh); keep_ = np.clip(gs(np.hypot((x - ex) * .75, z), .0150) + gs(np.hypot(x * .45, z - lip), .0090) + .8 * gs(np.hypot((x - wing[0] * .7) * .8, z - wing[2] - .002), .0095), 0, 1); earz = ss(.012, .004, eart); soft = (1 - ss(.15, .6, keep_)) * (1 - earz)
h = lap(h, E, 6, .5, soft)[:, 0]
for _ in range(8): v = lap(v, E, 1, .5, soft); v = lap(v, E, 1, -.52, soft)
back = ss(-.010, .025, v[:, 1]); nape = line([(0, -.1130), (.030, -.1110), (.058, -.1010)], .0034, 1.5, .8)      # fat fold of the nape
v += nrm * ((h * front - 1.7 * nape * back + 4.2 * back * np.exp(-((z + .1290) / .0110) ** 2 - (x / .062) ** 4) + 2.4 * back * np.exp(-((z + .0960) / .0110) ** 2 - (x / .056) ** 4)) * .001)[:, None]
v += nrm * (.00035 * noise(v[:, 0] * 90 + v[:, 1] * 60, v[:, 2] * 95, 5, 9, .6, 2.0) * soft)[:, None]      # skin is never quite even
q2o = q2[ordr]
mx, mz_ = np.abs(v[:, 0]) - mc[0], v[:, 2] - EZ - mc[2]; w_ = ss(-.0030, .0002, mx) * ss(.0075, .0040, mx) * (v[:, 1] < Y0 + .045); az = np.abs(mz_); v[:, 2] += w_ * (np.sign(mz_) * np.where(az < .0012, az * .04, .00005 + (az - .0012) * (.0045 - .00005) / (.0045 - .0012)) - mz_) * (az < .0045)      # stop A2: the corner of the mouth is closed; it was a round hole of 1.6 mm behind the last point of the lips
for k in (1, -1):                                          # nowhere does the ball come through the skin round the lids
    c0 = np.array([k * IR[0], FY + r_, IR[2]]); w = v - c0; d = np.linalg.norm(w, axis=1); m = (w[:, 1] < 0) & (d < r_ + .0010) & (d > r_ - .008) & ~inpoly(np.c_[v[:, 0] * k, v[:, 2]], q2o) & (np.hypot(w[:, 0], w[:, 2]) < r_ + .005); m &= ~np.isin(np.arange(len(v)), list(fix)); m &= (nrm * w).sum(1) > 0; v[m] = c0 + w[m] / d[m][:, None] * (r_ + .0010); print('kept off the ball', m.sum())
np.savez(W / 'skin_cage.npz', X=v[:len(X)], F=np.array([(f + [-1])[:4] for f in F]), EZ=EZ, iris=IR, front=FY, r=r_, Y0=Y0, brow=np.array(BROW), mc=mc, lip=lip, wing=wing, ear=earm)
low = 1.386; kf = ~(v[pad(Fh)][:, :, 2] < low).any(1) & ~(v[pad(Fh)][:, :, 2] > 1.712).any(1); Fh, mh = pad(Fh)[kf], mh[kf]
sk = Part('Skin', v, Fh, mh); C2 = lambda L: spline(np.c_[np.array(L), np.zeros(len(L))], 60)[:, :2]
fr_ = lambda p: p[:, 1] < Y0 + .066
def lips(p): x_, z_ = np.abs(p[:, 0]), p[:, 2] - EZ; U_, L_ = C2(LIPU), C2(LIPL + [(mc[0] + .0005, lip - .0005)]); return np.minimum(np.minimum(np.interp(x_, U_[:, 0], U_[:, 1]) - z_, z_ - np.interp(x_, L_[:, 0], L_[:, 1])), mc[0] - x_)
split_at(sk, lips, fr_, 'lip'); sk.save()
for s, k in (('.L', 1), ('.R', -1)):
    th = np.linspace(0, math.pi, 25); a = np.linspace(0, TAU, 40, endpoint=False); c0 = np.array([k * IR[0], FY + r_, IR[2]]); C = Cage(); i = C.grid(np.array([c0 + np.c_[np.cos(a) * math.sin(u) * r_, np.full(40, -math.cos(u) * r_), np.sin(a) * math.sin(u) * r_] for u in th[1:-1]]), 'eye'); C.cap(i[0], 'eye', flip=True); C.cap(i[-1], 'eye'); f = pad(C.f); f = f if volume(C.v, f) > 0 else flip(f); T_ = Part('Eye' + s, C.v, f, C.m); cen = np.array([np.mean([C.v[j] for j in q], 0) for q in C.f]); an = np.degrees(np.arccos(np.clip(-(cen[:, 1] - c0[1]) / np.linalg.norm(cen - c0, axis=1), -1, 1))); T_.m = np.where(an < 10, 'pupil', np.where(an < 25, 'iris', 'eye'))
    cc = np.array([k * (IR[0] - .0128), ball(IR[0] - .0115, IR[2]) + .0022, IR[2] - .0030]); u_ = unit(C.v - c0); T_ = Part('Eye' + s, np.vstack([T_.v, cc + u_ * [.0032, .0021, .0027]]), np.vstack([f, f + len(T_.v)]), np.r_[T_.m, np.full(len(f), 'lip')]); T_.save()      # the red corner of the eye
print('HEAD', len(X), len(sk.f))
if '--pic' in sys.argv:
    import shot; ms = shot.parts(['Skin', 'Eye.L', 'Eye.R']); shot.save(shot.hcat([shot.small(shot.view(ms, shot.DIR[d], center=(0, -.035, EZ - .055), wide=.33, h=1500, persp=1)) for d in ('front', 'q', 'left', 'back')]), W / 'tmp/head.png')
