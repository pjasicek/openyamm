#!/usr/bin/env python3
"""rob_zombie T2R (lane B3): the T export carries five KHR variants (the base's m438_a/b/c, then rob_zombie_a/b, the
skins the bindings name). l6_add_tiers.py treats variant 0/1/2 as skins a/b/c, so the texpass source is normalised
first: the variants become [rob_zombie_a, rob_zombie_b], each primitive maps them to the materials the T export gave
rob_zombie_a/b, renamed Zombie_A[_LODn] and Zombie_B[_LODn] (l6_add_tiers.py finds the far LOD materials by the
<name>_LOD<n> pattern), the default material is skin a's, and the base's m438 materials are compacted away.
Usage: b3_variants.py <in glb> <out glb>"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import region_variants as RV  # noqa: E402

src, dst = sys.argv[1:3]
doc, binary = RV.read_glb(src)
names = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
keep = [names.index('rob_zombie_a'), names.index('rob_zombie_b')]
renamed = {}
for mesh in doc['meshes']:
    for pr in mesh['primitives']:
        ext = pr.get('extensions', {}).get('KHR_materials_variants')
        if not ext:
            continue
        by_variant = {v: mp['material'] for mp in ext['mappings'] for v in mp['variants']}
        mats = [by_variant[k] for k in keep]
        ext['mappings'] = [{'material': m, 'variants': [i]} for i, m in enumerate(mats)]
        pr['material'] = mats[0]
        for skin, m in zip('ab', mats):
            hit = re.match(r'(.+)_A(_LOD\d)?_rob_zombie_' + skin + '$', doc['materials'][m]['name'])
            assert hit, doc['materials'][m]['name']
            renamed[m] = f'{hit.group(1)}_{skin.upper()}{hit.group(2) or ""}'
for m, n in renamed.items():
    doc['materials'][m]['name'] = n
doc['extensions']['KHR_materials_variants']['variants'] = [{'name': 'rob_zombie_a'}, {'name': 'rob_zombie_b'}]
doc, binary = RV._compact(doc, binary)
RV.write_glb(dst, doc, binary)
print('WROTE', dst, sorted(renamed.values()))
