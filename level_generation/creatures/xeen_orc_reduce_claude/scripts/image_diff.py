#!/usr/bin/env python3
"""Which images differ between two GLBs (by name and bytes). Usage: image_diff.py <a.glb> <b.glb>"""
import hashlib, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bglbio
out = []
for p in sys.argv[1:3]:
    d, b = bglbio.read(p); m = {}
    for im in d['images']:
        v = d['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0)
        m[im.get('name')] = hashlib.sha1(b[o:o + v['byteLength']]).hexdigest()[:12]
    out.append(m)
for k in sorted(set(out[0]) | set(out[1])):
    print('same' if out[0].get(k) == out[1].get(k) else 'DIFF', k)
