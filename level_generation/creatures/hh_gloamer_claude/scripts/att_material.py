#!/usr/bin/env python3
"""Give a rigid attachment GLB (own geometry, UVs and LODs kept) one new material on maps resampled from the body
atlas (scripts/attachment_maps.py): base colour, normal, ORM (G roughness, B metal) and the region mask the later
region_variants.py step reads (as `openyamm_region_mask`). Every primitive gets the new material <name>; old
materials, textures and images are dropped and the buffer compacted (hes_hound_codex/scripts/compact_glb.py).
Usage: att_material.py <in.glb> <out.glb> <material name> <base.png> <normal.png> <orm.png> <mask.png>"""
import json
import struct
import subprocess
import sys
from pathlib import Path

src, dst, name, base, normal, orm, mask = sys.argv[1:8]
raw = open(src, 'rb').read()
n = struct.unpack('<I', raw[12:16])[0]
doc = json.loads(raw[20:20 + n])
off = 20 + n
blen = struct.unpack('<I', raw[off:off + 4])[0]
binary = bytearray(raw[off + 8:off + 8 + blen])
doc['images'] = []
doc['textures'] = []
doc.setdefault('samplers', [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}])
for i, path in enumerate((base, normal, orm, mask)):
    data = Path(path).read_bytes()
    while len(binary) % 4:
        binary.append(0)
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data)})
    binary += data
    doc['images'].append({'name': f'{name.lower()}_{Path(path).stem}', 'mimeType': 'image/png',
                          'bufferView': len(doc['bufferViews']) - 1})
    doc['textures'].append({'source': i, 'sampler': 0})
doc['materials'] = [{'name': name, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0},
                                                            'metallicRoughnessTexture': {'index': 2},
                                                            'metallicFactor': 0},
                     'normalTexture': {'index': 1},
                     'extras': {'openyamm_specular': 0, 'openyamm_region_mask': {'index': 3}}}]
for mesh in doc['meshes']:
    for pr in mesh['primitives']:
        pr['material'] = 0
doc.get('extensions', {}).pop('KHR_materials_variants', None)
for mesh in doc['meshes']:
    for pr in mesh['primitives']:
        (pr.get('extensions') or {}).pop('KHR_materials_variants', None)
if 'extensionsUsed' in doc:
    doc['extensionsUsed'] = [e for e in doc['extensionsUsed'] if e != 'KHR_materials_variants']
while len(binary) % 4:
    binary.append(0)
doc['buffers'][0]['byteLength'] = len(binary)
js = json.dumps(doc, separators=(',', ':')).encode()
js += b' ' * ((4 - len(js) % 4) % 4)
out = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(binary)) + struct.pack('<I', len(js)) + b'JSON' + js \
    + struct.pack('<I', len(binary)) + b'BIN\x00' + bytes(binary)
tmp = Path(dst).with_suffix('.tmp.glb')
tmp.write_bytes(out)
compact = Path(__file__).resolve().parents[2] / 'hes_hound_codex/scripts/compact_glb.py'
subprocess.run([sys.executable, str(compact), str(tmp), dst], check=True)
tmp.unlink()
print('ATT_MATERIAL', dst, name)
