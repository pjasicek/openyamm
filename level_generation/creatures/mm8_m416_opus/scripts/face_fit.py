"""Step 1a1: solves the MPFB face targets so that her landmarks and outlines fall on the head masters (front and profile, both free in scale).
Linear least squares with bounds, outlines picked again each round. Reads work/base.npz, writes scripts/face_targets.json. gltf_venv python."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.optimize import lsq_linear
P = Path(__file__).resolve().parents[1]; d = np.load(P / 'work/base.npz'); co0, T0, names = d['co'].astype(float), d['T'].astype(float), [str(x) for x in d['tn']]; body = np.zeros(len(co0), bool); body[d['g_body']] = 1
RIDGE = float(sys.argv[1]) if len(sys.argv) > 1 else .004
HEADD = ('head', 'l-eye', 'r-eye', 'eyebrows', 'nose', 'mouth', 'l-cheek', 'r-cheek', 'chin', 'forehead', 'l-ear', 'r-ear', 'nostril'); lash_ = np.concatenate([d['g_helper-l-eyelashes-1'], d['g_helper-l-eyelashes-2']]); d = dict(d); d['lash'] = lash_; d['lash_x'] = co0[lash_, 0]
var = {}
for i, n in enumerate(names):
    if n.startswith(('head-trans', 'head-angle', 'neck-', 'measure', 'nose-trans-in', 'nose-trans-out', 'mouth-trans-in', 'mouth-trans-out', 'head-oval', 'head-inverted', 'head-diamond', 'head-triangular')) : continue
    if n.startswith('r-') or not n.startswith(HEADD): continue
    var[n] = T0[i] + (T0[names.index('r-' + n[2:])] if n.startswith('l-') else 0)
VN = list(var); T = np.array([var[n] for n in VN]); print(len(VN), 'variables')
# front master, x from the middle line, y down; half widths averaged from both sides
F_ID = {'mouth corner': (7185, 77, 660), 'ala': (7099, 54, 567), 'upper lid': (7774, None, 425), 'lower lid': (7787, None, 460), 'lip peak': (7215, 17, 628), 'lower lip edge': (7241, None, 693)}
F_W = {496: 224, 592: 208, 640: 200, 688: 181, 712: 161, 748: 117}          # outline of the face without the ears
S_Y = {328: 963, 376: 972, 448: 950, 472: 957, 496: 970, 520: 986, 600: 964, 710: 951, 778: 948}    # profile outline, x at each y
L = np.zeros(len(co0), bool); L[co0[:, 0] > 0] = 1
FIX = {}
def once(k, i): return FIX.setdefault(k, i)                 # points on the middle line are chosen on the base head and kept
w = np.zeros(len(VN)); sf, tf, sp, ty, tz = .0004, 1.6, .00033, .2, 1.6
def grp(n): return d['g_' + n] if 'g_' + n in d else None
eyec = int(np.argmin(np.linalg.norm(co0 - co0[7774] - [0, .012, -.004], axis=1)))
for it in range(14):
    co = co0 + np.tensordot(w, T, 1); A, b, W, lab = [], [], [], []
    mid = np.nonzero(body & (np.abs(co[:, 0]) < 4e-4))[0]; nt = mid[(co[mid, 2] > co[body, 2].max() - .22)]; nt = once('nt', nt[co[nt, 1].argmin()]); ny, nz = co[nt, 1], co[nt, 2]
    front = [i for i in mid if co[i, 1] < ny + .075 and co[i, 2] > nz - .10]
    def eq(i, ax, coef, rhs0, wt, name):                      # (co_i + w T_i)[ax] = linear in the camera unknowns
        r = np.zeros(len(VN) + 5); r[:len(VN)] = T[:, i, ax]
        for k, c in coef.items(): r[len(VN) + k] = -c
        A.append(r * wt); b.append((rhs0 - co0[i, ax]) * wt); W.append(wt); lab.append(name)
    fx = lambda i, px, wt, n: eq(i, 0, {0: px}, 0, wt, n); fz = lambda i, py, wt, n: eq(i, 2, {0: -py, 1: 1}, 0, wt, n)
    py_ = lambda i, px, wt, n: eq(i, 1, {2: -px, 3: 1}, 0, wt, n); pz = lambda i, py, wt, n: eq(i, 2, {2: -py, 4: 1}, 0, wt, n)
    for n, (i, x, y) in F_ID.items():
        if x: fx(i, x, 1, n + ' x')
        fz(i, y, 1.3, n + ' z')
    z = co[:, 2]; face = body & L & ((co[:, 1] < ny + .098) | (z < tf - sf * 725))
    if it > 1:
        for y, hw in F_W.items():
            zz = tf - sf * y; c = np.nonzero(face & (np.abs(z - zz) < .006))[0]; i = c[co[c, 0].argmax()]; fx(i, hw, .8, f'width {y}')
        for y, x in S_Y.items():
            zz = tz - sp * y; c = np.array(front); c = c[np.argsort(np.abs(co[c, 2] - zz))[:3]]; i = c[co[c, 1].argmin()]
            py_(i, x + (tz - sp * y - co[i, 2]) * 0, .8, f'profile {y}')
    # nose, lips, chin along the middle line
    fz(nt, 556, 1.5, 'nose tip f'); py_(nt, 1010, 1.5, 'nose tip y'); pz(nt, 555, 1.5, 'nose tip z')
    lo = [i for i in front if nz - .075 < co[i, 2] < nz - .006]
    sn = FIX['sn'] if 'sn' in FIX else once('sn', max((i for i in lo if co[i, 2] > nz - .024 and co[i, 1] < ny + .032), key=lambda i: co[i, 1])); fz(sn, 591, 1, 'subnasale f'); pz(sn, 591, 1, 'subnasale z')
    st = 7229; fz(st, 655, 1.3, 'stomion f'); pz(st, 657, 1, 'stomion z')
    ul = FIX['ul'] if 'ul' in FIX else once('ul', min((i for i in lo if co[st, 2] + .001 < co[i, 2] < co[st, 2] + .010), key=lambda i: co[i, 1])); py_(ul, 977, 1, 'upper lip y')
    ll = FIX['ll'] if 'll' in FIX else once('ll', min((i for i in lo if co[st, 2] - .012 < co[i, 2] < co[st, 2] - .001), key=lambda i: co[i, 1])); py_(ll, 969, 1, 'lower lip y')
    ch = FIX['ch'] if 'ch' in FIX else once('ch', min((i for i in lo + [j for j in front if co[j, 2] <= nz - .06] if co[i, 2] < co[st, 2] - .022), key=lambda i: co[i, 1])); py_(ch, 957, 1.2, 'chin y'); pz(ch, 748, .6, 'chin z')
    cb = 732 if body[732] else ch; pz(cb, 791, 1.2, 'chin bottom z'); fz(cb, 792, 1.2, 'chin bottom f')
    ic, oc = d['lash'][d['lash_x'].argmin()], d['lash'][d['lash_x'].argmax()]
    fx(ic, 53, 1.2, 'inner corner'); fz(ic, 455, 1, 'inner corner z'); fx(oc, 148, 1.2, 'outer corner'); fz(oc, 444, 1, 'outer corner z')
    ear = np.nonzero(body & L & (co[:, 1] > ny + .098) & (co[:, 1] < ny + .165) & (z > nz - .04) & (z < nz + .055) & (co[:, 0] > .058))[0]
    if it > 2 and len(ear):
        e = ear[co[ear, 0].argmax()]; fx(e, 300, .4, 'ear out'); top = max((i for i in ear if co[i, 0] > co[e, 0] - .008), key=lambda i: co[i, 2]); fz(top, 408, .5, 'ear top'); bot = min((i for i in ear if co[i, 0] > co[e, 0] - .03 and co[i, 1] < co[e, 1] + .01), key=lambda i: co[i, 2]); fz(bot, 588, .5, 'ear lobe')
        bk = max((i for i in ear if co[i, 0] > co[e, 0] - .012), key=lambda i: co[i, 1]); py_(bk, 467, .4, 'ear back')
    sk = np.nonzero(body)[0]; cr = sk[co[sk, 2].argmax()]; pz(cr, 48, .3, 'crown'); bkh = sk[z[sk] > nz][co[sk[z[sk] > nz], 1].argmax()]; py_(bkh, 250, .2, 'skull back')
    A_, b_ = np.array(A), np.array(b); n = len(VN); R = np.zeros((n, n + 5)); R[np.arange(n), np.arange(n)] = RIDGE; LO = {'l-cheek-bones-incr': .25, 'eyebrows-angle-up': .2}; lb = np.r_[[LO.get(x, 0) for x in VN], 2.98e-4, 0, 2.98e-4, -1, 0]; ub = np.r_[[1. for x in VN], 3.12e-4, 4, 3.12e-4, 1, 4]
    s = lsq_linear(np.vstack([A_, R]), np.r_[b_, np.zeros(n)], bounds=(lb, ub), max_iter=400); w = w * .3 + s.x[:n] * .7 if it else s.x[:n]; sf, tf, sp, ty, tz = s.x[n:]
    r = (A_ @ np.r_[w, s.x[n:]] - b_) / np.array(W) * 1000
print('scales mm/px', sf * 1000, sp * 1000, 'rms mm', np.sqrt((r ** 2).mean()).round(2)); print({l: float(x.round(1)) for l, x in zip(lab, r)})
out = {}
for n, x in zip(VN, w):
    if x > .03:
        out[n] = round(float(x), 3)
        if n.startswith('l-'): out['r-' + n[2:]] = round(float(x), 3)
print({k: v for k, v in out.items() if not k.startswith('r-')}); out = {k: v for k, v in out.items() if '-ear-trans-up' not in k}; out.update({'l-ear-trans-down': .15, 'r-ear-trans-down': .15}); (P / 'scripts/face_targets.json').write_text(json.dumps(out, indent=0)); (P / 'work/face_cam.json').write_text(json.dumps(dict(sf=sf, tf=tf, sp=sp, ty=ty, tz=tz)))
