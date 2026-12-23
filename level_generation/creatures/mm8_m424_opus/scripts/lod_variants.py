"""lod_variants.py <glb>: every reduced colour and shadow mesh gets the colour-variant list of LOD0's primitive with the same material (build_actor_lods.py drops it)."""
import json, struct, sys
b = open(sys.argv[1], 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); rest = b[20 + n:]; k = 0
V = {p['material']: p['extensions'] for p in d['meshes'][0]['primitives'] if 'extensions' in p}; assert len(V) == 1
for m in d['meshes'][1:]:
    for p in m['primitives']:
        if 'extensions' not in p and p['material'] in V: p['extensions'] = V[p['material']]; k += 1
j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
open(sys.argv[1], 'wb').write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + len(rest)) + struct.pack('<II', len(j), 0x4E4F534A) + j + rest); print('variants added to', k, 'primitives')
