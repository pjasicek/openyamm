#!/usr/bin/env python3
"""Texture URIs a cooked GLB references (images[].uri), one per line, sorted.
Usage: cooked_uris.py <cooked glb>"""
import json
import struct
import sys

with open(sys.argv[1], 'rb') as f:
    data = f.read()
assert data[:4] == b'glTF', 'not a GLB'
n = struct.unpack_from('<I', data, 12)[0]
doc = json.loads(data[20:20 + n])
for u in sorted({im['uri'] for im in doc.get('images', []) if 'uri' in im}):
    print(u)
