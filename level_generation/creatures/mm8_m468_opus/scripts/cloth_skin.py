"""Cloth of the trousers against the skin of the legs in the clips: how many points of the outer cloth lie inside the skin, how deep. cloth_skin.py <rig.npz> [clip ...]"""
import sys
from geo import *
import rt
r = rt.Rig(sys.argv[1]); C = np.load(P / 'work/clips.npz'); PN = [str(x) for x in r.g['parts']]; F = r.g['f']; pt = r.g['part'][F[:, 0]]; sk = F[pt == PN.index('Skin')]; tr = F[pt == PN.index('Trousers')]; ids = np.unique(tr)
key = np.unique(np.round(r.V * 1e5).astype(int), axis=0, return_inverse=True)[1].ravel(); e = np.r_[sk[:, [0, 1]], sk[:, [1, 2]], sk[:, [2, 0]]]; _, i, c = np.unique(np.sort(key[e], 1), axis=0, return_index=True, return_counts=True); bd = np.zeros(len(r.V), bool); bd[np.isin(key, key[e[i[c == 1]]])] = 1
arm = r.W[:, [i for n, i in r.ix.items() if any(q in n for q in ('Arm', 'Hand', 'Finger'))]].sum(1); legf = sk[(arm[sk].max(1) < .2)]; tw = np.concatenate([r.V[tr][:, [a, b]].mean(1) for a, b in ((0, 1), (1, 2), (2, 0))])
for n in sys.argv[2:] or ['Standing', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Cast', 'Hit', 'Death', 'Dead', 'Fidget']:
    R, p = C[n + '|R'], C[n + '|p']; fr = np.unique(np.linspace(0, len(R) - 1, min(len(R), 16)).astype(int)); X = r.skin(R[fr], p[fr]); w = []
    for k, x in enumerate(X):
        t = Tree(x, legf); q = np.r_[x[ids], x[tr].mean(1)]; own = np.r_[r.V[ids], r.V[tr].mean(1)]; d, i, pt_, b, nn = t.near(q); s = t.signed(q); ok = ~bd[t.f[i]].any(1) & (r.V[t.f[i]].mean(1)[:, 0] * own[:, 0] > 0) & (own[:, 2] < .95); s = np.where(ok, s, 1); w.append(((s < -.002).sum(), -s.min() * 1e3, own[s.argmin()].round(2).tolist(), int(fr[k])))
    a = max(w, key=lambda y: y[1]); print(f'{n:9s} points inside, worst frame {max(y[0] for y in w):4d} of {len(q)}, mean {np.mean([y[0] for y in w]):.0f}; deepest {a[1]:.0f} mm in frame {a[3]} at rest place {a[2]}')
