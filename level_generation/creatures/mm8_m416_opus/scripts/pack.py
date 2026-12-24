"""Step 3 preparation, numpy side: pack.py -> work/bake_in.npz: the game mesh (rig.npz, body parts only) with its normals and, for every game part, the detailed surface it is baked from (moved by warp.py like the game mesh). The Blender side is uv.py and bake.py."""
import json
from geo import *
import warp, normals
g = np.load(P / 'work/rig.npz'); PN = [str(x) for x in g['parts']]; B = int(g['body']); names = [str(x) for x in g['names']]; f = g['f'][g['f'][:, 0] < B]; out = dict(v=g['v'][:B], f=f, part=g['part'][:B], parts=g['parts'], w=g['w'][:B], names=g['names'])
S = {k: Mesh.load(P / f'work/{k}.npz').p for k in ('head', 'garments', 'headgear')}; ALL = {n: (k, n) for k in S for n in S[k]}; ALL['Head'] = ('head', 'Skin')
low = Mesh.load(P / 'work/low.npz'); N = np.zeros((B, 3)); miss = []; off = {}
def src(n):
    if n.startswith('Eye.'): return [('head', q + n[3:]) for q in ('White', 'Iris', 'Pupil')]
    if n == 'Hair': return [('headgear', q) for q in S['headgear'] if q.startswith('Hair.')]
    if n == 'Vest': return [('garments', q) for q in S['garments'] if q == 'Vest' or q.startswith('Vest.rim')]
    return [ALL[n]] if n in ALL else []
for i, n in enumerate(PN):
    idx = np.nonzero(g['part'][:B] == i)[0]
    if not len(idx): continue
    fi = f[g['part'][f[:, 0]] == i]; m = np.full(B, -1); m[idx] = np.arange(len(idx)); N[idx] = normals.part(n, g['v'][idx], m[fi]); q = src(n)
    if not q: miss.append(n); continue
    V, F, k = [], [], 0
    for a, b in q: v, h, _ = S[a][b]; h = tri(np.asarray(h) if isinstance(h, np.ndarray) else h); V.append(warp.part(n if n.startswith('Head') else b, np.asarray(v))); F.append(h + k); k += len(v)
    V, F = np.vstack(V), np.vstack(F); d = Tree(V, F).near(g['v'][idx])[0]; off[n] = [round(1000 * float(np.percentile(d, x)), 1) for x in (50, 95, 100)]; out['H|' + n + '|v'] = V.astype('f4'); out['H|' + n + '|f'] = F.astype('i4')
out['n'] = N; np.savez(P / 'work/bake_in.npz', **out); print('no detailed source (keep flat):', miss); print('game mesh off the detailed one, mm (50, 95, 100 %):', off)
