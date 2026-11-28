"""Tier data of an hh_overseer GLB after tp_apply.py: variants ov_a/ov_b/ov_c/ov_vharg (the old ov_krav slot is
renamed to ov_vharg; ov_ghulkat is dropped from the variant list and every mapping), each material's region ramps
from its set's tier_ramps.py JSON (by the material's variant, every LOD), and the factor-only glow cells' colour.

Usage: finish_materials.py <in.glb> <out.glb> PREFIX=ramps.json [PREFIX=ramps.json ...]
       (a material takes the JSON of the longest name prefix it starts with; glow materials start with OV_Glow)"""
import json
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb  # noqa: E402

GLOW = {'ov_a': [1.0, 0.36, 0.05], 'ov_b': [1.0, 0.24, 0.03], 'ov_c': [0.30, 1.0, 0.16], 'ov_vharg': [1.0, 0.17, 0.02]}
src, dst = sys.argv[1], sys.argv[2]
table = {}
for arg in sys.argv[3:]:
    k, v = arg.split('=', 1)
    table[k] = json.load(open(v))['ramps']
g = Glb(src)
doc = g.doc
ext = doc['extensions']['KHR_materials_variants']
old = [v['name'] for v in ext['variants']]
assert old[:5] == ['ov_a', 'ov_b', 'ov_c', 'ov_krav', 'ov_ghulkat'], old
drop = old.index('ov_ghulkat')
ext['variants'] = [{'name': n} for n in ['ov_a', 'ov_b', 'ov_c', 'ov_vharg']]
names = ['ov_a', 'ov_b', 'ov_c', 'ov_vharg']
mat_variant = {}
for mesh in doc['meshes']:
    for pr in mesh['primitives']:
        mat_variant.setdefault(pr['material'], 'ov_a')
        maps = pr.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])
        keep = []
        for m in maps:
            vs = [v for v in m['variants'] if v != drop]
            if vs:
                m['variants'] = vs
                keep.append(m)
                for v in vs:
                    mat_variant[m['material']] = names[v]
        if maps:
            pr['extensions']['KHR_materials_variants']['mappings'] = keep
set_count = {}
for mi, variant in mat_variant.items():
    mat = doc['materials'][mi]
    name = mat['name']
    if name.startswith('OV_Glow'):
        c = GLOW[variant]
        mat.setdefault('pbrMetallicRoughness', {})['baseColorFactor'] = c + [1.0]
        mat['emissiveFactor'] = c
        mat.setdefault('extras', {})['openyamm_bloom'] = True
        mat['extras']['openyamm_pulse'] = [0.2, 2.4]
        set_count['glow'] = set_count.get('glow', 0) + 1
        continue
    hits = [k for k in table if name.startswith(k)]
    if not hits:
        continue
    key = max(hits, key=len)
    mat.setdefault('extras', {})['openyamm_region_ramps'] = table[key][variant]
    set_count[key] = set_count.get(key, 0) + 1
g.save(dst)
print('FINISHED', dst, set_count)
