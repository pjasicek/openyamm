"""Step 1d: head and neck: the fitted face gets its lids (loops on an almond measured on the master), planes and lines; detailed skin, eyeballs. Writes work/head.blend and
work/skin_cage.npz (base mesh loops for the game head, face_low.py)."""
import sys; exec(open(__file__.replace('head.py', 'kit.py')).read())
from mathutils.kdtree import KDTree
start(); q = np.load(P / 'work/cage_order.npz'); ids, F = q['ids'], [[int(i) for i in f if i >= 0] for f in q['F']]; BO = load('body', ['Body'])['Body']; X = arr(BO)[ids]; inv = {int(b): a for a, b in enumerate(ids)}; bpy.data.objects.remove(BO); X = narrow_face(X)
I = json.loads((P / 'scripts/face_ids.json').read_text()); g_ = lambda k: [inv[i] for i in I[k]]; R1, B1, R2, R3 = g_('R1'), g_('B1'), g_('R2'), g_('R3'); kd = KDTree(len(X)); [kd.insert(x, i) for i, x in enumerate(X)]; kd.balance(); MI = np.array([kd.find(x * [-1, 1, 1])[1] for x in X]); assert (MI[MI] == np.arange(len(X))).all()
nb = [set() for _ in X]
for f in F:
    for a, b in zip(f, f[1:] + f[:1]): nb[a].add(b); nb[b].add(a)
