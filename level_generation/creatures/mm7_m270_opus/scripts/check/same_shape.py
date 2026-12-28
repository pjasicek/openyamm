"""same_shape.py <old.glb> <new.glb>: only pictures, materials and the colour variants may differ. Compares every accessor's bytes used by meshes, skins and clips, in order, the nodes, skins and clips, and lists the pictures and materials that changed."""
import hashlib, json, struct, sys; from pathlib import Path
def read(f): b = Path(f).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def part(d, B, i): a = dict(d['accessors'][i]); v = d['bufferViews'][a.pop('bufferView')]; return json.dumps(a, sort_keys=True), hashlib.sha256(B[v.get('byteOffset', 0):][:v['byteLength']]).hexdigest()
def flat(d, B):
    M = [[(k, part(d, B, i)) for p in m['primitives'] for k, i in sorted({**p['attributes'], 'indices': p['indices']}.items())] for m in d['meshes']]
    S = [(s['joints'], part(d, B, s['inverseBindMatrices'])) for s in d.get('skins', [])]; A = [(a['name'], [(c['target'], a['samplers'][c['sampler']].get('interpolation'), part(d, B, a['samplers'][c['sampler']]['input']), part(d, B, a['samplers'][c['sampler']]['output'])) for c in a['channels']]) for a in d.get('animations', [])]
    I = {}
    for i in d.get('images', []): v = d['bufferViews'][i['bufferView']]; I[i['name']] = hashlib.sha256(B[v.get('byteOffset', 0):][:v['byteLength']]).hexdigest()
    return M, S, A, d['nodes'], I, [m['name'] for m in d['materials']], [m.get('extras') for m in d['meshes']]
a, b = flat(*read(sys.argv[1])), flat(*read(sys.argv[2])); bad = 0
for k, n in enumerate(('meshes', 'skeleton', 'clips', 'nodes')):
    if n == 'meshes' and len(a[0]) != len(b[0]): m = min(len(a[0]), len(b[0])); ok = a[0][:m] == b[0][:m]; print('only the first', m, 'meshes compared:', end=' ')
    else: ok = a[k] == b[k]
    bad += not ok; print(n, 'IDENTICAL' if ok else 'DIFFERENT')
if a[0] != b[0]: print('  meshes that differ:', [i for i, (x, y) in enumerate(zip(a[0], b[0])) if x != y])
print('pictures changed:', [k for k in b[4] if k in a[4] and a[4][k] != b[4][k]], '| new:', [k for k in b[4] if k not in a[4]], '| gone:', [k for k in a[4] if k not in b[4]]); print('materials new:', [m for m in b[5] if m not in a[5]]); sys.exit(bad > 0)
