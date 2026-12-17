#!/usr/bin/env python3
"""T -> R phase, lane B1: list a GLB's materials with the image index of each texture slot, and image sizes.
Usage: t2r_glb_images.py <glb>"""
import io
import json
import struct
import sys

from PIL import Image

raw = open(sys.argv[1], 'rb').read()
n = struct.unpack('<I', raw[12:16])[0]
doc = json.loads(raw[20:20 + n])
binoff = 20 + n + 8
tex = doc.get('textures', [])
for i, m in enumerate(doc.get('materials', [])):
    pbr = m.get('pbrMetallicRoughness', {})
    slots = {'base': pbr.get('baseColorTexture'), 'mr': pbr.get('metallicRoughnessTexture'),
             'normal': m.get('normalTexture')}
    print('material', i, m.get('name'), {k: tex[v['index']]['source'] for k, v in slots.items() if v})
for i, im in enumerate(doc.get('images', [])):
    bv = doc['bufferViews'][im['bufferView']]
    data = raw[binoff + bv.get('byteOffset', 0): binoff + bv.get('byteOffset', 0) + bv['byteLength']]
    print('image', i, im.get('name'), Image.open(io.BytesIO(data)).size)
for i, me in enumerate(doc['meshes']):
    print('mesh', i, me.get('name'), [p.get('material') for p in me['primitives']])
