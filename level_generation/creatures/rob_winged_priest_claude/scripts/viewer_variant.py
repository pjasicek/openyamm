#!/usr/bin/env python3
"""Review-viewer copy of a GLB with KHR_materials_variants resolved to one variant (the shared review viewer does not
select variants): every primitive gets the material its mapping gives the variant, the extension is dropped.
The runtime file is not changed. Usage: viewer_variant.py <in glb> <variant name> <out glb>"""
import json
import struct
import sys

src, variant, dst = sys.argv[1:4]
raw = open(src, 'rb').read()
n = struct.unpack_from('<I', raw, 12)[0]
doc = json.loads(raw[20:20 + n])
rest = raw[20 + n:]
names = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
vi = names.index(variant)
changed = 0
for mesh in doc['meshes']:
    for p in mesh['primitives']:
        ext = p.get('extensions', {}).pop('KHR_materials_variants', None)
        if ext:
            for m in ext['mappings']:
                if vi in m['variants']:
                    p['material'] = m['material']
                    changed += 1
        if 'extensions' in p and not p['extensions']:
            del p['extensions']
doc['extensions'].pop('KHR_materials_variants')
if not doc['extensions']:
    del doc['extensions']
doc['extensionsUsed'] = [e for e in doc.get('extensionsUsed', []) if e != 'KHR_materials_variants']
if not doc['extensionsUsed']:
    del doc['extensionsUsed']
text = json.dumps(doc, separators=(',', ':')).encode()
text += b' ' * (-len(text) % 4)
out = struct.pack('<II', len(text), 0x4E4F534A) + text + rest
open(dst, 'wb').write(struct.pack('<III', 0x46546C67, 2, 12 + len(out)) + out)
print('VARIANT', variant, 'primitives', changed, '->', dst)
