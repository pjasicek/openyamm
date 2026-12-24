"""Step 1c: helmet with spike and horns, coif, gorget, pauldrons, belt, strap, quiver with arrows. Cages with their detailed surface; rivets are detail only. Writes work/armour.blend."""
import sys; exec(open(__file__.replace('armour.py', 'kit.py')).read())
start(); B = body_trees(); q = np.load(P / ('work/tunic_sim.npz' if '--flat' not in sys.argv else 'work/tunic_flat.npz')); TU = BVHTree.FromPolygons(q['v'].tolist(), q['f'].tolist()); TS = BVHTree.FromPolygons((q['vs'] if 'vs' in q else q['v']).tolist(), q['f'].tolist()); RIV = Cage(); TAU = 2 * math.pi
def ring(n, cx, cy, z, rx, ry, a0=-math.pi / 2, zf=None):        # starts in front, runs to his left
    a = a0 + np.arange(n) / n * TAU; return np.c_[cx + rx * np.cos(a), cy + ry * np.sin(a), np.full(n, z) if zf is None else z + zf(a)]
def rivet(p, n, r, h=.55):
    t, u, w = frame(n, [0, 0, 1] if abs(n[2]) < .9 else [0, 1, 0]); a = np.arange(8) / 8 * TAU; rows = [np.asarray(p) + np.outer(np.cos(a), u) * r * s + np.outer(np.sin(a), w) * r * s + np.asarray(t) * k * r * h for s, k in ((1.0, -.3), (.95, .35), (.6, .85))]; i = RIV.grid(rows, 'gold'); RIV.cap(i[-1], 'gold', tip=np.asarray(p) + np.asarray(t) * r * h); return i
def knob(C, p, n, r, h, m, seg=6):                          # a raised boss in the game mesh too
    t, u, w = frame(n, [0, 0, 1] if abs(n[2]) < .9 else [0, 1, 0]); a = np.arange(seg) / seg * TAU; rows = [np.asarray(p) + (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)) * r * s + t * k * h for s, k in ((1.0, -.25), (.72, .62))]; i = C.grid(rows, m); C.cap(i[-1], m, tip=np.asarray(p) + t * h)
# ---------------- helmet: dome, two bands, rim; the rim drops a little towards the back
HC, N = np.array([0, -.033]), 24; tilt = lambda a: -.0085 * np.sin(a) - .004                  # +sin = behind
Zr = lambda z, k=1.: (lambda a: tilt(a) * k)
C = Cage(); rows = []; prof = [(.0905, .1095, 1.5115, 1), (.0945, .1135, 1.5133, 1), (.0952, .1142, 1.5325, 1), (.0915, .1105, 1.5352, 1), (.0905, .1095, 1.5475, .9), (.0880, .1065, 1.5503, .9), (.0800, .0985, 1.5790, .6), (.0610, .0765, 1.6065, .3), (.0340, .0440, 1.6245, .1), (.0140, .0165, 1.6310, 0)]
for rx, ry, z, k in prof: rows.append(ring(N, 0, HC[1], z, rx, ry, zf=Zr(z, k)))
inner = ring(N, 0, HC[1], 1.5265, .0800, .1000, zf=Zr(0)); hm = ['dark', 'dark', 'dark', 'gold', 'gold', 'dark', 'dark', 'dark', 'dark']
i = C.grid([inner] + rows, 'dark', mats=['dark'] + hm); C.cap(i[-1], 'dark')
for r in (2, 3, 5, 6): C.crease(i[r], .6)
def strip_(v, n, o):                                       # the brass strip over the crown: 21 mm wide, raised, and hammer marks
    w = ss(.0112, .0098, np.abs(v[:, 0])) * ss(1.551, 1.5525, v[:, 2]) * (np.abs(v[:, 1] - HC[1]) > .0) ; h = .0022 * w - .0006 * ss(.0085, .0095, np.abs(v[:, 0])) * w * 0
    d = noise(v[:, 0] * 60, v[:, 2] * 60 + v[:, 1] * 50, 3) * .00035 * (1 - w) * (v[:, 2] > 1.55); o['strip'] = 1; return v + n * (h + d)[:, None]
