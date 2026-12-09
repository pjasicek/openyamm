#!/usr/bin/env python3
"""The engine's LOD-reference rule, before an install (engine/models/GltfModelLoader.cpp: one bad reference makes the
game refuse the world's whole decoration set): a mesh's `openyamm_lods` (at most three) or `openyamm_shadow_lods`
(at most four) must list other existing meshes, each once, never the mesh itself.

    python3 tools/lod_check.py <glb> [<glb> ...]      exits 1 and names each bad reference
"""
import json
import struct
import sys


def problems(path):
    data = open(path, 'rb').read()
    n = struct.unpack('<I', data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    meshes = doc.get('meshes', [])
    out = []
    for mi, mesh in enumerate(meshes):
        extras = mesh.get('extras') or {}
        for key, most in (('openyamm_lods', 3), ('openyamm_shadow_lods', 4)):
            if key not in extras:
                continue
            idx = extras[key]
            if (not isinstance(idx, list) or not idx or len(idx) > most or len(set(idx)) != len(idx)
                    or any(not isinstance(i, int) or i < 0 or i >= len(meshes) or i == mi for i in idx)):
                out.append(f'{path}: mesh {mi} ({mesh.get("name")}) {key} {idx} (meshes {len(meshes)})')
    return out


def main():
    bad = [p for path in sys.argv[1:] for p in problems(path)]
    for line in bad:
        print('LOD REFERENCE', line)
    print(f'lod_check: {len(sys.argv) - 1} files, {len(bad)} bad references')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
