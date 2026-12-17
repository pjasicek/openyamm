#!/usr/bin/env python3
"""rob_dragon T2R (lane B3): the six skins on the applied GLB (the three sets' new layouts and tier A's final maps in
the shared Dragon{Body,Head,Wings}_A slots; the base's B and C materials already shared those images).
For every skin s in a-f and every material X_A (DragonBody_A, DragonHead_A, DragonWings_A and their _LOD2/_LOD3), a copy
named X_A..._rob_dragon_<s> takes the set's ramps textures/rob_<set>_<s>_ramps.json (far LODs: their LOD0 set's ramps;
lod_repair's fix_variant_maps --all re-transfers far maps per variant afterwards). KHR_materials_variants becomes the six
skins rob_dragon_a..f (the base's m182_a/b/c skins are dropped with their materials), each primitive's default
material is skin a's copy, and unreferenced materials, textures and images are compacted away.
Usage: dragon_tiers.py <in glb> <out glb>"""
import copy
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared'))
import region_variants as RV  # noqa: E402

src, dst = sys.argv[1:3]
SKINS = 'abcdef'
SETS = {'DragonBody': 'body', 'DragonHead': 'head', 'DragonWings': 'wings'}
doc, binary = RV.read_glb(src)
mats = {m['name']: i for i, m in enumerate(doc['materials'])}
ramps = {(st, s): json.load(open(HERE / 'textures' / f'rob_{st}_{s}_ramps.json'))['ramps']
         for st in SETS.values() for s in SKINS}
copies = {}   # (A material index, skin) -> new material index
for name, mi in list(mats.items()):
    hit = re.match(r'(Dragon(?:Body|Head|Wings))_A(_LOD\d)?$', name)
    if not hit:
        continue
    st = SETS[hit.group(1)]
    for s in SKINS:
        m = copy.deepcopy(doc['materials'][mi])
        m['name'] = f'{name}_rob_dragon_{s}'
        m.setdefault('extras', {})['openyamm_region_ramps'] = ramps[(st, s)]
        doc['materials'].append(m)
        copies[(mi, s)] = len(doc['materials']) - 1
a_of = {}     # any base material index (A, B or C of a set and LOD) -> that set's and LOD's A material index
for name, mi in mats.items():
    hit = re.match(r'(Dragon(?:Body|Head|Wings))_[ABC](_LOD\d)?$', name)
    if hit:
        a_of[mi] = mats[f'{hit.group(1)}_A{hit.group(2) or ""}']
changed = 0
for mesh in doc['meshes']:
    for pr in mesh['primitives']:
        if 'material' not in pr or pr['material'] not in a_of:
            continue
        am = a_of[pr['material']]
        pr['material'] = copies[(am, 'a')]
        pr.setdefault('extensions', {})['KHR_materials_variants'] = {
            'mappings': [{'material': copies[(am, s)], 'variants': [vi]} for vi, s in enumerate(SKINS)]}
        changed += 1
doc['extensions']['KHR_materials_variants']['variants'] = [{'name': f'rob_dragon_{s}'} for s in SKINS]
doc, binary = RV._compact(doc, binary)
RV.write_glb(dst, doc, binary)
print(f'WROTE {dst}: {changed} primitives, {len(copies)} skin materials, {len(doc["materials"])} materials after compact')
