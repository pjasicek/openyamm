"""shadow.py build <folder> | put <folder> <in.glb> <out.glb>: four light shadow meshes made part by part from LOD0's outer surfaces (work/rig.npz), and their exchange in a finished GLB.
Only the outline counts. The shadow pass draws faces turned to the sun only, so linings, soles, belt relief, brooch, clasps and gold edges are left out; mouth and eye holes are closed. The cape is one
sheet for both sides: its outward face lies a little under the cape's cloth, its inward face behind the lining. Kept points are LOD0's points with LOD0's weights, drawn inwards by INSET so that the shadow never lies outside the body it falls on.
`put` writes POSITION, JOINTS_0 and WEIGHTS_0 only (the pass of an opaque model reads nothing else); every other mesh, clip, skin and picture stays byte for byte."""
import copy, json, os, sys; from multiprocessing import get_context; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[2]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]; cmd, folder = sys.argv[1], Path(sys.argv[2]); args = sys.argv[3:]; sys.argv = sys.argv[:1]
BUDGET = {'Skin': (240, 170, 90, 44), 'Hair': (230, 160, 84, 48), 'Hand': (150, 108, 58, 36), 'Nails': (24, 14, 0, 0), 'Top': (360, 270, 140, 86), 'Skirt': (290, 220, 98, 62), 'Cape': (290, 210, 80, 46), 'Collar': (110, 76, 42, 26), 'Collar_rim': (44, 28, 0, 0),
          'Shoe': (74, 52, 30, 18), 'Leg': (12, 10, 6, 6), 'Cuff': (20, 14, 8, 0), 'Belt': (40, 24, 16, 12), 'Shirt': (24, 14, 8, 4)}
INSET = (.0012, .0015, .002, .0025); CAPE_IN = (.005, .006, .008, .010); THIN = {'Hand': .5, 'Nails': 0., 'Collar': 0., 'Collar_rim': 0., 'Belt': 2., 'Cuff': .5, 'Shirt': 1., 'Shoe': .7}; HOLD = {'Skirt': 6., 'Cape': 6., 'Top': 3., 'Skin': 1.5, 'Collar': 5., 'Shoe': 2., 'Hand': .5, 'Hair': 2.}
if cmd == 'build':
    import lods as L, posed
    from transfer_textures import normalize
    def fill(f, v):
        """closes the holes of mouth and eyes (small open loops in front)"""
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); s = {tuple(x) for x in e}; nx = {}
        for a, b in s:
            if (b, a) not in s: nx.setdefault(b, []).append(a)
        out, seen = [], set()
        for a0 in list(nx):
            if a0 in seen: continue
            l = [a0]; seen.add(a0)
            while True:
                n = [x for x in nx.get(l[-1], []) if x not in seen]
                if not n: break
                l.append(n[0]); seen.add(n[0])
            q = v[l]
            if len(l) > 2 and np.ptp(q, 0).max() < .09 and q[:, 1].mean() < -.05: out += [(l[0], l[i], l[i + 1]) for i in range(1, len(l) - 1)]; print('  closed a hole of', len(l), 'points at', q.mean(0).round(3))
        return np.vstack([f, np.array(out, int)]) if out else f
    def part(a):
        name, s = a; f = L.fam(name); want = BUDGET.get(f, (0,) * 4)[s]
        if not want: return None
        f0 = L.G[name]['ri']; u, inv = np.unique(f0, return_inverse=True); v = L.V[u]; w = L.W[u].astype(float); _, idx, at = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True); at = at.reshape(-1); v, w = v[idx], w[idx]; F = at[inv.reshape(-1, 3)]
        F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; F = np.array(list({tuple(np.roll(t, -int(np.argmin(t)))) for t in F}))
        if f == 'Hair' and s > 0: c = L.comp(F, len(v)); F = F[c[F[:, 0]] == np.bincount(c[F[:, 0]]).argmax()]      # the cap; at the first level with its locks
        if f == 'Skin': F = fill(F, v)
        wt = np.ones(len(v))
        if f == 'Skin': wt = np.where(v[:, 2] < 1.40, .2, np.where(v[:, 1] > .0, .4, 2.))
        fn = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]); N = np.zeros_like(v); [np.add.at(N, F[:, k], fn) for k in range(3)]; N = normalize(N); T = F if len(F) <= want else posed.collapse(L.poses(v, w), F, want, HOLD.get(f, 1.), weight=wt); y = v - N * INSET[s] * THIN.get(f, 1.)
        if f == 'Cape': y = np.vstack([v - N * CAPE_IN[s], v]); T = np.vstack([T, T[:, ::-1] + len(v)]); w = np.vstack([w, w])      # each face lies behind the cloth it could darken: the outer one under the cape, the one that looks at the coat on the cape
        return name, y, w, T
    if __name__ == '__main__':
        folder.mkdir(parents=True, exist_ok=True); jobs = [(n, s) for s in range(4) for n in L.G]
        with get_context("fork").Pool(6) as pool: res = pool.map(part, jobs, chunksize=1)
        for s in range(4):
            X, W, F, I, o = [], [], [], [], 0
            for (n, k), r in zip(jobs, res):
                if k == s and r: X.append(r[1]); W.append(r[2]); F.append(r[3] + o); I += [L.NM.index(n)] * len(r[3]); o += len(r[1])
            X, W, F = map(np.concatenate, (X, W, F)); u, i = np.unique(F, return_inverse=True); np.savez(folder / f's{s}.npz', X=X[u], W=W[u], f=i.reshape(-1, 3), part=np.array(I)); print('S%d' % s, len(F), 'triangles', len(u), 'points', dict(zip(*[q.tolist() for q in np.unique([L.NM[k].split('.')[0] for k in I], return_counts=True)])))
else:
    from build_actor_lods import append_accessor, read_glb, write_glb; import splice_lods as sp
    d, B = read_glb(Path(args[0])); B = bytearray(B); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); M = {m['name']: m for m in d['meshes']}
    def acc(a, typ, comp, mm=False):
        a = np.ascontiguousarray(a, {5126: '<f4', 5123: '<u2', 5121: 'u1'}[comp]); q = dict(componentType=comp, count=len(a), type=typ); q.update(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if mm else {}); return append_accessor(d, B, q, a.tobytes())
    for s, l in enumerate(('', '_LOD1', '_LOD2', '_LOD3')):
        z = np.load(folder / f's{s}.npz'); W = z['W']; j = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, j, 1); w[w < .004] = 0; w = w / w.sum(1, keepdims=True); j = np.where(w > 0, j, 0); p = M[f'M422{l}_Shadow']['primitives']; q = dict(attributes=dict(POSITION=acc(z['X'] @ C.T, 'VEC3', 5126, True), JOINTS_0=acc(j, 'VEC4', 5121), WEIGHTS_0=acc(w, 'VEC4', 5126)), indices=acc(z['f'].reshape(-1), 'SCALAR', 5123)); q.update({k: v for k, v in p[0].items() if k not in ('attributes', 'indices')}); M[f'M422{l}_Shadow']['primitives'] = [q]
    B = sp.compact(d, B); d['buffers'][0]['byteLength'] = len(B); write_glb(Path(args[1]), d, B); print('WROTE', args[1], round(Path(args[1]).stat().st_size / 1e6, 1), 'MB')
