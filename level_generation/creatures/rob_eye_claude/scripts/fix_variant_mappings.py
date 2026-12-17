"""Gives every primitive that lost its KHR_materials_variants mapping on the way through the LOD builds the mapping of
the LOD0 primitive with the same default material, so each tier reaches every LOD (after the winged priest's script,
for several LOD0 primitives). Fails if a primitive's material has no LOD0 mapping.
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
by_mat = {}
for p in lod0['primitives']:
    ext = p.get('extensions', {}).get('KHR_materials_variants')
    if ext:
        by_mat[p.get('material')] = ext
fixed = []
for mesh in doc['meshes']:
    for pi, p in enumerate(mesh['primitives']):
        if 'KHR_materials_variants' in p.get('extensions', {}):
            continue
        if p.get('material') not in by_mat:
            raise SystemExit(f'{mesh.get("name")} primitive {pi}: material {p.get("material")} has no mapping')
        p.setdefault('extensions', {})['KHR_materials_variants'] = json.loads(json.dumps(by_mat[p.get('material')]))
        fixed.append(f'{mesh.get("name")}/{pi}')
text = json.dumps(doc, separators=(',', ':')).encode()
text += b' ' * (-len(text) % 4)
out = struct.pack('<II', len(text), 0x4E4F534A) + text + rest
open(dst, 'wb').write(struct.pack('<III', 0x46546C67, 2, 12 + len(out)) + out)
print('MAPPINGS added to', fixed)
