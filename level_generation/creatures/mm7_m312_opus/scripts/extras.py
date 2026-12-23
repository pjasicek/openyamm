"""Step 1d: hair, bun, ringlets, pearl earrings, eyes, hands, legs and shoes: fine and LOD0 versions, work/hi_extra.npz and work/lo_extra.npz (skin and hands of LOD0 come from low.py)."""
from parts import *
sm_ = json.loads((P / 'work/skin_map.json').read_text()); FX = lambda px: px * .53e-3; FZ = lambda py: 1.3455 + (767 - py) * .53e-3; PY = lambda px: sm_['PYa'] + sm_['PYb'] * px; PZ = lambda py: sm_['PZa'] + sm_['PZb'] * py
SKM = Mesh.load(P / 'work/skin2.npz'); sv, sf, _ = SKM.p['Skin']; ST = Tree(sv, sf); HC = np.array([0, -.010, 1.500])
# the skull as a radius over directions, the ears smoothed away
NA, NE = 180, 90; az = np.linspace(-math.pi, math.pi, NA, endpoint=False); el = np.linspace(-math.pi / 2 + .01, math.pi / 2 - .01, NE); A_, E_ = np.meshgrid(az, el, indexing='ij'); DR = np.stack([np.sin(A_) * np.cos(E_), -np.cos(A_) * np.cos(E_), np.sin(E_)], -1); RAD_ = np.nan_to_num(ST.ray(np.tile(HC + [1e-4, 2e-4, 0], (NA * NE, 1)), DR.reshape(-1, 3))[0].reshape(NA, NE), nan=.12); q = HC + DR * RAD_[..., None]; ear = (np.abs(q[..., 0]) > .088) & (np.abs(q[..., 1] - .016) < .088) & (q[..., 2] < 1.560) & (q[..., 2] > 1.365)
for _ in range(1): ear |= np.roll(ear, 1, 0) | np.roll(ear, -1, 0)
for _ in range(2500): m = (np.roll(RAD_, 1, 0) + np.roll(RAD_, -1, 0) + np.pad(RAD_, ((0, 0), (1, 0)), 'edge')[:, :-1] + np.pad(RAD_, ((0, 0), (0, 1)), 'edge')[:, 1:]) / 4; RAD_[ear] = m[ear]
from scipy.ndimage import map_coordinates
def look_up(G, d):
    a = np.arctan2(d[..., 0], -d[..., 1]); e = np.arcsin(np.clip(d[..., 2], -1, 1)); return map_coordinates(np.pad(G, ((1, 2), (0, 0)), 'wrap'), [(a + math.pi) / (2 * math.pi) * NA + 1, (e + math.pi / 2 - .01) / (math.pi - .02) * (NE - 1)], order=1, mode='nearest')
def hairform():
    """outer form of the hair over directions: skull plus thickness, its hollows closed (above and behind the ears), softened"""
    from scipy.ndimage import grey_closing, gaussian_filter
    z = HC[2] + RAD_ * DR[..., 2]; side = np.abs(DR[..., 0]) ** 2; back = ss(0, .8, DR[..., 1]); front = ss(0, .8, -DR[..., 1]); G = RAD_ + .004 + .019 * side * ss(1.36, 1.56, z) + .009 * back + .012 * front
    T_ = np.vstack([G[-60:], G, G[:60]]); C = grey_closing(T_, size=(46, 26)); C = gaussian_filter(np.maximum(C, T_), (5, 4), mode='nearest'); return np.maximum(C, gaussian_filter(T_, (3, 2)))[60:-60]
def skull(d):
    a = np.arctan2(d[..., 0], -d[..., 1]); e = np.arcsin(np.clip(d[..., 2], -1, 1)); return map_coordinates(np.pad(RAD_, ((1, 2), (0, 0)), 'wrap'), [(a + math.pi) / (2 * math.pi) * NA + 1, (e + math.pi / 2 - .01) / (math.pi - .02) * (NE - 1)], order=1, mode='nearest')
