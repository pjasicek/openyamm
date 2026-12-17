"""Write a GLB's embedded images as PNG files (for stale_textures_of.py: the replaced model's own images).
Usage: glb_images.py <glb> <out dir>"""
import json
import struct
import sys
from pathlib import Path

data = Path(sys.argv[1]).read_bytes()
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
jlen = struct.unpack_from('<I', data, 12)[0]
doc = json.loads(data[20:20 + jlen])
bstart = 20 + jlen + 8
for i, im in enumerate(doc.get('images', [])):
    bv = doc['bufferViews'][im['bufferView']]
    raw = data[bstart + bv.get('byteOffset', 0): bstart + bv.get('byteOffset', 0) + bv['byteLength']]
    (out / f"{i:02d}_{im.get('name', 'image')}.png").write_bytes(raw)
print('IMAGES', len(doc.get('images', [])), out)
