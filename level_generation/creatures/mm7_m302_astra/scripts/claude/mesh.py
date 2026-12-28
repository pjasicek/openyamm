"""Game mesh of the Claude round. Takes over the good parts of the Codex mesh (work/shape.npz: face, nose, ears, eyes, cap, vest, shirt, belt, boots, legs, laces) and makes anew: beard, moustache, mouth, sideburns, nape, brows, fleece, studs, bracers, hands; corrects limb thickness.
Writes work/claude/shape.npz: v (mm), f, n, tags, mats, bones, w (dicts), flow (hair and wool direction per vertex for the bake mesh)."""
from motion import *
import short
rng = np.random.default_rng(302); a0 = np.load(P / 'work/shape.npz', allow_pickle=True); OV, OF, OT, OM = a0['v'].astype(float), a0['f'], a0['tags'].astype(str), a0['mats'].astype(str); OW = list(a0['w']); bones = {k: (q, [float(c) for c in x]) for k, (q, x) in a0['bones'].item().items()}
V, F, TG, MT, WT, FL = [], [], [], [], [], []; pc = PchipInterpolator; cos, sin, pi = np.cos, np.sin, np.pi
MAT = dict(beard='hair', lock='hair', tache='hair', brow='hair', nape='hair', burn='hair', lip='skin', mouth='dark', edge='fleece', armhole='fleece', cuff='fleece', stud='stud', rivets='stud', brace='leather', palm='skin', pupil='dark', iris='iris', eye='white')
def base(t): return t[1:] if t[0] in 'RL' and t[1:2].islower() else t
def add(tag, v, f, w, flow=None, out=None):
    """w: dict or function of the positions giving a list of dicts. out: point or per-vertex directions the faces must look along"""
    v = np.asarray(v, float); f = np.asarray(f, int)
    if out is not None:
        t = v[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); d = (out[f].mean(1) if np.ndim(out) == 2 else t.mean(1) - out); s = (n * d).sum()
        if s < 0: f = f[:, ::-1]
    assert f.max() < len(v), tag
    F.append(f + sum(map(len, V))); V.append(v); TG.append(np.repeat(tag, len(v)).astype('<U16')); MT.append(np.repeat(MAT.get(base(tag)) or MAT['palm'], len(v)).astype('<U16')); WT.append([w] * len(v) if isinstance(w, dict) else w(v)); FL.append(np.zeros((len(v), 4)) if flow is None else flow)
def grid(rows, n, closed=True, cap0=False, cap1=False, tip=False):
    """triangles of a loft of `rows` rings with n points; diagonals alternate"""
    f = []
    for i in range(rows - 1):
        for j in range(n if closed else n - 1):
            a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j; f += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
    if cap0: f += [(0, j + 1, j) for j in range(1, n - 1)]
    if cap1: k = (rows - 1) * n; f += [(k, k + j, k + j + 1) for j in range(1, n - 1)]
    if tip: k = rows * n - n; f += [(k + j, k + (j + 1) % n, rows * n) for j in range(n if closed else n - 1)]
    return f
mix = lambda a, b, t: {a: 1 - float(np.clip(t, 0, 1)), b: float(np.clip(t, 0, 1))}
def tidy(d):
    q = {}
    for k, x in d.items():
        if x > .004: q[k] = q.get(k, 0) + float(x)
    q = dict(sorted(q.items(), key=lambda t: -t[1])[:4]); s = sum(q.values()); return {k: x / s for k, x in q.items()}
h, chest, spine, pel = 'B_Head', 'B_Spine2', 'B_Spine', 'B_Pelvis'
def trunkw(y): return mix(pel, spine, (y - 657) / 105) if y < 780 else mix(spine, chest, (y - 780) / 132)
# ---------------------------------------------------------------- what stays
DROP = ('beard', 'burn', 'brow', 'nape', 'edge', 'armhole', 'cuff', 'stud', 'rivets', 'brace', 'palm', 'digit0', 'digit1', 'digit2', 'digit3', 'digit4', 'pupil', 'iris', 'eye', 'cap')
def keep(tag):
    m = OT == tag; i = np.flatnonzero(m); f = OF[m[OF[:, 0]]]; return OV[m].copy(), np.searchsorted(i, f), [OW[k] for k in i]
def limb(v, s):
    """thicker thigh, knee and boot shaft: round the leg's own axis, less on the outside of the hip, nothing at the foot"""
    y = v[:, 1]; k = pc([0, 70, 100, 150, 210, 260, 330, 400, 470, 540, 580, 640], [1, 1, 1.11, 1.17, 1.15, 1.02, .90, .93, 1.03, 1.03, 1, 1])(y); q = v.copy(); x = v[:, 0] * s - 83; xo = x * k; xo = np.where((xo > 0) & (y > 380), x + (xo - x) * np.interp(y, [380, 480], [.9, .35]), xo); z0 = np.where(y < 90, v[:, 2], np.where(y < 230, -3, 2)); q[:, 0] = s * (83 + xo); q[:, 2] = np.where(y < 90, v[:, 2], z0 + (v[:, 2] - z0) * (1 + (k - 1) * .85)); return q
def ankle(v, s):
    """the shaft narrows from the lower calf to the ankle and widens again into the foot (native 0, 180: 44 px of 600, -90: 52)"""
    y = v[:, 1]; kx = pc([0, 48, 68, 90, 116, 148, 180, 204, 700], [1, 1, .90, .78, .775, .83, .93, 1, 1])(y); kz = pc([0, 48, 68, 90, 116, 148, 180, 204, 700], [1, 1, .96, .86, .83, .87, .95, 1, 1])(y); q = v.copy(); q[:, 0] = s * 83 + (v[:, 0] - s * 83) * kx; q[:, 2] = -4 + (v[:, 2] + 4) * kz; return q
def hipw(v, w0=None):
    """one trouser seat: legs, laces and seat share the same hip bend, spread from the thigh to under the belt; the middle of the seat rides half on each thigh"""
    out = []
    for i, (x, y, z) in enumerate(v):
        a = float(pc([400, 450, 485, 520, 550, 574, 592, 700], [0, 0, .10, .36, .72, .95, 1, 1])(y + 42 * float(ss(10, 85, z)))); u = float(ss(-46, 46, x))
        if w0 is not None and y < 415: out.append(w0[i]); continue
        out.append(tidy({pel: a, 'B_L_Thigh': (1 - a) * u, 'B_R_Thigh': (1 - a) * (1 - u)}))
    return out
HOLE = {}
VX = np.array([122, 122, 117, 117, 115, 119, 121, 121, 122, 126, 129, 131, 130, 126, 124, 121, 121, 119.]) + 2        # the vest's own half width beside each of the 18 points
for s, S in ((-1, 'R'), (1, 'L')):                             # centre line of the fleece round each armhole: 18 points, the fleece itself stands 6 mm further out
    c = OV[OT == S + 'armhole'].reshape(-1, 7, 3).mean(1); kk = np.linspace(0, len(c), 18, endpoint=False); HOLE[s] = np.stack([np.interp(kk, np.arange(len(c) + 1), np.r_[c[:, i], c[0, i]]) for i in range(3)], 1) + [6 * s, 0, 0]; HOLE[s] += np.outer(ss(945, 1000, HOLE[s][:, 1]), [7 * s, 15, 0]); t = 1 - ss(850, 965, HOLE[s][:, 1]); HOLE[s][:, 0] = s * (abs(HOLE[s][:, 0]) * (1 - t) + VX * t)        # below the shoulder the fleece lies on the vest
    y_ = HOLE[s][:, 1].copy(); z_ = HOLE[s][:, 2] - 23; HOLE[s][:, 0] = s * np.interp(y_, [823, 850, 900, 950, 985, 1013], [153, 150, 147, 150, 160, 171]); HOLE[s][:, 1] -= 9 * ss(980, 1020, y_); HOLE[s][:, 2] = 23 + z_ * np.where(z_ < 0, 1.14, 1.05)      # native 0 and 180: wool to wool 26 % of the height at the chest, 31 % over the shoulders (yoke_width.py)
RO = lambda y: np.interp(y, [823, 850, 900, 950, 985, 1010], [21, 20, 21, 23, 30, 40]); RB = lambda y: np.interp(y, [823, 850, 900, 950, 985, 1010], [18, 19, 20, 22, 24, 24])
def hole(v, s):
    """how far a point lies out in the armhole (0 centre, 1 fleece line) and the fleece line's x there"""
    c = HOLE[s]; m = c.mean(0); a = np.arctan2(c[:, 1] - m[1], c[:, 2] - m[2]); o = np.argsort(a); r = np.hypot(c[:, 1] - m[1], c[:, 2] - m[2]); b = np.arctan2(v[:, 1] - m[1], v[:, 2] - m[2]); return np.hypot(v[:, 1] - m[1], v[:, 2] - m[2]) / np.interp(b, a[o], r[o], period=2 * pi), np.interp(b, a[o], abs(c[o, 0]), period=2 * pi)
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
HIDDEN = json.loads((D / 'hidden.json').read_text())            # faces (and their neighbours) no look of any clip ever showed: under cap, beard, vest and belt
def carry_w(v0, w0, v, k=4):
    d, i = cKDTree(v0).query(v, k); out = []
    for a, b in zip(1 / (d + 2) ** 2, i):
        q = {}
        for x, j in zip(a / a.sum(), b):
            for n, y in w0[j].items(): q[n] = q.get(n, 0) + x * y
        out.append(tidy(q))
    return out
