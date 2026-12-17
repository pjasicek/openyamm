"""A paint-only rebuild without a second far-LOD repair: the accepted repair step (geometry, LODs, UVs) takes the new
candidate's LOD0 maps and LOD0 material extras (region ramps). Images are matched by name, materials by name; the far
LOD maps are then re-transferred by fix_variant_maps.py --all as after the repair.
Refuses when the LOD0 meshes differ (triangle count, positions).
Use --finished after LOD transfer to keep the fitted hand animation and update every map.
Usage: swap_lod0_maps.py <repair step glb> <new candidate glb> <out glb> [--finished]"""
import sys

import numpy as np

from glb import Glb

step, cand, out = sys.argv[1:4]
gs, gc = Glb(step), Glb(cand)
ms, mc = gs.doc['meshes'][0], gc.doc['meshes'][0]
ps = gs.accessor(ms['primitives'][0]['attributes']['POSITION'])
pc = gc.accessor(mc['primitives'][0]['attributes']['POSITION'])
fs = gs.accessor(ms['primitives'][0]['indices'])
fc = gc.accessor(mc['primitives'][0]['indices'])
assert len(fs) == len(fc) and np.abs(ps[fs] - pc[fc]).max() < 1e-6, 'LOD0 differs: run the far-LOD repair again'
far = {m['name'] for m in gc.doc['materials'] if '_LOD' in m['name']}
cand_images = {im.get('name'): i for i, im in enumerate(gc.doc['images'])}
lod0_images = set()
if sys.argv[4:] == ['--finished']:
    assert len(cand_images) == len(gc.doc['images']) and None not in cand_images
    assert cand_images.keys() == {im['name'] for im in gs.doc['images']}
    assert [m['name'] for m in gs.doc['materials']] == [m['name'] for m in gc.doc['materials']]
    for left, right in zip(gs.doc['meshes'], gc.doc['meshes'], strict=True):
        for a, b in zip(left['primitives'], right['primitives'], strict=True):
            for key in ('POSITION', 'TEXCOORD_0'):
                assert np.array_equal(gs.accessor(a['attributes'][key]), gc.accessor(b['attributes'][key]))
            assert np.array_equal(gs.accessor(a['indices']), gc.accessor(b['indices']))
    far.clear()
    lod0_images.update(cand_images.values())
for m in gc.doc['materials']:
    if m['name'] in far:
        continue
    for key in ('baseColorTexture', 'metallicRoughnessTexture'):
        t = m.get('pbrMetallicRoughness', {}).get(key)
        if t:
            lod0_images.add(gc.doc['textures'][t['index']]['source'])
    for key in ('normalTexture',):
        if key in m:
            lod0_images.add(gc.doc['textures'][m[key]['index']]['source'])
    mask = m.get('extras', {}).get('openyamm_region_mask')
    if mask:
        lod0_images.add(gc.doc['textures'][mask['index']]['source'])
swapped = []
for i, im in enumerate(gs.doc['images']):
    j = cand_images.get(im.get('name'))
    if j is not None and j in lod0_images:
        gs.set_image(i, gc.view_bytes(gc.doc['images'][j]['bufferView']), name=im.get('name'))
        swapped.append(im.get('name'))
by_name = {m['name']: m for m in gc.doc['materials']}
for m in gs.doc['materials']:
    if m['name'] in by_name and m['name'] not in far:
        src = by_name[m['name']]
        for key in ('openyamm_region_ramps',):
            if key in src.get('extras', {}):
                m.setdefault('extras', {})[key] = src['extras'][key]
gs.save(out)
print('SWAPPED', swapped)
