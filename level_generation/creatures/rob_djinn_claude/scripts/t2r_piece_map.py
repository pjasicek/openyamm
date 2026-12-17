"""T2R goatee split helper: the dump's piece numbering (l6_head_split.dump_pieces) of the LOD0 colour mesh in two GLBs,
matched by triangle count and centroid, to carry head_split.json "parts" across a geometry edit.
Usage: t2r_piece_map.py <base glb> <new glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rise_of_baa' / 'scripts'))
import l6_head_split as HS  # noqa: E402


def pieces(path):
    g = Glb(path)
    pr = g.doc['meshes'][0]['primitives'][0]
    pos = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
    tri = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    key = np.round(pos, 7)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    tl = HS.dump_pieces({'tri': tri, 'weld': weld.ravel()})
    cen = pos[tri].mean(1)
    return {int(p): (int((tl == p).sum()), cen[tl == p].mean(0)) for p in np.unique(tl)}


a, b = pieces(sys.argv[1]), pieces(sys.argv[2])
for p, (n, c) in a.items():
    best = min(b, key=lambda q: abs(b[q][0] - n) * 1.0 + np.linalg.norm(b[q][1] - c) * 100)
    print(f'base piece {p:2d} tris {n:5d} at {np.round(c, 3)} -> new {best:2d} tris {b[best][0]:5d} '
          f'at {np.round(b[best][1], 3)}')
used = set()
for p, (n, c) in a.items():
    used.add(min(b, key=lambda q: abs(b[q][0] - n) * 1.0 + np.linalg.norm(b[q][1] - c) * 100))
for q in sorted(set(b) - used):
    print(f'new piece {q:2d} tris {b[q][0]:5d} at {np.round(b[q][1], 3)} (no base piece)')
