"""same.py <old glb> <new glb>: everything but LOD1 to LOD3 is the same data: LOD0, the four shadows, skeleton, clips, materials and pictures of the near model."""
import sys, json, hashlib
import numpy as np
T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def rd(p):
    b = open(p, 'rb').read(); n = int.from_bytes(b[12:16], 'little'); d = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i): q = d['accessors'][i]; v = d['bufferViews'][q['bufferView']]; t = np.dtype(T[q['componentType']]); k = K[q['type']]; return hashlib.sha256(np.ndarray((q['count'], k), t, B, v.get('byteOffset', 0) + q.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).tobytes()).hexdigest()
    def tex(o):
        if isinstance(o, dict): return {k: (img(o['index']) if k == 'index' else tex(v)) for k, v in o.items()}
        return [tex(x) for x in o] if isinstance(o, list) else o
    def img(i): im = d['images'][d['textures'][i]['source']]; v = d['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); return hashlib.sha256(B[o:o + v['byteLength']]).hexdigest()
    o = {}
    for m in d['meshes']:
        o['mesh ' + m['name']] = [dict(at={k: acc(i) for k, i in p['attributes'].items()}, ix=acc(p['indices']), mat=tex(d['materials'][p['material']]) if 'hadow' not in m['name'] else 0, looks=[(x['variants'], tex(d['materials'][x['material']])) for x in p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])]) for p in m['primitives']]
    nd = lambda i: d['nodes'][i].get('name', i)
    for a in d['animations']: o['clip ' + a['name']] = sorted((nd(c['target']['node']), c['target']['path'], a['samplers'][c['sampler']].get('interpolation', ''), acc(a['samplers'][c['sampler']]['input']), acc(a['samplers'][c['sampler']]['output'])) for c in a['channels'])
    s = d['skins'][0]; o['skeleton'] = [[nd(j) for j in s['joints']], acc(s['inverseBindMatrices']), [{k: v for k, v in x.items() if k != 'mesh'} for x in d['nodes']]]; o['extras'] = d['meshes'][0].get('extras'); return o
a, b = rd(sys.argv[1]), rd(sys.argv[2]); assert a.keys() == b.keys()
for k in a: print(f'{k:24s}', 'same' if a[k] == b[k] else 'DIFFERENT')