HF_ = hairform()
BC, BN = np.array([0, .050, 1.645]), un(np.array([0, .59, .81])); BR, BT = .104, .066
LOOP = [(0, 292, 'f'), (62, 284, 'f'), (122, 304, 'f'), (165, 348, 'f'), (190, 410, 'f'), (202, 480, 'f'), (585, 560, .114), (545, 518, .116), (480, 500, .116), (405, 545, .112), (386, 600, .112), (376, 684, .110), (362, 738, .098), (346, 764, .072), (334, 774, .036), (331, 776, 0)]
def loop():
    p = []
    for a, b, k in LOOP:
        if k == 'f': x, z = FX(a), FZ(b); y = -.6 + ST.ray([[x + 2e-4, -.6, z]], [0, 1, 0])[0][0]; p.append([x, y, z])
        else: p.append([k, PY(a), PZ(b)])
    p = np.array(p); return np.vstack([p, p[-2:0:-1] * [-1, 1, 1]])
LP = loop(); _c = np.vstack([LP, LP[:1]]); LS = spline(_c, 30 * 24 + 1)[:-1]
def hair(n):
    hi = n > 1; D0 = un(LS - HC); bd = un(BC + BN * -.03 - HC)
    def S(u, v):
        i = (u % 1.) * len(D0); j = i.astype(int) % len(D0); t = (i - np.floor(i))[..., None]; a = un(D0[j] * (1 - t) + D0[(j + 1) % len(D0)] * t); w = np.arccos(np.clip((a * bd).sum(-1), -1, 1))[..., None]; vv = v[..., None]; d = un((np.sin((1 - vv) * w) * a + np.sin(vv * w) * bd) / np.sin(w)); r0 = skull(d); r1 = look_up(HF_, d); wd = .20 + .42 * ss(.50, .80, np.abs(a[..., 0])) * ss(.35, .05, a[..., 2]); k = np.clip((v + .02) / (wd + .02), 0, 1); k = np.sin(k * math.pi / 2) ** 1.15; r = (r0 - .004) * (1 - k) + (r1 + .003) * k
        if hi: g = u * 2 * math.pi; f = ss(0, .05, v); r = r + f * (.0030 * noise(g * 9, v * 2.0, seed=61) + .0018 * noise(g * 26, v * 3, seed=62) + .0011 * noise(g * 80, v * 4, seed=63))
        else: r = r + .0010
        return HC + d * r[..., None]
    us = np.linspace(0, 1, 31); v, f = patch(S, us, [0, .07, .17, .34, .54, .74, .92], n, close=True); return v, face_out(v, f, HC)
e2_ = np.cross(BN, [1., 0, 0])
def bun(n):
    hi = n > 1
    def S(u, v):
        ph = v * math.pi * .86 + .0; rho = np.sin(ph) ** .85; h = np.cos(ph); dip = .30 * np.exp(-(v / .10) ** 2); r = BR * rho
        g = (.0032 * noise(np.cos(u) * 9 + v * 2, np.sin(u) * 9, v * 5, seed=71) + .0016 * np.sin(38 * u + 7 * v + 2 * noise(u * 3, v * 4, seed=72)) + .0008 * np.sin(95 * u + 9 * v)) * ss(0, .12, v) if hi else 0 * u
        return BC + (np.cos(u) * (r + g))[..., None] * np.array([1., 0, 0]) + (np.sin(u) * (r + g) * .98)[..., None] * e2_ + (BT * (h - dip) + g * .5)[..., None] * BN
    v, f = patch(S, np.linspace(0, 2 * math.pi, 15), [0, .12, .26, .42, .58, .76, 1.0], n, close=True); return v, face_out(v, f, BC)
