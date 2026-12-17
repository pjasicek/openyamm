"""The material and variant differences glb_diff.py flags, itemised: per material, which keys differ once texture
indices are ignored; and the variant names. Expected for rob_soldier: region ramps (new tier ramps) and the variant
names (gua_* -> rob_soldier_*). Usage: material_diff.py <before glb> <after glb>"""
import json
import struct
import sys


def doc(path):
    raw = open(path, 'rb').read()
    n = struct.unpack_from('<I', raw, 12)[0]
    return json.loads(raw[20:20 + n])


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in ('index', 'texCoord')}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


A, B = doc(sys.argv[1]), doc(sys.argv[2])
print('material count', len(A['materials']), len(B['materials']))
for a, b in zip(A['materials'], B['materials']):
    a, b = strip(a), strip(b)
    keys = sorted({k for k in set(a) | set(b) if a.get(k) != b.get(k)})
    sub = sorted({k for k in set(a.get('extras', {})) | set(b.get('extras', {}))
                  if a.get('extras', {}).get(k) != b.get('extras', {}).get(k)})
    print(f'{a.get("name"):22} -> {b.get("name"):22} differs: {keys} extras: {sub}')
print('variants', [v['name'] for v in A['extensions']['KHR_materials_variants']['variants']], '->',
      [v['name'] for v in B['extensions']['KHR_materials_variants']['variants']])
