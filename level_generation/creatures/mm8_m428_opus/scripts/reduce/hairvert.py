"""hairvert.py <in.glb> <out.glb> <level> [rounds]: closes the dots that hairdots.py counts by moving single hair vertices outward (never the dress, so no skin comes out): takes the hair triangles with the most dots, tries each corner 3 to 12 mm out, keeps the best, again."""
import sys, numpy as np; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import hairpoke as hp, hairdots as hd; from hairpoke import nn; from collections import Counter; from multiprocessing import get_context
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]; from splice_lods import compact; from build_actor_lods import write_glb
src, out, l = sys.argv[1:4]; hp.l = l; g, k, F, X, L = hp.prep(src); X0 = X.copy(); u, inv = np.unique(np.round(X, 4), axis=0, return_inverse=True); inv = inv.ravel(); H = F[np.char.startswith(L, 'Hair')]; hair = np.zeros(len(X), bool); hair[H.ravel()] = True; C = ('Running', 'Attack', 'Fidget', 'Death')
def put(X):
    n = 0
    for p in g.d['meshes'][k]['primitives']: m = g.d['accessors'][p['attributes']['POSITION']]['count']; p['attributes']['POSITION'] = g.add(X[n:n + m], 'VEC3', 5126, True); n += m
def look(clips=C):
    n, c = 0, Counter()
    for r in hd.scan(g, k, F, L, (150., 180., 210.), clips): n += r[3]; c.update(h for t, h in zip(r[5], r[6]) if L[t] != 'Skin' or X0[F[t]][:, 2].mean() < 0)
    return n, c
def trial(o): Y = X.copy(); s = (inv == o[0]) & hair; Y[s] += np.array(o[1]) * o[2]; put(Y); return look()[0], o, Y
best, c = look(); print('LOD' + l, 'start', best, flush=True)
for r in range(int(sys.argv[4]) if len(sys.argv) > 4 else 6):
    T = {}
    for h, _ in c.most_common(4):
        nrm = nn(X[H[h]][None])[0]
        for v in H[h]: T.setdefault(int(inv[v]), nrm)
    O = [(v, tuple(q), d) for v, q in T.items() for d in (.003, .007, .012)]
    if not O: break
    with get_context('fork').Pool(12) as pool: R = pool.map(trial, O, chunksize=1)
    n, o, Y = min(R, key=lambda t: t[0])
    if n > best * .985: break
    X = Y; put(X); best, c = look(); print('LOD' + l, 'round', r + 1, best, 'mm', o[2] * 1000, flush=True)
put(X); q = np.linalg.norm(X - X0, axis=1) * 1000; print('LOD' + l, 'moved', int((q > .01).sum()), 'hair corners, at most mm', round(q.max(), 1), 'all clips', look(hp.CL)[0]); write_glb(Path(out), g.d, bytes(compact(g.d, g.B)))
