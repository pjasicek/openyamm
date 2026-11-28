"""Far LODs (2, 3) of atlas primitives that still share their material with LOD0 (rigid weapons, the Forge's resin
and brass: one material on every LOD) get their own material copies `<name>_LOD<n>` (every variant mapping too) and
their own maps transferred from the new LOD0 paint onto their existing far UVs (lod_repair_claude transfer_textures,
as tp_apply.py does for primitives that already had far materials). Emission maps are not carried to far LODs.
Usage: far_split.py <in.glb> <out.glb> <node> <prims comma> [size2 512] [size3 256]"""
import copy
import sys
import types

import numpy as np

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import tp_common as C  # noqa: E402
from glb import Glb, png  # noqa: E402

sys.modules.setdefault('pymeshlab', types.ModuleType('pymeshlab'))
sys.path.insert(0, str(C.CREATURES / 'lod_repair_claude' / 'scripts'))
import transfer_textures as TT  # noqa: E402

src, dst, node, prims = sys.argv[1:5]
prims = [int(p) for p in prims.split(',')]
sizes = {2: int(sys.argv[5]) if len(sys.argv) > 5 else 512, 3: int(sys.argv[6]) if len(sys.argv) > 6 else 256}
g = Glb(src)
doc = g.doc
mi = C.lod0_mesh_index(doc, node)
lods = doc['meshes'][mi]['extras']['openyamm_lods']
near = set()
for m in [mi] + lods[:1]:
    for p in doc['meshes'][m]['primitives']:
        near.update(C.primitive_materials(p))
plan = []
for level in (2, 3):
    if len(lods) < level:
        continue
    for pi in prims:
        pr = doc['meshes'][lods[level - 1]]['primitives'][pi]
        mats = C.primitive_materials(pr)
        if not set(mats) & near:
            continue
        plan.append((level, pi, pr, mats))
binary = g.bin
for level, pi, pr, mats in plan:
    lod0 = doc['meshes'][mi]['primitives'][pi]
    corners = TT.source_faces(doc, binary, pr)
    uv = g.accessor(pr['attributes']['TEXCOORD_0']).astype(np.float64)
    maps, coverage = TT.transfer(doc, binary, lod0, pr, corners, uv[corners], sizes[level])
    textures = {}
    for kind, picture in maps.items():
        doc['images'].append({'name': f"{doc['materials'][mats[0]]['name']}_lod{level}_{kind}"})
        g.set_image(len(doc['images']) - 1, png(picture))
        doc['textures'].append({'source': len(doc['images']) - 1, 'sampler': 0} if doc.get('samplers') else
                               {'source': len(doc['images']) - 1})
        textures[kind] = len(doc['textures']) - 1
    clones = {}
    for m in mats:
        mat = copy.deepcopy(doc['materials'][m])
        mat['name'] = f"{mat['name']}_LOD{level}"
        have = TT.material_maps(mat)
        pbr = mat.setdefault('pbrMetallicRoughness', {})
        if 'basecolor' in have and 'basecolor' in textures:
            pbr['baseColorTexture'] = {'index': textures['basecolor']}
        if 'mr' in have and 'mr' in textures:
            pbr['metallicRoughnessTexture'] = {'index': textures['mr']}
        if 'normal' in have and 'normal' in textures:
            mat['normalTexture'] = {**mat['normalTexture'], 'index': textures['normal']}
        if 'mask' in have and 'mask' in textures:
            mat['extras']['openyamm_region_mask'] = {'index': textures['mask']}
        if 'emissiveTexture' in mat:
            mat.pop('emissiveTexture')
            mat['emissiveFactor'] = [0, 0, 0]
        doc['materials'].append(mat)
        clones[m] = len(doc['materials']) - 1
    pr['material'] = clones[pr['material']]
    for mapping in pr.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
        mapping['material'] = clones[mapping['material']]
    print(f'LOD{level} prim {pi}: {len(clones)} materials split, {sizes[level]}px, {coverage:.0%} covered, '
          f'maps {sorted(maps)}')
g.save(dst)
print('FAR_SPLIT', dst)
