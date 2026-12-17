#!/usr/bin/env python3
"""Copies a review-viewer GLB with each material's normalTexture.scale set to the value in the cooked runtime GLB
(assets_dev, after the sidecar's normal_relief lift), matched by material name, so the three.js viewer shows the relief
the game draws. Usage: apply_cooked_normal_scale.py <cooked runtime glb> <viewer glb> <out glb>"""
import json
import struct
import sys
from pathlib import Path


def read(path):
    raw = Path(path).read_bytes()
    jl = struct.unpack_from('<I', raw, 12)[0]
    return json.loads(raw[20:20 + jl]), raw[20 + jl:]


cooked, _ = read(sys.argv[1])
scales = {m['name']: m['normalTexture'].get('scale', 1.0) for m in cooked.get('materials', []) if 'normalTexture' in m}
doc, rest = read(sys.argv[2])
done, missing = {}, []
for m in doc.get('materials', []):
    if 'normalTexture' not in m:
        continue
    if m['name'] in scales:
        m['normalTexture']['scale'] = scales[m['name']]
        done[m['name']] = scales[m['name']]
    else:
        missing.append(m['name'])
js = json.dumps(doc, separators=(',', ':')).encode()
js += b' ' * (-len(js) % 4)
total = 12 + 8 + len(js) + len(rest)
Path(sys.argv[3]).write_bytes(struct.pack('<III', 0x46546C67, 2, total) + struct.pack('<II', len(js), 0x4E4F534A) + js
                              + rest)
print('SCALED', Path(sys.argv[3]).name, json.dumps(done), 'unmatched', missing)
