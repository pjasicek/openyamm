"""pweights.py <glb> <mode lod1|own1|shadow> <out.npz>: weight, lock, drop and never-seen flags per triangle for ../mm6_lch_opus/scripts/reduce/qem.py, by the garment parts of work/rig.npz.
lod1: LOD0 itself reduced to a new LOD1. own1: the installed LOD1 reduced itself. shadow: the outline only. A fourth argument, json: "w" weights, "lock" parts, "only" number of the material part to keep (the other is dropped). Round things at LOD1 (scarf, moustache, hair at the nape, collar) count more than flat cloth."""
import json, sys; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(P.parent / 'mm6_lch_opus/scripts/reduce')); from skin import load, acc
glb, mode, out = sys.argv[1:4]; d, B = load(glb); g = np.load(P / 'work/rig.npz'); N = np.array([str(x) for x in g['parts']]); PN = N[g['part'][g['f'][:, 0]]]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); V = g['v'] @ C.T; T3 = V[g['f']]; tr = cKDTree(T3.mean(1)); fn = lambda t: (lambda n: n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12))(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); FN = fn(T3)
def part(X, F):
    t = X[F]; n = fn(t); D, i = tr.query(t.mean(1), k=4); return PN[i[np.arange(len(t)), (D + 2e-3 * ((FN[i] * n[:, None]).sum(2) < 0)).argmin(1)]]
if __name__ == '__main__':
    base = d['nodes'][next(i for i, n in enumerate(d['nodes']) if 'mesh' in n)]['mesh']; m = next(x for x in d['meshes'] if x['name'] == d['meshes'][base]['name'] + ('' if mode == 'lod1' else '_LOD1')); W, L, D, K, FR = [], [], [], [], []
    TAB = dict(lod1=dict(Hand=6, Skin=2, Eye=4, Patch=3, Moustache=5, Scarf=4, Earring=2, Collar=2, Hook=3, Cuff=2, Boot=1.6, Sash=1.5, Tail=2, Knot=1.5, Belt=2, Buckle=2, Strap=2), own1=dict(Hand=6, Skin=2, Eye=4, Patch=3, Moustache=5, Scarf=4, Earring=2, Collar=2, Hook=3, Cuff=2, Boot=1.6, Sash=1.5, Tail=2, Knot=1.5, Belt=2, Buckle=2, Strap=2),
               shadow=dict(Hand=3, Skin=1, Eye=.05, Patch=.1, Moustache=1, Scarf=2, Earring=.3, Hook=3, Cuff=2, Boot=1.5, Tail=1.5, Knot=.5, Belt=.3, Buckle=.1, Strap=.1, Sash=1))[mode]
    J = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}; TAB.update(J.get('w', {})); LOCK = tuple(J.get('lock', ['Eye'] if mode != 'shadow' else [])); 
    for p in m['primitives']:
        X, F = acc(d, B, p['attributes']['POSITION']).astype(float), acc(d, B, p['indices']).reshape(-1, 3).astype(int); n = part(X, F); y = X[F].mean(1)[:, 1]; w = np.ones(len(F))
        for k, v in TAB.items(): w[np.char.startswith(n.astype(str), k)] = v
        W.append(w); L.append(np.char.startswith(n.astype(str), LOCK[0]) if len(LOCK) == 1 else np.array([str(x).startswith(LOCK) for x in n]) if LOCK else np.zeros(len(F), bool)); D.append(np.full(len(F), J.get('only') is not None and J['only'] != len(W) - 1)); K.append(n); FR.append(np.zeros(len(F), bool))
    n = np.concatenate(K).astype(str); np.savez(out, w=np.concatenate(W), lock=np.concatenate(L), drop=np.concatenate(D), free=np.concatenate(FR), name=n); u, c = np.unique(n, return_counts=True); print(mode, m['name'], 'locked', int(np.concatenate(L).sum()), 'of', len(n), dict(zip(u.tolist(), c.tolist())))
