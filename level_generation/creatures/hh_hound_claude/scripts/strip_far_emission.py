#!/usr/bin/env python3
"""Far colour LODs (<material>_LOD2/_LOD3) have their own UVs, so the LOD0 ember mask does not fit them: drop their
emissive texture and factor (no ember glow below about 180 px on screen). The images stay shared with LOD0/LOD1.
Usage: strip_far_emission.py <glb> (in place)."""
import json, struct, sys, re

p = sys.argv[1]
b = bytearray(open(p, 'rb').read())
n = struct.unpack('<I', b[12:16])[0]
doc = json.loads(b[20:20 + n])
k = 0
for m in doc['materials']:
    if re.search(r'_LOD[23]$', m.get('name', '')) and ('emissiveTexture' in m or 'emissiveFactor' in m):
        m.pop('emissiveTexture', None); m.pop('emissiveFactor', None)
        (m.get('extensions') or {}).pop('KHR_materials_emissive_strength', None)
        ex = m.get('extras') or {}
        for key in ('openyamm_pulse', 'openyamm_bloom', 'openyamm_flicker'):
            ex.pop(key, None)
        k += 1
js = json.dumps(doc, separators=(',', ':')).encode()
js += b' ' * ((4 - len(js) % 4) % 4)
rest = b[20 + n:]
out = bytearray(b[:12]) + struct.pack('<I', len(js)) + b'JSON' + js + rest
struct.pack_into('<I', out, 8, len(out))
open(p, 'wb').write(out)
print('STRIPPED far emission on', k, 'materials')
