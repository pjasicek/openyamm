"""Keep the head invariant, including explicit variant mappings for it."""
from pathlib import Path
import sys
P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'claude_shared'))
from region_variants import read_glb, write_glb, apply_variants

work = P / 'work'
apply_variants(work / 'shadow.glb', work / 'tiers.glb', P / 'textures/pman_ramps.json')
doc, data = read_glb(work / 'tiers.glb')
for mesh in doc['meshes']:
    for prim in mesh['primitives']:
        i = prim['material']
        if doc['materials'][i]['name'] == 'pman_head':
            prim.setdefault('extensions', {})['KHR_materials_variants'] = {
                'mappings': [dict(material=i, variants=[0, 1, 2])]}
write_glb(work / 'mapped.glb', doc, data)
