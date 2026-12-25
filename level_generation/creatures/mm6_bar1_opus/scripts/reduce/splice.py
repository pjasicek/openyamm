"""splice.py: the approved lists of work/reduce/final with the last corrections -> work/reduce/last and last.json: LOD1 fur cuffs (spots.py fur), LOD2 front locks of the old LOD2, LOD3 plus the hip skin (spots.py hip). Every other triangle stays the same."""
import json; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[2]; W = P / 'work/reduce'; O = W / 'last'; O.mkdir(exist_ok=True); g = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in g['parts']]); G = [np.load(P / f'work/frozen/geo_{w}.npz') for w in ('Body', 'Head')]; lab = np.concatenate([PN[q['part']] for q in G]).astype(str); nB = len(G[0]['part']); comp = np.load(W / 'spots/shells.npz')['comp']
rd = lambda f: (lambda z: z[z.files[0]])(np.load(f)); src = lambda t: t[:, 4] + nB * (t[:, 0] == 1); LOCKS = [102, 105, 107, 114, 115, 116, 117, 118]
def put(l, T): T = T[np.lexsort((T[:, 4], T[:, 0]))]; np.savez(O / f'{l}.npz', **{f'tris_{len(T)}': T}); J[l]['n'] = len(T); print(l, len(T))
J = json.loads((P / 'scripts/reduce/final.json').read_text())
a, f = rd(W / 'final/LOD1.npz'), rd(W / 'spots/fur.npz'); put('LOD1', np.r_[a[~np.char.startswith(lab[src(a)], 'Fur')], f])
a, o = rd(W / 'final/LOD2.npz'), rd(P / 'work/lod/LOD2.npz'); put('LOD2', np.r_[a[~np.isin(comp[src(a)], LOCKS)], o[np.isin(comp[src(o)], LOCKS)]])
put('LOD3', np.r_[rd(W / 'final/LOD3.npz'), rd(W / 'spots/hip.npz')])
for k in ('S0', 'S1', 'S2', 'S3'): (O / f'{k}.npz').write_bytes((W / f'final/{k}.npz').read_bytes())
J['LOD1']['push'] = json.loads((P / 'scripts/reduce/push.json').read_text()) if (P / 'scripts/reduce/push.json').exists() else []; (P / 'scripts/reduce/last.json').write_text(json.dumps(J, indent=1) + '\n')
