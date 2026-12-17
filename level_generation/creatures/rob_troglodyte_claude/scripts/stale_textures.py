#!/usr/bin/env python3
"""Cooked textures the replaced rob_troglodyte.glb left behind: in the old URI list (cooked_uris.py of the copy before
the install), not referenced by the new cooked copy and not referenced by any other cooked GLB under
assets_dev/engine/models. Prints the existing files of those URIs in assets_dev/engine/models and
assets_cooked/android/engine/models, one absolute path per line (the install removes exactly these).
Usage: stale_textures.py <old uri list> <new cooked glb>"""
import json
import struct
import sys
from pathlib import Path

REPO = Path('/home/pjasicek/github/OpenYAMM')
MODELS = REPO / 'assets_dev/engine/models'
ANDROID = REPO / 'assets_cooked/android/engine/models'


def uris(glb):
    data = glb.read_bytes()
    if data[:4] != b'glTF':
        return set()
    n = struct.unpack_from('<I', data, 12)[0]
    doc = json.loads(data[20:20 + n])
    return {(glb.parent / im['uri']).resolve() for im in doc.get('images', []) if 'uri' in im}


old_list = Path(sys.argv[1])
new = Path(sys.argv[2]).resolve()
old = {(MODELS / line.strip()).resolve() for line in old_list.read_text().splitlines() if line.strip()}
keep = uris(new)
for glb in MODELS.rglob('*.glb'):
    if glb.resolve() != new:
        keep |= uris(glb)
for p in sorted(old - keep):
    rel = p.relative_to(MODELS)
    for f in (MODELS / rel, ANDROID / rel):
        if f.exists():
            print(f)
