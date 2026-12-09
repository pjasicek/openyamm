#!/usr/bin/env python3
"""Set runtime material flags and link static LODs."""
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parents[2] / 'tools'))
from link_static_model_lods import link, read_glb, write_glb


def main(name, part=None):
    """part: a chest's lid (`<prop>_lid`), finished with its prop's spec from work/<prop>/<part>_raw.glb."""
    spec = json.loads((PROJECT / 'props.json').read_text())[name]
    out_name = part or name
    glow = spec.get('glow')
    doc, binary = read_glb(PROJECT / 'work' / name / (out_name + '_raw.glb'))
    for material in doc.get('materials', []):
        if spec.get('double_sided'):
            material['doubleSided'] = True     # the broken urn: an open shell shows its inside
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
    if any(node.get('name', '').endswith('_LOD1') for node in doc.get('nodes', [])):
        link(doc)          # small props (lod_ratios []) keep one level
    if spec.get('detail_surface'):
        from landmark_detail import add_detail
        binary = add_detail(doc, binary, name, spec['detail_surface'])
    export = PROJECT / 'export'
    export.mkdir(exist_ok=True)
    write_glb(export / (out_name + '.glb'), doc, binary)
    print('FINALIZED', out_name)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
