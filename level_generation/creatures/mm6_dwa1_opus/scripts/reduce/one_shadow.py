"""one_shadow.py <in.glb> <shadow level> <out.glb>: LOD0 in colour and this one shadow mesh at every level, so that a film shows the shadow mesh alone"""
import json, struct, sys; from pathlib import Path
b = Path(sys.argv[1]).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); m = next(m for m in d['meshes'] if 'openyamm_shadow_lods' in m.get('extras', {})); i = m['extras']['openyamm_shadow_lods'][int(sys.argv[2])]; o = m['extras']['openyamm_shadow_lods']; q = d['meshes'][i]
for k in o: d['meshes'][k] = dict(q, name=d['meshes'][k]['name'])      # the game refuses the same mesh number twice
j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); r = b[20 + n:]; Path(sys.argv[3]).write_bytes(struct.pack('<4sII', b'glTF', 2, 20 + len(j) + len(r)) + struct.pack('<I4s', len(j), b'JSON') + j + r); print('shadow level', sys.argv[2], 'mesh', q['name'], [d['accessors'][d['meshes'][k]['primitives'][0]['indices']]['count'] // 3 for k in o])