def out_ring(r, back): return [next(b for b in nb[v] if b not in back and b not in r) for v in r]
R22 = out_ring(R1, set(B1)) if len(set(B1) & set(out_ring(R1, set()))) == 0 else B1; 
def ring_from(r, prev): p = set(prev) | set(r); return [min((b for b in nb[v] if b not in p), key=lambda b: 0) for v in r]
R20 = ring_from(R1, B1); R19 = ring_from(R20, R1); R24 = ring_from(R2, B1); R26 = ring_from(R3, R24)
# ---- lids. millimetres from the middle of the iris; the master's opening: 24 mm wide, 8.4 mm high, outer corner a little higher
IR = np.array([.0297, 0, 1.4885]); r_ = .0135; FY = X[R1][:, 1].mean() - .0040; ball = lambda x, z, ex=0.: FY + r_ - np.sqrt(np.maximum((r_ + ex) ** 2 - (x - IR[0]) ** 2 - (z - IR[2]) ** 2, 1e-7))
p1 = X[R1]; i0, i1 = int(p1[:, 0].argmin()), int(p1[:, 0].argmax()); n = 28; ordr = [(i0 + k) % n for k in range(n)]; ju = ordr.index(i1); up_first = p1[ordr[ju // 2], 2] > p1[ordr[(ju + n) // 2], 2]
T = np.zeros(n); UP = np.zeros(n, bool)
for k, i in enumerate(ordr):
    if k <= ju: T[i] = k / ju; UP[i] = up_first
    else: T[i] = 1 - (k - ju) / (n - ju); UP[i] = not up_first
t = .5 - .5 * np.cos(np.pi * T) * .5 - (.5 - T) * .5; xi, zi, xo, zo = -.0127, -.0026, .0119, -.0002; bx = xi + (xo - xi) * t; bz = zi + (zo - zi) * t; fu = np.sin(np.pi * t ** (np.log(.5) / np.log(.46))) ** .78; fl = np.sin(np.pi * t ** (np.log(.5) / np.log(.58))) ** .85
fu, fl = np.nan_to_num(np.clip(fu, 0, 1)), np.nan_to_num(np.clip(fl, 0, 1)); q2 = np.c_[bx, bz + np.where(UP, .0039 * fu, -.0033 * fl)] + IR[[0, 2]]
o2 = np.array(q2)[ordr]; d = np.roll(o2, -1, 0) - np.roll(o2, 1, 0); nn = unit(np.c_[-d[:, 1], d[:, 0]]); nn = np.where((((o2 - o2.mean(0)) * nn).sum(1) < 0)[:, None], -nn, nn); NN = np.zeros((n, 2)); NN[ordr] = nn; mid = np.clip(np.sin(np.pi * np.clip(t, 0, 1)), 0, 1) ** .7; W = lambda a, b: np.where(UP, a, b)
fix = {}
def setr(R, off, y): 
    p = q2 + NN * off[:, None]
    for i, v in enumerate(R): fix[v] = np.array([p[i, 0], y[i] if len(np.shape(y)) else y, p[i, 1]])
    return p
one = np.ones(n); P1 = q2; setr(R1, 0 * one, ball(q2[:, 0], q2[:, 1]) - W(.0013, .0010) * (.35 + .65 * mid)); setr(R20, -.0002 * one, ball(q2[:, 0], q2[:, 1]) + .0012); setr(R19, .0010 * one, ball(q2[:, 0], q2[:, 1]) + .0040)
p = setr(B1, W(.0007, .0005) * (.4 + .6 * mid), 0 * one); y_ = ball(p[:, 0], p[:, 1], .0004) - W(.0017, .0013) * (.35 + .65 * mid); [fix.__setitem__(v, np.array([fix[v][0], y_[i], fix[v][2]])) for i, v in enumerate(B1)]
p = q2 + NN * (W(.0024, .0018) * (.45 + .55 * mid))[:, None]; y_ = ball(p[:, 0], p[:, 1], .0005) - W(.0020, .0012) * (.35 + .65 * mid); [fix.__setitem__(v, np.array([p[i, 0], y_[i], p[i, 1]])) for i, v in enumerate(R2)]
p = q2 + NN * (.0040 * (.5 + .5 * mid))[:, None]; y_ = ball(p[:, 0], p[:, 1], .0006) - .0014 * (.4 + .6 * mid); [fix.__setitem__(v, np.array([p[i, 0], y_[i], p[i, 1]])) for i, v in enumerate(R24) if UP[i] and mid[i] > .05]
p = q2 + NN * (.0050 * (.55 + .45 * mid))[:, None]; y_ = ball(p[:, 0], p[:, 1], .0008) + .0006 * mid; [fix.__setitem__(v, np.array([p[i, 0], y_[i], p[i, 1]])) for i, v in enumerate(R3) if UP[i] and mid[i] > .05]
SO = set(R19) | set(R20); st = list(R19); deep = set()                                                       # everything further in stays behind the ball
while st:
    for b in nb[st.pop()]:
        if b not in SO and b not in deep and b not in R1: deep.add(b); st.append(b)
for v in deep: fix[v] = np.array([IR[0] + (X[v][0] - IR[0]) * .8, max(X[v][1] + .002, FY + .006), IR[2] + (X[v][2] - IR[2]) * .8])
print('lids: behind the ball', len(deep)); fix |= {int(MI[v]): p * [-1, 1, 1] for v, p in list(fix.items())}
sys.path.insert(0, str(P.parent / 'mm6_arc1_opus/scripts')); import sculpt
dist = np.min([np.linalg.norm((X - IR * [k, 0, 1] - [0, FY + .012, 0]) * [1, .8, 1], axis=1) for k in (1, -1)], axis=0); X = sculpt.spread(X, nb, fix, dist < .030)
for k in (1, -1):                                          # the skin under and beside the lids lies over the ball, not in it
    c0 = np.array([k * IR[0], FY + r_, IR[2]]); w = X - c0; d = np.linalg.norm(w, axis=1); m = np.array([i not in fix for i in range(len(X))]) & (w[:, 1] < 0) & (d < r_ + .0016) & (d > r_ - .006); X[m] = c0 + w[m] / d[m][:, None] * (r_ + .0016); print('lifted off the ball', m.sum())
# ---- the planes and lines of the face
X = under_coif(X)
o = mesh('Skin', X, F, ['skin'] * len(F)); bpy.context.view_layer.objects.active = o; m = o.modifiers.new('s', 'SUBSURF'); m.levels = 3; bpy.ops.object.modifier_apply(modifier='s'); me = o.data; v = arr(o); nrm = np.empty(len(v) * 3); me.vertices.foreach_get('normal', nrm); nrm = nrm.reshape(-1, 3)
EZ = IR[2]; x, z = np.abs(v[:, 0]), v[:, 2] - EZ; fr = ss(-.055, -.085, v[:, 1]) * (z > -.14); gs = lambda d, s: np.exp(-(d / s) ** 2); mc, wing, lip = X[inv[I['HALF'][14]]] - [0, 0, EZ], X[inv[I['WING']]] - [0, 0, EZ], X[inv[I['HALF'][0]]][2] - EZ; ex = IR[0]; print('mouth corner', mc.round(4), 'wing', wing.round(4), 'lip line', round(lip, 4))
def line(pts, s, a=1.0):
    p = spline(np.c_[np.array(pts), np.zeros(len(pts))], 40)[:, :2]; d = np.hypot(x[:, None] - p[:, 0], z[:, None] - p[:, 1]); i = d.argmin(1); return a * gs(d.min(1), s) * np.sin(np.pi * np.clip((i + 3) / 45, 0, 1)) ** .5
BROW = [(.0110, .0098), (.0180, .0124), (.0300, .0158), (.0400, .0165), (.0490, .0115)]                    # frowning: low towards the nose
h = line([(.0052, .004), (.0062, .012), (.0056, .022)], .0019, -.5) + 1.2 * np.exp(-((x - .0115) / .0050) ** 2 - ((z - .0095) / .0050) ** 2) + line(BROW, .0050, 2.9)      # furrows over the nose, the ridge of the brows
h += -2.0 * np.exp(-((x - .0155) / .0045) ** 2 - ((z - .0035) / .0050) ** 2) + line([(ex + .002, .0125), (ex + .012, .0105), (ex + .018, .0050)], .0030, -1.0)                         # inner corner of the eye lies deep, hollow under the outer brow
h += line([(ex - .012, .0050), (ex - .002, .0098), (ex + .008, .0088), (ex + .0145, .0040)], .0016, -1.1) + line([(ex - .012, -.0085), (ex - .001, -.0145), (ex + .013, -.0115)], .0030, -.15) + line([(ex - .010, -.0065), (ex + .001, -.0085), (ex + .011, -.0060)], .0018, .15)      # crease, bag under the eye
h += line([(.0, .006), (.0, -.008), (.0, -.024)], .0032, .9) + line([(.0085, .000), (.0090, -.012), (.0120, -.026)], .0032, -1.3) + 1.0 * np.exp(-(x / .0065) ** 2 - ((z + .0335) / .0055) ** 2)      # bridge of the nose with its side planes, the tip
h += line([(wing[0] - .0040, wing[2] + .0100), (wing[0] + .0010, wing[2] + .0068), (wing[0] + .0028, wing[2] - .0005)], .0015, -1.5)                                                      # crease round the nostril's wing
h += line([(wing[0] + .003, wing[2] + .003), ((wing[0] + mc[0]) / 2 + .006, (wing[2] + mc[2]) / 2 + .002), (mc[0] + .007, mc[2] + .004)], .0036, -.22) + line([(wing[0] + .010, wing[2] + .004), ((wing[0] + mc[0]) / 2 + .0135, (wing[2] + mc[2]) / 2 + .002), (mc[0] + .014, mc[2] + .002)], .0070, .4)
h += -1.1 * np.exp(-(((x - .047) * .85 + (z + .058) * .35) / .0100) ** 2 - (((z + .058) * .85 - (x - .047) * .35) / .0170) ** 2) + line([(.0330, -.0290), (.0440, -.0230), (.0560, -.0130), (.0630, -.0060)], .0085, 1.6)      # hollow cheek under the cheekbone
h += -.8 * gs(np.hypot(x - mc[0] - .0015, z - mc[2]), .0034) - 1.9 * np.exp(-(x / .016) ** 2 - ((z - lip + .0200) / .0040) ** 2) - .7 * np.exp(-(x / .0026) ** 2 - ((z - lip - .0165) / .0050) ** 2) + .6 * np.exp(-((x - .0052) / .0018) ** 2 - ((z - lip - .0155) / .0050) ** 2)      # corners of the mouth, over the chin, philtrum
LIPU, LIPL = [(.0, lip + .0085), (.0050, lip + .0100), (.0130, lip + .0070), (.0215, lip + .0005)], [(.0, lip - .0125), (.010, lip - .0115), (.020, lip - .0050)]
h += line(LIPU, .0012, 1.3) + line(LIPL, .0014, 1.0) + line([(0, lip), (.012, lip + .0003), (.0215, lip - .0002)], .0010, -.9) - .7 * np.exp(-((x - .024) / .008) ** 2 - ((z - lip + .0150) / .0050) ** 2)      # borders of the lips, the closing line
h += 1.7 * np.exp(-((x - .0145) / .0085) ** 2 - ((z - lip + .0335) / .0085) ** 2) + line([(.0210, lip - .0420), (.0370, lip - .0330), (.0500, lip - .0170), (.0560, lip - .0010)], .0060, 1.9)      # square chin, edge of the jaw
E_ = np.array([e.vertices[:] for e in me.edges]); cn = np.bincount(E_.ravel(), minlength=len(v)).astype(float)
def avg(q): a = np.zeros_like(q); np.add.at(a, E_[:, 0], q[E_[:, 1]]); np.add.at(a, E_[:, 1], q[E_[:, 0]]); return a / (cn[:, None] if q.ndim > 1 else cn)
keep = np.clip(gs(np.hypot((x - ex) * .75, z), .0130) + gs(np.hypot(x * .45, z - lip), .0085) + .8 * gs(np.hypot((x - wing[0] * .7) * .8, z - wing[2] - .002), .0085), 0, 1); soft = 1 - ss(.15, .6, keep)      # lids, lips and nostrils stay crisp; elsewhere the skin is calm: no scratches from the strokes' edges, no dents
for _ in range(16): h += .5 * soft * (avg(h) - h)
for _ in range(14):
    for f_ in (.5, -.52): v += f_ * (soft * (v[:, 1] < .0))[:, None] * (avg(v) - v)
v += nrm * (h * fr * .001)[:, None]
a_, b_ = np.array([.056, .000, -.085]), np.array([.013, -.055, -.190]); w = np.c_[x, v[:, 1], z]; t_ = np.clip((w - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1); c = a_ + np.outer(t_, b_ - a_); d = np.linalg.norm((w - c) * [1, .35, 1], axis=1); v += nrm * (.0030 * gs(d, .0085) * ss(-.080, -.110, z) * (v[:, 1] < .02))[:, None]
v = under_coif(v); put(o, v); fa = np.array([(list(f) + [-1])[:4] for f in F]); np.savez(P / 'work/skin_cage.npz', X=v[:len(X)], F=fa, EZ=EZ, iris=IR, front=FY)
def near_line(p, L, wd):                                   # inside a stroke: wd(share of the length) = half width
    q_ = spline(np.c_[np.array(L), np.zeros(len(L))], 60)[:, :2]; d = np.hypot(np.abs(p[:, 0])[:, None] - q_[:, 0], (p[:, 2] - EZ)[:, None] - q_[:, 1]); i = d.argmin(1); return wd(i / 59) - d.min(1)
front_ = lambda p: p[:, 1] < -.085
split_at(o, lambda p: near_line(p, [(a, b + .0012) for a, b in BROW], lambda t: .0030 * ss(-.05, .25, t) * (1 - .65 * ss(.55, 1.0, t))), front_, 'brow')
def lips(p): x_, z_ = np.abs(p[:, 0]), p[:, 2] - EZ; U_, L_ = spline(np.c_[np.array(LIPU), np.zeros(4)], 40), spline(np.c_[np.array(LIPL + [(mc[0] + .0005, lip - .0005)]), np.zeros(4)], 40); return np.minimum(np.minimum(np.interp(x_, U_[:, 0], U_[:, 1]) - z_, z_ - np.interp(x_, L_[:, 0], L_[:, 1])), mc[0] - x_)
split_at(o, lips, front_, 'lip')
for s, k in (('.L', 1), ('.R', -1)):
    th = np.linspace(0, math.pi, 15); a = np.linspace(0, TAU := 2 * math.pi, 28, endpoint=False); c0 = np.array([k * IR[0], FY + r_, IR[2]]); C = Cage(); i = C.grid(np.array([c0 + np.c_[np.cos(a) * math.sin(u) * r_, np.full(28, -math.cos(u) * r_), np.sin(a) * math.sin(u) * r_] for u in th[1:-1]]), 'eye'); C.cap(i[0], 'eye', flip=True); C.cap(i[-1], 'eye'); e = mesh('Eye' + s, C.v, C.f, C.m); outward(e, c0); [e.data.materials.append(mat(n_)) for n_ in ('iris', 'pupil')]
    for p in e.data.polygons: an = math.acos(np.clip(-(p.center.y - c0[1]) / np.linalg.norm(np.array(p.center) - c0), -1, 1)); p.material_index = 2 if an < math.radians(12) else 1 if an < math.radians(25) else 0
print('HEAD', len(X), len(o.data.polygons)); save('head')