def new_vest(v0, f0, w0):
    """one outer surface instead of the old double shell: the front as it was, the back one even curve from the hem to the collar (native -90), no ledge, no groove down the spine"""
    Y_ = np.array([704, 736, 771, 806, 842, 880, 920, 957, 988, 1012, 1036.]); n = 25; T = v0[f0]; e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; P_ = np.zeros((len(Y_), n, 3))
    DB = pc([700, 736, 771, 806, 842, 880, 915, 957, 988, 1010, 1032], [118, 113, 108, 110, 117, 126, 131, 127, 117, 105, 78])(Y_); WX = pc([700, 736, 771, 806, 842, 900, 957, 988, 1010, 1032], [148, 142, 138, 142, 147, 148, 147, 146, 141, 95])(Y_)
    for i, y in enumerate(Y_):
        o = np.array([0, min(y, 1012), 15.]); 
        def ray(p):
            d = np.array([sin(p), 0, cos(p)]); h = np.cross(d, e2); a = (e1 * h).sum(1); q = np.abs(a) > 1e-6; g = np.where(q, 1 / np.where(q, a, 1), 0); k = o - T[:, 0]; u = g * (k * h).sum(1); c = np.cross(k, e1); w = g * (c @ d); t = g * (e2 * c).sum(1); m = q & (u > -.01) & (w > -.01) & (u + w < 1.01) & (t > 20); return t[m].max() if m.any() else np.nan
        a = np.linspace(0, 1, n); p0 = .17; ph = p0 + (2 * pi - 2 * p0) * a; x = np.array([ray(p) for p in ph]); bad = np.isnan(x); x[bad] = np.interp(ph[bad], ph[~bad], x[~bad]) if (~bad).any() else 60; x = np.where(ph < pi, x, x); x = (x + x[::-1]) / 2; X_ = x * sin(ph); Z_ = 15 + x * cos(ph)
        c = cos(ph); X2 = WX[i] * np.sign(sin(ph)) * np.abs(sin(ph)) ** (2 / 2.5); Z2 = np.where(c < 0, -(DB[i]) * np.abs(c) ** (2 / 2.5), 0); k = ss(.25, -.12, c); lim = WX[i] + 0 * ph; X_ = np.clip(X_, -lim, lim); P_[i] = np.c_[X_ * (1 - k) + X2 * k, 0 * ph + y, Z_ * (1 - k) + Z2 * k]
        if y > 1020: P_[i, :, 2] = np.where(c > 0, np.minimum(P_[i, :, 2], 15 + 52 * c), P_[i, :, 2])
    q = P_.copy(); q[1:-1] = P_[1:-1] * .6 + (P_[:-2] + P_[2:]) * .2; q[:, 1:-1] = q[:, 1:-1] * .7 + (q[:, :-2] + q[:, 2:]) * .15; q[..., 1] = P_[..., 1]; v = q.reshape(-1, 3); f = np.array(grid(len(Y_), n, False)); v[:, 1] -= 14 * np.clip(-v[:, 2] / 25, 0, 1) * exp_(-(v[:, 0] / 60) ** 4) * (v[:, 1] > 1000)
    c = v[f]; m = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); f = f[:, ::-1] if (m * (c.mean(1) - [0, 850, 15]) * [1, 0, 1]).sum() < 0 else f; return v, f, carry_w(v0, w0, v)
exp_ = np.exp
def new_boot(v0, w0, s):
    """foot as it was; the shaft one even tube from the ankle into the wool cuff, straight behind, a soft curve over the instep"""
    foot = v0[np.argsort(v0[:, 1], kind='stable')]; F0 = [v0[np.abs(v0[:, 1] - y) < 1.2] for y in (16, 29, 51, 68)]; an = np.arange(12) * 2 * pi / 12; rows = []
    for q in F0: assert len(q) == 12, len(q); rows.append(q[np.argsort(np.arctan2((q[:, 0] - 83 * s) / 65, (q[:, 2] - 50) / 125) % (2 * pi))])
    q = v0[:, 1] > 122; y = v0[q, 1] / 100; dx, dz = v0[q, 0] - s * 83, v0[q, 2] + 3; a = np.arctan2(dx, dz); B = lambda a, y: np.stack([p * b for p in (1 + 0 * y, y) for b in (1 + 0 * y, cos(a), sin(a))], -1); co = np.linalg.lstsq(B(a, y), np.hypot(dx, dz), rcond=None)[0]; R0 = rows[0]
    t = lambda q: np.arctan2((q[:, 0] - 83 * s) / 65, (q[:, 2] - 50) / 125); ka = np.arctan2(65 * sin(t(R0)), 62 * cos(t(R0)))
    for y in (150, 188, 226): r_ = B(ka, 0 * ka + y / 100) @ co; rows.append(np.c_[s * 83 + r_ * sin(ka), 0 * ka + y, -3 + r_ * cos(ka)])
    A = np.array(rows); y0 = np.array([16, 29, 51, 68, 150, 188, 226.]); Yn = np.array([16, 29, 50, 68, 90, 116, 148, 186, 226.]); out = np.stack([np.stack([pc(y0, A[:, j, c])(Yn) for c in (0, 2)], -1) for j in range(12)], 1); v = np.dstack([out[..., 0], np.repeat(Yn[:, None], 12, 1), out[..., 1]]); m = np.isin(Yn, (90, 116))[:, None]
    v[4, :, 2] = np.where(v[4, :, 2] < 0, v[4, :, 2], v[4, :, 2]); back = np.clip(-(v[..., 2] + 10) / 40, 0, 1); v[..., 2] = np.where(back > 0, v[..., 2] * (1 - back) + back * np.minimum(v[..., 2], v[..., 2]), v[..., 2]); v = v.reshape(-1, 3); f = np.array(grid(len(Yn), 12)); T = v[f]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); f = f[:, ::-1] if (n * (T.mean(1) - [s * 83, 100, 0]) * [1, 0, 1]).sum() < 0 else f
    return v, f, carry_w(v0, w0, v, 3)