Hh, Hl = part('Helmet', C, 3, strip_)
split_at(Hh, lambda v: .0107 - np.abs(v[:, 0]), lambda v: (v[:, 2] > 1.5503 - .0085 * (v[:, 1] - HC[1]) / .11) & (v[:, 2] < 1.70), 'gold')
hv = BVHTree.FromObject(Hh, bpy.context.evaluated_depsgraph_get())
def on(t, o, d, far=.3): h = t.ray_cast(Vector(o) + Vector(d).normalized() * far, -Vector(d).normalized(), far); return np.array(h[0]), np.array(h[1])
for a in np.arange(12) / 12 * TAU - math.pi / 2:
    d = [math.cos(a) * .82, math.sin(a), 0]; p, n = on(hv, [0, HC[1], 1.523 + tilt(a)], d); 
    if abs(a + math.pi / 2) > .01: rivet(p, n, .0046)
for sgn in (-1, 1):
    for e in (22, 38, 54, 70): p, n = on(hv, [0, HC[1], 1.553], [0, sgn * math.cos(math.radians(e)), math.sin(math.radians(e))]); rivet(p, n, .0028)
S = Cage(); p, n = on(hv, [0, HC[1], 1.523 + tilt(-math.pi / 2)], [0, -1, 0]); knob(S, p, n, .0078, .0048, 'pearl', 8); part('Stud', S, 2)
# ---------------- spike on its stepped base
C = Cage(); a_ = [(.0245, 1.6225), (.0245, 1.6295), (.0165, 1.6335), (.0165, 1.6385)]; i = C.grid([ring(12, 0, HC[1], z, r, r) for r, z in a_], 'dark'); [C.crease(i[r], .7) for r in (1, 2, 3)]
S_ = Cage(); j = S_.grid([ring(8, 0, HC[1], z, r, r) for r, z in ((.0150, 1.6365), (.0145, 1.6420), (.0085, 1.6680), (.0038, 1.6900))], 'gold'); S_.cap(j[-1], 'gold', tip=[0, HC[1], 1.7000]); part('SpikeBase', C, 2); part('Spike', S_, 2)
# ---------------- horns: closed, in their sockets
for s, k in (('L', 1), ('R', -1)):
    b = np.array([k * .0690, -.012, 1.5740]); p, n = on(hv, [0, -.020, 1.545], b - np.array([0, -.020, 1.545])); ax = unit(np.array([k * .93, .03, .36])); t, u, w = frame(ax, [0, 0, 1]); a = np.arange(12) / 12 * TAU; co = lambda c, r: c + np.outer(np.cos(a), u) * r + np.outer(np.sin(a), w) * r
    C = Cage(); q0 = p - ax * .010; i = C.grid([co(q0, .0215), co(p + ax * .0035, .0205), co(p + ax * .0055, .0185), co(p + ax * .0115, .0180), co(p + ax * .0125, .0130)], 'dark', flip=k < 0); [C.crease(i[r], .6) for r in (1, 2, 3)]; o, l = part('Socket.' + s, C, 2); outward(o, p); outward(l, p)
    path = spline([p + ax * .004, p + ax * .017 + [0, .002, .002], [k * .1125, .008, 1.6060], [k * .1125, .013, 1.6330], [k * .0985, .009, 1.6560]], [0, .16, .34, .52, .70, .87, .965]); rad = [.0148, .0144, .0132, .0112, .0082, .0047, .0021]; S_ = 8; a = np.arange(S_) / S_ * TAU; rows = []; up = np.array([0, 1., 0])
    for m_ in range(len(path)): tt = path[min(m_ + 1, len(path) - 1)] - path[max(m_ - 1, 0)]; t, u, w = frame(tt, up); rows.append(path[m_] + np.outer(np.cos(a), u) * rad[m_] + np.outer(np.sin(a), w) * rad[m_])
    C = Cage(); i = C.grid(rows, 'horn'); C.cap(i[-1], 'horn', tip=path[-1] + unit(path[-1] - path[-2]) * .0045); C.cap(i[0], 'horn', flip=True); C.crease(i[0]); o, l = part('Horn.' + s, C, 2, lambda v, n, o: v + n * (.00030 * np.sin(np.linalg.norm(v - p, axis=1) * 900) * ss(.055, .02, np.linalg.norm(v - p, axis=1)))[:, None]); outward(o); outward(l)
