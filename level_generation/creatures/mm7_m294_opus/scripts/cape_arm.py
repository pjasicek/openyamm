"""cape_arm.py [rig.npz]: how deep the long cape lies inside the arms, every clip and frame (mm), measured on points spread over the cape's triangles against the sleeve of the right and left arm."""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; c = np.load(P / 'work/clips.npz'); B = np.array([(1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (1, 0, 0), (0, 1, 0), (0, 0, 1)])
def load(f): return np.load(f)
def skin(g, clip, f, i):
    Rm = np.einsum('jab,jcb->jac', c[clip + '|R'][f], g['R']); t = c[clip + '|p'][f] - np.einsum('jab,jb->ja', Rm, g['pos']); w = g['w'][i]; M = np.einsum('vj,jab->vab', w, Rm); return np.einsum('vab,vb->va', M, g['v'][i]) + w @ t, M
def sets(g):
    PN = [str(x) for x in g['parts']]; N = [str(x) for x in g['names']]; out = {}; f = g['f']; pf = g['part'][f[:, 0]]
    for s in 'LR':
        arm = [j for j, n in enumerate(N) if n.startswith(f'B_{s}_') and any(k in n for k in ('Arm', 'Fore', 'Upper', 'Elbow', 'Twist', 'Hand'))]; W = g['w'][:, arm].sum(1); out[s] = f[(pf == PN.index('Tunic')) & (W[f].min(1) > .6)]
    return f[pf == PN.index('Cape')], out
def inside(X, V, F):
    """depth (m) of points inside the closed-ish tube V, F: behind the nearest face, only where the foot point lies on the tube"""
    t = V[F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; s = np.einsum('kb,fba->kfa', B, t).reshape(-1, 3); d, i = cKDTree(s).query(X, k=12); fi = i % len(F); h = np.einsum('nka,nka->nk', X[:, None] - s[i], n[fi]); return np.where((h < 0).mean(1) > .7, -np.min(np.where(h < 0, -h, 9), 1) * -1, 0) * (d[:, 0] < .06), n[fi[:, 0]]
if __name__ == '__main__':
    g = load(sys.argv[1] if len(sys.argv) > 1 else P / 'work/rig.npz'); g = {k: g[k] for k in g.files}; print([n for n in map(str, g['names']) if n.startswith('B_R_') and 'Finger' not in n]); cf, arms = sets(g)
    for s, af in arms.items():
        ci, ai = np.unique(cf), np.unique(af); mc, ma = np.full(len(g['v']), -1), np.full(len(g['v']), -1); mc[ci] = range(len(ci)); ma[ai] = range(len(ai)); print('arm', s, 'faces', len(af))
        for clip in ('Standing', 'Walking', 'Jog', 'Cast', 'Hit', 'Fidget', 'Death', 'Dead'):
            r = []
            for f in range(len(c[clip + '|R'])):
                C, _ = skin(g, clip, f, ci); A, _ = skin(g, clip, f, ai); X = np.einsum('kb,fba->kfa', B, C[mc[cf]]).reshape(-1, 3); d, _ = inside(X, A, ma[af]); r.append((d.max() * 1e3, int((d > .001).sum()), X[d.argmax()].round(2).tolist()))
            k = max(range(len(r)), key=lambda q: r[q][0]); print(f'  {clip:9s} deepest {r[k][0]:5.1f} mm at frame {k}, points {r[k][1]}, place {r[k][2]}; frames touching {sum(q[0] > 1 for q in r)} of {len(r)}; first frame {r[0][0]:.1f}')
