"""Gate of the far levels and shadow meshes from the GLB: far_gate.py <body glb> <club glb>. Mesh soundness, weights, normals, floor in every frame of Death and Dead and of all other clips every second frame, height, outline against the near model at the size the game switches at."""
import sys; AG = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np, fast; from fk import G
bad = []; D = np.radians
def mesh(g, m):
    o = 0; v, f, j, w, n = [], [], [], [], []
    for p in m['primitives']:
        a = p['attributes']; q = g.acc(a['POSITION']).astype(float); v.append(q); f.append(g.acc(p['indices']).reshape(-1, 3).astype(int) + o); n.append(g.acc(a['NORMAL'])); o += len(q)
        if 'JOINTS_0' in a: j.append(g.acc(a['JOINTS_0']).astype(int)); w.append(g.acc(a['WEIGHTS_0']).astype(float))
    return dict(v=np.vstack(v), f=np.vstack(f), n=np.vstack(n), j=np.vstack(j) if j else None, w=np.vstack(w) if w else None)
def sound(name, m):
    v, f = m['v'], m['f']; k = np.unique(np.round(v, 5), axis=0, return_inverse=True)[1].reshape(-1); e = np.sort(np.vstack([k[f][:, [0, 1]], k[f][:, [1, 2]], k[f][:, [2, 0]]]), 1); c = np.unique(e, axis=0, return_counts=True)[1]; fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ar = np.linalg.norm(fn, axis=1); wo = 0 if m['w'] is None else int((abs(m['w'].sum(1) - 1) > 1e-3).sum()); z = int((ar < 1e-10).sum()); zn = int((np.linalg.norm(m['n'], axis=1) < .5).sum()); an = int(((m['n'][f].mean(1) * fn).sum(1) < 0).sum())
    print(f'MESH {name:24s} triangles {len(f):6d} open edges {int((c == 1).sum()):3d} zero area {z} weights off {wo} zero normals {zn} normal against its face {an}'); (z or wo or zn or an > .01 * len(f)) and bad.append(name)
g = G('', AG[0]); c = G('', AG[1]); ME = {m['name']: mesh(g, m) for m in g.j['meshes']}; CL = [mesh(c, m) for m in c.j['meshes']]
for n, m in ME.items(): sound(n, m)
for m, x in zip(c.j['meshes'], CL): sound(m['name'], x)
sk = g.j['skins'][0]; jn = [g.n[k]['name'] for k in sk['joints']]; ib = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); POSE = {a['name']: np.stack([g.world(a['name'])[1][k] for k in jn], 1) @ ib for a in g.j['animations'] if a['name'] not in ('Walking', 'Running')}
def posed(m, c_, i): return np.einsum('vk,vkab,vb->va', m['w'], POSE[c_][i][m['j']][:, :, :3], np.c_[m['v'], np.ones(len(m['v']))])
base = 'Merchant'; lv = [n for n in ME if '_LOD' in n and 'Shadow' not in n]
for n in lv + [x for x in ME if 'Shadow' in x]:
    lo = {c_: min(posed(ME[n], c_, i)[:, 1].min() for i in range(0, len(q), 1 if c_ in ('Death', 'Dead') else 2)) * 1000 for c_, q in POSE.items()}; print('FLOOR', f'{n:22s}', {k: round(x, 1) for k, x in lo.items()}); 'Shadow' not in n and min(lo.values()) < -3 and bad.append(n + ' floor')
print('HEIGHT', {n: round(float(posed(m, 'Standing', 0)[:, 1].max() * 1000), 1) for n, m in ME.items()})
Z = np.array([[1., 0, 0], [0, 0, 1.], [0, -1, 0]])         # y up -> z up, facing -y
def outline(m, c_, i, az, px): v = posed(m, c_, i) @ np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]).T; im = fast.draw(v.astype('f4'), m['f'], np.ones((len(m['f']), 3), 'f4'), az, 3, (0, -.1, .93), 2.3, res=int(px * 2.3 / 1.88), ss=2, cull=True, bg=np.zeros(3, 'f4')); return im.max(2) > .25
for n, px in zip(lv, (500, 200, 80)):
    r = {}
    for c_, i in (('Standing', 0), ('Walk2', 8), ('Jog', 5), ('Attack', 13), ('Attack', 17), ('Hit', 8), ('Death', 12), ('Death', 24)):
        for az in (0, 90, 180): a, b = outline(ME[base], c_, i, az, px), outline(ME[n], c_, i, az, px); r[c_, i, az] = (a & b).sum() / (a | b).sum()
    k = min(r, key=r.get); print('OUTLINE', n, 'at', px, 'px: shared with the near model, mean', round(float(np.mean(list(r.values()))), 3), 'least', round(float(r[k]), 3), k); r[k] < .9 and bad.append(n + ' outline')
print('FAR GATE', 'FAIL ' + '; '.join(bad) if bad else 'no FAIL')