for tag in dict.fromkeys(OT):
    if base(tag) in DROP: continue
    v, f, w = keep(tag); s = -1 if tag[0] == 'R' else 1
    if base(tag) == 'boot':                                    # the shaft is smooth and nearly straight: radius per height and angle from a low-order fit, folds are left to two soft creases of the bake mesh
        v, f, w = new_boot(v, w, s)
    if base(tag) in ('leg', 'laces', 'boot'): v = limb(v, s)
    if base(tag) == 'boot': v = ankle(v, s)
    if base(tag) in ('leg', 'laces', 'seat'): w = hipw(v, None if tag == 'seat' else w)
    if tag == 'vest': v, f, w = new_vest(v, f, w)
    if tag == 'buckle': v[:, 2] += 5
    if base(tag) == 'sole':                                    # the heel block follows the round heel of the boot instead of standing out behind it as a square plank
        L_ = v * [s, 1, 1]; q = (L_[:, 1] < 15) & (L_[:, 2] < 16) & ~((L_[:, 1] > 11) & ((np.abs(L_[:, 0] - 83) > 52) | (L_[:, 2] > 15.5))); r_ = np.array([(83, 14), (45, 12), (34, -8), (43, -36), (60, -57), (83, -67)]); r_ = np.vstack([r_, [(166 - x, z) for x, z in r_[4:0:-1]]]); o = np.array([(83, 15), (47, 10), (35, -6), (35, -51), (47, -68), (83, -73), (118, -68), (130, -51), (130, -6), (118, 10)])
        d = np.hypot(L_[:, 0, None] - o[:, 0], L_[:, 2, None] - o[:, 1]); h_ = d.min(1) < 2.2; L_[h_, 0], L_[h_, 2] = r_[d.argmin(1)[h_]].T; k = (L_[:, 1] > 15) & (L_[:, 2] < -20); L_[k, 2] += 3.5; v = L_ * [s, 1, 1]; print(tag, 'heel corners moved', int(h_.sum()))
    if base(tag) == 'sleeve':                                  # the sleeve goes into the bracer and hangs over its rim
        r = v.reshape(-1, 11, 3); hy = [612, 630, 647] + [None] * 12; rx_ = [30, 32, 35, 40, 42.5, 43.5, 45, 44.5, 43, 47.5, 55, 58, 55, 42, 16]; rz_ = [31, 33, 36, 42, 46, 45, 44, 43, 44, 53, 68, 79, 76, 54, 20]          # radii from the native bitmap (upper arm 57 % and 64 % of the height)
        for i in range(15):
            c = r[i].mean(0); q = r[i] - c; a = np.arctan2(q[:, 0], q[:, 2]); rr = np.hypot(q[:, 0], q[:, 2]); fold = np.clip(rr / rr.mean() - 1, -.10, .10) * .6 * (i > 2); R = (1 + fold) * rx_[i] * rz_[i] / np.hypot(rz_[i] * sin(a), rx_[i] * cos(a)); r[i, :, 0] = s * 192 + R * sin(a); r[i, :, 2] = (23 if i < 3 else c[2]) + R * cos(a)
            if hy[i]: r[i, :, 1] = hy[i]
        r[3, :, 1] += 7; v = r.reshape(-1, 3)
    if tag == 'hook':                                           # smooth felt, no turned-up rim: the step above the edge is levelled
        k = v[:272].reshape(17, 16, 3).copy(); k[3] = (k[2] + k[5]) / 2; k = np.delete(k, 4, 0); u = np.array([0, 1, 2, 3, 4, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 10, 11, 12, 13, 14, 15]); m_ = 20      # rounder outline: 20 columns for 16, more rings over the crown and the bend
        c_ = CubicSpline(np.arange(17), np.concatenate([k, k[:, :1]], 1), axis=1, bc_type='periodic')(np.arange(m_) * 16 / m_); c_ = CubicSpline(np.arange(16), c_, axis=0)(u); v = c_.reshape(-1, 3); f = np.array(grid(len(u), m_, True, True, True)); T = v[f]; n_ = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); g_ = c_.mean(1)[(f[:, 0] // m_)]
        f = f[:, ::-1] if (n_ * (T.mean(1) - g_)).sum() < 0 else f; w = carry_w(OV[OT == 'hook'], w, v, 3)
    if tag == 'nose':                                           # native -90 and 0: a short, broad bulb set off below the brow, not a wedge from the brow to the tip
        L_ = v.copy(); ax = abs(L_[:, 0]); wing = np.zeros(len(v), bool); wing[112:] = True; o_ = [1179, 1163, 1147, 1131, 1116, 1105, 1097, 1092]; new = dict(zip(o_, zip([1167, 1153, 1141, 1130, 1119, 1107, 1097, 1090], [6, 7.5, 10.5, 18, 25, 27, 21.5, 11], [134, 134, 134, 134, 139, 148, 160, 178], [149, 156, 163, 184, 206, 212, 208, 198])))
        for y0 in o_:
            q = ~wing & (abs(v[:, 1] - y0) < 1.5); assert q.sum() == 14, (y0, q.sum()); Y1, wd_, zb, zf = new[y0]; zc = (v[q, 2].max() + v[q, 2].min()) / 2; zr = np.ptp(v[q, 2]) / 2; L_[q, 0] = v[q, 0] / ax[q].max() * wd_; L_[q, 1] = Y1; L_[q, 2] = (zb + zf) / 2 + (v[q, 2] - zc) / zr * (zf - zb) / 2
        sg = np.sign(v[wing, 0]); L_[wing] = np.c_[sg * (25 + (ax[wing] - 20) * .95), 1105.5 + (v[wing, 1] - 1107) * .95, 176 + (v[wing, 2] - 170) * 1.0]; v = L_
    if tag == 'nares': v = np.c_[np.sign(v[:, 0]) * (13.5 + (abs(v[:, 0]) - 19) * .9), 1095.5 + (v[:, 1] - 1100) * .8, 188 + (v[:, 2] - 183) * .9]
    if tag == 'lid':                                            # thin skin edge, the outside runs into the face instead of ending in a groove round a cord
        for e_ in (0, 70): k = v[e_:e_ + 70].reshape(5, 14, 3); r2 = k[3] + .42 * (k[2] - k[3]) - [0, 0, .6]; r1 = r2 + .62 * (k[1] - r2); r1[:, 2] = k[1][:, 2] + .55 * (r2[:, 2] - k[1][:, 2]); k[1], k[2] = r1, r2; v[e_:e_ + 70] = k.reshape(-1, 3)
    if tag == 'vest':
        pass
        for S_ in (-1, 1):                                      # inside the armhole the shirt shows, not the vest
            t_, xr = hole(v, S_); q = (v[:, 0] * S_ > 80) & (t_ < .84 + .18 * ss(860, 965, v[:, 1])); v[q, 0] = S_ * np.minimum(v[q, 0] * S_, xr[q] - 12 - 8 * (t_[q] < .85))
        for S_ in (-1, 1):                                      # and the edge of the hide runs out under the wool: no gap between them
            t_, xr = hole(v, S_); q = (v[:, 0] * S_ > 80) & (v[:, 1] < 1000); k = (1 - ss(1.0, 1.6, t_)) * (t_ >= .84) * q; v[:, 0] += S_ * k * np.maximum(xr - 9 - v[:, 0] * S_, 0)
        t_ = np.minimum(hole(v, -1)[0] + 9 * (v[:, 0] > -80), hole(v, 1)[0] + 9 * (v[:, 0] < 80)); f = f[~(t_[f] < .7).all(1)]; q = np.unique(f); w = [w[i] for i in q]; v = v[q]; f = np.searchsorted(q, f)
    if tag == 'vest': v[:, 1] += 17 * ss(996, 1010, v[:, 1]) * np.exp(-((abs(v[:, 0]) - 112) / 26) ** 2) * np.exp(-((v[:, 2] - 10) / 55) ** 2)      # its shoulder stands a little higher beside the neck: no daylight between side lock and wool
    if tag in HIDDEN: f = np.delete(f, HIDDEN[tag], 0); q = np.unique(f); v, w, f = v[q], [w[i] for i in q], np.searchsorted(q, f)
    m = OM[OT == tag][0]; n0 = len(MT); add(tag, v, f, dict(), None); MT[n0][:] = m; WT[n0] = w
    if base(tag) in ('boot', 'sole'):                          # the toe cap bends at the ball of the foot
        Q = f'B_{tag[0]}_'; WT[n0] = [tidy({**{k: x * (1 - q) for k, x in d.items()}, Q + 'Toe0': q}) for d, q in zip(w, ss(66, 128, v[:, 2]) * (1 - ss(75, 105, v[:, 1])))]
# ---------------------------------------------------------------- hair
for s, S in ((-1, 'R'), (1, 'L')): bones[f'B_{S}_Toe0'] = (f'B_{S}_Foot', [s * 83, 16, 98])
J0 = [(1052, 190), (962, 208), (866, 208), (776, 190)]
for s in 'RL':
    for i, (y, z) in enumerate(J0): bones[f'Lock{s}{i}'] = (chest if i == 0 else f'Lock{s}{i - 1}', [(-38 if s == 'R' else 38) * [1, 1, .85, .55][i], y, z])
def hairw(v):
    out = []
    for x, y, z in v:
        u = np.clip((x + 48) / 96, 0, 1); q = np.interp(y, [722, 821, 914, 1000, 1046, 1082], [4, 3, 2, 1, .5, 0]); d = {}
        for k in (int(q), int(q) + 1):
            if k > 4: continue
            for S, g in (('L', u), ('R', 1 - u)): n = h if k == 0 else f'Lock{S}{k - 1}'; d[n] = d.get(n, 0) + (1 - abs(k - q)) * g
        out.append(tidy(d))
    return out
def tachew(v): return [tidy({h: 1 - q + q * d.get(h, 0), **{k: q * x for k, x in d.items() if k != h}}) for d, q in zip(hairw(v), .55 * ss(1062, 985, v[:, 1]))]      # the moustache goes with the face, only its ends give way to the beard
Yb = [692, 720, 760, 800, 840, 880, 925, 970, 1010, 1040, 1070, 1090, 1112, 1150, 1185]
sA, sB, sC, sT = (pc(Yb, q) for q in ([19, 42, 62, 79, 93, 103, 110, 113, 110, 106, 104.5, 105, 107, 109.5, 104], [14, 33, 54, 70, 80, 88, 96, 110, 127, 137, 131, 122, 110, 105, 101], [150, 142, 136, 136, 135, 131, 122, 106, 91, 80, 74, 70, 63, 58, 56], [10, 22, 30, 33, 30, 27, 25, 27, 38, 43, 34, 22, 14, 9, 8]))       # flat on the chest: native -90 shows a sheet of hair, no bulge; the end a little blunt
def surf(ph, y, lift=0.):                                      # beard surface: angle round the jaw (radians, 0 = front), height; lift outwards
    ph, y = np.broadcast_arrays(np.asarray(ph, float), np.asarray(y, float)); A, B, C = sA(y), sB(y), sC(y); n = np.stack([sin(ph) / A, 0 * y, cos(ph) / B], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return np.stack([A * sin(ph), y, C + B * cos(ph)], -1) + n * np.asarray(lift, float)[..., None], n
def strip(tag, p, n, wd, ht, w, closed=False, sink=2.5, skew=0., seed=0, tip=True):
    """one lock: path p, surface normal n, width wd and height ht per row; an arch of four points, its edges sunk in the layer below; last row is the tip"""
    p = np.asarray(p, float); t = unit(np.gradient(p, axis=0)); sd = unit(np.cross(n, t)); m = len(p) - 1; wd, ht = np.broadcast_to(wd, len(p)), np.broadcast_to(ht, len(p)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; rows, fl = [], []
    for i in range(m):
        for a, b in ((-.5, -sink), (-.24 + skew, ht[i]), (.2 + skew, ht[i] * .86), (.5, -sink)): rows.append(p[i] + sd[i] * a * wd[i] + n[i] * b); fl.append((a, L[i], seed, 1))
    rows.append(p[m]); fl.append((0, L[m], seed, 1)); f = grid(m, 4, closed=closed, cap0=closed, tip=True); out = np.vstack([np.repeat(n[:m], 4, 0), n[m:]])
    if closed:                                                  # tube: outward = away from the path
        c = np.vstack([np.repeat(p[:m] , 4, 0), p[m:] - t[m:] * 3]); out = np.array(rows) - c + 1e-6
    add(tag, rows, f, w, np.array(fl, float), out)
seed = iter(range(1, 999)); vary = iter(range(9999)); VARY = [1.25, .72, 1., 1.4, .62, .9, 1.15, .78, 1.3, .68, 1.05]; _t = OV[OF[np.isin(OT[OF[:, 0]], ['face', 'nose'])]]; SKIN = cKDTree(np.vstack([_t[:, 0] * a + _t[:, 1] * b + _t[:, 2] * (1 - a - b) for a in np.linspace(0, 1, 7) for b in np.linspace(0, 1 - a, 7)]))
def lock(ph, y, wd, ht, lift=(0, 0), rows=6, tag='lock', closed=False, skew=0., wave=0., hug=False):
    """lock on the beard: ph and y are lists of (start, middle, end); angles in degrees"""
    t = np.linspace(0, 1, rows); k = np.linspace(0, 1, len(ph)); P_ = np.radians(pc(k, ph)(t)) + np.radians(wave) * sin(t * 5 + ph[0]); Y = pc(k, y)(t); l = np.interp(t, np.linspace(0, 1, len(lift)), lift); l[0] = min(l[0], -6 if closed else -5); p, n = surf(P_, Y, l)
    if hug:                                                     # above the jaw the lock lies on the head: no daylight at the temple
        d, i = SKIN.query(p); p += (SKIN.data[i] - p) * (np.clip(1 - 1.5 / np.maximum(d, 1e-6), 0, 1) * ss(1070, 1108, p[:, 1]))[:, None]
    wd = wd * VARY[next(vary) % len(VARY)]; W_ = wd * np.interp(t, [0, .16, .45, .75, .92, 1], [.5, .86, 1, .86, .55, 0]); H_ = .58 * ht * np.interp(t, [0, .15, .5, .85, 1], [.25, .8, 1, .7, .3]); 
    if hug: l_ = [0, 5, 2] + [0] * (rows - 3); p -= n * np.array(l_)[:, None]; W_[1] *= .72; H_[1] *= .6
    if closed: W_[0] *= .25; p[0] -= n[0] * 2.                  # the root is a point that dips into the hair, no sawn end
    strip(tag, p, n, W_, H_, hairw, closed, 2.5 if not closed else ht * .5, skew, next(seed))
# core: one closed shell under the locks; its upper edge climbs from the lip to the temple; hollow for the mouth
nf, nb, R_ = 15, 6, 10; rows, fl = [], []
for i, s in enumerate([0, .045, .11, .23, .38, .53, .68, .81, .92, 1.]):
    lim = np.radians(np.interp(s, [0, .12, .3, 1], [86, 90, 86, 84])); ph = np.linspace(-1, 1, nf) * lim; up = 1084 + 30 * ss(.12, .28, abs(ph) / lim) + 54 * ss(.55, 1.05, abs(ph) / lim) + 34 * ss(.62, 1., abs(ph) / lim); dn = 700 + 44 * (abs(ph) / lim) ** 1.6; y = up + (dn - up) * s; y = np.where(s > .3, y, y); p, n = surf(ph, y, -3. - 5 * ss(1130, 1165, y)); m = np.exp(-((y - 1077) / 13) ** 2 - (p[:, 0] / 22) ** 2); p[:, 2] -= 19 * m
    d_, i_ = SKIN.query(p); g = ss(16, 30, abs(p[:, 0])) * (1 - ss(14, 62, up - y)); p += (SKIN.data[i_] + n * np.interp(up - y, [0, 14, 30, 60], [-3, 3, 8, 14])[:, None] - p) * g[:, None]      # the upper edge grows out of the skin of the cheeks
    pb = np.linspace(1, -1, nb) * lim; yb = np.interp(pb, ph, y); A, B, C = sA(yb), sB(yb), sC(yb); th = sT(yb) - 3; q = np.stack([A * (.955 - .075 * ss(1120, 1160, yb)) * sin(pb), yb, C + (B - th * (.45 + .55 * cos(pb))) * cos(pb)], 1)
    if i == 0: q[:, 1] -= 7; q[:, 2] -= 0
    rows += [*p, *q]; fl += [(a / 2, (1 - s) * 0 + s * 420, 0, 0) for a in np.linspace(-1, 1, nf)] + [(a / 2, s * 420, 0, 0) for a in np.linspace(1, -1, nb)]
c = np.repeat(np.array(rows).reshape(R_, -1, 3).mean(1), nf + nb, 0); a_, b_, zip_ = 0, nf + nb - 1, []                              # the openings of the shell are closed from its front edge to its back edge, the same on both cheeks; a fan from one corner stood higher on one side and folded through the tip
while a_ < nf - 1 or b_ > nf:
    if b_ == nf or (a_ < nf - 1 and (a_ + 1) / (nf - 1) <= (nf + nb - b_) / (nb - 1)): zip_.append((a_, a_ + 1, b_)); a_ += 1
    else: zip_.append((a_, b_ - 1, b_)); b_ -= 1
k_ = (R_ - 1) * (nf + nb); lid_ = [(p, q, o) for p, o, q in zip_] + [(k_ + p, k_ + o, k_ + q) for p, o, q in zip_]
add('beard', rows, grid(R_, nf + nb) + lid_, hairw, np.array(fl, float), np.array(rows) - c)
# long outer locks: their tips make the uneven outline, left and right not alike
for ph, y, w, l in [((-72, -76, -82), (1020, 905, 812), 40, (-7, 2, 5)), ((-66, -72, -84), (990, 865, 758), 38, (-7, 3, 5)), ((-52, -62, -78), (960, 820, 716), 36, (-7, 3, 4)), ((-30, -40, -52), (940, 790, 686), 34, (-8, 3, 4)),
                    ((73, 77, 81), (1025, 920, 829), 40, (-7, 2, 5)), ((68, 74, 85), (995, 880, 779), 38, (-7, 3, 5)), ((56, 66, 80), (965, 830, 733), 36, (-7, 3, 4)), ((34, 44, 60), (935, 785, 694), 34, (-8, 3, 4)), ((4, 5, 2), (940, 780, 681), 38, (-8, 3, 3))]: lock(ph, y, w, 9, l, 5, closed=True, wave=2.5)
# middle layer, tips at many heights
for ph, y, w in [((-10, -20, -27), (1060, 930, 760), 34), ((13, 19, 21), (1056, 920, 742), 34), ((-27, -38, -49), (1062, 950, 806), 34), ((30, 41, 47), (1060, 940, 789), 34), ((-46, -56, -68), (1066, 965, 842), 34), ((48, 59, 71), (1068, 975, 858), 34), ((1, -5, -3), (1052, 900, 786), 30)]: lock(ph, y, w, 9.5, (2, 5, 9), 6, closed=True, skew=rng.uniform(-.06, .06), wave=3)
# upper layer: from under the lip and over the jaw
for ph, y, w in [((-8, -14, -11), (1056, 985, 884), 26), ((9, 11, 16), (1056, 975, 862), 27), ((-20, -31, -36), (1062, 990, 900), 28), ((22, 30, 35), (1064, 1000, 912), 28), ((-41, -47, -55), (1082, 1010, 915), 30), ((42, 50, 56), (1080, 1005, 899), 30), ((-60, -66, -72), (1100, 1020, 926), 31), ((61, 66, 74), (1102, 1025, 938), 31)]: lock(ph, y, w, 8.5, (5, 10, 13), 5, closed=True, skew=rng.uniform(-.08, .08), wave=3)
# cheek and sideburn: roots at different heights make the edge ragged, the hair falls forward and down
for S in (-1, 1):
    for ph, y, w in [((80, 82, 80), (1186, 1128, 1050), 17), ((74, 76, 72), (1142, 1100, 1033), 21), ((64, 67, 63), (1115, 1076, 1016), 22), ((54, 57, 54), (1101, 1063, 1002), 22), ((42, 46, 45), (1094, 1058, 1006), 22), ((88, 84, 77), (1192, 1112, 1032), 26)]:
        o = 5 * S; y = [min(y[0], 1084 + 30 * float(ss(.12, .28, ph[0] / 86)) + 54 * float(ss(.55, 1.05, ph[0] / 86)) + 34 * float(ss(.62, 1, ph[0] / 86)) - (13 if ph[0] < 60 else 6)), *y[1:]]; lock([S * q for q in ph], [q + o * (i > 0) + rng.uniform(-3, 3) for i, q in enumerate(y)], w, 7, (2, 4, 7) if ph[0] < 78 else (-8, -1, 5) if ph[0] < 85 else (-9, -2, 3), 5, wave=1.5, hug=True)
# moustache: two full tufts parted under the nose, each with a smaller one below; mouth and lower lip show between them
def tuft(tag, pts, wd, ht, w, n, sides=6, sd=None, skew=0):
    k = np.linspace(0, 1, len(pts)); t = np.linspace(0, 1, n); p = pc(k, np.array(pts, float))(t); r = pc(np.linspace(0, 1, len(wd)), wd)(t); g = pc(np.linspace(0, 1, len(ht)), ht)(t); tn = unit(np.gradient(p, axis=0)); o = unit(np.stack([p[:, 0] * .4, 0 * t, 0 * t + 60], 1)); sdv = unit(np.cross(o, tn)); o = np.cross(tn, sdv); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; rows, fl = [], []
    for i in range(n - 1):
        for b in np.arange(sides) * 2 * pi / sides: rows.append(p[i] + sdv[i] * cos(b) * r[i] + o[i] * (sin(b) * g[i] + skew * cos(b) * g[i])); fl.append((b / 2 / pi - .5, L[i], sd or next(seed), 1))
    rows.append(p[-1]); fl.append((0, L[-1], 0, 1)); c = np.vstack([np.repeat(p[:-1], sides, 0), p[-1:] - tn[-1:] * 3]); add(tag, rows, grid(n - 1, sides, True, True, False, True), w, np.array(fl, float), np.array(rows) - c)
head = {h: 1.}
for S in (-1, 1):
    j = 0 if S < 0 else 4
    tuft('tache', [(S * -2, 1094, 184), (S * 22, 1093, 194), (S * 46, 1077, 196), (S * 62, 1050 - j, 193), (S * 70, 1016 - j, 194), (S * 81, 984 - 2 * j, 197)], [8.5, 11, 12, 10, 7.5, 3], [7, 11, 12, 11, 8, 3], tachew, 8)
    tuft('tache', [(S * -1, 1086, 187), (S * 26, 1083, 199), (S * 45, 1063, 203), (S * 54, 1036 + j, 205), (S * 56, 1004 + 3 * j, 209)], [4, 7, 7.5, 6, 3], [4, 7, 8, 6, 3], tachew, 6, 5)
def dome(tag, c, r, m, k, w):                                  # low ellipsoid: middle ring and pole, base ring sunk
    y = np.arange(m) * 2 * pi / m; rows = [(c[0] + r[0] * q * cos(t), c[1] + r[1] * q * sin(t), c[2] + r[2] * e) for q, e in k for t in y] + [(c[0], c[1], c[2] + r[2])]; add(tag, rows, grid(len(k), m, True, tip=True), w, None, np.tile([0, 0, 1.], (len(rows), 1)))
dome('mouth', (0, 1077, 176), (27, 5.5, 14), 8, [(1, 0), (.8, .8)], {h: 1.}); dome('lip', (0, 1068, 177), (22, 7.5, 20), 10, [(1, 0), (.86, .55), (.5, .92)], {h: 1.})
rng.uniform(-1, 1, 10); [next(seed) for _ in range(2)]      # the nape below keeps the random numbers its painting was made for
# brows: one low bushy ridge each that ends thin and flat on the skin, three short tufts on it break the outline; the single hairs are painted
for S in (-1, 1):
    k = np.linspace(0, 1, 8); q = np.linspace(0, 1, 6); p = np.stack([pc(q, [8, 23, 40, 57, 73, 87])(k), pc(q, [1152, 1158.5, 1163, 1163.5, 1158, 1150])(k), pc(q, [158, 158, 153, 144, 131, 113])(k)], 1); p[:, 0] *= S; d_, i_ = SKIN.query(p); p = SKIN.data[i_] + unit(np.c_[p[:, 0] * .8, 0 * k + 6, p[:, 2] - 40]) * 1.2; n = unit(np.c_[p[:, 0] * .8, 0 * k + 6, p[:, 2] - 40]); hw = lambda v: [{h: 1.}] * len(v)
    strip('brow', p, n, 23 * np.array([.6, .9, 1, 1, .9, .68, .42, 0]), 9 * np.array([.7, 1, 1, .95, .75, .5, .25, 0]), hw, False, 3., 0, next(seed))
    for x, y, x2, y2, w, g in [(12, 1155, 28, 1168, 9, 8.5), (30, 1162, 52, 1170.5, 10, 8.5), (50, 1165, 74, 1165, 9, 7)]:
        t = np.array([0, .35, .7, 1]); p = np.c_[S * (x + (x2 - x) * t), y + (y2 - y) * t + 2 * sin(pi * t), 0 * t + 150]; p[:, 2] = np.interp(abs(p[:, 0]), [8, 23, 40, 57, 73, 87], [158, 158, 153, 144, 131, 113]); d_, i_ = SKIN.query(p); n = unit(np.c_[p[:, 0] * .8, 0 * t + 9, p[:, 2] - 40]); p = SKIN.data[i_] + n * 1.5; strip('brow', p, n, w * np.array([.6, 1, .7, 0]), g * np.array([.6, 1, .75, .3]), hw, False, 3., 0, next(seed))
# nape: scalp shell that follows the skull and locks of uneven length over the collar
def napes(t, y, l=0.):                                          # t: angle, 180 degrees = back
    t, y = np.broadcast_arrays(np.asarray(t, float), np.asarray(y, float)); A, B, C = (np.interp(y, [1036, 1060, 1090, 1130, 1160, 1192], q) for q in ([74, 82, 92, 102, 110, 101], [58, 63, 70, 78, 82, 78], [6, 6, 10, 18, 26, 36])); n = np.stack([sin(t) / A, 0 * y, cos(t) / B], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return np.stack([A * sin(t), y, C + B * cos(t)], -1) + n * np.asarray(l, float)[..., None], n
nw = lambda v: [tidy(mix(chest, h, .55 + (y - 1030) / 90)) for y in v[:, 1]]; Tn = np.radians(np.linspace(84, 276, 12)); rows, fl = [], []
for i, y in enumerate((1192, 1155, 1112, 1074, 1046)): p, n = napes(Tn, y + (5 * sin(5 * Tn) if i == 4 else 0), -2); rows += [*p]; fl += [(a, 1192 - y, 0, 0) for a in np.linspace(-.5, .5, 12)]
rows = np.array(rows); inner = np.stack([73 * sin(Tn), 1088 + 0 * Tn, 50 + 63 * cos(Tn)], 1); rows = np.vstack([rows, inner]); fl += [(a, 150, 0, 0) for a in np.linspace(-.5, .5, 12)]; add('nape', rows, grid(6, 12, False), nw, np.array(fl, float), np.vstack([rows[:60] - [0, 0, 20], np.tile([0, -30., 0], (12, 1))]) * [1, 0, 1] + [0, -1, 0])
for t, y0, y1, w in [(114, 1160, 1096, 31), (137, 1150, 1068, 36), (155, 1165, 1062, 35), (173, 1150, 1050, 36), (191, 1165, 1058, 35), (208, 1150, 1051, 36), (226, 1160, 1063, 36), (241, 1150, 1071, 34), (254, 1155, 1096, 30)]:
    s = np.linspace(0, 1, 5); p, n = napes(np.radians(t + rng.uniform(-3, 3) + 5 * sin(s * 3 + t)), y0 + (y1 - 17 * np.exp(-((t - 182) / 45) ** 4) - y0) * s, np.interp(s, [0, .5, 1], [0, 2, 6] if 140 < t < 235 else [-1, 0, 0])); strip('nape', p, n, w * np.array([.6, .95, 1, .62, 0]), 7 * np.array([.3, .8, 1, .7, .2]), nw, False, 3, rng.uniform(-.05, .05), next(seed))
# ---------------------------------------------------------------- fleece: a lumpy roll and open clumps on it
def lump(p, a, s=15.):                                         # smooth cell noise, repeatable
    q = p / s; o = np.stack([sin(q @ m * 2.3 + k) for k, m in enumerate(np.array([[1, .3, .5], [-.4, 1, .6], [.7, -.5, 1], [.9, .8, -.3], [-1, .4, .7]]))]); return a * (o[0] * o[1] + o[2] * o[3] + .5 * o[4])
def roll(tag, C_, ro, rb, m, w, inner, amp=4.4, even=False):
    """closed roll of wool on the centre line C_ (n,3): half axis ro (n) away from inner(point), rb across it; soft lumps, no spikes"""
    n = len(C_); t = unit(np.roll(C_, -1, 0) - np.roll(C_, 1, 0)); o = -np.array([inner(p) for p in C_]); o = unit(o - (o * t).sum(1, keepdims=True) * t); b = np.cross(t, o); an = np.arange(m) * 2 * pi / m; q = o[:, None] * (cos(an)[None] * np.asarray(ro)[:, None])[..., None] + b[:, None] * (sin(an)[None] * np.asarray(rb)[:, None])[..., None]; ring = C_[:, None] + q; d = unit(q); ring = ring + d * lump(np.concatenate([abs(ring[..., :1]), ring[..., 1:]], -1) if even else ring, amp, 13.)[..., None]; X = ring.reshape(-1, 3); L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(C_, -1, 0) - C_, axis=1))]; f = grid(n, m) + [(a_, b_, c_) for j in range(m) for a_, b_, c_ in (((n - 1) * m + j, (n - 1) * m + (j + 1) % m, (j + 1) % m), ((n - 1) * m + j, (j + 1) % m, j))]; add(tag, X, f, w, np.c_[np.tile(an, n) / 6.28, np.repeat(L[:-1], m), 0 * X[:, 0], 0 * X[:, 0]], (d.reshape(-1, 3)))
ew = lambda v: [tidy(trunkw(y)) for y in v[:, 1]]
c = OV[OT == 'edge'].reshape(-1, 6, 3); cen = c.mean(1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([cen, cen[:1]]), axis=0), axis=1))]; k = np.linspace(0, L[-1], 41, endpoint=False); K = np.vstack([cen, cen[:1]]); EC = np.stack([np.interp(k, L, K[:, i]) for i in range(3)], 1)
q_ = np.linspace(0, L[-1], 4001); kx = np.stack([np.interp(q_, L, K[:, i]) for i in range(3)], 1); q0 = q_[np.argmin(abs(kx[:, 0]) + 1e3 * ((kx[:, 2] > 0) | (kx[:, 1] < 950)))]; k = (k + q0 - k[29]) % L[-1]; EC = np.stack([np.interp(k, L, K[:, i]) for i in range(3)], 1); j_ = (58 - np.arange(41)) % 41; EC = (EC + EC[j_] * [-1, 1, 1]) / 2      # ring 29 stands in the middle of the back, the rest in pairs
up = ss(985, 1012, EC[:, 1]); hem = 1 - ss(715, 745, EC[:, 1]); back = up * np.clip(-(EC[:, 2] + 5) / 28, 0, 1) * np.exp(-(EC[:, 0] / 60) ** 4); side = up * np.exp(-((EC[:, 2] - 22) / 38) ** 2) * ss(45, 75, abs(EC[:, 0]))           # collar: a broad band that stands up beside the neck and dips behind it
EC[:, 1] += 13 * side - 11 * back; EC[:, 2] -= 25 * back; EC[:, 0] *= 1 + .05 * side; ER = [19 + 11 * up, 20 + 7 * hem]
roll('edge', EC, *ER, 6, ew, lambda p: np.array([-p[0], 0 if p[1] < 980 else -40, 16 - p[2]]) if p[1] < 985 else np.array([-p[0] * .3, -60, 12.]), even=True)
for s, S in ((-1, 'R'), (1, 'L')):
    cl_, ua_ = f'B_{S}_Clavicle', f'B_{S}_UpperArm'; cen = HOLE[s]
    def aw(v, s=s, cl_=cl_, ua_=ua_):                          # over the shoulder the wool rides on the arm a little: the raised arm pushes it up, no hole opens
        g = .26 * ss(960, 1015, v[:, 1]) * ss(150, 205, v[:, 0] * s); return [tidy({chest: .28 * (1 - q), cl_: .72 * (1 - q), ua_: q}) for q in g]
    y_ = cen[:, 1]; roll(S + 'armhole', cen, RO(y_), RB(y_), 6, aw, lambda p, s=s: np.array([-s, .22 * float(ss(960, 1005, p[1])), 0]))
    m0 = cen.mean(0); X = np.vstack([m0 + (cen - m0) * [1, t, t] + [s * dx, 0, 0] for t, dx in ((.95, 2), (.83, 26))] + [m0 + [s * 48, 0, 0]]); yf = grid(2, 18, True, tip=True)                      # the shirt fills the armhole right under the wool and carries the shoulder into the sleeve
    add(S + 'yoke', X, yf, lambda v, cl_=cl_, ua_=ua_: [tidy({chest: .28, cl_: .72})] * 18 + [{cl_: .5, ua_: .5}] * 18 + [{cl_: .4, ua_: .6}], None, np.tile([s, 0, 0.], (len(X), 1))); MT[-1][:] = OM[OT == S + 'sleeve'][0]
    # boot cuff: thick turned-down fleece, an even band with soft lumps
    pr = [(204, 71), (210, 86), (230, 92.5), (260, 94), (287, 92), (303, 85), (309, 57)]; t = np.arange(14) * 2 * pi / 14; X = []
    for i, (y, r) in enumerate(pr): e = 3 * sin(3 * t + s) + 2 * sin(5 * t + 2 * s) if i < 2 else 2 * sin(4 * t + i); X.append(np.c_[s * 83 + r * sin(t), y + 1.5 * e, -2 + r * cos(t)])
    X = np.array(X); d = X - [s * 83, 0, -2]; d[..., 1] = 0; d = unit(d); X += d * (lump(X, 4.6, 13.) * (np.arange(7)[:, None] < 6))[..., None]; X = X.reshape(-1, 3); cw = lambda v, S=S: [{f'B_{S}_Calf': 1.}] * len(v); add(S + 'cuff', X, grid(7, 14, True, True, True), cw, np.c_[np.tile(t, 7) / 6.28, X[:, 1], 0 * X[:, :2]], d.reshape(-1, 3))
    # bracer: rolled rim over the sleeve, low domes as rivets
    x = s * 192; tw = {f'B_{S}_ForearmTwist': 1.}; t = np.arange(12) * 2 * pi / 12; pr = [(531, 27), (533, 30.4), (541, 32.6), (549, 32), (600, 36.6), (634, 41.8), (645, 45.2), (654, 43.6), (649, 38.5)]; X = np.array([(x + r * sin(q), y, 23 + r * 1.05 * cos(q)) for y, r in pr for q in t]); d = X - [x, 0, 23]; d[:, 1] = 0; add(S + 'brace', X, grid(len(pr), 12, True, True, True), tw, None, d)
    def stud(tag, p, n, r, ht, w, m=7):
        a = unit(np.cross(n, [0, 1, 0])); b = np.cross(n, a); q = np.arange(m) * 2 * pi / m; X = np.vstack([p + (a * cos(q)[:, None] + b * sin(q)[:, None]) * r - n * 1.2, p + (a * cos(q)[:, None] + b * sin(q)[:, None]) * r * .74 + n * ht * .72, p + n * ht]); add(tag, X, grid(2, m, True, tip=True), w, None, np.tile(n, (len(X), 1)))
    for q in (np.arange(7) + .5) * 2 * pi / 7: n = np.array([sin(q), 0, cos(q)]); stud(S + 'rivets', np.array([x, 629, 23]) + n * [40.4, 0, 42.4], unit(n + [0, -.1, 0]), 6.4, 3.8, tw)
