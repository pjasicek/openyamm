#!/usr/bin/env python3
"""Rigid attachment LOD0: vertices, faces, open edges, pieces, UV seam vertices, bounding box. Usage: rigid_info.py <glb>..."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bglbio as gb
for path in sys.argv[1:]:
    doc, b = gb.read(path); node = next(n for n in doc['nodes'] if 'mesh' in n)
    for pr in gb.prims(doc, b, node['mesh']):
        T = pr['T']; P = pr['POSITION'].astype(float); UV = pr['TEXCOORD_0'].astype(float)
        key = np.unique(np.round(P, 6), axis=0, return_inverse=True)[1].reshape(-1); TF = key[T]
        E = Counter()
        for t in TF:
            for a, c in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                E[(min(a, c), max(a, c))] += 1
        print(Path(path).name, node['name'], 'tris', len(T), 'glb verts', len(P), 'topo verts', key.max() + 1,
              'open edges', sum(1 for v in E.values() if v == 1), 'nonmanifold', sum(1 for v in E.values() if v > 2),
              'bbox', (P.max(0) - P.min(0)).round(3), 'uv', UV.min(0).round(3), UV.max(0).round(3), 'normals' , 'NORMAL' in pr)
