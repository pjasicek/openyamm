#!/usr/bin/env python3
"""Turn every closed part with a negative volume (check_winding.py's INVERTED) outward in a finished GLB: its
triangles' corner order is reversed in place. These are a few-triangle chitin specks that the chest re-weld and
the LOD collapse close inside out; nothing else is touched.
Usage: fix_winding.py <glb>..."""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/decorations/mm8_3d/animated/scripts'))
sys.path.insert(0, str(REPO / 'tools'))
from check_winding import array, components  # noqa: E402
from link_static_model_lods import read_glb, write_glb  # noqa: E402


def fix(path):
    document, binary = read_glb(Path(path))
    flipped = 0
    for mesh in document['meshes']:
        for prim in mesh['primitives']:
            material = document['materials'][prim['material']]
            if material.get('doubleSided') or material.get('alphaMode') == 'BLEND':
                continue
            pos = array(document, binary, prim['attributes']['POSITION']).astype(np.float64)
            tris = array(document, binary, prim['indices']).reshape(-1, 3).astype(np.int64)
            keys = [tuple(np.round(p, 5)) for p in pos]
            changed = False
            for part in components(tris, keys):
                t = tris[part]
                edges = defaultdict(int)
                for tri in t:
                    for i in range(3):
                        edges[tuple(sorted((keys[tri[i]], keys[tri[(i + 1) % 3]])))] += 1
                if not all(n == 2 for n in edges.values()):
                    continue
                a, b, c = pos[t[:, 0]], pos[t[:, 1]], pos[t[:, 2]]
                if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0:
                    tris[part] = t[:, ::-1]
                    flipped += 1
                    changed = True
            if changed:
                accessor = document['accessors'][prim['indices']]
                view = document['bufferViews'][accessor['bufferView']]
                start = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
                dtype = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[accessor['componentType']]
                data = tris.reshape(-1).astype(dtype).tobytes()
                binary[start:start + len(data)] = data
    write_glb(Path(path), document, binary)
    print('FIXED', Path(path).name, 'parts turned outward:', flipped)


if __name__ == '__main__':
    for item in sys.argv[1:]:
        fix(item)
