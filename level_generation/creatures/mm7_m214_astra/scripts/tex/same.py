"""same.py: near mesh, weights and clips of the painted GLB against the accepted grey GLB (review/stop_a)"""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent)); from ren import *
A, B = (G('', p) for p in (P / 'review/stop_a/mm7_m214_astra.glb', P / 'work/cand/mm7_m214.glb'))
def tri(g):
    v, f, n, j, w = geom(g); t = v[f].reshape(-1, 9); nm = [g.n[i]['name'] for i in g.j['skins'][0]['joints']]; W = np.zeros((len(v), len(nm))); np.add.at(W, (np.arange(len(v))[:, None], j), w); o = np.argsort(nm); return t, W[f][:, :, o], sorted(nm)
a, b = tri(A), tri(B); from scipy.spatial import cKDTree
d, i = cKDTree(np.sort(b[0].reshape(-1, 3, 3), 1).reshape(-1, 9)).query(np.sort(a[0].reshape(-1, 3, 3), 1).reshape(-1, 9)); print('triangles', len(a[0]), len(b[0]), 'largest difference of a triangle mm', round(d.max() * 1000, 4), 'different partners', len(np.unique(i))); print('joints equal', a[2] == b[2], 'mean weights per triangle, largest difference', np.abs(a[1].mean(1) - b[1].mean(1)[i]).max().round(4))
for c in A.j['animations']:
    n = c['name']; (ta, wa), (tb, wb) = A.world(n), B.world(n); print(n, 'keys', len(ta), len(tb), 'largest difference mm', round(max(np.abs(wa[k][:, :3, 3] - wb[k][:, :3, 3]).max() for k in wa) * 1000, 4) if len(ta) == len(tb) else 'LENGTH')
