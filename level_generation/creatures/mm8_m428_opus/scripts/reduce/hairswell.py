"""hairswell.py <in.glb> <out.glb> <level> <mm,mm,...>: her hair of one level a little larger, every hair vertex moved along the hair's own normal by the best of the given distances (fewest dot pixels of hairdots.py). Positions only."""
import sys, numpy as np; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import hairpoke as hp, hairdots as hd; from multiprocessing import get_context
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]; from splice_lods import compact; from build_actor_lods import write_glb
src, out, l = sys.argv[1:4]; hp.l = l; g, k, F, X, L = hp.prep(src); X0 = X.copy(); ih = np.char.startswith(L, 'Hair'); hair = np.zeros(len(X), bool); hair[F[ih].ravel()] = True; H = F[ih & ~np.char.endswith(L, '_in')]; u, inv = np.unique(np.round(X, 4), axis=0, return_inverse=True); inv = inv.ravel(); N = np.zeros((len(u), 3)); q = np.cross(X[H[:, 1]] - X[H[:, 0]], X[H[:, 2]] - X[H[:, 0]])
for i in range(3): np.add.at(N, inv[H[:, i]], q)
N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); N = N[inv] * hair[:, None]
def put(X):
    n = 0
    for p in g.d['meshes'][k]['primitives']: m = g.d['accessors'][p['attributes']['POSITION']]['count']; p['attributes']['POSITION'] = g.add(X[n:n + m], 'VEC3', 5126, True); n += m
def count(mm): put(X0 + N * mm / 1000); return sum(r[3] for r in hd.scan(g, k, F, L, (150., 180., 210.))), mm
with get_context('fork').Pool(8) as pool: r = pool.map(count, [float(x) for x in sys.argv[4].split(',')])
print('LOD' + l, r, 'best', min(r), flush=True); put(X0 + N * min(r)[1] / 1000); write_glb(Path(out), g.d, bytes(compact(g.d, g.B)))
