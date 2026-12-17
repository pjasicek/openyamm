#!/usr/bin/env python3
"""Lane B2 (serpentfly): the wing primitive's ramps. l6_add_tiers.py's heads= path gives the second LOD0 primitive
(the serpentfly's DflyWing set, painted by its own Meshy jobs on its own layout and image) the body's ramps; the wings
have their own region mask and so their own ramps: textures/rob_w<s>_ramps.json per skin s (b2_regions.py with
TEXPASS=texpass_wing.json for the wing paints wa and wc; b2_tier_ramps.py for a colour-only wb). A skin without its
own file takes its wing paint's (wa for a and b, wc for c, given as s=paint). The far LOD wing materials
(<name>_LOD2/_LOD3) take the same ramps. Usage: b2_wing_ramps.py <family> <in> <out> a=wa b=wa c=wc"""
import json
import sys
from pathlib import Path

CREATURES = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
family, src, dst = sys.argv[1:4]
paints = dict(a.split('=', 1) for a in sys.argv[4:])
HERE = CREATURES / f'rob_{family}_claude'
sys.path.insert(0, str(HERE / 'scripts'))
from glb import Glb  # noqa: E402

g = Glb(src)
doc = g.doc
mats = doc['materials']
names = {m['name']: i for i, m in enumerate(mats)}
mesh = next(m for m in doc['meshes'] if len(m['primitives']) > 1)
mapping = mesh['primitives'][1]['extensions']['KHR_materials_variants']['mappings']
# MM9's wing has no normal slot, so apply.py skips A/B's shared normal while l6_add_tiers.py adds C's.
normal = len(doc['textures'])
image = len(doc['images'])
doc['images'].append({})
g.set_image(image, (HERE / 'textures/rob_wa_final_normal.png').read_bytes(), name='rob_serpentfly_wa_normal')
doc['textures'].append({'sampler': 0, 'source': image})
for mp in mapping:
    for v in mp['variants']:
        s = 'abc'[v]
        own = HERE / 'textures' / f'rob_w{s}_ramps.json'
        rp = own if own.exists() else HERE / 'textures' / f'rob_{paints[s]}_ramps.json'
        ramps = json.loads(rp.read_text())['ramps']
        m = mats[mp['material']]
        if paints[s] == 'wa':
            m['normalTexture'] = {'index': normal}
        assert 'normalTexture' in m
        m.setdefault('extras', {})['openyamm_region_ramps'] = ramps
        print(f'{m["name"]} (skin {s}): ramps {rp.name}')
        for suffix in ('_LOD2', '_LOD3'):
            far = names.get(m['name'] + suffix)
            if far is not None:
                mats[far].setdefault('extras', {})['openyamm_region_ramps'] = ramps
g.save(dst)
print('WROTE', dst)
