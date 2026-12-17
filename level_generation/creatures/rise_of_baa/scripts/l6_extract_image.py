#!/usr/bin/env python3
"""Lane L6: write one image of a GLB (by index) to a PNG file.
Usage: l6_extract_image.py <glb> <image index> <out.png>"""
import io
import json
import struct
import sys

from PIL import Image

raw = open(sys.argv[1], 'rb').read()
n = struct.unpack('<I', raw[12:16])[0]
doc = json.loads(raw[20:20 + n])
binoff = 20 + n + 8
img = doc['images'][int(sys.argv[2])]
bv = doc['bufferViews'][img['bufferView']]
data = raw[binoff + bv.get('byteOffset', 0): binoff + bv.get('byteOffset', 0) + bv['byteLength']]
Image.open(io.BytesIO(data)).save(sys.argv[3])
print('WROTE', sys.argv[3], img.get('name'))
