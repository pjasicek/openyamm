#!/usr/bin/env python3
"""Cooked texture URIs of installed GLBs (witch install, 2026-12-12).
    install_uris.py uris <glb>                   the image URIs the GLB references, one per line
    install_uris.py stale <old uri list> <glb>   the old URIs that <glb> no longer references and that no other GLB under
                                                 assets_dev references, as absolute paths of the files that exist in
                                                 assets_dev/engine/models and assets_cooked/android/engine/models"""
import json
import struct
import sys
from pathlib import Path

REPO = Path('/home/pjasicek/github/OpenYAMM')
TREES = [REPO / 'assets_dev/engine/models', REPO / 'assets_cooked/android/engine/models']


def uris(glb):
    data = Path(glb).read_bytes()
    if data[:4] != b'glTF':
        return set()
    n = struct.unpack_from('<I', data, 12)[0]
    doc = json.loads(data[20:20 + n])
    return {im['uri'] for im in doc.get('images', []) if 'uri' in im}


if sys.argv[1] == 'uris':
    print('\n'.join(sorted(uris(sys.argv[2]))))
else:
    old = {line.strip() for line in open(sys.argv[2]) if line.strip()}
    me = Path(sys.argv[3]).resolve()
    gone = old - uris(me)
    used = set()
    for g in (REPO / 'assets_dev').rglob('*.glb'):
        if g.resolve() != me:
            used |= uris(g)
    for u in sorted(gone - used):
        for t in TREES:
            f = t / u
            if f.is_file():
                print(f)
    print(f'# old {len(old)}, gone {len(gone)}, used elsewhere {len(gone & used)}', file=sys.stderr)
