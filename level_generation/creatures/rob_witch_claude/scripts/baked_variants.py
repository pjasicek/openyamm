#!/usr/bin/env python3
"""Tier variants with their own base colour (CLAUDE_CREATURE_TEXTURES.md: a tier that differs in pattern, not just
colour, bakes its own base colour; the witch's B suit is plain purple with blue swirled panels, A's red with gold vines).
Every listed material gets one copy per extra variant that differs only in its baseColorTexture (normal, ORM, sampler,
extras shared); every primitive using it gets KHR_materials_variants mappings. The first variant is the material itself.
Usage: baked_variants.py in.glb out.glb config.json
config: {"variants": ["wi_a", "wi_b"],
         "materials": [{"base": "Witch_A", "prefix": "Witch", "textures": {"wi_b": "textures/wi_b_basecolor_2k.png"}}]}
Texture paths are relative to the config file. Uses claude_shared/region_variants.py's GLB reader, writer and compaction."""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import region_variants as RV


def main():
    src, dst, cfg_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    cfg = json.loads(cfg_path.read_text())
    variants = cfg['variants']
    doc, binary = RV.read_glb(src)
    binary = bytearray(binary)
    names = [m.get('name', '') for m in doc['materials']]
    replaced = {}
    for entry in cfg['materials']:
        base = next(i for i, n in enumerate(names) if n == entry['base'] or n.startswith(entry['base'] + '.'))
        copies = [base]
        doc['materials'][base]['name'] = f"{entry['prefix']}_{variants[0].split('_')[-1].upper()}"
        old_tex = doc['materials'][base]['pbrMetallicRoughness']['baseColorTexture']
        for variant in variants[1:]:
            png = (cfg_path.parent / entry['textures'][variant]).read_bytes()
            binary += b'\0' * (-len(binary) % 4)
            doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(png)})
            binary += png
            doc['images'].append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': 'image/png',
                                  'name': Path(entry['textures'][variant]).stem})
            tex = {'source': len(doc['images']) - 1}
            if 'sampler' in doc['textures'][old_tex['index']]:
                tex['sampler'] = doc['textures'][old_tex['index']]['sampler']
            doc['textures'].append(tex)
            m = copy.deepcopy(doc['materials'][base])
            m['name'] = f"{entry['prefix']}_{variant.split('_')[-1].upper()}"
            m['pbrMetallicRoughness']['baseColorTexture'] = dict(old_tex, index=len(doc['textures']) - 1)
            doc['materials'].append(m)
            copies.append(len(doc['materials']) - 1)
        replaced[base] = copies
    mapped = 0
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            if prim.get('material') not in replaced:
                continue
            copies = replaced[prim['material']]
            prim.setdefault('extensions', {})['KHR_materials_variants'] = {
                'mappings': [{'material': copies[k], 'variants': [k]} for k in range(len(variants))]}
            mapped += 1
    doc.setdefault('extensionsUsed', [])
    if 'KHR_materials_variants' not in doc['extensionsUsed']:
        doc['extensionsUsed'].append('KHR_materials_variants')
    doc.setdefault('extensions', {})['KHR_materials_variants'] = {'variants': [{'name': v} for v in variants]}
    doc, out = RV._compact(doc, bytes(binary))
    RV.write_glb(dst, doc, out)
    print(f'BAKEDVAR {dst}: {len(variants)} variants on {mapped} primitives, {len(doc["images"])} images, '
          f'{len(out) / 1e6:.1f} MB buffer')


if __name__ == '__main__':
    main()
