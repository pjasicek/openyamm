#!/usr/bin/env python3
"""Every row's click meshes exist in its GLB (oymap validate refuses a click name a GLB lacks); with --snapshot DIR
also in V-O's frozen copy of the GLBs (output/hesper_hive/V-O/vl_glb). Prints problems or "rows ok".

    tools/check_rows.py [--snapshot DIR]
"""
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import registry  # noqa: E402


def meshes(path):
    d = Path(path).read_bytes()
    n = struct.unpack('<I', d[12:16])[0]
    doc = json.loads(d[20:20 + n])
    return {m.get('name') for m in doc['meshes']} | {nd.get('name') for nd in doc['nodes']}


def main():
    snap = Path(sys.argv[sys.argv.index('--snapshot') + 1]) if '--snapshot' in sys.argv else None
    bad = 0
    for r in registry.rows():
        if not (registry.OUT / r['glb']).exists() or not r.get('into'):
            continue
        for c in registry.door_meshes(r):
            for label, folder in (('out', registry.OUT), ('snapshot', snap)):
                if folder is None or not (folder / r['glb']).exists():
                    continue
                if c not in meshes(folder / r['glb']):
                    print(f"{r['id']}: click mesh '{c}' missing in {label}/{r['glb']}")
                    bad += 1
    print('rows ok' if not bad else f'{bad} problems')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
