"""Capacitor glass with depth (VD3's D08 note, 2026-11-26: the cells read as flat lime blobs). The column's glass cells
(material HM_column_Energy*) were a factor-only emissive; their UVs already lie on the body atlas, where the 4K paint
shows green glass with bright lightning veins and darker edges. Each Energy material now takes:

- baseColorTexture: its LOD's body base colour (the painted glass, dark rims and all);
- emissiveTexture: a grey glow map derived from that paint: glass body low (about 0.22), veins and the bright core
  near full, dark rims near zero (luminance, contrast curve, local maximum for the vein cores), so the emissive
  factor (kc_apply's KREEGAN_GREEN for the bound skin) is no longer one flat value over the whole cell.

    glass_depth.py <in.glb> <out.glb>
"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
from region_variants import read_glb, write_glb  # noqa: E402

src, dst = sys.argv[1:3]
doc, binary = read_glb(src)
binary = bytearray(binary)


def image(texture):
    source = doc['images'][doc['textures'][texture]['source']]
    view = doc['bufferViews'][source['bufferView']]
    start = view.get('byteOffset', 0)
    return Image.open(io.BytesIO(bytes(binary[start:start + view['byteLength']]))).convert('RGB')


def add_texture(img, like):
    global binary
    data = io.BytesIO()
    img.save(data, 'PNG', optimize=True)
    data = data.getvalue()
    binary += b'\0' * (-len(binary) % 4)
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data)})
    binary += data
    doc['images'].append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': 'image/png'})
    texture = {'source': len(doc['images']) - 1}
    if 'sampler' in doc['textures'][like]:
        texture['sampler'] = doc['textures'][like]['sampler']
    doc['textures'].append(texture)
    return len(doc['textures']) - 1


def glow_map(base):
    rgb = np.asarray(base, np.float64) / 255
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    green = np.clip((rgb[..., 1] - rgb[..., 2]) * 2.0, 0, 1)          # glass is green; rims and frames are not
    level = np.clip((lum - 0.08) / 0.42, 0, 1) ** 1.6                  # dark rim -> 0, veins -> 1
    veins = np.asarray(Image.fromarray((level * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)),
                       np.float64) / 255
    glow = (0.22 * green + 0.78 * veins * green) * np.clip(level * 1.4 + 0.15, 0, 1)
    glow = np.clip(glow / max(np.percentile(glow[green > 0.2], 99.5), 1e-3), 0, 1)
    return Image.fromarray((glow * 255 + 0.5).astype(np.uint8)).convert('RGB')


bodies = {}
for material in doc['materials']:
    if material['name'].startswith('HM_column_Body'):
        lod = material['name'].split('_LOD')[1] if '_LOD' in material['name'] else '0'
        bodies.setdefault(lod, material['pbrMetallicRoughness']['baseColorTexture']['index'])
made = {}
for material in doc['materials']:
    if not material['name'].startswith('HM_column_Energy'):
        continue
    lod = material['name'].split('_LOD')[1] if '_LOD' in material['name'] else '0'
    base_texture = bodies[lod]
    if lod not in made:
        made[lod] = add_texture(glow_map(image(base_texture)), base_texture)
    pbr = material.setdefault('pbrMetallicRoughness', {})
    pbr['baseColorTexture'] = {'index': base_texture}
    pbr['baseColorFactor'] = [1.0, 1.0, 1.0, 1.0]
    material['emissiveTexture'] = {'index': made[lod]}
    factor = material.get('emissiveFactor') or [0.33, 1.0, 0.042]
    material['emissiveFactor'] = [round(c / max(factor), 4) for c in factor]   # veins reach full; the map dims the rest
    print('GLASS', material['name'], 'base', base_texture, 'glow', made[lod], 'factor', material.get('emissiveFactor'))
write_glb(dst, doc, bytes(binary))
print('WROTE', dst)
