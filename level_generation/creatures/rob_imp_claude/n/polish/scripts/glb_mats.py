#!/usr/bin/env python3
"""Materials of a GLB: textures used per slot with image sizes, normal scale, extras keys.
Usage: glb_mats.py <glb>"""
import io, json, struct, sys
from PIL import Image
raw = open(sys.argv[1], 'rb').read()
jl = struct.unpack_from('<I', raw, 12)[0]
js = json.loads(raw[20:20 + jl])
bin0 = 20 + jl + 8
def img_size(ii):
    im = js['images'][ii]
    bv = js['bufferViews'][im['bufferView']]
    data = raw[bin0 + bv.get('byteOffset', 0): bin0 + bv.get('byteOffset', 0) + bv['byteLength']]
    return Image.open(io.BytesIO(data)).size, im.get('name')
def tex(t):
    if t is None: return None
    s = js['textures'][t['index']]['source']
    return (s,) + img_size(s) + ((('scale', t['scale']),) if 'scale' in t else ())
for i, m in enumerate(js['materials']):
    pb = m.get('pbrMetallicRoughness', {})
    print(i, m.get('name'), 'base', tex(pb.get('baseColorTexture')), 'mr', tex(pb.get('metallicRoughnessTexture')),
          'normal', tex(m.get('normalTexture')), 'extras', list(m.get('extras', {}).keys()),
          'mask', m.get('extras', {}).get('openyamm_region_mask'))
print('variants', js.get('extensions', {}).get('KHR_materials_variants'))
