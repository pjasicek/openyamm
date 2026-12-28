"""one_level.py <in.glb> <level> <out.glb>: this far level as the only mesh, for the picture tools"""
import json, struct, sys; from pathlib import Path
b = Path(sys.argv[1]).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); m = next(m for m in d['meshes'] if 'openyamm_lods' in m.get('extras', {})); l = int(sys.argv[2])
if l: m['primitives'] = d['meshes'][m['extras']['openyamm_lods'][l - 1]]['primitives']
m.pop('extras'); d['meshes'] = [m]; next(x for x in d['nodes'] if 'mesh' in x)['mesh'] = 0; j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); r = b[20 + n:]; Path(sys.argv[3]).write_bytes(struct.pack('<4sII', b'glTF', 2, 20 + len(j) + len(r)) + struct.pack('<I4s', len(j), b'JSON') + j + r)
