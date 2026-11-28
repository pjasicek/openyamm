#!/usr/bin/env python3
"""Set emissiveFactor on every material (LOD copies included) whose name starts with a prefix, in place.
    set_emissive.py <glb> PREFIX r,g,b [PREFIX r,g,b ...]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))
from build_actor_lods import read_glb, write_glb
path, *pairs = sys.argv[1:]
doc, raw = read_glb(Path(path))
for prefix, rgb in zip(pairs[::2], pairs[1::2]):
    value = [float(v) for v in rgb.split(',')]
    hit = [m['name'] for m in doc['materials'] if m['name'].startswith(prefix) and m.get('emissiveFactor')]
    for m in doc['materials']:
        if m['name'] in hit:
            m['emissiveFactor'] = value
    print(prefix, value, len(hit), 'materials')
write_glb(Path(path), doc, bytearray(raw))
