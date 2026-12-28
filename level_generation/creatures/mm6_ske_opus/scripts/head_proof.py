"""head_proof.py: export/ against work/before_head/export (state before the new head): what is byte-identical"""
import json, struct, hashlib, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]
def load(f): d = f.read_bytes(); n = struct.unpack('<I', d[12:16])[0]; return json.loads(d[20:20 + n]), d[28 + n:]
def acc(g, b, i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']] * {5126: 4, 5125: 4, 5123: 2, 5121: 1}[a['componentType']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); return b[o:o + k * a['count']]
def img(g, b): return {i['name']: hashlib.sha256(b[(v := g['bufferViews'][i['bufferView']]).get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]).hexdigest()[:12] for i in g['images']}
(a, A), (n, N) = load(P / 'work/before_head/mm6_ske.glb'), load(P / 'export/mm6_ske.glb'); strip = lambda x: {k: v for k, v in x.items() if k in ('name', 'translation', 'rotation', 'scale', 'children', 'matrix')}; nj = len(n['skins'][0]['joints'])
nm = lambda g: [g['nodes'][j]['name'] for j in g['skins'][0]['joints']]; print('skeleton', nm(a) == nm(n) and [strip(a['nodes'][j]) for j in a['skins'][0]['joints']] == [strip(n['nodes'][j]) for j in n['skins'][0]['joints']], nj, 'joints; bind matrices', acc(a, A, a['skins'][0]['inverseBindMatrices']) == acc(n, N, n['skins'][0]['inverseBindMatrices']))
ca, cn = {x['name']: x for x in a['animations']}, {x['name']: x for x in n['animations']}
for k in cn: 
    f = lambda g, b, c: [(g['nodes'][h['target']['node']]['name'], h['target']['path'], acc(g, b, c['samplers'][h['sampler']]['input']), acc(g, b, c['samplers'][h['sampler']]['output'])) for h in c['channels']]
    print('clip', k, f(a, A, ca[k]) == f(n, N, cn[k]), end='; ')
print(set(ca) == set(cn)); m = lambda g: next(x for x in g['meshes'] if any('Skeleton' == o.get('name') and o.get('mesh') == i for i, x_ in enumerate(g['meshes']) if x_ is x for o in g['nodes'])); pa, pn = m(a)['primitives'], m(n)['primitives']
print('body primitive', all(acc(a, A, pa[0]['attributes'][k]) == acc(n, N, pn[0]['attributes'][k]) for k in pa[0]['attributes']) and acc(a, A, pa[0]['indices']) == acc(n, N, pn[0]['indices']), [n['accessors'][p['indices']]['count'] // 3 for p in pn], 'triangles, before', [a['accessors'][p['indices']]['count'] // 3 for p in pa])
ia, i_n = img(a, A), img(n, N); print('pictures', {k: ia.get(k) == v for k, v in i_n.items()}); mt = lambda g: {x['name']: json.dumps({k: v for k, v in x.get('extras', {}).items() if 'ramps' in k}) + str(x.get('emissiveFactor')) for x in g['materials']}; print('ramps and eye strength', {k: mt(a).get(k) == v for k, v in mt(n).items()}); print('cutlass file', (P / 'work/before_head/mm6_ske_sword_opus.glb').read_bytes() == (P / 'export/mm6_ske_sword_opus.glb').read_bytes())
