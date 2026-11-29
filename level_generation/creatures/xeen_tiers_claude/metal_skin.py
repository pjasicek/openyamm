#!/usr/bin/env python3
"""A metal look for one Xeen tier skin on a shared texture set (D-202, the Gorgon's bronze hide): the shared
metallic-roughness textures get the listed region-mask channels in their blue (metallic) channel, and only the listed
skins' materials raise metallicFactor (every other skin keeps metallicFactor 0, so B x 0 leaves it unchanged). The
same skins can take a roughnessFactor and a plain specular scale (their specular mask off, so the masked hide catches
light). Mesh, base colour, masks and ramps stay as they are.

    metal_skin.py <in.glb> <out.glb> <spec.json>

spec.json:
  {"metal_channels": [3, 2],          # region-mask channels written (max) into every LOD's metallic-roughness blue
   "skins": {"<skin>": {"metallic": 0.6, "roughness": 0.5, "specular": 0.6}}}

`metallic` is metallicFactor (the texel's metallic = blue x factor), `roughness` roughnessFactor (x the texture's green),
`specular` sets openyamm_specular and drops openyamm_specular_mask (and a mask-tied specular occlusion).
The blue channel must be 0 in the source (the tool refuses otherwise: another skin's metal would change).
"""
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / 'claude_shared'))
import xeen_tiers as xt                       # noqa: E402
import region_variants as rv                  # noqa: E402
from add_region import image_bytes, replace_image   # noqa: E402


def main(src, dst, spec_path):
    doc, binary = xt.read(src)
    spec = json.load(open(spec_path))
    variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
    mat_skins = {}
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            for m in prim.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
                mat_skins.setdefault(m['material'], set()).update(variants[i] for i in m['variants'])
    done = set()
    for mi, mat in enumerate(doc['materials']):
        ex = mat.get('extras', {})
        pbr = mat['pbrMetallicRoughness']
        if 'openyamm_region_mask' not in ex or 'metallicRoughnessTexture' not in pbr:
            continue
        mr_image = doc['textures'][pbr['metallicRoughnessTexture']['index']]['source']
        if mr_image not in done:
            mr = Image.open(io.BytesIO(image_bytes(doc, binary, mr_image))).convert('RGB')
            mask = Image.open(io.BytesIO(image_bytes(doc, binary,
                                                     doc['textures'][ex['openyamm_region_mask']['index']]['source'])))
            mask = np.asarray(mask.convert('RGBA').resize(mr.size, Image.BILINEAR))
            arr = np.asarray(mr).copy()
            if arr[..., 2].max() > 0:
                raise SystemExit(f'image {mr_image}: the metallic channel is already used')
            arr[..., 2] = np.max(np.stack([mask[..., c] for c in spec['metal_channels']]), axis=0)
            out = io.BytesIO()
            Image.fromarray(arr, 'RGB').save(out, 'PNG', optimize=True)
            binary = replace_image(doc, bytearray(binary), mr_image, out.getvalue())
            done.add(mr_image)
            print(f'image {mr_image}: metallic channel from mask channels {spec["metal_channels"]}, '
                  f'{(arr[..., 2] > 127).mean() * 100:.1f} % metal')
        for skin in mat_skins.get(mi, set()):
            rule = spec['skins'].get(skin)
            if not rule:
                continue
            if 'metallic' in rule:
                pbr['metallicFactor'] = rule['metallic']
            if 'roughness' in rule:
                pbr['roughnessFactor'] = rule['roughness']
            if 'specular' in rule:
                ex['openyamm_specular'] = rule['specular']
                ex.pop('openyamm_specular_mask', None)
            print(f'material {mat["name"]} ({skin}): metallic {pbr.get("metallicFactor")}, '
                  f'roughness {pbr.get("roughnessFactor", 1)}, specular {ex.get("openyamm_specular")}')
    doc, binary = rv._compact(doc, bytes(binary))
    xt.write(dst, doc, binary)
    print('WROTE', dst)


if __name__ == '__main__':
    main(*sys.argv[1:4])
