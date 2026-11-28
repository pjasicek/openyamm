"""Give a GLB without KHR_materials_variants one named variant (the skin kc_apply keys and the binding selects):
every primitive of every mesh (LODs and shadows included) maps the variant to its own default material.

    add_variant.py <in.glb> <out.glb> <variant>

A GLB that already has variants gets the new one as a copy of the defaults too (materials shared, not duplicated).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
from region_variants import read_glb, write_glb  # noqa: E402

src, dst, name = sys.argv[1:4]
doc, binary = read_glb(src)
ext = doc.setdefault('extensions', {}).setdefault('KHR_materials_variants', {'variants': []})
names = [v['name'] for v in ext['variants']]
if name in names:
    raise SystemExit(f'{src} already has variant {name}')
index = len(names)
ext['variants'].append({'name': name})
used = doc.setdefault('extensionsUsed', [])
if 'KHR_materials_variants' not in used:
    used.append('KHR_materials_variants')
count = 0
for mesh in doc['meshes']:
    for primitive in mesh['primitives']:
        if 'material' not in primitive:
            continue
        mappings = primitive.setdefault('extensions', {}).setdefault('KHR_materials_variants', {'mappings': []})
        mappings['mappings'].append({'material': primitive['material'], 'variants': [index]})
        count += 1
write_glb(dst, doc, binary)
print('VARIANT', name, 'on', count, 'primitives ->', dst)