# ---------------- coif: from under the rim round the back to the other cheek; its border lies on cheek, jaw and neck (no gap), below it falls in soft folds under the gorget
q_ = np.load(P / 'work/skin_cage.npz'); SK = BVHTree.FromPolygons(q_['X'].tolist(), [[int(x) for x in f if x >= 0] for f in q_['F']]); M = 19
def skin_x(y, z): h = SK.ray_cast(Vector((.3, y, z)), Vector((-1, 0, 0))); return h[0].x if h[0] and h[0].x > 0 else 0.
C = Cage(); rows, ins = [], []
for z, wx, wb in COIF:
    e = coif_edge(z); half = []; fo = float(ss(1.452, 1.385, z))
    for t in np.abs(np.linspace(-1, 1, M))[:M // 2 + 1][::-1]:                                          # 0 = behind, 1 = the border
        if t < .60: a_ = t / .60 * math.pi / 2; px, py = wx * math.sin(a_), CY + wb * math.cos(a_)
        else: h = (t - .60) / .40; py = CY + (e[1] - CY) * h; px = max(float(coif_x(py, z)[0]), skin_x(py, z) + .0045 - .0012 * h) if h < .999 else skin_x(py, z) + .0024
        half.append([px, py, z])
    half = np.array(half); n_ = unit(half * [1, 1, 0] - [0, CY, 0]); half += n_ * (.0036 * fo * np.array([.6, -1, 1, -.8, .9, -1, .8, -.6, 0, 0]))[:, None]; rows.append(np.vstack([half[:0:-1] * [-1, 1, 1], half])); ins.append([skin_x(e[1] + .0025, z) - .0035, e[1] + .0025, z])
rows, ins = np.array(rows), np.array(ins); xb = rows[:, -1, 0].copy(); xs = np.maximum(xb, np.convolve(np.pad(xb, 1, 'edge'), [.25, .5, .25], 'valid')); rows[:, -1, 0] = xs; rows[:, 0, 0] = -xs; i = C.grid(rows, 'mail', closed=False); print('coif border x mm', (1000 * xs).round(1).tolist())
for col, s_ in ((0, -1), (M - 1, 1)): b = C.add(ins * [s_, 1, 1]); C.strip(i[:, col], b + np.arange(len(ins)), 'mail', closed=False, flip=s_ > 0); C.crease(i[:, col], .8, False)
def sag(v, n, o): z = v[:, 2]; g = np.arctan2(v[:, 0], v[:, 1] - CY); return v + n * ((.0026 * np.sin(g * 9 + z * 40) * ss(1.45, 1.38, z) + .0005 * np.sin(z * 330 + 2.4 * np.sin(g * 2)) * ss(1.46, 1.40, z) + .0007 * noise(g * 5, z * 60, 61)) * (np.abs(v[:, 0]) > .0))[:, None]
o, l = part('Coif', C, 3, sag)
# ---------------- gorget: cowl with a V at the neck, bib in front, round plate behind
N = 28; th = np.arange(N) / N * TAU; EB = [(0, 0, 1.236), (.040, -1, 1.2375), (.0770, -1, 1.2420), (.0830, -1, 1.2740), (.0920, -1, 1.3080), (.1130, -1, 1.3330), (.1270, -.35, 1.351), (.1290, .45, 1.349), (.1200, 1, 1.326), (.0980, 1, 1.290), (.0660, 1, 1.262), (.0340, 1, 1.250), (0, 1, 1.247)]      # his left half: x, side, z of the lower edge
ph = np.array([0, 14, 27, 39, 51, 64, 79, 96, 112, 127, 141, 158, 180]); G = []; kk = np.arange(15) / 14 * 180
half = [(np.interp(a, ph, [e[0] for e in EB]), np.interp(a, ph, [-1 if e[1] == 0 else e[1] for e in EB]), np.interp(a, ph, [e[2] for e in EB])) for a in kk]
def low_pt(x, s, z, lift=.0065):
    if abs(s) > .9: h = TU.ray_cast(Vector((x, s * .5, z)), Vector((0, -s, 0)), .6); return np.array(h[0]) + [0, s * lift, 0]
    h = TU.ray_cast(Vector((x, s * .055 - .015, 1.6)), Vector((0, 0, -1)), .6); return np.array(h[0]) + [0, 0, lift]
bot = [low_pt(*e) for e in half]; bot = np.array(bot + [bot[14 - i] * [-1, 1, 1] for i in range(1, 14)])
top = []
for a in np.radians(np.arange(N) / N * 360):
    c = math.cos(a); z = 1.3880 + .008 * ss(.1, -.8, c) - .038 * ss(.50, 1.0, c) ** 1.2; top.append([.0985 * math.sin(a), -.022 - (.078 + .004 * ss(.5, 1, c)) * c if c > 0 else -.022 - .095 * c, z])
top = np.array(top); ctr0 = np.array([0, -.022, 0]); flat = unit((top - ctr0) * [1, 1, 0]); pl = []                          # flat: outwards, level
def plate_pt(p, t):                                        # on the plate: over the cloth, bulging a little like beaten metal
    h = TU.find_nearest(Vector(p)); d = (Vector(p) - h[0]).dot(h[1]); return p + np.array(h[1]) * max(0, .0062 + .006 * (1 - t) - d)
secs = {}
for t in (.26, .46, .53, .78, .93, 1.0): secs[t] = np.array([plate_pt(p, t) for p in top * (1 - t) + bot * t])
nn_ = []
for c_ in range(N):                                        # the plate's outward direction per column
    q_ = secs[1.0][c_] - top[c_]; tn = secs[1.0][(c_ + 1) % N] + secs[.46][(c_ + 1) % N] - secs[1.0][c_ - 1] - secs[.46][c_ - 1]; n = unit(np.cross(tn, q_)); nn_.append(n if n @ (flat[c_] + [0, 0, .5]) > 0 else -n)
nn_ = np.array(nn_); nn_ = unit(nn_ + .5 * (np.roll(nn_, 1, 0) + np.roll(nn_, -1, 0)))
for t in secs:
    for _ in range(2): secs[t] = (np.roll(secs[t], 1, 0) + 4 * secs[t] + np.roll(secs[t], -1, 0)) / 6 if t < .9 else secs[t]
kn = np.exp(-(np.degrees(np.where(th > math.pi, th - TAU, th)) / 9) ** 2)[:, None] * nn_ * .0038      # a slight ridge down the middle in front
rows = [top - flat * .0065 + [0, 0, -.026], top - flat * .0020 + [0, 0, -.0010], top + flat * .0022 + [0, 0, .0012], top + flat * .0048 + [0, 0, -.0032], top + flat * .0014 + [0, 0, -.0068],
        secs[.26] + nn_ * .0034 + kn, secs[.46] + nn_ * .0040 + kn, secs[.46] * .75 + secs[.53] * .25 + nn_ * .0002 + kn * .6, secs[.78] + nn_ * .0008 + kn, secs[.93] + nn_ * .0004 + kn * .7, secs[1.0] * .8 + secs[.93] * .2 + nn_ * .0042 + kn * .4, secs[1.0] + unit(secs[1.0] - secs[.78]) * .0012 + nn_ * .0004, secs[1.0] - nn_ * .0040]
rows = np.array(rows); C = Cage(); i = C.grid(rows[::-1], 'gold'); last = len(rows) - 1; [C.crease(i[last - r], w) for r, w in ((1, .5), (4, .9), (6, .9), (7, .9), (9, .8), (11, .6))]
def beaten(v, n, o):                                       # beaten by hand; its outside never dips into the cloth
    v = v + n * (noise(v[:, 0] * 55, v[:, 2] * 60 + v[:, 1] * 50, 5, 7, 1, 3) * .00045)[:, None]; c = 0
    for k in np.nonzero(v[:, 2] < 1.375)[0]:
        h = TU.find_nearest(Vector(v[k])); m = np.array(h[1]); d = (v[k] - np.array(h[0])) @ m
        if n[k] @ m > .10 and d < .0045: v[k] += m * (.0045 - d); c += 1
    print('collar lifted off the cloth at', c, 'points'); return v
go, gl = part('Gorget', C, 3, beaten); print('gorget outward', np.mean([p.normal.dot(p.center - Vector((0, -.02, 1.30))) > 0 for p in gl.data.polygons]))
gt = BVHTree.FromObject(go, bpy.context.evaluated_depsgraph_get())
for row, every, off in ((rows[8] * .25 + rows[9] * .75, 2, 0), (rows[5] * .22 + rows[6] * .78, 2, 1)):      # rivets along the lower edge and along the upper plate
    for c_ in range(off, N, every):
        d = nn_[c_]; h = gt.ray_cast(Vector(row[c_] + d * .03), Vector(-d), .06)
        if h[0]: rivet(np.array(h[0]), np.array(h[1]), .0030, .7)
# ---------------- pauldrons: a bell over the shoulder, rounded at both ends, flared outer lip; an upper plate lies over the lower one; brass edge all round
for s, k in (('L', 1), ('R', -1)):
    U, TT = 13, np.array([0, .16, .36, .52, .57, .84, 1.0]); V_ = len(TT); rows = np.zeros((V_, U, 3)); fi = np.r_[4, np.linspace(12.5, 167.5, U - 2), 176]; yc_ = -.012; fi = 90 + (fi - 90) * (1 - .06 * np.abs((fi - 90) / 83) ** 3)
    def shape(f, t):
        u = (f - 90) / 86; f_ = math.radians(f); sn, cs = math.sin(f_), math.cos(f_); sp = max(sn, 0); t_ = .47 + (t - .47) * max(.42, (1 - min(1, abs(u)) ** 5) ** .5)      # round ends
        inn = np.array([.128 + .026 * (1 - sp), yc_ - .101 * cs, 1.196 + .172 * sn]); out = np.array([.172 + .108 * sp ** .55, yc_ - .100 * cs * (1 - .05 * sp), 1.196 + .126 * sn]); p = inn * (1 - t_) + out * t_
        p += np.array([.22, -.75 * cs, .85 * sp]) * .031 * math.sin(math.pi * min(1, t_ * 1.06)) ** .85 * (.45 + .55 * sp) + np.array([.3, 0, 1]) * .015 * t_ ** 4 * sp; return p * [k, 1, 1]
    for r, t in enumerate(TT):
        for c, f in enumerate(fi):
            p = shape(f, t); h = TS.find_nearest(Vector(p)); d = (Vector(p) - h[0]).dot(h[1]); rows[r, c] = p + np.array(h[1]) * max(0, .0080 - d) if d > -.05 else p
    ctr = np.array([k * .185, yc_, 1.235]); rows[:4] += unit(rows[:4] - ctr) * (.0034 * ss(0, .3, TT[:4]))[:, None, None] * (1 - ss(.72, .98, np.abs(fi - 90) / 86))[None, :, None]                                            # the upper plate stands 3.4 mm higher
    C = Cage(); i = C.grid(rows, 'dark', closed=False, flip=k > 0, mats=['gold'] + ['dark'] * 4 + ['gold']); C.m = ['gold' if q % (U - 1) in (0, U - 2) else m for q, m in enumerate(C.m)]; nt = len(C.f); C.crease(i[3], .9, False); C.crease(i[4], .8, False); rim = [*i[0], *i[1:, -1], *i[-1, -2::-1], *i[-2:0:-1, 0]]; cen = rows.mean((0, 1)); pr = np.array([C.v[x] for x in rim])
    n_ = unit(pr - ctr); inw = unit(rows[2:5].mean((0, 1)) - pr); i1 = C.add(pr - n_ * .0046 - inw * .0012); C.strip(rim, i1 + np.arange(len(rim)), 'gold', flip=k < 0); i2 = C.add(pr - n_ * .0050 + inw * .012); C.strip(i1 + np.arange(len(rim)), i2 + np.arange(len(rim)), 'gold', flip=k < 0)
    ur = rows[[0, 2, 5, 6]]; under = ur - unit(ur - ctr) * .0052; u_ = C.add(under) + np.arange(4 * U).reshape(4, U)          # the underside
    C.face([(u_[r, c], u_[r, c + 1], u_[r + 1, c + 1], u_[r + 1, c])[::1 if k > 0 else -1] for r in range(3) for c in range(U - 1)], 'dark'); C.crease(rim, .8)
    from mathutils.kdtree import KDTree
    dn = np.vstack([pr[a_] * (1 - t) + pr[(a_ + 1) % len(pr)] * t for a_ in range(len(pr)) for t in np.linspace(0, 1, 9)[:-1]]); kd = KDTree(len(dn)); [kd.insert(x, y) for y, x in enumerate(dn)]; kd.balance()
    def rimmed(v, n, o):
        d = np.array([kd.find(x)[2] for x in v]); w = ss(.0140, .0120, d); return v + n * (.0024 * w * (1 - .35 * np.exp(-((d - .0065) / .0030) ** 2)) + noise(v[:, 0] * 60, v[:, 1] * 60 + v[:, 2] * 50, 8 + k, 7) * .0006 * (1 - w))[:, None]
    o, l = part('Pauldron.' + s, C, 3, rimmed); dk = [m.name for m in o.data.materials].index('dark'); [setattr(p_, 'material_index', dk) for p_ in o.data.polygons[:nt * 64]]; split_at(o, lambda v: .0128 - np.array([kd.find(x)[2] for x in v]), None, 'gold')
    t_ = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); C = Cage()
    def at(f, t):
        p = shape(f, t); d = unit(p - ctr); h = t_.ray_cast(Vector(p + d * .05), Vector(-d), .1); return np.array(h[0]), unit(np.array(h[1]) * .7 + d * .3)
    for f, t in ((50, .30), (90, .27), (130, .30), (68, .74), (112, .74)): p, n = at(f, t); knob(C, p, n, .0135, .0120, 'dark')
    part('Knobs.' + s, C, 2)
    for f in np.linspace(24, 156, 8):
        for t in (.045, .955): p, n = at(f, t); rivet(p, n, .0028, .7)
