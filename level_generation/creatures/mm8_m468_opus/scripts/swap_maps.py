"""swap_maps.py <in.glb> <out.glb> <ramps.json> <dir ...>: puts pictures (by their name in the GLB, first folder that has them) and the tier ramps into a finished GLB. Meshes, UVs, rig, clips and far levels keep their bytes; that is asserted."""
import hashlib, json, re, struct, sys; from pathlib import Path
src, out, rf, *dirs = sys.argv[1:]
def read(f): b = Path(f).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def geo(d, B): v = d['bufferViews']; return [(json.dumps({k: x for k, x in a.items() if k != 'bufferView'}, sort_keys=True), v[a['bufferView']].get('byteStride'), hashlib.sha256(B[v[a['bufferView']].get('byteOffset', 0):][:v[a['bufferView']]['byteLength']]).hexdigest()) for a in d['accessors']]
d, B = read(src); g0 = geo(d, B); keep = {k: json.dumps(d[k], sort_keys=True) for k in ('meshes', 'nodes', 'skins', 'animations', 'textures', 'samplers')}; own = {v['bufferView']: v['name'] for v in d['images']}; N = bytearray(); done = []; same = []
for i, v in enumerate(d['bufferViews']):
    o = v.get('byteOffset', 0); b = B[o:o + v['byteLength']]; f = next((Path(x) / (own[i] + '.png') for x in dirs if (Path(x) / (own[i] + '.png')).exists()), None) if i in own else None
    if f: (done if f.read_bytes() != b else same).append(own[i]); b = f.read_bytes()
    N.extend(bytes(-len(N) % 4)); v['byteOffset'] = len(N); v['byteLength'] = len(b); N.extend(b)
R = json.loads(Path(rf).read_text())['materials'][0]['ramps']; hit = 0
for m in d['materials']:
    n = re.sub(r'_lod\d$', '', m['name'].lower())
    if n in R: assert 'openyamm_region_ramps' in m['extras']; m['extras']['openyamm_region_ramps'] = R[n]; hit += 1
d['buffers'][0]['byteLength'] = len(N); assert geo(d, bytes(N)) == g0 and all(json.dumps(d[k], sort_keys=True) == v for k, v in keep.items())
j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); N.extend(bytes(-len(N) % 4)); d['buffers'][0]['byteLength'] = len(N); Path(out).write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(N)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(N), b'BIN\0') + N)
print('changed', done, 'same', same, 'never named', sorted(set(own.values()) - set(done) - set(same)), 'ramps in', hit, 'materials; accessors, meshes, nodes, skins, clips identical')