def ringlet(p, turns, rad, thick, n, s, ph=0.):
    m = int(turns * (26 if n > 1 else 4)) + 1; t = np.linspace(0, 1, m); c = spline(p, m); a = ph + t * turns * 2 * math.pi * s; k = ss(0, .10, t) * (1 - .25 * t); tt, nn, bb = frames(c, (0, 1, 0)); q = c + (nn * np.cos(a)[:, None] + bb * np.sin(a)[:, None]) * (rad * k)[:, None]; w = thick * (1 - .35 * t) * (.55 + .45 * ss(0, .12, t)) * np.where(t > .97, .5, 1.); v, f = tube(q, w, 10 if n > 1 else 4, up=(0, 1, .2), sq=1.45)
    if n > 1: v = v + .0009 * np.sin(v[:, 2:] * 900 + v[:, :1] * 700)
    return v, f
RL = [([[FX(176), PY(615), FZ(436)], [FX(236), PY(645), FZ(520)], [FX(258), PY(632), FZ(640)], [FX(256), PY(628), FZ(760)], [FX(246), PY(630), FZ(806)]], 6.5, .0100, .0088), ([[.088, PY(330), PZ(690)], [.097, PY(300), PZ(760)], [.099, PY(292), PZ(830)], [.097, PY(296), PZ(896)]], 3.75, .0105, .0092)]
def rls(i, s):
    """the curls are no mirror pairs: on her left side both are shorter and looser"""
    p, t, r, w = RL[i]; p = np.array(p) * [s, 1, 1]
    if s < 0: return p, t, r, w, 0.
    k, dt, kr = ((.88, -1.25, 1.10), (.86, -.75, 1.08))[i]; q = p.copy(); q[1:] = p[0] + (p[1:] - p[0]) * [1, 1, k]; q[-1, 0] += .004; return q, t + dt, r * kr, w * 1.03, 1.1
def curl(n):
    """the loose strand on her forehead: a flat ribbon lying on the skin, thin at both ends"""
    m = 8 if n == 1 else 60; c = spline(np.array([[FX(2), 0, FZ(272)], [FX(17), 0, FZ(292)], [FX(38), 0, FZ(310)], [FX(47), 0, FZ(334)], [FX(38), 0, FZ(355)], [FX(27), 0, FZ(362)]]), m); d_, _, q, _, nn = ST.near(np.c_[c[:, 0], -.6 + ST.ray(np.c_[c[:, 0], np.full(m, -.6), c[:, 2]], [0, 1, 0])[0], c[:, 2]]); t = np.linspace(0, 1, m); tt = un(np.gradient(q, axis=0)); bb = un(np.cross(tt, nn)); w = .0056 * np.sqrt(np.clip(1 - t, 0, 1)) * (.7 + .3 * ss(0, .3, t)) + .0003; k = 3 if n == 1 else 13; u = np.linspace(-1, 1, k)
    r = q[None] + bb[None] * (u[:, None] * w)[..., None] + nn[None] * (-.0005 + .0029 * np.sqrt(np.clip(1 - u[:, None] ** 2, 0, 1)) * np.minimum(w / .004, 1) + (.0004 * np.sin(u[:, None] * 14) * (np.abs(u[:, None]) < .9) if n > 1 else 0))[..., None]; v, f = grid(r, close_u=False); return v, face_out(v, f, np.array([0, 0, 1.5]))
def ringlets(n):
    o = []
    for s in (1, -1):
        for i in (0, 1): p, t, r, w, ph = rls(i, s); o.append(ringlet(p, t, r, w, n, s, ph))
    o.append(curl(n)); return weld(o, 1e-9)
