"""carry the 'from' landmark curves of m464's base over to this base (same MakeHuman topology)"""
import sys, json, math
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus/scripts')
from geo import *
M = P.parent / 'mm8_m464_opus'
def prep(pp, S):
    B = Mesh.load(pp / 'work/body.npz'); v, f, _ = B.p['Body']; ey = {s: B.p['Eye.' + s] for s in 'LR'}; E0 = {s: (e[0].min(0) + e[0].max(0)) / 2 for s, e in ey.items()}; ze = E0['L'][2]
    w = ss(ze + S['skull'][0], ze + S['skull'][1], v[:, 2]); bk = ss(-.02, .06, v[:, 1]); v = v.copy(); v[:, 0] *= 1 + w * (S['skull'][2] - 1); v[:, 1] += S['skull'][3] * bk * w
    for s_, k in (('L', 1), ('R', -1)): d = (v - E0[s_] - np.array([.003 * k, 0, 0])) / [.017, .06, .017]; v = v + np.outer(np.exp(-(d ** 4).sum(1)), np.array(S['eye']['move']) * [k, 1, 1] * 1e-3)
    for s_, k in (('L', 1), ('R', -1)): d = v - E0[s_] - np.array(S['eye']['move']) * [k, 1, 1] * 1e-3; v = v + d * ((S['eye']['r'] - 1) * np.exp(-((d / [.0215, .03, .0165]) ** 4).sum(1)))[:, None]
    return v, np.asarray(f), E0
S0 = json.loads((M / 'scripts/face.json').read_text()); v0, f0, E0 = prep(M, S0)
S1 = json.loads(json.dumps(S0)); S1['eye']['move'] = [float(sys.argv[1]), 0, 0]; v1, f1, E1 = prep(P, S1); assert (f0 == f1).all()
tip = v1[np.abs(v1[:, 0]) < .001]; i = tip[:, 1].argmin(); z0 = float(tip[i, 2]) ; t = tri(f0); T0 = Tree(v0, t)
k = .283e-3; K1 = .291e-3; out = {}
nt = v1[(np.abs(v1[:, 0]) < .003) & (v1[:, 2] < E1['L'][2])]; print('eye', E0['L'], E1['L'], 'tips', z0, S0['z0'])
Z1 = E1['L'][2] + (0) ; z0 = float(z0); print('eye py in my frame', 556 + (z0 - E1['L'][2]) / K1, 'eye hw', E1['L'][0] / K1)
for n, c in enumerate(S0['wrap']):
    q = np.array(c['from'], float); o = np.c_[(640 - q[:, 0]) * k, np.full(len(q), -.6), S0['z0'] - (q[:, 1] - 556) * k]; d, i, _ = T0.ray(o, [0, 1, 0]); h = o + np.outer(d, [0, 1, 0]); a, b, c_ = (v0[t[i, j]] for j in range(3))
    N = np.cross(b - a, c_ - a); den = (N * N).sum(1); w1 = (np.cross(c_ - h, a - h) * N).sum(1) / den; w2 = (np.cross(a - h, b - h) * N).sum(1) / den; w0 = 1 - w1 - w2
    m = v1[t[i, 0]] * w0[:, None] + v1[t[i, 1]] * w1[:, None] + v1[t[i, 2]] * w2[:, None]; out[n] = [[round(640 - x[0] / K1, 1), round(556 + (z0 - x[2]) / K1, 1)] for x in m]; print(c.get('name'), q[:3].tolist(), '->', out[n])
json.dump(dict(z0=z0, frm=out), open(P / 'work/from.json', 'w'))
sheet([view(v1, t, (.7, .55, .48), a, at=(0, -.06, 1.58), size=.27, res=800, persp=1.5) for a in ('front', 'left', 'tq')], 3, P / 'work/tmp/base_head.png')
