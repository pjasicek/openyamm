"""Fits the face to the head masters: landmarks of the base mesh (fixed vertex numbers) against points measured on the front and side pictures, least squares over
MakeHuman's own face targets (each between 0 and 1). Writes scripts/face_targets.json. Venv python (scipy). Heights in metres on the 1.70 m figure."""
import gzip, json, os, sys
from pathlib import Path
import numpy as np
from scipy.optimize import lsq_linear
P = Path(__file__).resolve().parents[1]; D = Path('/home/pjasicek/.config/blender/5.2/extensions/blender_org/mpfb/data/targets')
z = np.load(P / 'work/neutral.npz'); V0 = z['v'][:13380].copy(); T = json.loads((P / 'scripts/shape.json').read_text())
def target(name):
    d = np.zeros((len(V0), 3))
    for l in gzip.open(next(D.glob(f'**/{name}.target.gz')), 'rt'):
        if l[0] != '#' and l.strip():
            i, a, b, c = l.split(); i = int(i)
            if i < len(d): d[i] = [float(a) * .1, -float(c) * .1, float(b) * .1]
    return d
def both(n): return target('l-' + n[3:]) + target('r-' + n[3:]) if n.startswith('lr-') else target(n)
K = (T['crown'] - T['sole']) / (V0[:, 2].max() - V0[:, 2].min()); V = V0.copy(); base = {}
for n, w in T['targets'].items(): V += w * both(n)
lo = V[:, 2].min(); K = (T['crown'] - T['sole']) / (V[:, 2].max() - lo); X = np.c_[V[:, 0], V[:, 1], V[:, 2] - lo] * K + [0, 0, T['sole']]; print('scale', K)
mid = np.nonzero((np.abs(X[:, 0]) < 1e-4) & (X[:, 2] > 1.3) & (X[:, 1] < -.03))[0]; mid = mid[np.argsort(-X[mid, 2])]
used = np.unique(z['f'][z['f'] >= 0]); used = used[used < 13380]; mid = [i for i in mid if i in set(used.tolist()) and not (1.36 < X[i, 2] < 1.53 and X[i, 1] > -.1265)]
ID = json.loads((P / 'scripts/face_ids.json').read_text()); R1 = ID['R1']; ST = ID['HALF'][0]; WING = ID['WING']; CORNER = ID['HALF'][14]; PEAK = ID['RIM_U'][3]
eye = X[R1].mean(0); print('checks', X[ST], X[WING], X[CORNER], X[PEAK]); print('eye', eye.round(4)); nose = min((i for i in mid if 1.40 < X[i, 2] < eye[2] - .005), key=lambda i: X[i, 1]); st = ST
low = [i for i in mid if X[i, 2] < X[st, 2] - .004 and X[i, 2] > X[st, 2] - .075]
print('midline', [(i, X[i, 1].round(4), X[i, 2].round(4)) for i in mid if X[i, 2] > 1.36][:60])
if '--look' in sys.argv: sys.exit()
between = lambda a, b: [i for i in mid if b < X[i, 2] < a]
sub = max(between(X[nose, 2] - .004, X[st, 2] + .008), key=lambda i: X[i, 1]); ul = min(between(X[st, 2] + .011, X[st, 2] + .001), key=lambda i: X[i, 1]); ll = min(between(X[st, 2] - .001, X[st, 2] - .013), key=lambda i: X[i, 1])
dent = max(between(X[ll, 2] - .004, X[ll, 2] - .02), key=lambda i: X[i, 1]); chin = min(between(X[dent, 2] - .004, X[dent, 2] - .035), key=lambda i: X[i, 1]); nas = max(between(eye[2] + .012, eye[2] - .012), key=lambda i: X[i, 1])
cb = [i for i in used if abs(X[i, 0]) < .004 and X[i, 2] > 1.33 and X[i, 1] < X[chin, 1] + .012]; bot = min(cb, key=lambda i: X[i, 2]); print(dict(nose=nose, sub=sub, ul=ul, ll=ll, dent=dent, chin=chin, nas=nas, bot=bot))
ear = np.linalg.norm(target('l-ear-trans-up'), axis=1) > 1e-5; ink = lambda i, o: np.linalg.norm(X[i, [0, 2]] - o)
F = lambda px, py: (abs(px - 627) / 3175, 1.70 - (py - 18) / 3175)       # front picture
L = []                                                   # vertex, axis, wanted, weight
def pt(i, x=None, y=None, z_=None, w=1.0): [L.append((int(i), a, q, w)) for a, q in ((0, x), (1, y), (2, z_)) if q is not None]
r = np.array(R1); ri, ro = r[X[r, 0].argmin()], r[X[r, 0].argmax()]; pt(ri, *[F(573, 694)[0]], None, F(573, 694)[1]); pt(ro, F(496, 687)[0], None, F(496, 687)[1])
pt(WING, F(564, 778)[0], None, F(564, 778)[1], 1.2); pt(sub, None, None, F(0, 806)[1], 1.5); pt(nose, None, None, F(0, 768)[1]); pt(CORNER, F(544, 884)[0], None, F(544, 884)[1], 1.5); pt(st, None, None, F(0, 879)[1], 1.5); pt(PEAK, None, None, F(0, 846)[1], 1.2); pt(bot, None, None, F(0, 1016)[1], 1.5)
nt = -(.0 - X[nose, 1]); S = 1 / 2955
prof = {nas: 975, sub: 984, ul: 997, ll: 992, dent: 968, chin: 971}
near = lambda h: min((i for i in mid if X[i, 2] > X[nose, 2]), key=lambda i: abs(X[i, 2] - h)); br_, gl_ = near((X[nas, 2] + X[nose, 2]) / 2 + .001), near(X[nas, 2] + .015)
REL = [(br_, nose, (1012 - 995) * S, 1.6), (gl_, nose, (1012 - 980) * S, 1.4), (ro, nose, .036, .6)] + [(i, nose, (1012 - x) * S, 1.6) for i, x in prof.items()]        # depth behind the tip of the nose, from the side picture
for py, px in ((700, 414), (800, 418), (850, 428), (884, 438), (930, 460), (960, 482), (990, 520)):       # outline of cheek and jaw
    zz = F(0, py)[1] + .011; c = [i for i in used if abs(X[i, 2] - zz) < .006 and X[i, 0] > 0 and not ear[i] and X[i, 1] < (-.03 if py < 900 else -.06)]; i = max(c, key=lambda i: X[i, 0] - 2 * abs(X[i, 2] - zz)); pt(i, F(px, 0)[0], None, None, .8)
