#!/usr/bin/env python3
"""Replace the region ramps in a built runtime GLB (every LOD's material copies) with a new ramps.json, without
rebuilding: a material named <prefix>_<A|B|C|...>[_LODn] takes ramps[<variant of that letter>]. Masks, maps, geometry
and clips are untouched. Usage: patch_ramps.py <glb> <ramps.json> [<variant prefix, e.g. gloamer_>] (in place)"""
import json, struct, sys
path, cfg = sys.argv[1], json.load(open(sys.argv[2]))
ramps = cfg['materials'][0]['ramps']
vp = sys.argv[3] if len(sys.argv) > 3 else cfg['variants'][0].rsplit('_', 1)[0] + '_'
b = bytearray(open(path, 'rb').read())
n = struct.unpack('<I', b[12:16])[0]
doc = json.loads(b[20:20 + n])
k = 0
for m in doc['materials']:
    ex = m.get('extras') or {}
    if 'openyamm_region_ramps' not in ex:
        continue
    letter = m['name'].split('_LOD')[0].rsplit('_', 1)[1].lower()
    ex['openyamm_region_ramps'] = ramps[vp + letter]
    k += 1
js = json.dumps(doc, separators=(',', ':')).encode()
js += b' ' * ((4 - len(js) % 4) % 4)
out = bytearray(b[:12]) + struct.pack('<I', len(js)) + b'JSON' + js + b[20 + n:]
struct.pack_into('<I', out, 8, len(out))
open(path, 'wb').write(out)
print('PATCHED ramps on', k, 'materials of', path)
