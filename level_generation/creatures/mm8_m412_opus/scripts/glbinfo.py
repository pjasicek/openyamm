import json, struct, sys
b = open(sys.argv[1], 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); A = d['accessors']
for m in d['meshes']: print(m['name'], m.get('extras'), [(d['materials'][p['material']]['name'], A[p['indices']]['count'] // 3, [(v['variants'], d['materials'][v['material']]['name']) for v in p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])]) for p in m['primitives']])