names = [n[:-10] for d in ('head', 'eyebrows', 'eyes', 'nose', 'mouth', 'chin', 'cheek') for n in sorted(os.listdir(D / d)) if n.endswith('.target.gz')]; names = sorted({'lr-' + n[2:] if n[:2] in ('l-', 'r-') else n for n in names}); bad = ('trans-in', 'trans-out', 'age', 'asym', 'head-angle', 'septum', 'compression', 'epicanthus', 'push', 'bag', 'dimples', 'laugh', 'cleft', 'triang', 'diamond', 'scale-depth', 'head-trans', 'philtrum', 'eyefold')
names = [n for n in names if not any(b in n for b in bad) or n == 'nose-scale-depth-decr' or n == 'nose-scale-depth-incr' or n.startswith('lr-eye-trans')]
A = np.zeros((len(L) + len(REL), len(names))); b = np.zeros(len(A)); w = np.zeros(len(A)); DT = {n: both(n) * K for n in names}
for k, (i, a, q, ww) in enumerate(L): b[k] = q - X[i, a]; w[k] = ww; A[k] = [DT[n][i, a] for n in names]
for k, (i, j, q, ww) in enumerate(REL, len(L)): b[k] = q - (X[i, 1] - X[j, 1]); w[k] = ww; A[k] = [DT[n][i, 1] - DT[n][j, 1] for n in names]
G = np.zeros((len(A), 2)); HC = np.array([0, X[nose, 1] + .10, 1.34])      # free for the whole head: scale about the root of the neck, shift in height
for k, (i, a, q, ww) in enumerate(L): G[k] = [X[i, a] - HC[a], float(a == 2)]
for k, (i, j, q, ww) in enumerate(REL, len(L)): G[k, 0] = X[i, 1] - X[j, 1]
reg = float(next((a[4:] for a in sys.argv if a.startswith('reg=')), .0035)); m_ = len(names); M = np.vstack([np.c_[A, G] * w[:, None], np.c_[np.eye(m_) * reg, np.zeros((m_, 2))]]); s = lsq_linear(M, np.r_[b * w, np.zeros(m_)], bounds=(np.r_[np.zeros(m_), -.06, -.02], np.r_[np.ones(m_), .03, .02])); x = s.x[:m_]; g = s.x[m_:]; print('head scale', 1 + g[0], 'shift', g[1]); A = np.c_[A, G]; x_ = s.x
print('error mm before', (b * 1000).round(1).tolist(), '\nafter', ((b - A @ x_) * 1000).round(1).tolist()); out = {n: round(float(q), 3) for n, q in zip(names, x) if q > .03}; print(len(out), out); (P / 'scripts/face_targets.json').write_text(json.dumps({'head': {'scale': round(1 + g[0], 4), 'shift': round(g[1], 5), 'centre': HC.round(4).tolist()}, 'targets': out}, indent=1))
