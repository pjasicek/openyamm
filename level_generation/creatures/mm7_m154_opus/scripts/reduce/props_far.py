"""props_far.py <before glb> <out glb> <LOD1> <LOD2> <LOD3>: far levels of bow or arrow with fewer triangles. Collapses the INSTALLED mesh of each level (posed.py: kept vertices are original ones, a cut of the layout
only moves along the cut), so the shared atlas and its pictures stay and LOD0 is not touched. 0 = keep the level. Tips and nocks weigh much more. Old accessors stay in the file only when still used."""
import sys, numpy as np
from pathlib import Path
S = Path(__file__).resolve().parent; sys.path[:0] = [str(S), str(S.parent)]
from glblib import Glb
sys.path.insert(0, str(S.parents[2] / 'lod_repair_claude/scripts')); import posed
from transfer_textures import closest_on_triangles
src, out, *want = sys.argv[1:]; g = Glb(src); un = lambda n: n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-14); c2 = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]; bow = 'bow' in Path(src).name
for l, k in enumerate(map(int, want), 1):
    p = g.d['meshes'][l]['primitives'][0]; at = p['attributes']; X, N, U = (g.acc(at[a]).astype(float) for a in ('POSITION', 'NORMAL', 'TEXCOORD_0')); f = g.acc(p['indices']).reshape(-1, 3).astype(int)
    if not k or k >= len(f): print(g.d['meshes'][l]['name'], len(f), 'kept'); continue
    v, inv = np.unique(np.round(X, 5), axis=0, return_inverse=True); inv = inv.reshape(-1); fw = inv[f]; e = {}
    for t in range(len(f)):
        for a in range(3): s = sorted(((fw[t, a], f[t, a]), (fw[t, (a + 1) % 3], f[t, (a + 1) % 3]))); e.setdefault((int(s[0][0]), int(s[1][0])), []).append((s[0][1], s[1][1]))
    seams = [q for q, z in e.items() if len(z) == 2 and np.abs(U[z[0][0]] - U[z[1][0]]).max() + np.abs(U[z[0][1]] - U[z[1][1]]).max() > 1e-5]
    # charts: triangles joined over edges that are not cuts
    par = list(range(len(f))); own = {}
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for t in range(len(f)):
        for a in range(3): s = tuple(sorted((int(fw[t, a]), int(fw[t, (a + 1) % 3])))); own.setdefault(s, []).append(t)
    cut = set(seams)
    for s, z in own.items():
        if s not in cut and len(z) == 2: par[root(z[0])] = root(z[1])
    lab = np.array([root(i) for i in range(len(f))]); have = {}
    for t in range(len(f)):
        for a in range(3): have.setdefault(int(fw[t, a]), {}).setdefault(int(lab[t]), []).append(U[f[t, a]])
    long = v[:, np.ptp(v, 0).argmax()]; z = (long - long.min()) / np.ptp(long); wt = 1 + 30. * ((z < .08) | (z > .92)) if bow else 1 + 10. * ((z < .12) | (z > .8))
    n0 = un(np.cross(v[fw[:, 1]] - v[fw[:, 0]], v[fw[:, 2]] - v[fw[:, 0]])); key = {tuple(sorted(map(int, q))): t for t, q in enumerate(fw)}
    kept = posed.collapse(v[None], fw, k, 1., weight=wt, seams=seams); fn = np.cross(v[kept[:, 1]] - v[kept[:, 0]], v[kept[:, 2]] - v[kept[:, 0]]); u = un(fn); lost = 0; far_ = 0; uv = np.zeros((len(kept), 3, 2)); nr = np.zeros((len(kept), 3, 3)); dens = np.sqrt(np.abs(c2(U[f[:, 1]] - U[f[:, 0]], U[f[:, 2]] - U[f[:, 0]])).sum() / np.linalg.norm(np.cross(v[fw[:, 1]] - v[fw[:, 0]], v[fw[:, 2]] - v[fw[:, 0]]), axis=1).sum()); near = v[fw].mean(1); lim = np.cos(np.radians(50 if bow else 40)); adj = {}
    for i, t in enumerate(kept):
        for x in t: adj.setdefault(int(x), []).append(i)
    sg = np.sign(np.median(c2(U[f[:, 1]] - U[f[:, 0]], U[f[:, 2]] - U[f[:, 0]])))
    for i, t in enumerate(kept):
        com = set.intersection(*[set(have[int(x)]) for x in t]); best = None; L3 = np.linalg.norm(v[t] - v[np.roll(t, -1)], axis=1)
        for c in com:
            for a in have[int(t[0])][c]:
                for b in have[int(t[1])][c]:
                    for d in have[int(t[2])][c]: q = np.array([a, b, d]); r = np.abs(np.linalg.norm(q - np.roll(q, -1, 0), axis=1) / dens - L3).sum() / L3.sum() + (c2(q[1] - q[0], q[2] - q[0]) * sg <= 0); best = min(best or (9e9, None), (r, q.tolist()), key=lambda y: y[0])
        if best is None or best[0] > 1.:                   # no chart holds all three corners: the chart in which their nearest points lie closest, among triangles that face the same way
            lost += 1; cand = sorted({int(lab[j]) for j in np.argsort(np.linalg.norm(near - v[t].mean(0), axis=1) + .05 * (n0 @ u[i] < .3))[:10]}); o = []
            for c in cand: m = np.flatnonzero(lab == c); ds, ba = closest_on_triangles(v[t], *(np.repeat(v[fw[m]][None, :, a], 3, 0) for a in range(3))); y = ds.argmin(1); o.append((ds[range(3), y].sum() + .02 * (n0[m].mean(0) @ u[i] < .2), (ba[range(3), y][:, :, None] * U[f[m[y]]]).sum(1).tolist()))
            best = min(o, key=lambda y: y[0]); far_ = max(far_, best[0])
        uv[i] = best[1]
        for a, x in enumerate(t): s = sum(fn[j] for j in adj[int(x)] if u[j] @ u[i] > lim); nr[i, a] = un(s)
    key, ix = np.unique(np.c_[kept.ravel(), np.round(nr.reshape(-1, 3), 4), np.round(uv.reshape(-1, 2), 6)], axis=0, return_inverse=True); p['attributes'] = dict(POSITION=g.add(v[key[:, 0].astype(int)], 'VEC3', mm=True), NORMAL=g.add(un(key[:, 1:4]), 'VEC3'), TEXCOORD_0=g.add(key[:, 4:], 'VEC2')); p['indices'] = g.add(ix.reshape(-1), 'SCALAR', 5123)
    print(g.d['meshes'][l]['name'], len(f), '->', len(kept), 'triangles off their chart', lost, 'by at most', round(far_ * 1000, 1), 'mm', 'length', round(np.ptp(v[:, np.ptp(v, 0).argmax()]) * 1000, 1), '->', round(np.ptp(v[np.unique(kept)][:, np.ptp(v, 0).argmax()]) * 1000, 1), 'mm')
# drop accessors nobody uses any more
used = sorted({i for m in g.d['meshes'] for p in m['primitives'] for i in [p['indices'], *p['attributes'].values()]}); old = g.d['accessors']; bv = g.d['bufferViews']; B = bytes(g.B); img = [i['bufferView'] for i in g.d['images']]; nb = bytearray(); nv = {}
for i in sorted(set(img) | {old[a]['bufferView'] for a in used}): q = bv[i]; o = q.get('byteOffset', 0); nb.extend(bytes(-len(nb) % 4)); nv[i] = (len(nv), {**q, 'byteOffset': len(nb)}); nb.extend(B[o:o + q['byteLength']])
g.d['bufferViews'] = [q for _, q in sorted(nv.values(), key=lambda y: y[0])]; g.B = nb; mp = {a: n for n, a in enumerate(used)}; g.d['accessors'] = [{**old[a], 'bufferView': nv[old[a]['bufferView']][0]} for a in used]
for i in g.d['images']: i['bufferView'] = nv[i['bufferView']][0]
for m in g.d['meshes']:
    for p in m['primitives']: p['indices'] = mp[p['indices']]; p['attributes'] = {a: mp[i] for a, i in p['attributes'].items()}
g.write(out)
