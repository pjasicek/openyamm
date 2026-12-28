"""Step 1a: the statue's man. MakeHuman body (work/base.npz from dump_body.py) with shape targets, laid in the bind pose, every limb brought to the length and
thickness of the sprite (scripts/shape.json). -> work/body.npz (v, f, w, names) and work/body_joints.json. Metres, z up, he looks towards -y, +x is his left."""
from mh import *
S = json.loads((P / 'scripts/shape.json').read_text()); z = np.load(W / 'base.npz'); V = z['co'].astype(float).copy(); F = z['faces'].astype(int); tn = {str(n): i for i, n in enumerate(z['tn'])}
def tgt(n):
    if n.startswith('lr-'): return tgt('l-' + n[3:]) + tgt('r-' + n[3:])
    return z['T'][tn[n]] if n in tn else target(n, len(V))
for n, w in S['targets'].items(): V += w * tgt(n)
h = Human(V, F); A = {n: np.eye(3) for n in h.names}
def stretch(b, sl, s1, s2, front=(0, -1, 0)):              # along the bone, across it sideways, across it front to back; children move along
    a = h.T[b] - h.H[b]; L = a.copy(); a = unit(a); f = np.asarray(front, float); f = unit(f - a * (f @ a)); s_ = np.cross(a, f); R = np.c_[a, s_, f]; A[b] = R @ np.diag([sl, s1, s2]) @ R.T; d = h.G[b][:3, :3] @ (A[b] @ L - L); st = list(h.ch[b])
    while st: n = st.pop(); h.G[n][:3, 3] += d; st += h.ch[n]
for s, k in (('.L', 1), ('.R', -1)):
    q = S['pose']; r = np.radians; dv = lambda out, fwd: unit([k * math.tan(r(out)), -math.tan(r(fwd)), -1.])
    h.aim('upperarm01' + s, 'lowerarm01' + s, dv(*q['upper'])); h.aim('lowerarm01' + s, 'wrist' + s, dv(*q['lower'])); h.aim('wrist' + s, 'finger3-1' + s, dv(*q['hand']))
    h.aim('upperleg01' + s, 'lowerleg01' + s, dv(*q['thigh'])); h.aim('lowerleg01' + s, 'foot' + s, dv(*q['shin'])); t = h.head('toe2-1' + s) - h.head('foot' + s); h.aim('foot' + s, 'toe2-1' + s, [k * math.sin(r(q['toe'])) * np.hypot(*t[:2]), -math.cos(r(q['toe'])) * np.hypot(*t[:2]), -np.linalg.norm(t) * q['drop']])
def chain(b, *m): [stretch(x + s, *m) for x in b for s in ('.L', '.R')]
def mid(b, *m): [stretch(x, *m) for x in b]
for names, m in S['stretch']: (mid if names[0] in h.names else chain)(names, *m)
G = np.array([h.G[n] for n in h.names]); B = np.array([np.r_[np.c_[A[n], h.H[n] - A[n] @ h.H[n]], [[0, 0, 0, 1]]] for n in h.names]); M = np.einsum('vb,bij->vij', h.W, G @ B); M[h.W.sum(1) < .5] = np.eye(4)
X = np.einsum('vij,vj->vi', M, np.c_[h.V, np.ones(len(h.V))])[:, :3]; J = {n: [(G[i] @ np.r_[h.H[n], 1])[:3], (G[i] @ B[i] @ np.r_[h.T[n], 1])[:3]] for i, n in enumerate(h.names)}
g = z['g_body']; lo = X[g][:, 2].min(); K = S['crown'] / (X[g][:, 2].max() - lo); f_ = lambda p: (np.asarray(p) - [0, 0, lo]) * K; X = f_(X); J = {n: [f_(a).tolist(), f_(b).tolist()] for n, (a, b) in J.items()}
use = np.zeros(len(X), bool); use[g] = True; F_ = F[use[F].all(1)]; F_[F_[:, 3] == F_[:, 2], 3] = -1
np.savez_compressed(W / 'body.npz', v=X[:NB], f=F_, w=h.W[:NB], names=np.array(h.names)); (W / 'body_joints.json').write_text(json.dumps(J)); print('scale', round(K, 3), X[g].min(0).round(3), X[g].max(0).round(3))
for n in ('head', 'neck01', 'clavicle.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'toe2-1.L', 'spine05', 'spine04', 'spine03', 'spine02', 'spine01'): print(n, np.round(J[n][0], 3))
