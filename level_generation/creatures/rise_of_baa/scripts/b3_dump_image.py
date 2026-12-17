#!/usr/bin/env python3
"""Lane B3: write the base colour (or region mask) image of one material of a GLB to a PNG, to check what a viewer
model or an export actually carries. Usage: b3_dump_image.py <glb> <material name> <out.png> [basecolor|region_mask]"""
import io
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import region_variants as RV  # noqa: E402

doc, binary = RV.read_glb(sys.argv[1])
kind = sys.argv[4] if len(sys.argv) > 4 else 'basecolor'
m = next(m for m in doc['materials'] if m['name'] == sys.argv[2])
tex = m['pbrMetallicRoughness']['baseColorTexture'] if kind == 'basecolor' else m['extras']['openyamm_region_mask']
img = doc['images'][doc['textures'][tex['index']]['source']]
bv = doc['bufferViews'][img['bufferView']]
data = binary[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
Image.open(io.BytesIO(data)).save(sys.argv[3])
print('WROTE', sys.argv[3], img.get('name'))
