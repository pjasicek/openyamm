"""same_tex.py <old.glb> <new.glb>: images of LOD0 and LOD1 (byte hashes over every material variant), variant names, scene extras, bounds of LOD0"""
import sys, json, struct, hashlib
def rd(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def imgs(d, B, name):
    m = next(x for x in d['meshes'] if x.get('name') == name); out = []
    for p in m['primitives']:
        for i in [p.get('material')] + [q['material'] for q in p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])]:
            mt = d['materials'][i]; ref = []
            def walk(o, k=''):
                if isinstance(o, dict):
                    if 'index' in o and isinstance(o['index'], int): t = d['textures'][o['index']]; s = t.get('source', next((e['source'] for e in t.get('extensions', {}).values() if 'source' in e), None)); v = d['bufferViews'][d['images'][s]['bufferView']]; a = v.get('byteOffset', 0); ref.append((k, hashlib.sha256(B[a:a + v['byteLength']]).hexdigest()[:12]))
                    [walk(x, k + '/' + y) for y, x in o.items()]
            walk(mt); out.append((mt.get('name'), {k: v for k, v in mt.items() if isinstance(v, (int, float, str, list))}, ref))
    a = d['accessors'][m['primitives'][0]['attributes']['POSITION']]; return out, a.get('min'), a.get('max')
(o, OB), (n, NB) = map(rd, sys.argv[1:3]); names = [m['name'] for m in o['meshes'] if m['name'].split('_LOD')[-1] in '0' or '_' not in m['name'] or m['name'].endswith(('_LOD0', '_LOD1'))]
for x in names:
    if x in [m['name'] for m in n['meshes']]: a, b = imgs(o, OB, x), imgs(n, NB, x); print(x, 'materials and images same', a[0] == b[0], len(a[0]), 'bounds same', a[1:] == b[1:])
print('variants same', o.get('extensions') == n.get('extensions'), 'skins same', len(o.get('skins', [])) == len(n.get('skins', [])))