for q in np.arange(1, 12) * 2 * pi / 12: n = unit(np.array([sin(q) / 157, 0, cos(q) / 123])); stud('stud', np.array([155 * sin(q), 626 - 9 * cos(q), 121.5 * cos(q)]), n, 9.2, 5., {pel: 1.})
# ---------------------------------------------------------------- eyes with fewer triangles, hands
for s, S in ((-1, 'R'), (1, 'L')):
    dome('eye', (s * 42, 1144, 137), (19, 9, 10), 10, [(1, 0), (.75, .66)], {h: 1.}); dome('iris', (s * 43, 1145, 145.4), (7.8, 7.7, 2.2), 10, [(1, 0), (.6, .8)], {'Eye' + S: 1.}); dome('pupil', (s * 43, 1145, 146.9), (4.1, 4.7, 1.7), 8, [(1, 0)], {'Eye' + S: 1.})
    H = np.load(W / 'hands_low.npz'); root = np.array([s * 192, 538, 23.]); nm = [f'B_{S}_Hand'] + [f'B_{S}_Finger{i}{j}' for i in range(5) for j in range(3)]
    for k, q in zip(nm[1:], H[S + 'j']): bones[k] = (nm[0] if k.endswith('0') else k[:-1] + str(int(k[-1]) - 1), (root + q).tolist())
    g = H[S + 'w']; w = [tidy(dict(zip(nm, r))) for r in g]; k = g[:, 1:].reshape(-1, 5, 3).sum(2); lab = np.where(g[:, 0] > .5, 5, k.argmax(1)); FF = H[S + 'f']; hv = H[S + 'v'].astype(float); hv[:, [0, 2]] *= (1 - .15 * ss(-16, 0, hv[:, 1]) - .18 * ss(-9, 2, hv[:, 1]))[:, None]; r_ = np.hypot(hv[:, 0], hv[:, 2] / 1.05); lim_ = np.interp(hv[:, 1], [-24, -17, -11, -6, 28], [60, 38, 25, 20.5, 18]); hv[:, 1] = np.where(hv[:, 1] > -2, -2 + (hv[:, 1] + 2) * .25, hv[:, 1]); hv[:, [0, 2]] *= np.minimum(1, lim_ / np.maximum(r_, 1e-6))[:, None]; add(S + 'palm', root + hv, FF, dict(), None); q_ = .85 * ss(-24, -9, H[S + 'v'][:, 1]); WT[-1] = [tidy({**{k: x * (1 - u) for k, x in d.items()}, f'B_{S}_ForearmTwist': u}) for d, u in zip(w, q_)]
