"""same.py <candidate folder>: against work/reduce/before: LOD0 of body, sword and scabbard (every attribute, indices, material), images, skin, nodes, clips: the same bytes or not; which other levels differ; triangles; weights, normals and variants of the far levels"""
import json, sys, hashlib; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); from glblib import Glb
P = Path(__file__).resolve().parents[2] / 'work/reduce'; K = Path(sys.argv[1]); H = lambda b: hashlib.sha256(b).hexdigest()[:12]
def img(g, i): v = g.d['bufferViews'][g.d['images'][i]['bufferView']]; o = v.get('byteOffset', 0); return H(bytes(g.B[o:o + v['byteLength']]))
def tex(g, x):      # a material with every texture index replaced by the bytes of its picture
    if isinstance(x, dict): return {k: (img(g, g.d['textures'][v]['source']) if k == 'index' else tex(g, v)) for k, v in x.items()}
    return [tex(g, v) for v in x] if isinstance(x, list) else x
def mesh(g, m):
    o = []
    for p in m['primitives']:
        x = p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []); o.append({**{k: H(g.acc(i).tobytes()) for k, i in p['attributes'].items()}, 'i': H(g.acc(p['indices']).tobytes()), 'mat': tex(g, g.d['materials'][p['material']]) if 'material' in p else None, 'var': [(sorted(q['variants']), g.d['materials'][q['material']]['name']) for q in x]})
    return o
for m in ('', '_sword', '_scabbard'):
    a, b = Glb(P / f'before/source_mm8_m656{m}.glb'), Glb(K / f'mm8_m656{m}.glb'); A, B = ({x['name']: x for x in g.d['meshes']} for g in (a, b)); assert list(A) == list(B), (list(A), list(B)); z = next(iter(A)); same = [n for n in A if mesh(a, A[n]) == mesh(b, B[n])]
    clip = lambda g: H(json.dumps([[c['name'], [[g.d['nodes'][q['target']['node']]['name'], q['target']['path'], *[H(g.acc(c['samplers'][q['sampler']][s]).tobytes()) for s in ('input', 'output')]] for q in c['channels']]] for c in g.d.get('animations', [])]).encode())
    node = lambda g: json.dumps([{k: v for k, v in n.items()} for n in g.d['nodes']]); skin = lambda g: [(s['joints'], H(g.acc(s['inverseBindMatrices']).tobytes())) for s in g.d.get('skins', [])]
    print(f'{z}: LOD0', 'SAME' if z in same else 'DIFFERENT', '| clips', clip(a) == clip(b), '| nodes', node(a) == node(b), '| skin', skin(a) == skin(b), '| unchanged:', same)
    for n in B:
        bad = 0; c = [sum(g.d['accessors'][p['indices']]['count'] for p in M[n]['primitives']) // 3 for g, M in ((a, A), (b, B))]
        for p in B[n]['primitives']:
            at = p['attributes']; N = b.acc(at['NORMAL']) if 'NORMAL' in at else np.array([[0, 0, 1.]]); bad += int((np.abs(np.linalg.norm(N, axis=1) - 1) > .01).sum() + (~np.isfinite(N)).sum()); bad += int((np.abs(b.acc(at['WEIGHTS_0']).astype(float).sum(1) - 1) > .01).sum()) if 'WEIGHTS_0' in at else 0
        print(f'  {n:26s} {c[0]:6d} -> {c[1]:6d}  {100 * (c[1] / c[0] - 1):+5.0f} %   bad normals or weights {bad}')
