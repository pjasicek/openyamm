"""Fits the face to the head masters: landmarks of the base mesh against points measured on the front and side pictures, least squares over MakeHuman's own face targets (each between 0 and 1).
Writes scripts/face_targets.json. Heights in metres on the 1.69 m figure. (Method of ../mm7_m154_opus, own measurements.)"""
from mh import *
from scipy.optimize import lsq_linear
z = np.load(W / 'neutral.npz'); V0 = z['v'][:NB].copy(); T = json.loads((P / 'scripts/shape.json').read_text()); both_ = lambda n: both(n, NB); V = V0.copy()
for n, w in T['targets'].items(): V += w * both_(n)
lo = V[:, 2].min(); K = (T['crown'] - T['sole']) / (V[:, 2].max() - lo); X = np.c_[V[:, 0], V[:, 1], V[:, 2] - lo] * K + [0, 0, T['sole']]; print('scale', K)
mid = np.nonzero((np.abs(X[:, 0]) < 1e-4) & (X[:, 2] > 1.33) & (X[:, 1] < -.03))[0]; mid = mid[np.argsort(-X[mid, 2])]; used = np.unique(z['f'][z['f'] >= 0]); used = used[used < NB]; us = set(used.tolist())
ID = json.loads((P / 'scripts/face_ids.json').read_text()); R1 = ID['R1']; ST = ID['HALF'][0]; WING = ID['WING']; CORNER = ID['HALF'][14]; PEAK = ID['RIM_U'][3]; eye = X[R1].mean(0); print('eye', eye.round(4), 'nose y', X[mid, 1].min().round(4)); fy = X[ST, 1]
mid = [i for i in mid if i in us and not (eye[2] - .118 < X[i, 2] < eye[2] + .04 and X[i, 1] > fy + .013)]; nose = min((i for i in mid if eye[2] - .06 < X[i, 2] < eye[2] - .005), key=lambda i: X[i, 1]); st = ST
between_ = lambda a, b: [i for i in mid if b < X[i, 2] < a]
sub = max(between_(X[nose, 2] - .004, X[st, 2] + .008), key=lambda i: X[i, 1]); ul = min(between_(X[st, 2] + .011, X[st, 2] + .001), key=lambda i: X[i, 1]); ll = min(between_(X[st, 2] - .001, X[st, 2] - .013), key=lambda i: X[i, 1])
dent = max(between_(X[ll, 2] - .004, X[ll, 2] - .02), key=lambda i: X[i, 1]); chin = min(between_(X[dent, 2] - .004, X[dent, 2] - .035), key=lambda i: X[i, 1]); nas = max(between_(eye[2] + .012, eye[2] - .012), key=lambda i: X[i, 1])
cb = [i for i in used if abs(X[i, 0]) < .004 and X[i, 2] > eye[2] - .13 and X[i, 1] < X[chin, 1] + .012]; bot = min(cb, key=lambda i: X[i, 2]); print(dict(nose=nose, sub=sub, ul=ul, ll=ll, dent=dent, chin=chin, nas=nas, bot=bot))
ear = np.linalg.norm(both_('lr-ear-trans-up'), axis=1) > 1e-5; EYE = 1.5235; SX, SF, SS = 4120., 3900., 3950.      # a longer, narrower face than the painted one, as on the sprite
F = lambda px, py: (abs(px - 633) / SX, EYE - (py - 478) / SF); L = []
def pt(i, x=None, z_=None, w=1.0): [L.append((int(i), a, q, w)) for a, q in ((0, x), (2, z_)) if q is not None]
r = np.array(R1); ri, ro = r[X[r, 0].argmin()], r[X[r, 0].argmax()]; pt(ri, *F(574, 491)); pt(ro, *F(464, 480)); pt(WING, *F(567, 622), 1.2); pt(sub, None, F(0, 657)[1], 1.5); pt(nose, None, F(0, 628)[1]); pt(CORNER, *F(536, 744), 1.5); pt(st, None, F(0, 735)[1], 1.5); pt(PEAK, None, F(0, 702)[1], 1.2); pt(bot, None, F(0, 913)[1], 1.5)
prof = {nas: 202, sub: 198, ul: 195, ll: 206, dent: 226, chin: 211}; near = lambda h: min((i for i in mid if X[i, 2] > X[nose, 2]), key=lambda i: abs(X[i, 2] - h)); br_, gl_ = near((X[nas, 2] + X[nose, 2]) / 2 + .001), near(X[nas, 2] + .015)
REL = [(br_, nose, (174 - 137) / SS, 1.6), (gl_, nose, (172 - 137) / SS, 1.4), (ro, nose, .042, .6)] + [(i, nose, (x - 137) / SS, 1.6) for i, x in prof.items()]
for py, px in ((480, 375), (540, 373), (580, 377), (640, 386), (700, 394), (760, 402), (800, 425), (840, 480), (870, 515), (890, 550)):       # outline of cheek and jaw
    zz = F(0, py)[1] + (X[ro, 2] - F(0, 480)[1]); c = [i for i in used if abs(X[i, 2] - zz) < .006 and X[i, 0] > 0 and not ear[i] and X[i, 1] < (-.03 if py < 740 else -.06) + (X[nose, 1] + .155)]; i = max(c, key=lambda i: X[i, 0] - 2 * abs(X[i, 2] - zz)); pt(i, F(px, 0)[0], None, .8)
