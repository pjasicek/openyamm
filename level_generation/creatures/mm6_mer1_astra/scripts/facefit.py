"""Claude round, head step 1: fits the CC0 MakeHuman head to the HD head masters (../mm6_mer1_rebuild_claude/references_head/01_front.png, 03_left.png), which agree with the native
sprite within 3 mm at this scale (eye to mouth 80 / 78 mm, eye to crease of the chin 127 / 125, brim 37 / 37). Least squares over the face targets, each 0 to 1.
Reads work/base.npz (dump_body.py), writes scripts/face_targets.json. Method of ../mm8_m456_opus, own measurements."""
from nb import *
from scipy.optimize import lsq_linear
z = np.load(W / 'base.npz'); tn = z['tn'].tolist(); TT = z['T']; NB = 13380; V0 = z['co'][:NB].astype(float); F0 = z['faces']; F0 = F0[(F0 < NB).all(1)]
def both(n): return TT[tn.index('l-' + n[3:])][:NB].astype(float) + TT[tn.index('r-' + n[3:])][:NB] if n.startswith('lr-') else TT[tn.index(n)][:NB].astype(float)
ID = json.loads((P / 'scripts/face_ids.json').read_text()); R1 = ID['R1']; EYE = 1.638; NOSEY = -.158
SF, SS, CX, EY = 3670., 3500., 636., 473.; F = lambda px, py: (abs(px - CX) / SF, EYE - (py - EY) / SF)
K = (121.5 / SF) / V0[R1][:, 0].mean(); X = V0 * K; X[:, 2] += EYE - X[R1][:, 2].mean(); ST = ID['HALF'][0]; WING = ID['WING']; CORNER = ID['HALF'][14]; PEAK = ID['RIM_U'][3]; eye = X[R1].mean(0); print('scale', K, 'eye', eye.round(4))
mid = np.nonzero((np.abs(X[:, 0]) < 1e-4) & (X[:, 2] > EYE - .26) & (X[:, 1] < eye[1] + .08))[0]; mid = mid[np.argsort(-X[mid, 2])]; used = np.unique(F0); fy = X[ST, 1]
mid = [i for i in mid if not (eye[2] - .135 < X[i, 2] < eye[2] + .04 and X[i, 1] > fy + .015)]; nose = min((i for i in mid if eye[2] - .07 < X[i, 2] < eye[2] - .005), key=lambda i: X[i, 1]); st = ST
bw = lambda a, b: [i for i in mid if b < X[i, 2] < a]
sub = max(bw(X[nose, 2] - .004, X[st, 2] + .009), key=lambda i: X[i, 1]); ul = min(bw(X[st, 2] + .013, X[st, 2] + .001), key=lambda i: X[i, 1]); ll = min(bw(X[st, 2] - .001, X[st, 2] - .015), key=lambda i: X[i, 1])
dent = max(bw(X[ll, 2] - .004, X[ll, 2] - .024), key=lambda i: X[i, 1]); chin = min(bw(X[dent, 2] - .004, X[dent, 2] - .040), key=lambda i: X[i, 1]); nas = max(bw(eye[2] + .014, eye[2] - .014), key=lambda i: X[i, 1])
bot = min((i for i in mid if X[i, 1] < X[chin, 1] + .016 and X[i, 2] > EYE - .16), key=lambda i: X[i, 2]); print(dict(nose=nose, sub=sub, ul=ul, ll=ll, dent=dent, chin=chin, nas=nas, bot=bot))
ear = np.linalg.norm(both('lr-ear-trans-up'), axis=1) > 1e-5; L = []
def pt(i, x=None, z_=None, w=1.0): [L.append((int(i), a, q, w)) for a, q in ((0, x), (2, z_)) if q is not None]
r = np.array(R1); ri, ro = r[X[r, 0].argmin()], r[X[r, 0].argmax()]; pt(ri, *F(705, 487)); pt(ro, *F(811, 484)); pt(WING, *F(708, 634), 1.4); pt(sub, None, F(0, 662)[1], 1.5); pt(nose, None, F(0, 612)[1]); pt(CORNER, *F(722, 766), 1.6); pt(st, None, F(0, 762)[1], 1.5); pt(PEAK, None, F(0, 729)[1], 1.2); pt(bot, None, F(0, 938)[1], 1.3); pt(chin, None, F(0, 868)[1], .8)
prof = {nas: 274, sub: 245, ul: 236, ll: 240, dent: 258, chin: 241}; near = lambda h: min((i for i in mid if X[i, 2] > X[nose, 2]), key=lambda i: abs(X[i, 2] - h)); br_, gl_ = near((X[nas, 2] + X[nose, 2]) / 2 + .001), near(X[nas, 2] + .017)
REL = [(br_, nose, (226 - 183) / SS, 1.6), (gl_, nose, (262 - 183) / SS, 1.4), (ro, nose, .054, .7)] + [(i, nose, (x - 183) / SS, 1.6) for i, x in prof.items()]
# The outline of cheeks and jaw is not fitted: no mix of targets is that broad (tried: a cube with corners). head.py lays it on sections measured on the sprite.
bad = ('trans-in', 'trans-out', 'age', 'asym', 'head-angle', 'septum', 'compression', 'epicanthus', 'push', 'bag', 'dimples', 'laugh', 'cleft', 'triang', 'diamond', 'scale-depth', 'head-trans', 'philtrum', 'eyefold', 'measure', 'neck-', 'head-', 'cheek-')
fam = ('head-', 'eyebrows-', 'eye-', 'nose-', 'mouth-', 'chin-', 'cheek-', 'neck-'); names = sorted({'lr-' + n[2:] if n[:2] in ('l-', 'r-') else n for n in tn if n[2 * (n[:2] in ('l-', 'r-')):].startswith(fam)})
names = [n for n in names if (not any(b in n for b in bad) or n in ('nose-scale-depth-decr', 'nose-scale-depth-incr') or n.startswith('lr-eye-trans')) and (not n.startswith('lr-') or 'r-' + n[3:] in tn)]
A = np.zeros((len(L) + len(REL), len(names))); b = np.zeros(len(A)); w = np.zeros(len(A)); DT = {n: both(n) * K for n in names}; PRE = {'head-fat-incr': .55, 'lr-cheek-volume-incr': .55, 'neck-double-incr': .5}; X = X + sum(q * both(n) * K for n, q in PRE.items())
for k, (i, a, q, ww) in enumerate(L): b[k] = q - X[i, a]; w[k] = ww; A[k] = [DT[n][i, a] for n in names]
for k, (i, j, q, ww) in enumerate(REL, len(L)): b[k] = q - (X[i, 1] - X[j, 1]); w[k] = ww; A[k] = [DT[n][i, 1] - DT[n][j, 1] for n in names]
G = np.zeros((len(A), 1))
for k, (i, a, q, ww) in enumerate(L): G[k] = float(a == 2)
reg, m_ = .0035, len(names); M = np.vstack([np.c_[A, G] * w[:, None], np.c_[np.eye(m_) * reg, np.zeros((m_, 1))]]); s = lsq_linear(M, np.r_[b * w, np.zeros(m_)], bounds=(np.r_[np.zeros(m_), -.03], np.r_[np.ones(m_), .03])); g = s.x[m_:]; A = np.c_[A, G]
print('shift', g, 'error mm before', (b * 1000).round(1).tolist(), '\nafter', ((b - A @ s.x) * 1000).round(1).tolist()); out = {n: round(float(q), 3) for n, q in zip(names, s.x) if q > .03}; print(len(out), out); DT |= {n: 0 for n in PRE}; out |= PRE
V = X + sum(q * DT[n] for n, q in out.items()) + [0, 0, g[0]]; V[:, 1] += NOSEY - V[nose, 1]; (P / 'scripts/face_targets.json').write_text(json.dumps({'scale': float(K), 'shift': float(g[0]), 'targets': out}, indent=1)); np.savez(W / 'body_head.npz', v=V, f=F0, nose=nose); print('eye now', V[R1].mean(0).round(4), 'nose', V[nose].round(4), 'back', V[(V[:, 2] > EYE)][:, 1].max().round(3), 'crown', V[:, 2].max().round(3))
if '--pic' in sys.argv:
    import shot; m = [(V, F0, 'body')]; shot.save(shot.hcat([shot.small(shot.view(m, shot.DIR[d], center=(0, -.03, EYE - .05), wide=.36, h=1300)) for d in ('front', 'q', 'left', 'back')]), W / 'tmp/fit.png')
