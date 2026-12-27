"""same.py <candidate body.glb> <candidate knife.glb>: against work/before_reduce: LOD0 (every attribute, indices, material, pictures, variants), nodes, skin, clips: the same bytes or not; triangles of every mesh; normals, weights, NaN, variants of the new levels (after mm8_m656_opus/scripts/reduce/same.py)"""
import json, sys, hashlib; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from glblib import Glb
P = Path(__file__).resolve().parents[2]; H = lambda b: hashlib.sha256(b).hexdigest()[:12]
def img(g, i): v = g.d['bufferViews'][g.d['images'][i]['bufferView']]; o = v.get('byteOffset', 0); return H(bytes(g.B[o:o + v['byteLength']]))
def tex(g, x):
    if isinstance(x, dict): return {k: (img(g, g.d['textures'][v]['source']) if k == 'index' or k.endswith('_texture') and isinstance(v, int) else tex(g, v)) for k, v in x.items()}
    return [tex(g, v) for v in x] if isinstance(x, list) else x
def mesh(g, m): return [{**{k: H(g.acc(i).tobytes()) for k, i in p['attributes'].items()}, 'i': H(g.acc(p['indices']).tobytes()), 'mat': tex(g, g.d['materials'][p['material']]) if 'material' in p else None, 'var': [(sorted(q['variants']), tex(g, g.d['materials'][q['material']])) for q in p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])]} for p in m['primitives']]
clip = lambda g: H(json.dumps([[c['name'], c.get('extras'), [[g.d['nodes'][q['target']['node']]['name'], q['target']['path'], *[H(g.acc(c['samplers'][q['sampler']][s]).tobytes()) for s in ('input', 'output')]] for q in c['channels']]] for c in g.d.get('animations', [])]).encode())
for old, new in zip(('mm6_bar1.glb', 'mm6_bar1_sword_opus.glb'), sys.argv[1:]):
    a, b = Glb(P / 'work/before_reduce' / old), Glb(new); A, B = ({x['name']: x for x in g.d['meshes']} for g in (a, b)); z = next(iter(A)); skin = lambda g: [(s['joints'], H(g.acc(s['inverseBindMatrices']).tobytes())) for s in g.d.get('skins', [])]
    print(new, hashlib.sha256(Path(new).read_bytes()).hexdigest()); print(f'{z}: LOD0', 'SAME' if mesh(a, A[z]) == mesh(b, B[z]) else 'DIFFERENT', '| clips', clip(a) == clip(b), len(a.d.get('animations', [])), '| nodes', a.d['nodes'] == b.d['nodes'], '| skin', skin(a) == skin(b), '| file MB %.2f -> %.2f' % (len(a.B) / 1e6, len(b.B) / 1e6))
    cnt = lambda g, m: sum(g.d['accessors'][p['indices']]['count'] for p in m['primitives']) // 3
    for i, x in enumerate(b.d['meshes']):
        n = x['name']; bad = 0; nv = []
        for p in x['primitives']:
            at = p['attributes']; X = b.acc(at['POSITION']); bad += int((~np.isfinite(X)).sum()); N = b.acc(at['NORMAL']) if 'NORMAL' in at else np.array([[0, 0, 1.]]); bad += int((~np.isfinite(N)).sum() + (np.abs(np.linalg.norm(N, axis=1) - 1) > .01).sum()); nv.append(len(p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])))
            if 'WEIGHTS_0' in at: w = b.acc(at['WEIGHTS_0']).astype(float); w = w / (255 if b.d['accessors'][at['WEIGHTS_0']]['componentType'] == 5121 else 1); bad += int((np.abs(w.sum(1) - 1) > .01).sum())
        o = cnt(a, a.d['meshes'][i]) if i < len(a.d['meshes']) else 0; c = cnt(b, x); print(f'  {n:26s} {o:6d} -> {c:6d}', f'{100 * (c / o - 1):+5.0f} %' if o else '  new', f'  bad normals, weights or NaN {bad}  variants per primitive {nv}')
