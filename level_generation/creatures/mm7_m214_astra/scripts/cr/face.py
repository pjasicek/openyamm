"""Step 2: what MakeHuman's targets do not reach on her head: closed firm lips, almond eyes under a low lid, a stern brow, cheekbone and jaw corner, and long pointed ears that stand
upright against the head as on the sprite (tip at z 1.69, 5 native pixels wide). Works on the fitted cage of body.py, her left side, mirrored."""
import json
from mh import *
ID = json.loads((P / 'scripts/cr/face_ids.json').read_text())
# the mouth: height of the upper and lower border over the closing line in mm over shares of the half width
LX = [0, .13, .30, .52, .76, 1.]; LU = [6.0, 6.7, 7.2, 5.6, 2.9, .6]; LL = [7.4, 7.4, 7.1, 5.9, 3.6, .5]; SEAM = [.5, .1, -.4, -.1, .5, 1.1]
RU, PU = [0, .30, .62, .88, 1.0, 1.20], [0, 1.8, 2.9, 3.4, 3.4, 3.0]; RL, PL = [0, .25, .55, .83, 1.0, 1.25], [0, 1.7, 2.8, 2.3, .3, -3.0]
def g3(o, c, r, k=2): c, r = np.asarray(c), np.asarray(r); return np.exp(-(np.linalg.norm((o - c) / r, axis=1)) ** k)
def lips(o):
    L = [np.array(q) for q in ID['LIP']]; g = {}; [g.setdefault(k, ([], []))[j].append(int(v)) for j, d in enumerate((ID['UP'], ID['LO'])) for v, k in d.items()]
    for u, l in g.values():
        if u and l: a, b = o[u].mean(0), o[l].mean(0); m = (a + b) / 2; o[u] += (m - a) * [0, .5, 1]; o[l] += (m - b) * [0, .5, 1] + [0, .0004, .0005]
    s = L[0][10:]; xc = o[L[0][5:11], 0].mean(); mm = .001; yb = np.polyfit(o[s, 0] ** 2, o[s, 1], 2); zb = o[s, 2].mean()
    for k, r in enumerate(L):
        up = np.arange(20) >= 9; x = o[r, 0]; q = np.clip(x / xc, 0, 1); env = (1 - q ** 2) ** .75; w = (1 - ss(.86, 1., q)) * (.75 if k == 5 else 1); sm = np.interp(q, LX, SEAM)
        z = zb - sm * mm + np.where(up, RU[k] * np.interp(q, LX, LU), -RL[k] * np.interp(q, LX, LL)) * mm; y = np.polyval(yb, x ** 2) - np.where(up, PU[k], PL[k]) * mm * env; w = w * (1 if k else (up | (q < .9)))
        z = z + (0 if k else np.where(up, 0, .0004)); y = y + (0 if k else np.where(up, 0, .0004)); o[r, 2] += w * (z - o[r, 2]); o[r, 1] += w * (y - o[r, 1])
    return o
def lids(o, eye):
    d = o[:, [0, 2]] - eye[[0, 2]]; f = np.exp(-(np.linalg.norm(d * [1, 1.25], axis=1) / .0225) ** 4) * (o[:, 1] < eye[1] + .004) * ss(.006, .016, o[:, 0]); r = np.linalg.norm(o - eye, axis=1); p = o.copy(); p[:, 0] += f * d[:, 0] * .10; p[:, 2] -= f * np.maximum(d[:, 1], 0) * .16
    on = np.unique(np.concatenate([ID['LID'][0], ID['LID'][1], ID['LID'][2]])); back = lambda p: eye + (p[on] - eye) * (r[on] / np.linalg.norm(p[on] - eye, axis=1))[:, None]; p[on] = back(p); o = p; d = (o - eye) * 1000; r = np.linalg.norm(o - eye, axis=1)
    near = (o[:, 1] < eye[1] + .004) * ss(.006, .012, o[:, 0]); up = ss(-2.6, .6, d[:, 2]) * ss(11.5, 5.2, d[:, 2]); p = o.copy(); p[:, 2] += .001 * near * (-2.0 * up * np.maximum(1 - (d[:, 0] / 15.5) ** 2, 0) ** .8 + .9 * ss(3, 14, d[:, 0]) * np.exp(-(np.hypot(d[:, 0] - 14, d[:, 2]) / 8) ** 2)); p[on] = back(p)
    lo_ = near * ss(-1., -4., d[:, 2]) * ss(-12, -7, d[:, 2]) * np.maximum(1 - (d[:, 0] / 15.) ** 2, 0); p[:, 2] += .0017 * lo_; p[on] = back(p)
    for k, h in ((1, .0007), (2, .0005)): i = np.array(ID['LID'][k]); u = ss(-1.5, 1., d[i, 2]) * ss(17, 13, np.abs(d[i, 0])); p[i] += unit(p[i] - eye) * (h * u)[:, None]
    return p
