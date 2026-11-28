#!/usr/bin/env python3
"""Set material extras / PBR fields on a GLB without other changes (region_variants.py --extra without variants).
    set_extras.py in.glb out.glb PREFIX KEY=VALUE [PREFIX KEY=VALUE ...]
KEY `pbr.<name>` sets pbrMetallicRoughness.<name>; otherwise extras.<KEY>. VALUE is JSON."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))
from build_actor_lods import read_glb, write_glb

src, dst, *pairs = sys.argv[1:]
doc, binary = read_glb(Path(src))
for prefix, assignment in zip(pairs[::2], pairs[1::2]):
    key, value = assignment.split('=', 1)
    value = json.loads(value)
    hits = 0
    for material in doc['materials']:
        if not material['name'].startswith(prefix):
            continue
        hits += 1
        if key.startswith('pbr.'):
            material.setdefault('pbrMetallicRoughness', {})[key[4:]] = value
        else:
            material.setdefault('extras', {})[key] = value
    if not hits:
        raise SystemExit(f'no material starts with {prefix}')
write_glb(Path(dst), doc, bytearray(binary))
print('extras set on', dst)
