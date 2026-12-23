"""swap_part.py <before.glb> <in.glb> <out.glb> <level> <parts.npz> <part>...: the named parts of that level are taken from <before.glb> unchanged; the rest of the level stays that of <in.glb>. Shadow meshes are not touched."""
import sys; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb as G, uvpart as U
b, g = G.Glb(sys.argv[1]), G.Glb(sys.argv[2]); k = int(sys.argv[4]); names = sys.argv[6:]; nb, _, _, _, ob = U.parts(b, b.lod(0), b, b.lod(k), sys.argv[5]); ng, _, _, _, og = U.parts(b, b.lod(0), g, g.lod(k), sys.argv[5])
for i, p in enumerate(g.lod(k)['primitives']):
    q = next(x for x in b.lod(k)['primitives'] if b.name(x['material']) == g.name(p['material'])); j = b.lod(k)['primitives'].index(q); fa = g.acc(p['indices']).reshape(-1, 3).astype(int)[~np.isin(ng[og[:, 0] == i], names)]; fb = b.acc(q['indices']).reshape(-1, 3).astype(int)[np.isin(nb[ob[:, 0] == j], names)]
    if not len(fb): continue
    va, ia = np.unique(fa, return_inverse=True); vb, ib = np.unique(fb, return_inverse=True); at = {}
    for a, acc in p['attributes'].items(): m = g.d['accessors'][acc]; n = b.d['accessors'][q['attributes'][a]]; assert (m['componentType'], m['type']) == (n['componentType'], n['type']), a; at[a] = g.add(np.concatenate([g.acc(acc)[va], b.acc(q['attributes'][a])[vb]]), m['type'], m['componentType'], 'min' in m)
    p['attributes'] = at; p['indices'] = g.add(np.concatenate([ia.ravel(), ib.ravel() + len(va)]).reshape(-1, 1), 'SCALAR', 5123); print('SWAP', g.name(p['material']), len(fa), '+', len(fb))
g.compact(); g.save(sys.argv[3]); print(sys.argv[3], g.tris(k))
