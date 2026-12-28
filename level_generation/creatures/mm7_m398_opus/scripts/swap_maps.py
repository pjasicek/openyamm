"""swap_maps.py <in.glb> <maps dir> <out.glb>: new pictures (every level whose picture is in the folder, named as in the GLB) and cloth ramps in a finished GLB. Meshes, UVs, rig, clips, far levels keep their bytes (asserted)."""
import hashlib, json, re, struct, sys; from pathlib import Path
src, D, out = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
def read(f): b = Path(f).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def geo(d, B): return [(json.dumps({k: v for k, v in a.items() if k != 'bufferView'}, sort_keys=True), hashlib.sha256(B[d['bufferViews'][a['bufferView']].get('byteOffset', 0):][:d['bufferViews'][a['bufferView']]['byteLength']]).hexdigest()) for a in d['accessors']]
d, B = read(src); g0 = geo(d, B); keep = {k: json.dumps(d[k], sort_keys=True) for k in ('meshes', 'nodes', 'skins', 'animations')}; own = {v['bufferView']: v['name'] for v in d['images']}; N = bytearray(); changed = []
for i, v in enumerate(d['bufferViews']):
    b = B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]; f = D / (own.get(i, '-') + '.png')
    if i in own and f.exists():
        if f.read_bytes() != b: changed.append(own[i])
        b = f.read_bytes()
    N.extend(bytes(-len(N) % 4)); v['byteOffset'] = len(N); v['byteLength'] = len(b); N.extend(b)
ramps = json.loads((D / 'ramps.json').read_text())['materials'][0]['ramps']
for m in d['materials']:
    n = re.sub(r'_lod\d$', '', m['name'].lower())
    if n in ramps: m['extras']['openyamm_region_ramps'] = ramps[n]
d['buffers'][0]['byteLength'] = len(N); N.extend(bytes(-len(N) % 4)); assert geo(d, bytes(N)) == g0 and all(json.dumps(d[k], sort_keys=True) == v for k, v in keep.items())
j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); Path(out).write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(N)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(N), b'BIN\0') + N); print(Path(out).name, 'pictures changed:', changed, '; every accessor, mesh, node, skin and clip identical')