# ---------------- belt and buckle
N = 28; th = np.arange(N) / N * TAU; C = Cage(); zb = lambda a: .967 - .004 * np.cos(a); rows = []
rad = np.max([[np.linalg.norm(cast(TU, [0, .002, zb(a) + dz], [math.sin(a), -math.cos(a), 0], .3) - [0, .002, zb(a) + dz]) for a in th] for dz in (-.012, 0, .012)], axis=0); rad = np.maximum(rad, (np.roll(rad, 1) + np.roll(rad, -1)) / 2); rad = (np.roll(rad, 1) + 2 * rad + np.roll(rad, -1)) / 4
for dz, o_ in ((-.021, -.006), (-.0225, .0055), (0, .0072), (.0225, .0055), (.021, -.006)): rows.append(np.c_[np.sin(th) * (rad + o_), .002 - np.cos(th) * (rad + o_), zb(th) + dz])
np.savez(P / 'work/belt.npz', th=th, rad=rad); i = C.grid(rows, 'belt'); C.crease(i[1], .7); C.crease(i[3], .7); bo, _ = part('Belt', C, 2, lambda v, n, o: v - n * (.0008 * np.exp(-((np.abs(v[:, 2] - zb(np.arctan2(v[:, 0], -v[:, 1] + .002))) - .0165) / .0014) ** 2))[:, None])
bt = BVHTree.FromObject(bo, bpy.context.evaluated_depsgraph_get()); h = bt.ray_cast(Vector((0, -.5, zb(0))), Vector((0, 1, 0))); p = np.array(h[0]); C = Cage(); a = np.arange(12) / 12 * TAU; f_ = lambda rx, rz, y: np.c_[rx * np.cos(a), np.full(12, p[1] + y), p[2] + rz * np.sin(a)]; rows = [f_(.0270, .0340, .004), f_(.0280, .0350, -.0035), f_(.0235, .0305, -.0060), f_(.0215, .0285, -.0050), f_(.0125, .0170, -.0125)]
i = C.grid(rows, 'gold'); C.cap(i[-1], 'pearl', tip=[0, p[1] - .0150, p[2]]); C.m = [m if r < 36 else 'pearl' for r, m in enumerate(C.m)]; [C.crease(i[r], .7) for r in (1, 2, 3)]; o, l = part('Buckle', C, 2); outward(o, [0, 0, p[2]]); outward(l, [0, 0, p[2]])
# ---------------- quiver on the back, its mouth behind the left shoulder
top, bot = np.array([.150, .146, 1.445]), np.array([-.110, .1, .945]); bot[1] = max(cast(TU, [x_, 0, z_], [0, 1, 0], .3)[1] for x_, z_ in ((-.12, .93), (-.10, .97), (-.07, 1.03), (-.03, 1.10))) + .0415; print('quiver y', bot[1]); ax = unit(top - bot); L = np.linalg.norm(top - bot); t, u, w = frame(ax, [0, 1, 0]); a = np.arange(14) / 14 * TAU; co = lambda x, r, sq=1.: bot + ax * x + np.outer(np.cos(a), u) * r * sq + np.outer(np.sin(a), w) * r
C = Cage(); pr = [(-.020, .020), (-.012, .034), (.012, .0415), (.12, .0425), (.26, .0430), (.40, .0440), (L - .040, .0455), (L - .034, .0490), (L - .006, .0500), (L, .0470), (L - .004, .0410), (L - .050, .0385)]; i = C.grid([co(x, r, .90) for x, r in pr], 'fur', flip=False); C.cap(i[0], 'fur', flip=True); C.cap(i[-1], 'pupil'); [C.crease(i[r], .5) for r in (7, 8, 9)]
for r in range(2, 7): C.v[:] = C.v; g_ = np.random.default_rng(70 + r).uniform(-1, 1, 14); [C.v.__setitem__(int(i[r, c]), C.v[int(i[r, c])] + unit(C.v[int(i[r, c])] - bot - ax * ((C.v[int(i[r, c])] - bot) @ ax)) * .0026 * g_[c]) for c in range(14)]      # hide with the hair on: no clean cylinder
def fur(v, n, o):
    x = (v - bot) @ ax; g = np.arctan2((v - bot) @ w, (v - bot) @ u); d = np.linalg.norm(v - bot - np.outer(x, ax), axis=1); return v + n * (((noise(g * 9 + .8 * np.sin(x * 60), x * 55, 11, 7, 1, 3) * .0024 + noise(g * 22, x * 120, 12, 7, 1, 3) * .0014) * (d > .0350) * (x < L - .002) * (x > -.015) * (((n * (v - bot - np.outer(x, ax))).sum(1)) > 0)))[:, None]
