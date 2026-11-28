#!/usr/bin/env python3
"""Set runtime material flags, link static LODs and export the cold, broken vent variant."""
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parents[2] / 'tools'))
from link_static_model_lods import link, read_glb, write_glb
from collapse_vent import write_collapsed_vent


def main(name):
    spec = json.loads((PROJECT / 'props.json').read_text())[name]
    glow = spec.get('glow')
    doc, binary = read_glb(PROJECT / 'work' / name / (name + '_raw.glb'))
    for material in doc.get('materials', []):
        if not spec.get('has_metal'):
            material['pbrMetallicRoughness']['metallicFactor'] = 0.0
        extensions = material.setdefault('extensions', {})
        if material.get('extras', {}).get('openyamm_flipbook'):
            material['alphaMode'] = 'BLEND'
            material['doubleSided'] = True
            extensions['KHR_materials_unlit'] = {}
        if glow and 'emissiveTexture' in material:
            material['emissiveFactor'] = [1.0, 1.0, 1.0]
            extensions['KHR_materials_emissive_strength'] = {'emissiveStrength': glow['strength']}
            if 'pulse' in glow:
                material.setdefault('extras', {})['openyamm_pulse'] = glow['pulse']
        if not extensions:
            material.pop('extensions')
    used = set(doc.get('extensionsUsed', []))
    for material in doc['materials']:
        used.update(material.get('extensions', {}))
    if used:
        doc['extensionsUsed'] = sorted(used)
    link(doc)
    if spec.get('detail_surface'):
        from landmark_detail import add_detail
        binary = add_detail(doc, binary, name, spec['detail_surface'])
    export = PROJECT / 'export'
    export.mkdir(exist_ok=True)
    write_glb(export / (name + '.glb'), doc, binary)
    if name == 'hh_imp_vent':
        write_collapsed_vent(export / (name + '.glb'), export / 'hh_imp_vent_dead.glb')
    print('FINALIZED', name)


if __name__ == '__main__':
    main(sys.argv[1])