def ball(c, r, a, b): th = np.linspace(.0, math.pi, b + 1)[1:-1]; ph = np.linspace(0, 2 * math.pi, a, endpoint=False); v, f = grid(c + r * np.array([[[math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t)] for p in ph] for t in th]), cap0=True, cap1=True); return v, outward(v, f)
def mouth(n):
    """a dark strip behind the lips closes the mouth"""
    x = np.linspace(-1, 1, 7 if n == 1 else 60) * FX(84); z = FZ(639) + .0035 * (np.abs(x) / FX(84)) ** 2; y = np.array([-.6 + ST.ray([[a + 2e-4, -.6, b - .006]], [0, 1, 0])[0][0] for a, b in zip(x, z)]) + .010; v, f = grid(np.array([np.c_[x, y + .004, z + .012], np.c_[x, y, z - .010]]), close_u=False); return v, face_out(v, f, np.array([0, .3, FZ(639)]))
def earrings(n):
    o = []; g = []
    for s in (1, -1): c = np.array([s * .1455, PY(528), FZ(697) + .007]); o.append(ball(c, .0138, *((8, 5) if n == 1 else (32, 20)))); g.append(ball(c + [-s * .001, 0, .0205], .0062, *((5, 3) if n == 1 else (20, 12))))
    return weld(o, 1e-9), weld(g, 1e-9)
def eyes(n):
    o = []
    for q in 'LR':
        v = SKM.p['Eye.' + q][0]; c = (v.max(0) + v.min(0)) / 2; r = (v.max(0) - v.min(0))[0] / 2; th = np.linspace(0, 1.25, 5 if n == 1 else 24)[1:]; ph = np.linspace(0, 2 * math.pi, 10 if n == 1 else 48, endpoint=False); w = np.array([[[math.sin(t) * math.cos(p), -math.cos(t), math.sin(t) * math.sin(p)] for p in ph] for t in th]) * r; w = np.concatenate([np.tile(np.array([[[0, -r, 0]]]), (1, len(ph), 1)), w]); vv, f = grid(c + w); f = [list(dict.fromkeys(x)) for x in f]; a, b = weld([(vv, f)], 1e-7); o.append((a, face_out(a, b, c)))
    return weld(o, 1e-9)
ANK = np.array([.122, .012, .10]); KNEE = np.array([.118, -.012, .375])
def leg(s, n):
    a = 32 if n > 1 else 9; t = np.linspace(0, 1, 20 if n > 1 else 4); c = np.array([ANK + [0, .006, -.03], ANK + (KNEE - ANK) * .5 + [0, .008, 0], KNEE, KNEE + [0, .012, .09]]); c = spline(c, len(t)); v, f = tube(c, np.interp(t, [0, .35, .65, 1], [.043, .062, .060, .070]), a, up=(0, -1, 0)); return v * [s, 1, 1], outward(v * [s, 1, 1], f)
SHOE = tab([(-.212, .012, .030), (-.204, .032, .043), (-.180, .051, .055), (-.130, .061, .064), (-.070, .060, .080), (-.015, .054, .101), (.035, .050, .108), (.070, .043, .100), (.086, .026, .080), (.091, .010, .065)])
def shoe(s, n):
    hi = n > 1; ys = [-.212, -.200, -.172, -.120, -.060, -.005, .045, .076, .091]; A = 11
    def S(u, y):
        q = SHOE(y); w, h = q[..., 0], q[..., 1]; cu, su = np.cos(u), np.sin(u); x = w * np.sign(cu) * np.abs(cu) ** .8; z = np.where(su > 0, .022 + (h - .022) * np.abs(su) ** .85, .022 - .022 * np.abs(su) ** .35)
        if hi: x = x * (1 + .055 * ss(.024, .020, z) ) ; z = z - .0022 * np.exp(-((z - .023) / .0022) ** 2) + .0016 * np.sin(y * 260 + x * 40) * ss(.05, .08, z) * ss(-.13, -.08, y) * ss(-.0, -.04, y); x = x + np.sign(x) * .002 * np.exp(-((z - .025) / .004) ** 2) * -1
        a = math.radians(9); return np.stack([ANK[0] + x * math.cos(a) - y * math.sin(a) * .9, ANK[1] + y + .0 + x * math.sin(a) * .5, z], -1)
    v, f = patch(S, np.linspace(0, 2 * math.pi, A), ys, n, close=True); m = (A - 1) * n; k = len(sub(ys, n))
    for e in (0, k - 1): c = len(v); v = np.vstack([v, v[[i * k + e for i in range(m)]].mean(0)]); f = f + [[i * k + e, ((i + 1) % m) * k + e, c][::1 if e else -1] for i in range(m)]
    v = v * [s, 1, 1]; return v, outward(v, f)
