#!/usr/bin/env python3
"""Exit 0 when the GLB has a material with a normal map (then it needs the rob_* normal cook sidecar), else 1.
Usage: has_normals_ex.py <glb>"""
import json
import struct
import sys
from pathlib import Path
raw = Path(sys.argv[1]).read_bytes()
doc = json.loads(raw[20:20 + struct.unpack_from('<I', raw, 12)[0]])
n = sum('normalTexture' in m for m in doc.get('materials', []))
print('NORMALS', Path(sys.argv[1]).name, n, 'materials with a normal map')
sys.exit(0 if n else 1)
