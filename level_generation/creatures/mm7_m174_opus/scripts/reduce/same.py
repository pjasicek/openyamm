"""same.py <candidate.glb>: against work/before_reduce: LOD0 (attributes, triangles, materials), LOD0's pictures, clips, nodes with sockets, skin, variants, joint boxes (bounds): the same bytes or not. Then triangles per level, bad normals and weights, and whether every corner of a lighter level is a corner of LOD0 (place and weights)."""
import json, sys, hashlib; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); from glblib import Glb
P = Path(__file__).resolve().parents[2]; H = lambda b: hashlib.sha256(b).hexdigest()[:12]; a, b = Glb(P / 'work/before_reduce/mm7_m174.glb'), Glb(sys.argv[1]); A, B = ({x['name']: x for x in g.d['meshes']} for g in (a, b))
def img(g, i): v = g.d['bufferViews'][g.d['images'][i]['bufferView']]; o = v.get('byteOffset', 0); return H(bytes(g.B[o:o + v['byteLength']]))
def tex(g, x):
    if isinstance(x, dict): return {k: (img(g, g.d['textures'][v]['source']) if k == 'index' else tex(g, v)) for k, v in x.items()}
    return [tex(g, v) for v in x] if isinstance(x, list) else x
var = lambda g, p: [(sorted(q['variants']), g.d['materials'][q['material']]['name']) for q in p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])]
mesh = lambda g, m: [{**{k: H(g.acc(i).tobytes()) for k, i in p['attributes'].items()}, 'i': H(g.acc(p['indices']).tobytes()), 'mat': tex(g, g.d['materials'][p['material']]) if 'material' in p else None, 'var': [(v, tex(g, next(m for m in g.d['materials'] if m['name'] == n))) for v, n in var(g, p)]} for p in m['primitives']]
clip = lambda g: H(json.dumps([[c['name'], [[g.d['nodes'][q['target']['node']]['name'], q['target']['path'], *[H(g.acc(c['samplers'][q['sampler']][s]).tobytes()) for s in ('input', 'output')]] for q in c['channels']]] for c in g.d['animations']]).encode())
skin = lambda g: [(s['joints'], H(g.acc(s['inverseBindMatrices']).tobytes())) for s in g.d['skins']]; box = lambda g: json.dumps([[int(k), *map(float, v)] for q in g.boxes() for k, v in q.items()])
print('meshes and order', list(A) == list(B), '| LOD0', mesh(a, A['ClericSun']) == mesh(b, B['ClericSun']), '| clips', clip(a) == clip(b), '| nodes and sockets', json.dumps(a.d['nodes']) == json.dumps(b.d['nodes']), '| skin', skin(a) == skin(b), '| joint boxes', box(a) == box(b), '| variants', a.d.get('extensions') == b.d.get('extensions'), '| LOD lists', A['ClericSun'].get('extras') == B['ClericSun'].get('extras'))
key = lambda g, p: np.hstack([g.acc(p['attributes']['POSITION']).astype(float).round(5), *(lambda J, W: (np.where(W > 0, J, 0)[np.arange(len(J))[:, None], np.argsort(-W, 1, kind='stable')], -np.sort(-W, 1)))(g.acc(p['attributes']['JOINTS_0']).astype(float), g.acc(p['attributes']['WEIGHTS_0']).astype(float).round(4))])
ref = {tuple(r) for p in B['ClericSun']['primitives'] for r in key(b, p)}
for n in B:
    bad = far = 0; c = [sum(g.d['accessors'][p['indices']]['count'] for p in M[n]['primitives']) // 3 for g, M in ((a, A), (b, B))]
    for p in B[n]['primitives']:
        at = p['attributes']; N = b.acc(at['NORMAL']) if 'NORMAL' in at else np.array([[0, 0, 1.]]); bad += int((np.abs(np.linalg.norm(N, axis=1) - 1) > .01).sum() + (~np.isfinite(N)).sum() + (np.abs(b.acc(at['WEIGHTS_0']).astype(float).sum(1) - 1) > .01).sum()); far += sum(tuple(r) not in ref for r in key(b, p))
    print(f'  {n:24s} {c[0]:6d} -> {c[1]:6d}  {100 * (c[1] / c[0] - 1):+5.0f} %  {"same" if mesh(a, A[n]) == mesh(b, B[n]) else "changed"}  bad normals or weights {bad}  corners not from LOD0 {far}  variants {[var(b, p) for p in B[n]["primitives"]][0] if "hadow" not in n else "-"}')