V = np.vstack(V); F = np.vstack(F); TG = np.concatenate(TG); VL = V.copy(); m = np.isin([base(t) for t in TG], short.PARTS); V[m, 1] = short.lift(V[m, 1])
for k in bones:                                                # shorter arms: joints move with the mesh
    if short.arm_bone(k): bones[k] = (bones[k][0], [bones[k][1][0], float(short.lift(bones[k][1][1])), bones[k][1][2]])
MT = np.concatenate(MT); WT = [d for q in WT for d in q]; FL = np.vstack(FL); a, b, c = V[F].transpose(1, 0, 2); n = np.cross(b - a, c - a); N = np.zeros_like(V); [np.add.at(N, F[:, i], n) for i in range(3)]; N = unit(N); assert max(map(len, WT)) <= 4 and all(abs(sum(d.values()) - 1) < 1e-4 for d in WT)
WT = [{k: float(x) for k, x in d.items()} for d in WT]; from collections import Counter; C_ = Counter(base(t) if base(t) in ('sleeve', 'cuff', 'armhole', 'palm', 'brace', 'rivets', 'boot', 'leg', 'laces', 'sole') else t for t in TG[F[:, 0]]); print(len(F), 'triangles', len(bones), 'joints', C_.most_common()); print('degenerate', (np.linalg.norm(n, axis=1) < 1e-3).sum())
k_ = np.asarray(TG).astype(str) == 'edge'; q_ = np.asarray(V, float)[k_]; d_ = ss(-36, -62, q_[:, 2]) * ss(955, 975, q_[:, 1]) * ss(105, 60, np.abs(q_[:, 0])); d_ = np.c_[0 * d_, d_ * (11 * ss(1012, 1040, q_[:, 1]) - 7 * ss(1040, 1015, q_[:, 1])), -d_ * (26 + 20 * ss(1012, 984, q_[:, 1]))]; V = np.asarray(V, float).copy(); VL = np.asarray(VL, float).copy(); V[k_] += d_; VL[k_] += d_      # the collar is a thick roll behind: it covers the place where the vest turns in under it (the seam had a bend there)
# ---------------------------------------------------------------- the distance field had grown the left thumb onto the index fingertip: cut the join, close both sides. OLD: face of the numbering before, or -1; CAP: the face whose paint a closing face takes
HL = dict(T=np.array([[9, -30, 30], [27, -58, 56], [37, -86, 64], [41, -110, 59.]]), r=[(14.3, 13.3, 12, 10.8)], rt=(18, 15, 13.8, 11.6), F=[np.array([0, -103, 45.]) + np.vstack([[0, 0, 0], np.cumsum([[l * sin(np.radians(a)), -l * cos(np.radians(a)), 0] for l, a in zip((40, 30, 22), (36, 112, 168))], 0)])])      # left hand's thumb and index axes and radii, as in hands.py
def part_thumb(V, F, TG, WT):
    on = lambda i, j: sum(x for k, x in WT[i].items() if k.startswith('B_L_Finger') and (k[-2] == '4') == j); pf = np.flatnonzero(TG[F[:, 0]] == 'Lpalm'); lab = {int(i): sum(on(a, True) for a in F[i]) > sum(sum(WT[a].values()) - on(a, True) for a in F[i]) for i in pf}; E = {}
    for i in pf:
        for a, b in ((0, 1), (1, 2), (2, 0)): E.setdefault(frozenset((int(F[i][a]), int(F[i][b]))), []).append(int(i))
    nb = {int(i): [j for a, b in ((0, 1), (1, 2), (2, 0)) for j in E[frozenset((int(F[i][a]), int(F[i][b])))] if j != i] for i in pf}
    for _ in range(12):                                         # even line: a face goes with two of its three neighbours
        ch = [i for i in lab if sum(lab[j] for j in nb[i]) >= 2 and not lab[i] or sum(lab[j] for j in nb[i]) <= 1 and lab[i]]
        if not ch: break
        for i in ch[::2]: lab[i] = not lab[i]
    be = {}                                                     # directed border edges of the thumb
    for i in pf:
        if lab[int(i)]:
            for a, b in ((0, 1), (1, 2), (2, 0)):
                e = (int(F[i][a]), int(F[i][b])); o = [j for j in E[frozenset(e)] if j != i][0]
                if not lab[o]: be.setdefault(e[0], []).append((e[1], int(i), o))
    loops = []
    while be:
        a = next(iter(be)); lp = [a]
        while True:
            q = be[lp[-1]].pop();
            if not be[lp[-1]]: del be[lp[-1]]
            lp.append(q[0]); loops_e = (lp[-2], q[0], q[1], q[2]); loops.append([]) if len(lp) == 2 else None; loops[-1].append(loops_e)
            if q[0] == a: break
    lp = min(loops, key=lambda q: V[[e[0] for e in q], 1].mean()); lv = [e[0] for e in lp]; print('thumb loops', [len(q) for q in loops], 'cut at height', V[lv, 1].mean().round()); assert len(set(lv)) == len(lv), 'line crosses itself'
    new = {a: len(V) + k for k, a in enumerate(lv)}; F = F.copy(); th = [i for i in lab if lab[i]]; side, st = set(), [lp[0][2]]
    while st:                                                   # every thumb face takes the copies of the border points
        i = st.pop()
        if i in side: continue
        side.add(i); st += [j for j in nb[i] if lab[j]]
    for i in side: F[i] = [new.get(int(x), int(x)) for x in F[i]]
    clean = lambda d, j: tidy({k: x for k, x in d.items() if not (k.startswith('B_L_Finger') and (k[-2] == '4') != j)}) if any((k[-2] == '4') == j or not k.startswith('B_L_Finger') for k in d) else {('B_L_Finger42' if j else 'B_L_Finger02'): 1.}
    WT = list(WT) + [clean(WT[a], True) for a in lv]
    for a in lv: WT[a] = clean(WT[a], False)
    for i in side:
        for a in F[i]: WT[a] = clean(WT[a], True)
    own_ = lambda d, a: sum(x for k, x in d.items() if k.startswith(a))
    for a in {int(x) for i in lab if i not in side for x in F[i]}:      # no trace of the thumb's end on the index, nor of the index on the thumb's root
        d = WT[a]
        if own_(d, 'B_L_Finger0') > own_(d, 'B_L_Finger4') or (own_(d, 'B_L_Finger41') + own_(d, 'B_L_Finger42') > 0 and own_(d, 'B_L_Finger0') > .05): WT[a] = clean(d, False)
    V = np.vstack([V, V[lv]]); TG = np.r_[TG, TG[lv]]; caps, src, extra = [], [], []
    for ring, j, faces in ((lv, 0, [i for i in lab if i not in side]),):      # each fingertip is a round pad about its own bone: the join had left a horn
        Q_ = (HL['T'] if j == 4 else HL['F'][0]) * [-1, 1, 1]; Q_ = Q_ + np.array(bones[f'B_L_Finger{j}2'][1]) - Q_[2]; rq = np.array(HL['rt'] if j == 4 else HL['r'][0])
        def cone_(x):                                           # nearest point of the finger's own axis and its radius there
            best = None
            for t_ in range(3):
                d = Q_[t_ + 1] - Q_[t_]; h_ = np.clip((x - Q_[t_]) @ d / (d @ d), 0, 1); c_ = Q_[t_] + h_[:, None] * d; r_ = rq[t_] + (rq[t_ + 1] - rq[t_]) * h_; g_ = np.linalg.norm(x - c_, axis=1) - r_
                if best is None: best = [g_, c_, r_]
                else: m_ = g_ < best[0]; best = [np.where(m_, g_, best[0]), np.where(m_[:, None], c_, best[1]), np.where(m_, r_, best[2])]
            return best
        q = np.array(sorted({int(x) for i in faces for x in F[i] if WT[int(x)].get('B_L_Hand', 0) < .5 and (j == 4 or sum(y for k, y in WT[int(x)].items() if k.startswith('B_L_Finger0')) > .5)})); x = V[q]; g_, c_, r_ = cone_(x); near = np.linalg.norm(x[:, None] - V[ring][None], axis=2).min(1); w_ = np.maximum(1 - ss(2, 16, near), ss(.3, .8, np.array([own_(WT[a], f'B_L_Finger{j}2') + (own_(WT[a], 'B_L_Finger41') if j == 4 else 0) for a in q]))); V[q] = x + (c_ + unit(x - c_) * r_[:, None] - x) * w_[:, None]; print('  tip', j, len(q), 'points, off the finger', g_[near < 2].min().round(1), g_[near < 2].max().round(1), 'moved', np.linalg.norm(V[q] - x, axis=1).max().round(1))
        for _ in range(3):                                      # the end of the finger without a beak
            Vn = V.copy(); fs_ = np.array([F[i] for i in faces]); ends = np.array([a for a in q if WT[int(a)].get('B_L_Finger02', 0) > .6])
            for a in ends: nb_ = np.unique(fs_[(fs_ == a).any(1)]); Vn[a] = V[a] * .55 + V[nb_].mean(0) * .45
            V = Vn
        m0 = V[ring].mean(0); o_ = V[new[lv[0]] if j == 0 else lv[0]]; oth = V[[new[a] for a in lv] if j == 0 else lv].mean(0); Q2 = (HL['F'][0] if j == 4 else HL['T']) * [-1, 1, 1]; Q2 = Q2 + np.array(bones['B_L_Finger02' if j == 4 else 'B_L_Finger42'][1]) - Q2[2]; g_, c_, r_ = cone_(m0[None]); to_ = unit((Q2[2] + Q2[3]) / 2 - c_[0]); nv = len(V); V = np.vstack([V, c_[0] + to_ * r_[0]]); TG = np.r_[TG, TG[ring[:1]]]; WT.append(dict(WT[ring[0]])); extra.append(lv[0]); el = [e[2] if j == 4 else e[3] for e in lp]
        for a, b, fc in zip(ring, ring[1:] + ring[:1], el): caps.append((b, a, nv) if j == 4 else (a, b, nv)); src.append(fc)
    bar = [np.eye(3) * .25 + .25 for _ in caps]; root = max(loops, key=lambda q: V[[e[0] for e in q], 1].mean()); rl = [e[0] for e in root]
    inv_ = {v_: k_ for k_, v_ in new.items()}; O3 = {i: V[F[i]].copy() for i in side}; J1, J2 = (np.array(bones[f'B_L_Finger4{q}'][1]) for q in (1, 2)); d = unit(J2 - J1); pts = np.vstack(list(O3.values())); al = (pts - J1) @ d; ix2 = np.array(bones['B_L_Finger01'][1]); mid_ = pts.mean(0); o = mid_ - ix2; o = unit(o - (o @ d) * d); side_ = np.cross(d, o); st_ = np.array([8., 19, 30, 41, 51, 57.5]); rad_ = np.array([14, 13., 12.8, 12.6, 10.6, 6.]); n_ = len(rl); cen = []
    for a_, r_ in zip(st_, rad_):
        k = abs(al - a_) < 9; q = pts[k]; ho, hs = q @ o, q @ side_; cen.append(J1 + d * a_ + o * (ho.max() - r_ * .86 - J1 @ o) + side_ * ((hs.max() + hs.min()) / 2 - J1 @ side_))
    cen = np.array(cen); cen[1:-1] = cen[1:-1] * .5 + (cen[:-2] + cen[2:]) * .25; lc = V[rl]; m_ = lc.mean(0); ang = lambda x: np.arctan2((x - m_) @ side_, (x - m_) @ o); th0 = np.unwrap(ang(lc)); sg = np.sign(th0[-1] - th0[0]); th = th0[0] + sg * np.arange(n_) * 2 * pi / n_; th += (th0 - th).mean(); nv = len(V); rows_ = [c_ + r_ * (np.cos(q_)[:, None] * o * .86 + np.sin(q_)[:, None] * side_) for c_, r_, w_ in zip(cen, rad_, (.2, .55, .85, 1, 1, 1)) for q_ in [th0 * (1 - w_) + th * w_]]; rows_[0] = rows_[0] * .5 + (lc + d * 9) * .5; rows_[1] = rows_[1] * .86 + (lc + d * 20) * .14; V = np.vstack([V, *rows_, cen[-1][None] + d * 3.5]); names_ = [{'B_L_Finger40': .8, 'B_L_Hand': .2}, {'B_L_Finger40': .35, 'B_L_Finger41': .65}, {'B_L_Finger41': .6, 'B_L_Finger42': .4}, {'B_L_Finger42': 1.}, {'B_L_Finger42': 1.}, {'B_L_Finger42': 1.}]
    for x in names_: WT += [dict(x) for _ in range(n_)]
    WT.append({'B_L_Finger42': 1.}); TG = np.r_[TG, np.repeat(TG[rl[0]], 6 * n_ + 1)]; extra += [rl[0]] * (6 * n_ + 1); tube = []; ring_ = lambda i: rl if i == 0 else list(range(nv + (i - 1) * n_, nv + i * n_))
    tu = []; along_ = np.r_[0, 12., 23, 34, 45, 55, 61, 65] / 65
    for i in range(6):
        A_, B_ = ring_(i), ring_(i + 1)
        for k in range(n_): a_, b_, c_, e_ = A_[k], A_[(k + 1) % n_], B_[(k + 1) % n_], B_[k]; tube += [(a_, b_, c_), (a_, c_, e_)] if (i + k) % 2 else [(a_, b_, e_), (b_, c_, e_)]; ua, ub, uc, ue = ((k + x, along_[i + y]) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))); tu += [(ua, ub, uc), (ua, uc, ue)] if (i + k) % 2 else [(ua, ub, ue), (ub, uc, ue)]
    tube += [(ring_(6)[k], ring_(6)[(k + 1) % n_], nv + 6 * n_) for k in range(n_)]; tu += [((k, along_[6]), (k + 1, along_[6]), (k + .5, along_[7])) for k in range(n_)]; e0 = next((int(F[i][q]), int(F[i][(q + 1) % 3])) for i in lab if i not in side for q in range(3) if int(F[i][q]) in rl and int(F[i][(q + 1) % 3]) in rl and abs(rl.index(int(F[i][q])) - rl.index(int(F[i][(q + 1) % 3]))) in (1, n_ - 1)); tube, tu = ([t[::-1] for t in tube], [t[::-1] for t in tu]) if (rl.index(e0[1]) - rl.index(e0[0])) % n_ == 1 else (tube, tu)      # a shared edge runs the other way in the neighbour
    ids_ = list(O3); cO = np.array([O3[i].mean(0) for i in ids_]); nO = unit(np.cross(np.array([O3[i][1] - O3[i][0] for i in ids_]), np.array([O3[i][2] - O3[i][0] for i in ids_])))
    for t in tube:                                              # paint: the old thumb face that lies nearest and looks the same way
        X_ = V[list(t)]; nn = unit(np.cross(X_[1] - X_[0], X_[2] - X_[0])); k = int(np.argmin(np.linalg.norm(cO - X_.mean(0), axis=1) + 14 * (1 - nO @ nn))); T_3 = O3[ids_[k]]; e1, e2 = T_3[1] - T_3[0], T_3[2] - T_3[0]; G_ = np.array([[e1 @ e1, e1 @ e2], [e1 @ e2, e2 @ e2]]); bc = np.array([np.linalg.solve(G_, [(x - T_3[0]) @ e1, (x - T_3[0]) @ e2]) for x in X_]); bc = np.c_[1 - bc.sum(1), bc]; g_ = bc.mean(0); g2 = np.clip(g_, .1, .8); g2 /= g2.sum(); z_ = bc - g_; z_ *= min(1, .55 / max(1e-6, abs(z_).max())); caps.append(t); src.append(ids_[k]); bar.append(g2 + z_)
    kp = np.array([i not in side for i in range(len(F))]); ol = np.r_[np.flatnonzero(kp), -np.ones(len(caps), int)]; print('  new thumb', len(tube), 'faces for', len(side), 'old ones'); global BAR, OLD0, TUBE; TUBE = np.full((int(kp.sum()) + len(caps), 3, 2), np.nan); TUBE[-len(tu):] = np.array(tu, float) / [n_, 1]; BAR = np.concatenate([np.tile(np.eye(3), (int(kp.sum()), 1, 1)), np.array(bar)]); OLD0 = ol; return V, np.vstack([F[kp], caps]), TG, WT, np.r_[-np.ones(int(kp.sum()), int), src], len(lv), lv + extra