def bones(o, E):
    """stern brow, cheekbone, jaw corner; x, z from the middle between the eyes in metres"""
    p = o.copy(); z = o[:, 2] - E[2]; x = o[:, 0]; y = o[:, 1]; fr = ss(-.045, -.075, y); mm = .001
    n = lambda cx, cz, rx, rz, k=2: np.exp(-(np.hypot((x - cx) / rx, (z - cz) / rz)) ** k) * fr
    p[:, 1] -= mm * (1.5 * n(.024, .0170, .020, .0060) + 1.0 * n(.012, .0145, .010, .0060)); p[:, 2] -= mm * (2.6 * n(.013, .0175, .014, .010) + 1.0 * n(.030, .019, .016, .010))             # the brow comes forward and sits low over the nose
    p[:, 1] += mm * (.8 * n(0, .017, .0045, .010))                                                       # a trace of the frown between the brows
    cb = g3(o, (.047, E[1] + .012, E[2] - .021), (.020, .030, .0095)); p += cb[:, None] * np.array([1.5, -1.5, .3]) * mm; hc = g3(o, (.044, E[1] + .010, E[2] - .047), (.018, .030, .014)); p += hc[:, None] * np.array([.6, -.2, 0]) * mm     # cheekbone; the plane under it stays full
    return p
def jaw(o, E):
    """corner of the jaw under the ear at the height of the mouth, a straight clean edge from there to a narrower chin"""
    p = o.copy(); mm = .001; g = lambda c, r, d: g3(o, np.array(c) + [0, E[1], E[2]], r)[:, None] * np.array(d) * mm
    p += g((.054, .066, -.060), (.018, .026, .018), (1.6, .4, 1.5)); p += g((.050, .050, -.080), (.016, .028, .014), (.8, 0, 5.5)); p += g((.046, .030, -.090), (.015, .026, .012), (.4, 0, 3.0))        # the corner: soft and higher, the line falls from the lobe to the chin
    p += g((.046, .022, -.048), (.018, .030, .024), (2.6, -.6, 0))        # the cheek in front of it is filled
    p += g((.034, .012, -.084), (.014, .020, .016), (-1.8, .2, .0)); p += g((.020, -.002, -.098), (.012, .016, .012), (-1.2, 0, 0))           # the line in front of it, straight
    for t in np.linspace(.2, .85, 5): p += g((.046 - .032 * t, .052 - .058 * t, -.092 - .010 * t), (.014, .016, .008), (0, .5, 1.6))          # the hollow under the edge
    x, dy, dz = p[:, 0], p[:, 1] - E[1], p[:, 2] - E[2]; k = .20 * ss(-.018, -.064, dz) * ss(-.132, -.108, dz) * ss(.092, .068, dy); p[:, 0] = x - k * np.maximum(np.abs(x) - .024, 0) * np.sign(x)      # lower face narrower than the cheekbones: .70 at the mouth, as painted
    return p
def ears(o, E, T):
    w = np.clip(np.linalg.norm(target('l-ear-wing-incr')[:NB], axis=1) / .0055, 0, 1); i = np.nonzero(w > .02)[0]; w = ss(0, 1, w[i]); q = o[i].copy(); z0, z1 = q[:, 2].min(), q[:, 2].max(); t = (q[:, 2] - z0) / (z1 - z0); c = np.array([q[:, 0].min(), 0, 0]); ym = np.interp(t, *zip(*[(a, q[np.abs(t - a) < .10][:, 1].mean()) for a in np.linspace(.05, .95, 7)]))
    root = np.array([q[(np.abs(t - .5) < .2)][:, 0].min(), q[np.abs(t - .5) < .2][:, 1].min(), z0 + .4 * (z1 - z0)])
    lo, hi = T['lobe'] + E[2], T['tip'] + E[2]; zn = np.where(t < .42, z0 + (t / .42) * (.42 * (z1 - z0)) + (lo - z0) * (1 - t / .42) ** 1., 0) ; up = np.clip((t - .42) / .58, 0, 1); zb = z0 + .42 * (z1 - z0); zn = np.where(t >= .42, zb + (hi - zb) * (.42 * up + .58 * up ** 1.7), zn)
    nar = 1 - T['narrow'] * up ** 1.25; yn = root[1] + (q[:, 1] - ym) * nar * T['width'] + (ym - root[1]) * T['width'] * (1 - .35 * up) + T['back'] * up ** 1.4
    x0 = np.interp(t, *zip(*[(a, q[np.abs(t - a) < .12][:, 0].min()) for a in np.linspace(.05, .95, 7)])); xn = x0 + (q[:, 0] - x0) * T['wing'] * (1 - .30 * up) + T['out'] * up ** 1.1
    q2 = np.c_[xn, yn, zn]; o = o.copy(); o[i] = q + w[:, None] * (q2 - q); return o, i
EAR = {'lobe': -.047, 'tip': .069, 'narrow': .66, 'width': 1.42, 'back': .013, 'wing': 1.12, 'out': .009}
def finish(B, eye, parts=False):
    o = B.copy(); M = mirror_map(); half = B[:, 0] > 1e-6; hd = B[:, 2] > 1.46; E = eye * [0, 1, 1]
    o = lips(o); o = lids(o, eye); lid = np.unique(np.concatenate([ID['LID'][0], ID['LID'][1], ID['LID'][2]])); o = jaw(bones(o, E), E); r = np.linalg.norm(o - eye, axis=1); o, ei = ears(o, E, EAR)
    o = np.where(hd[:, None], o, B); o[M[half]] = o[half] * [-1, 1, 1]; o[np.abs(B[:, 0]) <= 1e-6, 0] = 0; return (o, ei) if parts else o
def paint(v, f, eye, sub, ei=None):
    """colours for grey pictures: skin, lips, brows, white, iris, pupil"""
    c = v[f].mean(1); col = np.tile([.47, .43, .40], (len(f), 1)); return col
