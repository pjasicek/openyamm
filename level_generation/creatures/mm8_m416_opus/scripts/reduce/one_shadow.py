"""one_shadow.py <in.glb> <level> <out.glb>: test copy with shadow mesh <level> in all four slots (the game picks the shadow level by shadow-map texels, not by `render lod`)."""
import json, struct, sys
b = open(sys.argv[1], 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); k = int(sys.argv[2]); m = next(m for m in d['meshes'] if 'openyamm_shadow_lods' in m.get('extras', {})); s = m['extras']['openyamm_shadow_lods']; q = json.dumps(d['meshes'][s[k]]['primitives'])
for i in s: d['meshes'][i]['primitives'] = json.loads(q)
j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); r = b[20 + n:]; open(sys.argv[3], 'wb').write(struct.pack('<III', 0x46546C67, 2, 20 + len(j) + len(r)) + struct.pack('<II', len(j), 0x4E4F534A) + j + r)