o, l = part('Quiver', C, 4, fur); outward(o, (top + bot) / 2); outward(l, (top + bot) / 2)
C, F_ = Cage(), Cage(); g = np.random.default_rng(4)
SP = [(-.018, -.014, 0), (.006, -.022, .012), (.024, -.004, -.004), (-.026, .012, .006), (-.002, .006, .016), (.018, .020, .004)]
for n_, (du, dw, dl) in enumerate(SP):
    b_ = bot + ax * (L - .046) + u * du * .9 + w * dw * .9; d = unit(ax + (u * du + w * dw) * 3.2 + u * .02); e = b_ + d * (.215 + dl); t, x, y = frame(d, u); r = .0031; a4 = np.arange(4) / 4 * TAU + .4
    i = C.grid([q0 + np.outer(np.cos(a4), x) * r + np.outer(np.sin(a4), y) * r for q0 in (b_, e - d * .010)], 'shaft'); a3 = np.arange(4) / 4 * TAU + .4; j = C.grid([e - d * .013 + np.outer(np.cos(a3), x) * .0036 + np.outer(np.sin(a3), y) * .0036, e + d * .006 + np.outer(np.cos(a3), x) * .0034 + np.outer(np.sin(a3), y) * .0034], 'nock'); C.face([tuple(j[1])], 'nock')
    for m_ in range(3):
        z_ = n_ * .7 + m_ * TAU / 3; dv = x * math.cos(z_) + y * math.sin(z_); base = e - d * .128; pts = [base + dv * .002, base + d * .018 + dv * .0215, base + d * .080 + dv * .0225, base + d * .104 + dv * .0165, base + d * .106 + dv * .002]; sd = np.cross(d, dv) * .0005; q1 = F_.add(np.array(pts) + sd); q2 = F_.add(np.array(pts) - sd); F_.face([tuple(range(q1, q1 + 5)), tuple(range(q2, q2 + 5))[::-1]], 'fletch')
