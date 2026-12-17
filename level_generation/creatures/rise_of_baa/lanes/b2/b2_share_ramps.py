#!/usr/bin/env python3
"""Lane B2 (T->R): l6_add_tiers.py gives the per-skin ramps to each mesh's first primitive only. A body painted as one
image set over several primitives (the hydra: body and HydraHeads share the paint, the mask and the layout,
merge_sets) needs the same ramps on the other primitives, or their skins keep the base's own one-region ramps (round 1:
all five heads stayed the base's bright green on every skin). For every mesh with more than one primitive: each other
primitive's material for skin <v> takes the ramps of primitive 0's material for skin <v>, when both use the same
region-mask image (LOD0 and LOD1 share it; the far LODs get theirs from l6_add_tiers.py's copy and lod_repair's
fix_variant_maps.py, which keeps the ramps). Run after l6_add_tiers.py. Usage: b2_share_ramps.py <family> <in> <out>"""
import copy
import sys
from pathlib import Path

CREATURES = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
family, src, dst = sys.argv[1:4]
sys.path.insert(0, str(CREATURES / f'rob_{family}_claude' / 'scripts'))
from glb import Glb  # noqa: E402

g = Glb(src)
doc = g.doc
mats = doc['materials']


def mask_image(mi):
    ex = mats[mi].get('extras', {})
    return doc['textures'][ex['openyamm_region_mask']['index']]['source'] if 'openyamm_region_mask' in ex else None


def per_variant(prim):
    out = {}
    for mp in prim.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
        for v in mp['variants']:
            out[v] = mp['material']
    return out


done = set()
for mesh in doc['meshes']:
    prims = mesh['primitives']
    if len(prims) < 2:
        continue
    first = per_variant(prims[0])
    for prim in prims[1:]:
        for v, mi in per_variant(prim).items():
            fi = first.get(v)
            if fi is None or mi in done or mask_image(mi) is None or mask_image(mi) != mask_image(fi):
                continue
            mats[mi]['extras']['openyamm_region_ramps'] = copy.deepcopy(mats[fi]['extras']['openyamm_region_ramps'])
            done.add(mi)
            print(f'{mesh["name"]}: {mats[mi]["name"]} <- ramps of {mats[fi]["name"]}')
# far LODs: <material>_LOD2/_LOD3 take their LOD0 material's ramps again (l6_add_tiers.py copied them before the fix)
names = {m['name']: i for i, m in enumerate(mats)}
for i, m in enumerate(mats):
    for suffix in ('_LOD2', '_LOD3'):
        base = names.get(m['name'][:-len(suffix)]) if m['name'].endswith(suffix) else None
        if base in done and 'openyamm_region_ramps' in m.get('extras', {}):
            m['extras']['openyamm_region_ramps'] = copy.deepcopy(mats[base]['extras']['openyamm_region_ramps'])
            print(f'{m["name"]} <- ramps of {mats[base]["name"]}')
g.save(dst)
print('WROTE', dst, len(done), 'materials')
