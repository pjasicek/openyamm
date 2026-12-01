#!/usr/bin/env python3
"""The far LOD materials (Annihilator_A_LOD2/LOD3, own UVs from lod_repair's unwrap) inherit LOD0's emissive texture,
which does not fit their UVs. Give each its own emission map, built from its own transferred region mask:
A (lights) x lime green, the colour of most lit texels (the muzzle bores) in textures/annihilator_emission_rgb.png, at a mean
brightness. Usage: far_emission.py in.glb out.glb"""
import io, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
from emission import read_glb, write_glb   # noqa: E402
LIGHT = np.array([0.55, 1.0, 0.2]) * 0.7

doc, binary = read_glb(sys.argv[1])


def image_bytes(index):
    img = doc['images'][doc['textures'][index]['source']]
    view = doc['bufferViews'][img['bufferView']]
    off = view.get('byteOffset', 0)
    return bytes(binary[off:off + view['byteLength']])


for m in doc['materials']:
    if '_LOD' not in m.get('name', '') or 'emissiveTexture' not in m:
        continue
    mask = np.asarray(Image.open(io.BytesIO(image_bytes(m['extras']['openyamm_region_mask']['index']))).convert('RGBA'),
                      np.float32) / 255
    rgb = mask[..., 3:4] * LIGHT
    png = io.BytesIO(); Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB').save(png, 'PNG')
    binary += b'\0' * (-len(binary) % 4)
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(png.getvalue())})
    binary += png.getvalue(); doc['buffers'][0]['byteLength'] = len(binary)
    doc['images'].append({'name': m['name'] + '_emission', 'mimeType': 'image/png',
                          'bufferView': len(doc['bufferViews']) - 1})
    base = m['pbrMetallicRoughness']['baseColorTexture']['index']
    tex = {'source': len(doc['images']) - 1}
    if 'sampler' in doc['textures'][base]:
        tex['sampler'] = doc['textures'][base]['sampler']
    doc['textures'].append(tex)
    m['emissiveTexture'] = {'index': len(doc['textures']) - 1}
    print('FAR EMISSION', m['name'], mask.shape[:2], 'glow texels', int((rgb.max(-1) > 0.05).sum()))
write_glb(sys.argv[2], doc, binary)
