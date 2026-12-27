"""Step 2: fits the face to the head masters (references_head): fixed vertices of the base mesh against points measured on the front and side pictures, bounded
least squares over MakeHuman's own face targets. Writes face_targets.json, read by body.py. Head scale and height stay free as picture alignment only; proportions count."""
import json, sys
import numpy as np
from scipy.optimize import lsq_linear
import body
from mh import *
FT = P / 'scripts/face_targets.json'; X, F, J, names, W = body.build(face=False); T = json.loads((P / 'scripts/shape.json').read_text()); V, _ = shaped(T)
K = np.ptp(X[:, 2][X[:, 2] > 1.55]) / np.ptp(V[:NB, 2][(X[:, 2] > 1.55)]); ID = json.loads((P / 'scripts/face_ids.json').read_text()); R1 = np.array(ID['R1']); ST, CORNER, PEAK, WING = ID['HALF'][0], ID['HALF'][14], ID['RIM_U'][3], ID['WING']; eye = X[R1].mean(0)
A_ = smoother(NB, F); ring = np.unique(np.nonzero(A_[ST])[1]); mid = np.nonzero((np.abs(X[:, 0]) < 1e-4) & (X[:, 2] > 1.40) & (X[:, 1] < -.05))[0]; mid = mid[np.argsort(-X[mid, 2])]
N = normals(X, F); mid = [i for i in mid if N[i, 1] < .35 and not (abs(X[i, 2] - X[ST, 2]) < .02 and X[i, 1] > X[ST, 1] + .004)]                     # skin of the midline only, not the mouth cavity
import fast; _t = fast.cast(np.c_[np.full(len(mid), .0004), np.full(len(mid), -1.), X[mid, 2]], np.tile([0, 1., 0], (len(mid), 1)), X, tris(F), far=False); mid = [i for i, q in zip(mid, _t) if q - 1 > X[i, 1] - .0012]      # seen from the front
btw = lambda a, b: [i for i in mid if b < X[i, 2] < a]; y = lambda i: X[i, 1]; z = lambda i: X[i, 2]
nose = min(btw(eye[2] - .005, z(ST)), key=y); sub = max(btw(z(nose) - .004, z(ST) + .008), key=y); ul = min(btw(z(ST) + .011, z(ST) + .001), key=y); ll = min(btw(z(ST) - .001, z(ST) - .013), key=y)
dent = max(btw(z(ll) - .004, z(ll) - .02), key=y); chin = min(btw(z(dent) - .004, z(dent) - .035), key=y); nas = max(btw(eye[2] + .012, eye[2] - .012), key=y); bot = min((i for i in range(NB) if abs(X[i, 0]) < .004 and X[i, 2] > 1.38 and y(i) < y(chin) + .012), key=z)
print('eye', eye.round(4), {k: (v, X[v].round(3).tolist()) for k, v in dict(nose=nose, sub=sub, ul=ul, st=ST, ll=ll, dent=dent, chin=chin, nas=nas, bot=bot, wing=WING, corner=CORNER, peak=PEAK).items()})
ear = np.linalg.norm(target('l-ear-trans-up'), axis=1)[:NB] > 1e-6; S = 1 / 2965; S2 = 1 / 3272; Z = lambda py: eye[2] + (622 - py) * S; H = lambda px: px * S; L = []
def pt(i, x=None, z_=None, w=1.): [L.append((int(i), a, q, w)) for a, q in ((0, x), (2, z_)) if q is not None]
ri, ro = R1[X[R1, 0].argmin()], R1[X[R1, 0].argmax()]; pt(ri, H(44.5), Z(631)); pt(ro, H(128), Z(615), 1.2); up, lo_ = R1[X[R1, 2].argmax()], R1[X[R1, 2].argmin()]; pt(up, None, Z(603), 1.2); pt(lo_, None, Z(641), 1.2)
pt(WING, H(42), Z(722), 1.2); pt(sub, None, Z(743), 1.5); pt(nose, None, Z(711)); pt(CORNER, H(60), Z(799), 1.5); pt(ST, None, Z(799), 1.5); pt(PEAK, None, Z(774), 1.2); pt(bot, None, Z(912), 1.5)
near = lambda h: min((i for i in mid if z(i) > z(nose)), key=lambda i: abs(z(i) - h)); br_, gl_ = near((z(nas) + z(nose)) / 2), near(z(nas) + .013)
REL = [(ro, nose, .0446, .25)] + [(i, nose, (989 - px) * S2, 1.6) for i, px in {nas: 935, br_: 963, gl_: 943, sub: 943, ul: 950, ll: 941, dent: 918, chin: 924}.items()]
nm = sorted({'lr-' + n[2:] if n[:2] in ('l-', 'r-') else n for d in ('head', 'eyebrows', 'eyes', 'nose', 'mouth', 'chin', 'cheek') for n in (q.name[:-10] for q in (D / 'targets' / d).glob('*.target.gz'))})
bad = ('trans-in', 'trans-out', 'age', 'asym', 'head-angle', 'septum', 'compression', 'epicanthus', 'push', 'bag', 'dimples', 'laugh', 'cleft', 'triang', 'diamond', 'round', 'scale-depth', 'head-trans', 'head-back', 'philtrum', 'eyefold', 'fat', 'oval', 'cheek-volume', 'double')
nm = [n for n in nm if not any(b in n for b in bad) or n.startswith('nose-scale-depth') or n.startswith('lr-eye-trans')]; DT = {n: both(n)[:NB] * K for n in nm}; m = len(nm)
cap = {'eyebrows-trans-forward': .001, 'lr-cheek-bones-incr': .06, 'nose-greek-incr': .001, 'nose-hump-incr': .001, 'nose-curve-convex': .1, 'nose-nostrils-angle-down': .05, 'mouth-angles-up': .3}; hi = np.array([cap.get(n, .8) for n in nm]); L0 = list(L); x = np.zeros(m); reg = .007
for it in range(6):                                      # the vertices that make the outline of cheek and jaw are chosen again on every pass
    Y = X + sum(q * DT[n] for q, n in zip(x, nm)); NY = normals(Y, F); L = list(L0); e_ = Y[R1].mean(0)
    for py, px in ((660, 193), (700, 189), (740, 182), (780, 172), (800, 164), (820, 151), (840, 133), (860, 111), (880, 85), (900, 54)):
        h = e_[2] - (py - 622) * S; c = [i for i in range(NB) if abs(Y[i, 2] - h) < .006 and Y[i, 0] > 0 and not ear[i] and Y[i, 1] < (.02 if py < 745 else -.02 if py < 825 else -.05)]; pt(max(c, key=lambda i: Y[i, 0] - 1.5 * abs(Y[i, 2] - h)), H(px), None, .8)
    rows = [(q - X[i, a], w, [DT[n][i, a] for n in nm] + [X[i, a] - (eye[2] if a == 2 else 0), float(a == 2)]) for i, a, q, w in L] + [(q - (y(i) - y(j)), w, [DT[n][i, 1] - DT[n][j, 1] for n in nm] + [y(i) - y(j), 0.]) for i, j, q, w in REL]
    b = np.array([r[0] for r in rows]); w = np.array([r[1] for r in rows]); A = np.array([r[2] for r in rows]); M = np.vstack([A * w[:, None], np.c_[np.eye(m) * reg, np.zeros((m, 2))], [0] * m + [.15, 0]])
    s = lsq_linear(M, np.r_[b * w, np.zeros(m + 1)], bounds=(np.r_[np.zeros(m), -.08, -.04], np.r_[hi, .08, .04])).x; x = .5 * x + .5 * s[:m] if it < 5 else s[:m]
e = b - A @ s
print('picture scale', (1 + s[-2]).round(3), 'shift', s[-1].round(4)); print('error mm: before', np.abs(b * 1000).mean().round(2), 'after mean', np.abs(e * 1000).mean().round(2), 'max', np.abs(e * 1000).max().round(2)); print([(int(r[0]), 'xyz'[r[1]], v) for r, v in zip(L, (e * 1000).round(1).tolist())], (e[len(L):] * 1000).round(1).tolist())
out = {n: round(float(q), 3) for n, q in zip(nm, s) if q > .03}; HAND = json.loads((P / 'scripts/face_hand.json').read_text()) if (P / 'scripts/face_hand.json').exists() else {}
for n, q in HAND.items(): out[n] = round(out.get(n, 0) + q, 3)
FT.write_text(json.dumps({'targets': out}, indent=1)); print(len(out), out)