names = [n[:-10] for d in ('head', 'eyebrows', 'eyes', 'nose', 'mouth', 'chin', 'cheek') for n in sorted(os.listdir(D / 'targets' / d)) if n.endswith('.target.gz')]; names = sorted({'lr-' + n[2:] if n[:2] in ('l-', 'r-') else n for n in names}); bad = ('trans-in', 'trans-out', 'age', 'asym', 'head-angle', 'septum', 'compression', 'epicanthus', 'push', 'bag', 'dimples', 'laugh', 'cleft', 'triang', 'diamond', 'scale-depth', 'head-trans', 'philtrum', 'eyefold')
names = [n for n in names if not any(b in n for b in bad) or n in ('nose-scale-depth-decr', 'nose-scale-depth-incr') or n.startswith('lr-eye-trans')]
A = np.zeros((len(L) + len(REL), len(names))); b = np.zeros(len(A)); w = np.zeros(len(A)); DT = {n: both_(n) * K for n in names}
for k, (i, a, q, ww) in enumerate(L): b[k] = q - X[i, a]; w[k] = ww; A[k] = [DT[n][i, a] for n in names]
for k, (i, j, q, ww) in enumerate(REL, len(L)): b[k] = q - (X[i, 1] - X[j, 1]); w[k] = ww; A[k] = [DT[n][i, 1] - DT[n][j, 1] for n in names]
G = np.zeros((len(A), 2)); HC = np.array([0, X[nose, 1] + .10, eye[2] - .150])
for k, (i, a, q, ww) in enumerate(L): G[k] = [X[i, a] - HC[a], float(a == 2)]
for k, (i, j, q, ww) in enumerate(REL, len(L)): G[k, 0] = X[i, 1] - X[j, 1]
reg, m_ = .0035, len(names); M = np.vstack([np.c_[A, G] * w[:, None], np.c_[np.eye(m_) * reg, np.zeros((m_, 2))]]); s = lsq_linear(M, np.r_[b * w, np.zeros(m_)], bounds=(np.r_[np.zeros(m_), -.06, -.02], np.r_[np.ones(m_), .05, .02])); g = s.x[m_:]; A = np.c_[A, G]
print('head scale', 1 + g[0], 'shift', g[1]); print('error mm before', (b * 1000).round(1).tolist(), '\nafter', ((b - A @ s.x) * 1000).round(1).tolist()); out = {n: round(float(q), 3) for n, q in zip(names, s.x) if q > .03}; print(len(out), out); (P / 'scripts/face_targets.json').write_text(json.dumps({'head': {'scale': round(1 + g[0], 4), 'shift': round(g[1], 5), 'centre': HC.round(4).tolist()}, 'targets': out}, indent=1))
