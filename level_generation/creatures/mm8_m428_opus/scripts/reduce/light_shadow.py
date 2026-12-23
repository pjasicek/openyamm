"""light_shadow.py <project folder> <base.glb> <out.glb> <mesh> <k=file.glb:level> ...: shadow level k of the base becomes the outer cloth of that file's colour level: its shadow mesh without linings, eyes, laces, buckles, bow string and
without cloth that lies wholly under another garment (the underskirt behind the overskirt). Labels come from the nearest LOD0 face of the project's rig file that faces the same way. The colour meshes stay byte for byte."""
import sys, copy, numpy as np; from pathlib import Path; from scipy.spatial import cKDTree; from glblib import Glb
P = Path(sys.argv[1]); base, out, node, *a = sys.argv[2:]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]; from splice_lods import compact; from build_actor_lods import write_glb
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); un = lambda n: n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12); nn = lambda t: un(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))
f = P / 'work/rig_split.npz'
if f.exists(): r = np.load(f); lab = r['fam'].astype(str); lab[r['inner'].astype(bool)] = 'inner_in'
else: r = np.load(P / 'work/rig.npz'); lab = np.array([str(x) for x in r['parts']])[r['part'][r['f'][:, 0]]]
T = (r['v'] @ C.T)[r['f']]; K = cKDTree(np.c_[T.mean(1), .05 * nn(T)]); OUT = ('Eye', 'Lace', 'Slide', 'Buckle', 'String', 'Choker'); g = Glb(base); M = g.d['meshes']; root = next(m for m in M if m['name'] == node); sh = root['extras']['openyamm_shadow_lods']
cnt = lambda m: sum(g.d['accessors'][p['indices']]['count'] // 3 for p in m['primitives'])
for x in a:
    k, v = x.split('='); fn, lv = v.rsplit(':', 1); h = Glb(fn); src = next(m for m in h.d['meshes'] if m['name'] == f'{node}_LOD{lv}_Shadow'); dst = M[sh[int(k)]]; ps = []; gone = {}
    for p, o in zip(src['primitives'], dst['primitives']):
        V = h.acc(p['attributes']['POSITION']).astype(float); F = h.acc(p['indices']).reshape(-1, 3).astype(int); t = V[F]; l = lab[K.query(np.c_[t.mean(1), .05 * nn(t)])[1]]; c = t.mean(1)
        bad = np.array([n.endswith(('_in', '_shelf', '_disc')) or n.startswith(OUT) for n in l]) | ((l == 'Underskirt') & (t[:, :, 1].min(1) > .30) & ~((np.abs(c[:, 0]) < .13) & (c[:, 2] > 0)))
        for n in l[bad]: gone[str(n)] = gone.get(str(n), 0) + 1
        F = F[~bad]; u, i = np.unique(F, return_inverse=True); q = dict(material=o['material'], indices=g.add(i.reshape(-1, 1), 'SCALAR', 5123), attributes={})
        if 'extensions' in o: q['extensions'] = copy.deepcopy(o['extensions'])
        for s, j in p['attributes'].items():
            z = h.d['accessors'][j]; q['attributes'][s] = g.add(h.acc(j)[u], z['type'], z['componentType'], s == 'POSITION')
            if 'normalized' in z: g.d['accessors'][q['attributes'][s]]['normalized'] = z['normalized']
        ps.append(q)
    dst['primitives'] = ps; print('shadow', k, 'from', Path(fn).name, 'LOD' + lv, cnt(dst), 'triangles; left out', gone)
print('colour', [cnt(M[i]) for i in [M.index(root)] + root['extras']['openyamm_lods']], 'shadow', [cnt(M[i]) for i in sh]); B = compact(g.d, g.B); write_glb(Path(out), g.d, bytes(B))
