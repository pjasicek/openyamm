#!/usr/bin/env python3
"""Add skins to the witch staff (xeen_witch_staff.glb: one base-colour texture, one emission mask, no region ramps):
each new skin copies variant 0's material with a recoloured base texture and its own emission colour (agent
xr-rebind-b, the coven's gold staff with a red jewel, Darkside image 63).

    staff_skin.py <in.glb> <out.glb> <spec.json>

spec: {"variants": {"<skin>": {"shaft": "#rrggbb", "jewel": "#rrggbb", "emissive": [r, g, b]}}}
  shaft: the pale bone shaft (unsaturated, bright texels) becomes this colour at its luminance ratio;
  jewel: texels under the emission mask take this hue and saturation, keeping their value.
"""
import colorsys
import copy
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from xeen_tiers import read, write  # noqa: E402


def image_bytes(doc, binary, index):
    view = doc['bufferViews'][doc['images'][index]['bufferView']]
    start = view.get('byteOffset', 0)
    return binary[start:start + view['byteLength']]


def append_image(doc, binary, data):
    binary = binary + b'\0' * ((-len(binary)) % 4)
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data)})
    binary = binary + data
    doc['buffers'][0]['byteLength'] = len(binary)
    doc['images'].append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': 'image/png'})
    doc['textures'].append({'source': len(doc['images']) - 1})
    return binary, len(doc['textures']) - 1


def hex_rgb(text):
    return np.array([int(text[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255.0


def recolour(base, emis, rule):
    rgb = base.astype(np.float32) / 255.0
    hsv = np.asarray(Image.fromarray(base).convert('HSV'), np.float32) / 255.0
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    out = rgb.copy()
    hgt, wid = lum.shape
    yy, xx = np.mgrid[0:hgt, 0:wid]
    # the shaft's strip of the 1024x128 atlas (its gutters and the fork's grey highlights stay)
    shaft = (hsv[..., 1] < 0.18) & (hsv[..., 2] > 0.55) & (xx > 0.16 * wid) & (xx < 0.62 * wid) & \
        (yy > 0.3 * hgt) & (yy < 0.8 * hgt)
    target = hex_rgb(rule['shaft'])
    ratio = (lum[shaft] / max(float(lum[shaft].mean()), 1e-4)) ** 1.8
    out[shaft] = np.clip(target[None, :] * ratio[:, None], 0, 1)
    # the crystal and its magenta halo at the atlas's left end
    jewel = (emis > 0.02) | ((xx < 0.2 * wid) & ((hsv[..., 0] > 0.75) | (hsv[..., 0] < 0.02)) & (hsv[..., 1] > 0.3))
    h, s, _ = colorsys.rgb_to_hsv(*hex_rgb(rule['jewel']))
    jhsv = hsv.copy()
    jhsv[..., 0] = h
    jhsv[..., 1] = np.maximum(jhsv[..., 1], s)
    jrgb = np.asarray(Image.fromarray((jhsv * 255).astype(np.uint8), 'HSV').convert('RGB'), np.float32) / 255.0
    w = np.where(emis > 0.02, np.clip((emis - 0.02) / 0.2, 0, 1), 1.0)[..., None]
    out = np.where(jewel[..., None], out * (1 - w) + jrgb * w, out)
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


def main(src, dst, spec_path):
    spec = json.load(open(spec_path))
    doc, binary = read(src)
    mat0 = doc['materials'][0]
    base = np.asarray(Image.open(io.BytesIO(image_bytes(
        doc, binary, doc['textures'][mat0['pbrMetallicRoughness']['baseColorTexture']['index']]['source']))).convert('RGB'))
    emis_img = Image.open(io.BytesIO(image_bytes(
        doc, binary, doc['textures'][mat0['emissiveTexture']['index']]['source']))).convert('L')
    emis = np.asarray(emis_img.resize((base.shape[1], base.shape[0]), Image.BILINEAR), np.float32) / 255.0
    variants = doc['extensions']['KHR_materials_variants']['variants']
    for name, rule in spec['variants'].items():
        if any(v['name'] == name for v in variants):
            raise SystemExit(f'{name} exists already')
        out = recolour(base, emis, rule)
        buf = io.BytesIO()
        Image.fromarray(out).save(buf, 'PNG', optimize=True)
        binary, tex = append_image(doc, binary, buf.getvalue())
        mat = copy.deepcopy(mat0)
        mat['name'] = f'Staff_{name}'
        mat['pbrMetallicRoughness']['baseColorTexture'] = {'index': tex}
        mat['emissiveFactor'] = rule['emissive']
        doc['materials'].append(mat)
        variants.append({'name': name})
        vi, mi = len(variants) - 1, len(doc['materials']) - 1
        for mesh in doc['meshes']:
            for pr in mesh['primitives']:
                pr.setdefault('extensions', {}).setdefault('KHR_materials_variants', {'mappings': []})[
                    'mappings'].append({'material': mi, 'variants': [vi]})
        Image.fromarray(out).save(Path(dst).with_suffix(f'.{name}.png'))
        print('VARIANT', name)
    write(dst, doc, binary)
    print('WROTE', dst)


if __name__ == '__main__':
    main(*sys.argv[1:4])
