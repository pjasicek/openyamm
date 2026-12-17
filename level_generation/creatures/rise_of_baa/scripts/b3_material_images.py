#!/usr/bin/env python3
"""Lane B3: per material of a GLB, the image index and name of its base colour, region mask, normal and metal/rough
textures, and its emissive texture if any, to check that every skin's material samples the new paint.
Usage: b3_material_images.py <glb>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rob_prophet_claude' / 'scripts'))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
doc = g.doc


def img(tex):
    if not tex:
        return '-'
    i = doc['textures'][tex['index']]['source']
    return f'{i}:{doc["images"][i].get("name", "")}'


for m in doc['materials']:
    pbr = m.get('pbrMetallicRoughness', {})
    print(m['name'], '| base', img(pbr.get('baseColorTexture')), '| mask',
          img(m.get('extras', {}).get('openyamm_region_mask')), '| normal', img(m.get('normalTexture')),
          '| mr', img(pbr.get('metallicRoughnessTexture')), '| emis', img(m.get('emissiveTexture')),
          '| ramps', len(m.get('extras', {}).get('openyamm_region_ramps', [])))
