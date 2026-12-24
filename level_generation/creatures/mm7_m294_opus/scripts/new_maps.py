"""new_maps.py <lods.glb> <lod0.glb>: gives an existing LOD file the images and materials of a rebuilt LOD0 (only textures changed; the collapse is not the same twice, so its open faces would have to be searched again)."""
import json, struct, sys
def rd(f): b = open(f, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; return json.loads(b[20:20 + n]), bytearray(b[28 + n:])
d, B = rd(sys.argv[1]); e, E = rd(sys.argv[2]); assert [x['name'] for x in d['materials']][:len(e['materials'])] == [x['name'] for x in e['materials']] and [x['name'] for x in d['images']][:len(e['images'])] == [x['name'] for x in e['images']]
d['materials'][:len(e['materials'])] = e['materials']; d['textures'][:len(e['textures'])] = e['textures']      # a finished file has the far levels' own behind them: they stay
for x, y in zip(d['images'], e['images']): v = e['bufferViews'][y['bufferView']]; data = E[v.get('byteOffset', 0):][:v['byteLength']]; B.extend(b'\0' * (-len(B) % 4)); x['bufferView'] = len(d['bufferViews']); d['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(data))); B.extend(data)
B.extend(b'\0' * (-len(B) % 4)); used = {x['bufferView'] for x in d['images']} | {a['bufferView'] for a in d['accessors'] if 'bufferView' in a}; out = bytearray(); ren = {}      # old image bytes go
for i in sorted(used): v = d['bufferViews'][i]; out.extend(b'\0' * (-len(out) % 4)); data = B[v.get('byteOffset', 0):][:v['byteLength']]; ren[i] = len(ren); v['byteOffset'] = len(out); out.extend(data)
d['bufferViews'] = [d['bufferViews'][i] for i in sorted(used)]
for x in d['images'] + [a for a in d['accessors'] if 'bufferView' in a]: x['bufferView'] = ren[x['bufferView']]
out.extend(b'\0' * (-len(out) % 4)); d['buffers'][0]['byteLength'] = len(out); j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
open(sys.argv[1], 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(out)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(out), b'BIN\0') + out); print('NEW MAPS in', sys.argv[1], len(out))
