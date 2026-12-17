#!/usr/bin/env python3
"""Region ramps per material of two GLBs, and whether they differ. Usage: ramps_diff.py <a.glb> <b.glb>"""
import json
import struct
import sys


def ramps(path):
    raw = open(path, 'rb').read()
    n = struct.unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:20 + n])
    out = {}
    for m in doc.get('materials', []):
        r = m.get('extras', {}).get('openyamm_region_ramps')
        if r is not None:
            out[m['name']] = r
    return out


a, b = ramps(sys.argv[1]), ramps(sys.argv[2])
for k in sorted(set(a) | set(b)):
    same = a.get(k) == b.get(k)
    print('%-28s %s' % (k, 'same' if same else 'DIFFERS'))
    if not same:
        print('  a', json.dumps(a.get(k))[:400])
        print('  b', json.dumps(b.get(k))[:400])
