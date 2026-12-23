"""shadow_slot.py <glb> <out.glb> <k>: a test file only: shadow mesh k in slot 0, so that a close film shows it."""
import json, struct, sys
b = open(sys.argv[1], 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); k = int(sys.argv[3])
for m in d['meshes']:
    if 'openyamm_shadow_lods' in m.get('extras', {}): x = m['extras']['openyamm_shadow_lods']; x[0], x[k] = x[k], x[0]; print(m['name'], m['extras']['openyamm_shadow_lods'])
j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); r = b[20 + n:]; open(sys.argv[2], 'wb').write(struct.pack('<III', 0x46546C67, 2, 20 + len(j) + len(r)) + struct.pack('<II', len(j), 0x4E4F534A) + j + r)
