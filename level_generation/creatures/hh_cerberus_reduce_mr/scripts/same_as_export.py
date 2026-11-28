#!/usr/bin/env python3
"""Drop-in check of a reduced export against the project export: clips (keys byte for byte), nodes, skins and inverse
binds, variants, and every LOD0/LOD1 material (all fields, texture references compared by image bytes) equal.
Usage: same_as_export.py <project export.glb> <reduced.glb>"""
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))
from build_actor_lods import read_glb, accessor_bytes  # noqa: E402
A, B = read_glb(Path(sys.argv[1])), read_glb(Path(sys.argv[2]))


def clips(dd):
    d, b = dd; h = hashlib.sha256()
    for a in d['animations']:
        h.update(a['name'].encode())
        for c in a['channels']:
            s = a['samplers'][c['sampler']]
            h.update(json.dumps([d['nodes'][c['target']['node']]['name'], c['target']['path'], s.get('interpolation')]).encode())
            h.update(accessor_bytes(d, b, s['input'])); h.update(accessor_bytes(d, b, s['output']))
    return h.hexdigest()


def resolved(dd, m):
    d, b = dd

    def walk(x):
        if isinstance(x, dict):
            out = {k: walk(v) for k, v in x.items()}
            if set(x) >= {'index'} and isinstance(x.get('index'), int) and len(x) <= 3:
                im = d['images'][d['textures'][x['index']]['source']]; v = d['bufferViews'][im['bufferView']]
                o = v.get('byteOffset', 0); out['index'] = hashlib.sha1(bytes(b[o:o + v['byteLength']])).hexdigest()
            return out
        return [walk(v) for v in x] if isinstance(x, list) else x
    return walk(m)


ok = {'clips': clips(A) == clips(B),
      'nodes': [{k: v for k, v in n.items() if k != 'mesh'} for n in A[0]['nodes']]
      == [{k: v for k, v in n.items() if k != 'mesh'} for n in B[0]['nodes']],
      'inverse binds': accessor_bytes(A[0], A[1], A[0]['skins'][0]['inverseBindMatrices'])
      == accessor_bytes(B[0], B[1], B[0]['skins'][0]['inverseBindMatrices']),
      'variants': A[0]['extensions']['KHR_materials_variants'] == B[0]['extensions']['KHR_materials_variants']}
mb = {m['name']: m for m in B[0]['materials']}
for m in A[0]['materials']:
    if '_LOD' not in m['name']:
        ok['material ' + m['name']] = resolved(A, m) == resolved(B, mb.get(m['name'], {}))
print('SAME_AS_EXPORT', 'OK' if all(ok.values()) else 'DIFFERS', {k: v for k, v in ok.items() if not v} or '')