n0_ = len(V); V, F, TG, WT, CAP, nl_, lv_ = part_thumb(np.asarray(V, float), F, np.asarray(TG).astype(str), WT); VL = np.vstack([VL, np.asarray(VL)[lv_]]); MT = np.r_[MT, MT[lv_]]; FL = np.vstack([FL, FL[lv_]])
DROP_F = np.array(json.loads((D / 'dropped.json').read_text()) if (D / 'dropped.json').exists() else [], int); OLD = OLD0; kf = ~(np.isin(OLD, DROP_F) & (OLD >= 0)); F, CAP, OLD, BAR, TUBE = F[kf], CAP[kf], OLD[kf], BAR[kf], TUBE[kf]; us_ = np.unique(F); mp_ = np.full(len(V), -1); mp_[us_] = np.arange(len(us_)); FROM = np.r_[np.arange(n0_), lv_][us_]; F = mp_[F]; V, VL, MT, FL, TG = V[us_], VL[us_], MT[us_], FL[us_], TG[us_]; WT = [WT[i] for i in us_]; a, b, c = V[F].transpose(1, 0, 2); n = np.cross(b - a, c - a); N = np.zeros_like(V); [np.add.at(N, F[:, i], n) for i in range(3)]; N = unit(N); print(len(F), 'triangles after the cut'); np.savez(W / 'topo.npz', old=OLD, cap=CAP, src=FROM, n0=n0_, bar=BAR, tube=TUBE)
WT = np.array(WT, dtype=object)
np.savez(W / 'shape.npz', vl=VL, v=V, f=F, n=N, tags=TG, mats=MT, bones=np.array(bones, dtype=object), w=np.array(WT, dtype=object), flow=FL)
