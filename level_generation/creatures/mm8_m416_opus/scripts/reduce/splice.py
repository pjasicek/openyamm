"""splice.py <build.glb> <installed.glb> <out.glb> <mesh>...: the build with the named meshes taken byte for byte from the installed GLB (the decimate is not repeatable to the last bit). They must use the same materials. Unused accessors and views are dropped, everything else is copied."""
import json, struct, sys, copy
def load(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
(j, d), (i, e) = load(sys.argv[1]), load(sys.argv[2]); assert j['materials'][0] == i['materials'][0]; views = []; blob = bytearray(); done = {}
def view(src, data, k):
    if (id(src), k) not in done:
        v = dict(src['bufferViews'][k]); o = v.get('byteOffset', 0); blob.extend(b'\0' * (-len(blob) % 8)); v['byteOffset'] = len(blob); v['buffer'] = 0; blob.extend(data[o:o + v['byteLength']]); done[id(src), k] = len(views); views.append(v)
    return done[id(src), k]
acc = []; seen = {}
def accessor(src, data, k):
    if (id(src), k) not in seen: a = dict(src['accessors'][k]); assert 'sparse' not in a; a['bufferView'] = view(src, data, a['bufferView']); seen[id(src), k] = len(acc); acc.append(a)
    return seen[id(src), k]
o = copy.deepcopy(j); old = {m['name']: m for m in i['meshes']}
for q, m in enumerate(o['meshes']):
    s, t = (i, e) if m['name'] in sys.argv[4:] else (j, d)
    if s is i:
        new = copy.deepcopy(old[m['name']])
        for p, r in zip(new['primitives'], m['primitives'], strict=True): assert i['materials'][p['material']] == j['materials'][r['material']], m['name']; p['material'] = r['material']; p['extensions'] = r['extensions'] if 'extensions' in r else p.get('extensions', {})
        o['meshes'][q] = m = new
    for p in m['primitives']: p['attributes'] = {k: accessor(s, t, a) for k, a in p['attributes'].items()}; p['indices'] = accessor(s, t, p['indices']); assert not p.get('targets')
for s in o.get('skins', []): s['inverseBindMatrices'] = accessor(j, d, s['inverseBindMatrices'])
for c in o.get('animations', []):
    for s in c['samplers']: s['input'] = accessor(j, d, s['input']); s['output'] = accessor(j, d, s['output'])
for im in o['images']: im['bufferView'] = view(j, d, im['bufferView'])
blob.extend(b'\0' * (-len(blob) % 4)); o['accessors'] = acc; o['bufferViews'] = views; o['buffers'] = [{'byteLength': len(blob)}]; t = json.dumps(o, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
open(sys.argv[3], 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(blob)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(blob), 0x4E4942) + blob); print('WROTE', sys.argv[3])
