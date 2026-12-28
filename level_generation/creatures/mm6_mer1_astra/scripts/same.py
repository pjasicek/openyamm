"""same.py <painted folder>: is the painted pair the measured one? Compares every triangle corner (place, joints, weights), the bind matrices and every key of every clip of <folder>/mm6_mer1.glb and the club with export/. The gates that read export/ hold for the painted GLB only if this prints SAME."""
import sys; from parts import *
F_ = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'ready'; bad = 0
def tris(g, pr, body):
    a = pr['attributes']; ix = g.acc(pr['indices']).ravel().astype(int); o = [np.round(g.acc(a['POSITION'])[ix].reshape(-1, 9).astype('f8'), 6)]
    if body:
        J, W = g.acc(a['JOINTS_0'])[ix].astype(int), g.acc(a['WEIGHTS_0'])[ix]; full = np.zeros((len(ix), len(g.d['skins'][0]['joints'])), 'f4'); [np.add.at(full, (np.arange(len(ix)), J[:, k]), W[:, k]) for k in range(4)]; o.append(np.round(full, 5).reshape(len(ix) // 3, -1))
    return np.concatenate(o, 1)
for f, body in (('mm6_mer1.glb', True), ('mm6_mer1_club_astra.glb', False)):
    a, b = Glb(P / 'export' / f), Glb(F_ / f); A = np.concatenate([tris(a, p, body) for p in a.d['meshes'][0]['primitives']]); B = np.concatenate([tris(b, p, body) for p in b.d['meshes'][0]['primitives']]); so = lambda x: x[np.lexsort(x[:, :9].T)]
    ok = A.shape == B.shape and np.allclose(so(A), so(B), atol=2e-5); print(f, 'triangles', len(A), len(B), 'places and weights', 'equal' if ok else 'DIFFERENT'); bad += not ok
    if body:
        ok = np.array_equal(a.acc(a.d['skins'][0]['inverseBindMatrices']), b.acc(b.d['skins'][0]['inverseBindMatrices'])); n = 0; ca, cb = ({x['name']: x for x in g.d['animations']} for g in (a, b)); ok &= sorted(ca) == sorted(cb)
        for k in ca:
            ch = lambda g, x: {(g.d['nodes'][c['target']['node']]['name'], c['target']['path']): x['samplers'][c['sampler']] for c in x['channels']}; p, q = ch(a, ca[k]), ch(b, cb[k]); ok &= p.keys() == q.keys()
            for key in p.keys() & q.keys(): ok &= all(np.array_equal(a.acc(p[key][s]), b.acc(q[key][s])) for s in ('input', 'output')); n += 1
        print('clips', len(ca), 'channels', n, 'equal' if ok else 'DIFFERENT'); bad += not ok
print('SAME' if not bad else 'NOT THE SAME'); sys.exit(bool(bad))
