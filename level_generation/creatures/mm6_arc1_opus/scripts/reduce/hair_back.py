"""hair_back.py <model.glb> <installed.glb> <out.glb> <level>: the hair of that level (family Hair, outside and inside) becomes the installed level's own, face for face and vertex for vertex; the rest of the level stays."""
import sys, numpy as np; from pathlib import Path; from glblib import Glb; import hairpoke as hp
src, old, out, l = sys.argv[1:5]; hp.l = l; P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]; from splice_lods import compact; from build_actor_lods import write_glb
g, k, F, X, L = hp.prep(src); o, ko, Fo, Xo, Lo = hp.prep(old); n = a0 = b0 = f0 = e0 = 0
for p, q in zip(g.d['meshes'][k]['primitives'], o.d['meshes'][ko]['primitives']):
    A = {s: g.acc(i) for s, i in p['attributes'].items()}; Q = {s: o.acc(i) for s, i in q['attributes'].items()}; f = g.acc(p['indices']).reshape(-1, 3).astype(int); h = o.acc(q['indices']).reshape(-1, 3).astype(int); la = L[f0:f0 + len(f)]; lo = Lo[e0:e0 + len(h)]; f0 += len(f); e0 += len(h)
    if 'WEIGHTS_1' in Q and 'WEIGHTS_1' not in A:
        W = np.c_[Q['WEIGHTS_0'], Q['WEIGHTS_1']].astype(float); J = np.c_[Q['JOINTS_0'], Q['JOINTS_1']]; i = np.argsort(-W, 1)[:, :4]; W = np.take_along_axis(W, i, 1); W /= W.sum(1, keepdims=True); Q['WEIGHTS_0'] = W; Q['JOINTS_0'] = np.take_along_axis(J, i, 1)
    keep = f[~np.char.startswith(la, 'Hair')]; add = h[np.char.startswith(lo, 'Hair')]; a0 += len(f) - len(keep); b0 += len(add)
    if len(f) == len(keep) and not len(add): continue
    u, i = np.unique(keep, return_inverse=True); v, j = np.unique(add, return_inverse=True); I = np.r_[i.reshape(-1, 3), j.reshape(-1, 3) + len(u)]
    for s in A: z = g.d['accessors'][p['attributes'][s]]; w = np.r_[A[s][u], Q[s][v].astype(A[s].dtype)]; p['attributes'][s] = g.add(w, z['type'], z['componentType'], s == 'POSITION'); z.get('normalized') and g.d['accessors'][p['attributes'][s]].update(normalized=True)
    p['indices'] = g.add(I.reshape(-1, 1), 'SCALAR', 5123)
print(f'LOD{l}: hair {a0} -> {b0} (installed), level {len(F)} -> {len(F) - a0 + b0}'); write_glb(Path(out), g.d, bytes(compact(g.d, g.B)))
