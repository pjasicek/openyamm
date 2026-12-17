"""Prints each material of a GLB with its texture slots and the image name/size behind each. Args: <glb>"""
import io
import json
import struct
import sys
from PIL import Image

data = open(sys.argv[1], 'rb').read()
jl = struct.unpack_from('<I', data, 12)[0]
g = json.loads(data[20:20 + jl])
bin_off = 20 + jl + 8
def image_info(ti):
    im = g['images'][g['textures'][ti]['source']]
    bv = g['bufferViews'][im['bufferView']]
    raw = data[bin_off + bv.get('byteOffset', 0): bin_off + bv.get('byteOffset', 0) + bv['byteLength']]
    return im.get('name', '?'), Image.open(io.BytesIO(raw)).size
for m in g['materials']:
    slots = {}
    pbr = m.get('pbrMetallicRoughness', {})
    for k in ('baseColorTexture', 'metallicRoughnessTexture'):
        if k in pbr: slots[k] = image_info(pbr[k]['index'])
    for k in ('normalTexture', 'occlusionTexture', 'emissiveTexture'):
        if k in m: slots[k] = image_info(m[k]['index']) + (m[k].get('scale', m[k].get('strength')),)
    print(m.get('name'), {k: v for k, v in pbr.items() if 'Texture' not in k}, slots)
