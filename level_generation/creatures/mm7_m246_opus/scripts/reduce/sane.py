"""sane.py <before.glb> <new.glb>: weights sum to one, no NaN / zero normals / zero triangles, winding (faces against their normals), bounds of the pose, floor contact of every clip, unchanged clips, skin, nodes, materials, variants on every level."""
import sys, json, hashlib; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import numpy as np, glb
(d, B), (e, E) = (glb.load(x) for x in sys.argv[1:3])
def sig(d, B):
    h = lambda i: hashlib.sha1(glb.acc(d, B, i).tobytes()).hexdigest()[:10]; img = lambda i: hashlib.sha1(bytes(B[(v := d['bufferViews'][i['bufferView']]).get('byteOffset', 0):][:v['byteLength']])).hexdigest()[:10]
    return dict(clips=[(a['name'], [(c['target'], h(a['samplers'][c['sampler']]['input']), h(a['samplers'][c['sampler']]['output'])) for c in a['channels']]) for a in d['animations']], nodes=d['nodes'], skins=[(k['joints'], h(k['inverseBindMatrices'])) for k in d.get('skins', [])], materials=d['materials'], textures=d['textures'], images=[img(i) for i in d['images']], extensions=d.get('extensions'), meshes=[(m['name'], m.get('extras'), [(p['material'], p.get('extensions')) for p in m['primitives']]) for m in d['meshes']])
if 'animations' in d:
    a, b = sig(d, B), sig(e, E); print('UNCHANGED', {k: a[k] == b[k] for k in a}, 'pictures that differ', [x['name'] for x, i, j in zip(d['images'], a['images'], b['images']) if i != j])
for n, (x, X) in (('old', (d, B)), ('new', (e, E))):
    for m in x['meshes']:
        r = []
        for p in m['primitives']:
            at = p['attributes']; P, N = glb.acc(x, X, at['POSITION']).astype(float), glb.acc(x, X, at['NORMAL']).astype(float) if 'NORMAL' in at else np.tile([0., 0, 1], (x['accessors'][at['POSITION']]['count'], 1)); F = glb.acc(x, X, p['indices']).reshape(-1, 3).astype(int); c = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); s = 0
            if 'JOINTS_0' in at: s = float(np.abs(glb.weights(x, X, p)[1].sum(1) - 1).max())
            r.append((len(F), round(s, 5), int((~np.isfinite(P)).sum() + (~np.isfinite(N)).sum()), int((np.linalg.norm(N, axis=1) < .5).sum()), int((np.linalg.norm(c, axis=1) < 1e-12).sum()), int(((c * N[F].sum(1)).sum(1) < 0).sum()) if 'NORMAL' in at else 'no normals'))
        print(n, m['name'], 'triangles, weight error, NaN, zero normals, zero triangles, faces against normals', r)
if 'animations' in d:
    w = {}
    for x, X in ((d, B), (e, E)):
        for m in x['meshes'][:4]:
            for a in x['animations']:
                L = glb.Pose(x, X, a['name'], 0).length; Q = [np.concatenate([glb.skin(x, X, p, glb.Pose(x, X, a['name'], t)) for p in m['primitives']]) for t in np.linspace(0, L, 5)]; w.setdefault((m['name'], a['name']), []).append((min(q[:, 1].min() for q in Q), np.concatenate(Q).min(0), np.concatenate(Q).max(0)))
    for n in dict.fromkeys(k[0] for k in w): r = [(k[1], v) for k, v in w.items() if k[0] == n]; f = max(r, key=lambda z: abs(z[1][1][0] - z[1][0][0])); b = max(r, key=lambda z: max(np.abs(z[1][1][1] - z[1][0][1]).max(), np.abs(z[1][1][2] - z[1][0][2]).max())); print('FLOOR', n, 'largest change of the lowest point mm', round(1000 * (f[1][1][0] - f[1][0][0]), 1), f[0], ' box, largest change mm', round(1000 * max(np.abs(b[1][1][1] - b[1][0][1]).max(), np.abs(b[1][1][2] - b[1][0][2]).max()), 1), b[0])
