"""F5 changes necklace colour, leaf mask and LOD1 UVs. Verify every corner, variant and clip."""
import sys

import numpy as np

from glb import Glb


before, after = [Glb(path) for path in sys.argv[1:]]
for k in ('nodes', 'skins', 'animations', 'extensions'):
    assert before.doc[k] == after.doc[k], k
for clip in before.doc['animations']:
    for sampler in clip['samplers']:
        for channel in ('input', 'output'):
            key = sampler[channel]
            assert np.array_equal(before.accessor(key), after.accessor(key))
for a, b in zip(before.doc['meshes'], after.doc['meshes'], strict=True):
    assert a['name'] == b['name']
    for p, q in zip(a['primitives'], b['primitives'], strict=True):
        assert p.get('extensions') == q.get('extensions')
        assert p.get('material') == q.get('material')
        left, right = before.accessor(p['indices']), after.accessor(q['indices'])
        for key in p['attributes']:
            src = before.accessor(p['attributes'][key])[left]
            dst = after.accessor(q['attributes'][key])[right]
            if key == 'TEXCOORD_0' and 'LOD1' in a['name']:
                print(a['name'], 'revised UV corners:', (src != dst).any(1).sum())
            else:
                assert np.array_equal(src, dst), (a['name'], key)
for a, b in zip(before.doc['materials'], after.doc['materials'], strict=True):
    assert a['name'] == b['name']
    assert a['extras']['openyamm_region_ramps'] == b['extras']['openyamm_region_ramps']
    for field, role in (('pbrMetallicRoughness', 'baseColorTexture'), ('extras', 'openyamm_region_mask'),
                        ('pbrMetallicRoughness', 'metallicRoughnessTexture'), ('', 'normalTexture')):
        def read(model, m):
            ref = (m[field] if field else m)[role]['index']
            return np.array(model.image(model.doc['textures'][ref]['source']))
        x, y = read(before, a), read(after, b)
        count = (x != y).any(2).sum()
        if count:
            print(a['name'], role, count)
            assert ((a['name'].startswith('Elf_A') and role == 'baseColorTexture')
                    or (a['name'].startswith('Elf_B') and role == 'openyamm_region_mask'))
print('PASS: unchanged positions, weights, normals, clips, variants, ramps and unrelated images')
