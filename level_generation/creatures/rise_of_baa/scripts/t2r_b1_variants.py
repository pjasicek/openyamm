"""Check variant images used by each colour primitive of a B1 GLB.

Use python3 t2r_b1_variants.py <family> <model.glb>. Hash the image bytes, not just
the texture indices. Equal normal maps and empty region masks are allowed on heads.
"""
import hashlib
import sys
from pathlib import Path

family, path = sys.argv[1:]
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / f'rob_{family}_claude' / 'scripts'))
from glb import Glb

model = Glb(path)
doc = model.doc
variants = doc['extensions']['KHR_materials_variants']['variants']
tiers = range(len(variants))
mesh = next(n['mesh'] for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
materials = doc['materials']


def maps(index):
    mat = materials[index]
    pbr = mat['pbrMetallicRoughness']
    slots = [pbr['baseColorTexture'], mat['normalTexture'], pbr['metallicRoughnessTexture'],
             mat['extras']['openyamm_region_mask']]
    if 'emissiveTexture' in mat:
        slots.append(mat['emissiveTexture'])
    images = [doc['textures'][slot['index']]['source'] for slot in slots]
    return tuple(hashlib.sha256(model.view_bytes(doc['images'][i]['bufferView'])).hexdigest() for i in images)


print(family, len(variants), 'skins. Image SHA256 prefixes: albedo normal metal-rough mask [emission]')
near = []
for lod, mi in enumerate([mesh] + doc['meshes'][mesh]['extras']['openyamm_lods']):
    prims = doc['meshes'][mi]['primitives']
    for group, pr in enumerate(prims):
        mappings = pr['extensions']['KHR_materials_variants']['mappings']
        mapped = {i: mp['material'] for mp in mappings for i in mp['variants']}
        assert set(mapped) == set(tiers)
        values = [maps(mapped[t]) for t in tiers]
        for t, hashes in enumerate(values):
            mat = materials[mapped[t]]
            print(lod, group, variants[t]['name'], mat['name'], *(h[:8] for h in hashes))
        expected = {'storm_elemental': 2, 'corrupted_angel': 1}.get(family, len(variants))
        assert len({v[0] for v in values}) == expected, (lod, group)
        if family == 'storm_elemental':
            assert values[0] == values[1] and values[0][0] != values[2][0]
            assert materials[mapped[0]]['extras']['openyamm_region_ramps'] != materials[mapped[1]]['extras']['openyamm_region_ramps']
        if lod == 0:
            near.append(values)
        if lod == 1:
            assert values == near[group], group
        if family == 'djinn' and group == 1:
            assert [materials[mapped[t]].get('alphaMode','OPAQUE') for t in tiers] == ['MASK','OPAQUE','OPAQUE']
print('PASS')
