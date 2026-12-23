#!/usr/bin/env python3
"""same.py <a.glb> <b.glb> : what differs between two files of one creature: each mesh, each clip, skin, nodes, materials, images, variants."""
import json, sys, hashlib; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); from skin import load, acc
import numpy as np
A, B = (load(f) for f in sys.argv[1:3]); h = lambda x: hashlib.md5(np.ascontiguousarray(x).tobytes()).hexdigest()[:8]
def mesh(D, m): d, b = D; return [(d['materials'][p['material']]['name'], h(acc(d, b, p['indices']).astype('<u4')), {k: h(acc(d, b, i)) for k, i in sorted(p['attributes'].items())}, json.dumps(p.get('extensions', {}), sort_keys=True)) for p in m['primitives']]
def img(D, i): d, b = D; v = d['bufferViews'][i['bufferView']]; o = v.get('byteOffset', 0); return hashlib.md5(b[o:o + v['byteLength']]).hexdigest()[:8]
def clip(D, a): d, b = D; return [(c['target']['node'], c['target']['path'], h(acc(d, b, a['samplers'][c['sampler']]['input'])), h(acc(d, b, a['samplers'][c['sampler']]['output']))) for c in a['channels']]
ma, mb = ({m['name']: mesh(D, m) for m in D[0]['meshes']} for D in (A, B))
for n in sorted(set(ma) | set(mb)): print(f'mesh {n:20s}', 'same' if ma.get(n) == mb.get(n) else 'DIFFERENT')
ca, cb = ({a['name']: clip(D, a) for a in D[0]['animations']} for D in (A, B)); print('clips', len(ca), len(cb), 'different:', [n for n in set(ca) | set(cb) if ca.get(n) != cb.get(n)] or 'none')
for k in ('nodes', 'scenes', 'materials', 'textures', 'samplers', 'extensions', 'extensionsUsed', 'asset'): print(k, 'same' if A[0].get(k) == B[0].get(k) else 'DIFFERENT')
ia, ib = ([(i.get('name'), img(D, i)) for i in D[0].get('images', [])] for D in (A, B)); print('images', len(ia), len(ib), 'different:', [x[0] for x, y in zip(ia, ib) if x != y] or 'none')
print('inverse binds', 'same' if all(h(acc(*A, a['inverseBindMatrices'])) == h(acc(*B, b['inverseBindMatrices'])) for a, b in zip(A[0]['skins'], B[0]['skins'])) else 'DIFFERENT', '| joints', 'same' if [s['joints'] for s in A[0]['skins']] == [s['joints'] for s in B[0]['skins']] else 'DIFFERENT')
