"""shoulder_measure.py: skin round both shoulder joints, panel 1 against now, every frame of every clip and the look limits: how far edges are drawn out, and how thick the arm is close to the joint"""
from geo import *
def load(a, b): return dict(np.load(P / a)), np.load(P / b)
SETS = {'panel 1': load('work/before_panel2/rig.npz', 'work/before_panel2/clips.npz'), 'now': load('work/panel/rig.npz', 'work/panel/clips.npz')}
def run(g, c):
    nm = [str(x) for x in g['names']]; pn = [str(x) for x in g['parts']]; ix = {n: i for i, n in enumerate(nm)}; V, W, F = g['v'], g['w'], g['f'].astype(int); sk = g['part'] == pn.index('Skin'); o = {}
    for s in 'LR':
        S, E = g['pos'][ix[f'B_{s}_UpperArm']], g['pos'][ix[f'B_{s}_Forearm']]; near = sk & (np.linalg.norm(V - S, axis=1) < .20) & (V[:, 0] * (1 if s == 'L' else -1) > .06); f = F[near[F].all(1)]; e = np.unique(np.sort(np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1), axis=0); l0 = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1); e, l0 = e[l0 > .006], l0[l0 > .006]; own = np.flatnonzero(sk & (W[:, [i for i, x in enumerate(nm) if x.startswith((f'B_{s}_UpperArm', f'B_{s}_Delt'))]].sum(1) > .5) & (np.linalg.norm(V - S, axis=1) < .16))
        for n in sorted({k.split('|')[0] for k in c.files if k.endswith('|R')}):
            for k in range(len(c[n + '|R'])):
                R, p = c[n + '|R'][k], c[n + '|p'][k]; q = np.unique(e); M = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', M, g['pos']); X = np.zeros_like(V); X[q] = np.einsum('vj,jab,vb->va', W[q], M, V[q]) + W[q] @ t; r = np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1) / l0; o[(n, s, k)] = (np.percentile(r, 95), r.max(), (r > 2).mean() * 100)
    return o
A, B = (run(*SETS[k]) for k in SETS); print('share of edges drawn out to more than twice their length, %, and the 95th percentile of the stretch: worst frame of the clip, panel 1 -> now')
for n in sorted({k[0] for k in A}):
    for s in 'LR': a, b = (max((v[2], round(v[0], 2), k[2]) for k, v in o.items() if k[0] == n and k[1] == s) for o in (A, B)); print(f'{n:9s} {s}  {a[0]:5.1f} % p95 {a[1]:.2f} (f{a[2]})  ->  {b[0]:5.1f} % p95 {b[1]:.2f} (f{b[2]})')