# ---------- hands: the MakeHuman hand in the dwarf's size, turned to hang from her cuff
HB_ = np.load(P / 'work/body_rest.npz'); HS = 1.26
def hand_src():
    d = HB_; bn = [str(x) for x in d['names']]; co = d['co'].astype(float); J_ = {b: d['head'][i].astype(float) for i, b in enumerate(bn)}; T_ = {b: d['tail'][i].astype(float) for i, b in enumerate(bn)}; h = [i for i, b in enumerate(bn) if b.endswith('.L') and any(k in b for k in ('wrist', 'finger', 'metacarpal'))]; w = d['W'][:, h].sum(1); far = d['W'][:, [i for i, b in enumerate(bn) if b == 'lowerarm02.L']].sum(1); o = J_['wrist.L']; ax = un(o - J_['lowerarm01.L']); body = np.zeros(len(co), bool); body[d['g_body']] = 1; f = [list(dict.fromkeys(q)) for q in d['faces'] if body[q].all()]; f = [q for q in f if (w[q] + far[q]).min() > .5 and ((co[q] - o) @ ax).min() > -.040]; v, f, W = compact(co, f, d['W']); return v, f, W, bn, J_, T_, o
HV, HF, HW, BNM, J_, T_, HO = hand_src()
d0 = un(J_['finger3-1.L'] - HO); a0 = J_['finger2-1.L'] - J_['finger5-1.L']; a0 = un(a0 - d0 * (a0 @ d0)); F0 = np.c_[d0, a0, np.cross(d0, a0)]
d1 = un(np.array([.26, -.16, -.95])); a1 = np.array([-.30, -.95, 0]); a1 = un(a1 - d1 * (a1 @ d1)); F1 = np.c_[d1, a1, np.cross(d1, a1)]; HP = WR_ + un(WR_ - EL) * .012
def to_hand(p): q = (np.asarray(p) - HO) @ F0; return HP + (q * [HS, HS * 1.13, HS * 1.16]) @ F1.T
def hand(s, n):
    v = to_hand(HV); f = HF; at = HW
    if n > 1: v, f = cc(v, f, 2)
    v = v * [s, 1, 1]; return v, face_out(v, f, v.mean(0)) if s > 0 else rev(face_out(v * [-1, 1, 1], f, (v * [-1, 1, 1]).mean(0)))
if __name__ == '__main__':
    for tag, n in (('lo', 1), ('hi', 6)):
        M = Mesh(); add = lambda name, vf, c: M.add(name, vf[0], vf[1], COL[c]); add('Hair', hair(n), 'hair'); add('Bun', bun(n), 'hair'); add('Ringlets', ringlets(n), 'hair'); a, b = earrings(n); add('Pearls', a, 'pearl'); add('Gold', b, 'brass'); add('Eyes', eyes(n), 'pearl'); add('Mouth', mouth(n), 'cord')
        for s, S_ in ((1, 'L'), (-1, 'R')): add('Leg.' + S_, leg(s, n), 'leg'); add('Shoe.' + S_, shoe(s, n), 'shoe'); add('Hand.' + S_, hand(s, n), 'skin')
        M.save(P / f'work/{tag}_extra.npz'); print(tag, {k: len(tri(x[1])) for k, x in M.p.items()}, sum(len(tri(x[1])) for x in M.p.values()), 'top', max(x[0][:, 2].max() for x in M.p.values()).round(4))
