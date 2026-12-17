#!/usr/bin/env python3
"""Lane L6: the KHR_materials_variants names and the material count of a GLB (no external packages).
Usage: l6_variants.py <glb> [...]"""
import json
import struct
import sys

for path in sys.argv[1:]:
    with open(path, 'rb') as f:
        f.read(12)
        length, _ = struct.unpack('<II', f.read(8))
        doc = json.loads(f.read(length))
    names = [v['name'] for v in doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
    print(path.rsplit('/', 1)[-1], 'variants', names, 'materials', len(doc.get('materials', [])),
          'joints', max((len(s['joints']) for s in doc.get('skins', [])), default=0))
