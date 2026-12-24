"""armpit_gate.py: the relaxed armpit patch (close_cuffs.py) against every other triangle that shares no corner with it, each frame, before and after. blender -b -P armpit_gate.py --"""
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; o, n = (np.load(P / f'work/{d}/rig.npz') for d in ('frozen', 'closed')); c = np.load(P / 'work/clips.npz'); PT = np.array([str(x) for x in o['parts']]); T = o['f']; k = len(o['v'])
assert np.allclose(o['w'], n['w'][:k]); mv = np.linalg.norm(n['v'][:k] - o['v'], axis=1) > 1e-4; u, ix = np.unique(np.round(o['v'], 5), axis=0, return_inverse=True); ix = ix.ravel(); patch = mv[T].any(1); fp = PT[o['part'][T[:, 0]]]; print(int(mv.sum()), 'vertices,', int(patch.sum()), 'triangles, parts', sorted(set(fp[patch])))
rest = np.flatnonzero(~patch); pi = np.flatnonzero(patch); W = o['w']; nb = [set(ix[t].tolist()) for t in T]
def tree(X, F): a, i = np.unique(F, return_inverse=True); return BVHTree.FromPolygons(X[a].tolist(), i.reshape(-1, 3).tolist())
for clip in sorted({x.split('|')[0] for x in c.files}):
    R, p = c[clip + '|R'], c[clip + '|p']; line = []
    bent = dict(n); c0 = n['v'][:k][mv].mean(0); bent['v'] = n['v'].copy(); bent['v'][:k][mv] += np.array([-np.sign(c0[0]) * .25, 0, 0])      # control: the patch pushed 25 cm through the chest must be found
    for g in (o, n, bent):
        A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); V = g['v'][:k]; cnt = []; S = set()
        for f in range(len(R)):
            X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]; H = [(i, j) for i, j in tree(X, T[pi]).overlap(tree(X, T[rest])) if not nb[pi[i]] & nb[rest[j]]]; cnt.append(len(H)); S |= {str(fp[rest[j]]) for _, j in H}
        line.append(f'{sum(x > 0 for x in cnt)} frames, at most {max(cnt)} crossings (frame {int(np.argmax(cnt))}) {sorted(S)}')
    print(f'{clip}: before {line[0]} | after {line[1]} | control {line[2]}')
