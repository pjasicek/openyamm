"""UVs of the vest's tufts: each lies on the painted hide just inside the edge it grows from (mirrored inwards, shortened where the chart ends), so no island of its own is needed. -> work/frozen/tuftuv.npz (f, uv, n per corner)"""
from geo import *
import raster, sets
g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / 'work/frozen/geo_Body.npz'); PN = [str(x) for x in g['parts']]; V, F = g['v'].astype(float), g['f']; ti = PN.index('Tufts'); f = F[g['part'][F[:, 0]] == ti]; v0 = np.flatnonzero(g['part'] == ti); root = np.load(P / 'work/frozen/tufts.npz')['root']; root = {int(i): r for i, r in zip(v0, root)}
k = q['lab'].astype(str) == 'Vest'; T3 = V[q['f'][k]]; U3 = q['uv'].reshape(-1, 3, 2)[k] * [1, -1] + [0, 1]; N3 = q['n'].reshape(-1, 3, 3)[k]; T = Tree(T3.reshape(-1, 3), np.arange(3 * len(T3)).reshape(-1, 3)); R = raster.load('Body', 2048); own = (R['part'] == sets.NAMES.index('Vest'))
adj = {}      # tufts as connected pieces
par = {int(i): int(i) for i in v0}
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for a in f: [par.__setitem__(find(int(a[i])), find(int(a[0]))) for i in (1, 2)]
for i in v0: adj.setdefault(find(int(i)), []).append(int(i))
uv, no, short = {}, {}, []
for idx in adj.values():
    r = root[idx[0]]; d, t, p, w, n = T.near(r[None]); t = int(np.ravel(t)[0]); n = np.ravel(n); tri3, tuv = T3[t], U3[t]; c = tri3.mean(0); e1, e2 = tri3[1] - tri3[0], tri3[2] - tri3[0]; M = np.linalg.pinv(np.stack([e1, e2], 1)); X = V[idx]; far = np.linalg.norm(X - r, axis=1); axis = un(X[far.argmax()] - r); axis = un(axis - n * (axis @ n)); inn = un(c - r); inn = un(inn - n * (inn @ n)); al = (X - r) @ axis; sd = np.cross(n, axis); si = np.cross(n, inn); cr = (X - r) @ sd
    for s in (1., .8, .6, .45, .3, .2, .1, .05):
        Y = r + np.outer(.004 + np.maximum(al, 0) * s, inn) + np.outer(cr * max(s, .3), si); ab = (M @ (Y - tri3[0]).T).T; u = tuv[0] + ab[:, :1] * (tuv[1] - tuv[0]) + ab[:, 1:] * (tuv[2] - tuv[0]); px = np.clip((u * 2048).astype(int), 0, 2047); ok = own[px[:, 1], px[:, 0]] & (np.linalg.norm(R['pos'][px[:, 1], px[:, 0]] - Y, axis=1) < .02)
        if ok.all(): break
    else: u = np.repeat((tuv.mean(0))[None], len(idx), 0) + (u - u.mean(0)) * .3
    short.append(s)
    for i, x in zip(idx, u): uv[i] = x * [1, -1] + [0, 1]; no[i] = n
fn = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); NC = np.array([[no[int(i)] for i in t] for t in f]); NC *= np.where((fn * NC[:, 0]).sum(1) >= 0, 1, -1)[:, None, None]
UV = np.array([[uv[int(i)] for i in t] for t in f])
if 'Cap' in PN:      # the lids in the trouser legs: a speck of the nearest lining each
    c_ = F[g['part'][F[:, 0]] == PN.index('Cap')]; k2 = q['lab'].astype(str) == 'TrousersIn'; T2 = Tree(V[q['f'][k2]].reshape(-1, 3), np.arange(3 * k2.sum()).reshape(-1, 3)); U2 = q['uv'].reshape(-1, 3, 2)[k2]; m_ = V[c_].mean(1); rim = V[c_][:, 1:].mean(1); j_ = T2.near(rim)[1]; ce = U2[j_].mean(1, keepdims=True); UC = ce + (U2[j_] - ce) * .5; nc = un(np.cross(V[c_[:, 1]] - V[c_[:, 0]], V[c_[:, 2]] - V[c_[:, 0]])); f = np.vstack([f, c_]); UV = np.concatenate([UV, UC]); NC = np.concatenate([NC, np.repeat(nc[:, None], 3, 1)])
np.savez(P / 'work/frozen/tuftuv.npz', f=f, uv=UV, n=NC); print('tufts', len(adj), 'triangles', len(f), 'share of the hide used', np.round(np.percentile(short, [5, 25, 50, 75]), 2))
