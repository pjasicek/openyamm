#!/usr/bin/env python3
"""Triangle count per mesh of GLBs (read only), e.g. a source against its cooked runtime copy: a cook that culls back
faces drops triangles, one that keeps them (cook.yml back_faces: keep) does not.

    tri_counts.py <glb> [<glb> ...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import xeen_tiers as xt  # noqa: E402

for path in sys.argv[1:]:
    doc, _ = xt.read(path)
    counts = [sum(doc['accessors'][p['indices']]['count'] // 3 for p in m['primitives']) for m in doc['meshes']]
    print(Path(path).relative_to(Path(path).parents[3]) if len(Path(path).parents) > 3 else path, counts)
