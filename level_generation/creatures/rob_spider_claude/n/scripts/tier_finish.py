#!/usr/bin/env python3
"""Spider tiers after region_variants.py and material_classes_to_orm.py:
- Spider_A (tier A, the masters' look) loses its region extras: the engine needs one to four ramps per material, and A
  is the base colour unchanged;
- Spider_C takes its own base colour image (textures/spider_c_basecolor.png: A's paint with the abdomen replaced by
  combed hair, CLAUDE_CREATURE_TEXTURES.md "a separate base colour for a tier only when it differs in pattern"),
  same sampler as A's; its ramps colour that image.
Either material may be absent (rob_spider: A only; rob_spider_widow: B and C).
Usage: tier_finish.py in.glb out.glb <c basecolor png>"""
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared'))
import region_variants as RV  # noqa: E402

src, dst, cpng = sys.argv[1:4]
doc, binary = RV.read_glb(src)
binary = bytearray(binary)
mats = {m.get('name'): i for i, m in enumerate(doc['materials'])}
if 'Spider_A' in mats:
    a = doc['materials'][mats['Spider_A']]
    for k in ('openyamm_region_mask', 'openyamm_region_ramps'):
        a.get('extras', {}).pop(k, None)
if 'Spider_C' not in mats:
    RV.write_glb(dst, doc, bytes(binary))
    print('TIERS A plain base;', mats)
    sys.exit()
data = Path(cpng).read_bytes()
binary += b'\0' * (-len(binary) % 4)
doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data)})
binary += data
doc['images'].append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': 'image/png', 'name': 'spider_c_basecolor'})
c = doc['materials'][mats['Spider_C']]
old = doc['textures'][c['pbrMetallicRoughness']['baseColorTexture']['index']]
tex = {'source': len(doc['images']) - 1}
if 'sampler' in old:
    tex['sampler'] = old['sampler']
doc['textures'].append(tex)
c['pbrMetallicRoughness']['baseColorTexture'] = dict(c['pbrMetallicRoughness']['baseColorTexture'],
                                                     index=len(doc['textures']) - 1)
doc['buffers'][0]['byteLength'] = len(binary)
RV.write_glb(dst, doc, bytes(binary))
print('TIERS A plain base, C own base colour', len(data), 'bytes;', {n: i for n, i in mats.items()})
