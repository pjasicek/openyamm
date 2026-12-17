#!/usr/bin/env python3
"""Gives every primitive that uses LOD0's body material but lost its KHR_materials_variants mapping on the way
through the LOD builds (LOD1 from build_lods_seam.py, the LOD0/LOD1 shadow copies) LOD0's mapping, so each tier's
paint reaches every LOD. Fails if a primitive without a mapping uses another material.
Usage: fix_variant_mappings.py <in glb> <out glb>"""
import json
import struct
import sys

src, dst = sys.argv[1:3]
raw = open(src, 'rb').read()
n = struct.unpack_from('<I', raw, 12)[0]
doc = json.loads(raw[20:20 + n])
rest = raw[20 + n:]
lod0 = next(m for m in doc['meshes'] if 'openyamm_lods' in (m.get('extras') or {}))
ref = lod0['primitives'][0]
mapping = ref['extensions']['KHR_materials_variants']
fixed = []
for mi, mesh in enumerate(doc['meshes']):
    for pi, p in enumerate(mesh['primitives']):
        if 'KHR_materials_variants' in p.get('extensions', {}):
            continue
        if p.get('material') != ref['material']:
            raise SystemExit(f'{mesh.get("name")} primitive {pi}: material {p.get("material")} has no mapping')
        p.setdefault('extensions', {})['KHR_materials_variants'] = json.loads(json.dumps(mapping))
        fixed.append(mesh.get('name'))
text = json.dumps(doc, separators=(',', ':')).encode()
text += b' ' * (-len(text) % 4)
out = struct.pack('<II', len(text), 0x4E4F534A) + text + rest
open(dst, 'wb').write(struct.pack('<III', 0x46546C67, 2, 12 + len(out)) + out)
print('MAPPINGS added to', fixed)
