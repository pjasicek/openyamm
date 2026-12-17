#!/usr/bin/env python3
"""Triangles per mesh of a GLB (for the composite row's numbers). Usage: tri_counts.py <glb> [...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))
from build_actor_lods import read_glb  # noqa: E402

for path in sys.argv[1:]:
    doc, _ = read_glb(Path(path))
    print(Path(path).name)
    for mesh in doc['meshes']:
        tris = sum(doc['accessors'][p['indices']]['count'] // 3 for p in mesh['primitives'])
        print(f'  {mesh.get("name")}: {tris}')