part('Arrows', C, 0); part('Fletching', F_, 0)
# ---------------- strap: over his left shoulder (under the gorget), across the chest to the right hip, up the back along the quiver
def on_tunic(x, z, s, lift): h = TU.ray_cast(Vector((x, s * .5, z)), Vector((0, -s, 0)), .6); return np.array(h[0]) + [0, s * lift, 0]
W = .0165; ln = [(.100, 1.310, -1), (.070, 1.284, -1), (.036, 1.245, -1), (.008, 1.190, -1), (-.022, 1.130, -1), (-.054, 1.070, -1), (-.086, 1.012, -1), (-.112, .985, -1)]; pts = [on_tunic(x, z, s_, .0035) for x, z, s_ in ln]
hip = [cast(TU, [0, .002, z], [-math.sin(b), -math.cos(b), 0], .3) + np.array([-math.sin(b), -math.cos(b), 0]) * .0045 for b, z in ((1.25, .972), (1.65, .964), (2.05, .965))]; sh = [np.array(TU.ray_cast(Vector((x, y, 1.6)), Vector((0, 0, -1)))[0]) + [0, 0, .004] for x, y in ((.134, .010), (.128, -.024))]
path = [bot + ax * (L - .10) - u * .030, *sh, *pts, *hip, bot + ax * .055 - u * .026]; c = spline(path, 21); c2 = spline(path, 84); R_ = []
tt = np.gradient(c, axis=0); 
for m_ in range(len(c)):
    h = TU.find_nearest(Vector(c[m_])); n = np.array(h[1]) if h[0] else np.array([0, 1, 0]); R_.append(unit(n))
R_ = np.array(R_); 
for _ in range(2): R_[1:-1] = unit(R_[:-2] + 2 * R_[1:-1] + R_[2:])
sd = unit(np.cross(unit(tt), R_)); c = np.array([p + n * max(0, .004 - (Vector(p) - TU.find_nearest(Vector(p))[0]).dot(Vector(n))) for p, n in zip(c, R_)]); C = Cage(); rows = [c - sd * W - R_ * .003, c - sd * W + R_ * .0022, c + sd * W + R_ * .0022, c + sd * W - R_ * .003]; i = C.grid(np.array(rows), 'belt', closed=False); C.crease(i[1], .8, False); C.crease(i[2], .8, False)
o, l = part('Strap', C, 2); outward(o, [0, 0, 1.15]); outward(l, [0, 0, 1.15])
o = mesh('Rivets', RIV.v, RIV.f, RIV.m); outward(o)
save('armour')
