"""Material data of a reworked Kreegan GLB after tp_apply.py (H-4 rework, lane V-C2).

- Body materials (--body PREFIX, every LOD): the carried hh_kreegan body set's material data: the Drudge's HSD_A
  region ramps (3 channels: flesh, harness, chitin) for every variant (kc_apply.py rewrites the bound skins' ramps
  from key colours on top), its specular, normal scale; LOD0 materials also get the Drudge's ember emission map and
  factor (far LODs stay without, as the Drudge's).
- Set materials (--set PREFIX=ramps.json, every LOD): the set's tier-A ramps (tier_fit.py) for every variant and a
  modest specular.
- --rename OLD=NEW renames variants (e.g. drop nothing, only names).
Usage: finish_materials.py <in.glb> <out.glb> --body Lancer_Body --emission <png> --set Lancer_Plate=<json> ..."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb  # noqa: E402

P = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('dst')
ap.add_argument('--body', action='append', default=[])
ap.add_argument('--emission')
ap.add_argument('--set', action='append', default=[])
ap.add_argument('--specular', type=float, default=0.35)
ap.add_argument('--rename', action='append', default=[])
ap.add_argument('--stripe', type=float, help='add a 4th body ramp: the flesh ramp x this factor (hunter stripes)')
a = ap.parse_args()
drudge = json.loads((P / 'textures/body/drudge_HSD_A_material.json').read_text())
g = Glb(a.src)
doc = g.doc
emission_tex = None
if a.emission:
    doc['images'].append({'name': 'hh_kreegan_body_emission'})
    g.set_image(len(doc['images']) - 1, Path(a.emission).read_bytes())
    doc['textures'].append({'source': len(doc['images']) - 1})
    emission_tex = len(doc['textures']) - 1
sets = {}
for spec in a.set:
    prefix, path = spec.split('=', 1)
    sets[prefix] = json.loads(Path(path).read_text())['ramps']
counts = {}
for m in doc['materials']:
    name = m.get('name', '')
    far = '_LOD' in name
    if any(name.startswith(b) for b in a.body):
        ex = m.setdefault('extras', {})
        ex['openyamm_region_ramps'] = json.loads(json.dumps(drudge['extras']['openyamm_region_ramps']))
        if a.stripe is not None:
            flesh = json.loads(json.dumps(ex['openyamm_region_ramps'][0]))
            flesh['colors'] = [[round(c * a.stripe, 6) for c in stop] for stop in flesh['colors']]
            ex['openyamm_region_ramps'].append(flesh)
        ex['openyamm_specular'] = drudge['extras'].get('openyamm_specular', 0)
        if 'normalTexture' in m:
            m['normalTexture']['scale'] = drudge['normalTexture'].get('scale', 1)
        m.setdefault('pbrMetallicRoughness', {})['metallicFactor'] = 0
        if not far and emission_tex is not None:
            m['emissiveTexture'] = {'index': emission_tex}
            m['emissiveFactor'] = drudge['emissiveFactor']
            if 'openyamm_pulse' in drudge['extras']:
                ex['openyamm_pulse'] = drudge['extras']['openyamm_pulse']
        counts['body'] = counts.get('body', 0) + 1
        continue
    hits = [k for k in sets if name.startswith(k)]
    if hits and 'openyamm_region_mask' not in m.get('extras', {}):
        hits = []                       # glow cells and other factor-only materials (HHW_ClothGlow): no ramps
    if hits:
        key = max(hits, key=len)
        ex = m.setdefault('extras', {})
        ex['openyamm_region_ramps'] = json.loads(json.dumps(sets[key]))
        ex['openyamm_specular'] = a.specular
        ex.pop('openyamm_specular_mask', None)
        counts[key] = counts.get(key, 0) + 1
for spec in a.rename:
    old, new = spec.split('=')
    for v in doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', []):
        if v['name'] == old:
            v['name'] = new
g.save(a.dst)
print('FINISHED', a.dst, counts)
