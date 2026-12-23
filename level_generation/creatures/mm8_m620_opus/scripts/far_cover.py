"""far_cover.py <baked.glb> <old baked.glb>: which back faces of LOD2 and LOD3 get a turned copy: cover.py's rays plus the visible gaps of gap_faces.py (work/tmp/gaps.LOD*.json, 4 mm pixels, 12 of them = one ray).
LOD0 and LOD1 keep the choice made for <old baked.glb> (same meshes, checked), so they stay as installed. Then run cover.py -- <baked.glb> <out.glb>."""
import collections, hashlib, json, struct, sys; from pathlib import Path
P = Path(__file__).resolve().parents[1]
def read(f): b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def mesh(d, B, name): m = next(x for x in d['meshes'] if x['name'] == name); return [hashlib.md5(B[d['bufferViews'][d['accessors'][i]['bufferView']].get('byteOffset', 0):][:d['bufferViews'][d['accessors'][i]['bufferView']]['byteLength']]).hexdigest() for p in m['primitives'] for i in (p['indices'], *[p['attributes'][k] for k in sorted(p['attributes'])])]
new, old = sys.argv[1:3]; N, O = read(new), read(old); geo = json.loads(Path(f'{new}.LOD2.json').read_text())['geo']; assert geo == json.loads(Path(f'{new}.LOD3.json').read_text())['geo']
for l, name in (('LOD0', 'Peasant'), ('LOD1', 'Peasant_LOD1')): assert mesh(*N, name) == mesh(*O, name), l + ' changed'; h = json.loads(Path(f'{old}.{l}.json').read_text()); h['geo'] = geo; Path(f'{new}.{l}.json').write_text(json.dumps(h)); print(l, 'unchanged')
for l in ('LOD2', 'LOD3'):
    f = Path(f'{new}.{l}.json'); h = json.loads(f.read_text()); rays = h.get('rays') or h['hit']; c = collections.Counter({a: float(b) for a, b in rays})
    for a, b in json.loads((Path(__import__('os').environ.get('GAPS') or P / 'work/tmp') / f'gaps.{l}.json').read_text()): c[a] += b / 12
    f.write_text(json.dumps(dict(geo=geo, rays=rays, hit=c.most_common()))); print(l, len(c), 'back faces')
