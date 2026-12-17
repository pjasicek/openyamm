"""Corrupted Elf: cut the horned helmet out of every mesh (coordinator 2026-12-11, matching Maestro's heads: A
bareheaded, B and C hooded, so no tier keeps it).

The helmet is four closed loose parts on B_Head in LOD0 (dome 298 triangles, horns 89 and 93, spike 38), wholly above
1.48 m in the bind pose; the head under it is closed (its only open edges are at the neck). Every far LOD and shadow
mesh keeps the helmet as loose parts above that height too (work/heads/helmet_parts_per_mesh.py: no part straddles
the brim), so each primitive loses its loose parts (welded at 0.01 mm) whose lowest point is at or above --drop-z and
that lie in the head box (|x| < 0.13 m, -0.10 < z < 0.17 m), and its vertices are compacted (every attribute
accessor rewritten, the index accessor remapped). No accessor is shared between primitives in this model; the script
checks that.

Usage: cut_helmet.py <in glb> <out glb> [--drop-z 1.48]"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

SRC, OUT = sys.argv[1:3]
DROP = float(sys.argv[sys.argv.index('--drop-z') + 1]) if '--drop-z' in sys.argv else 1.48
g = Glb(SRC)
doc = g.doc


def parts(P, T):
    key = np.round(P / 1e-5).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    n = weld.max() + 1
    a = np.r_[weld[T[:, 0]], weld[T[:, 1]], weld[T[:, 2]]]
    b = np.r_[weld[T[:, 1]], weld[T[:, 2]], weld[T[:, 0]]]
    _, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)
    return lab[weld]


seen = {}
for mesh in doc['meshes']:
    for pr in mesh['primitives']:
        for k, v in list(pr['attributes'].items()) + [('indices', pr['indices'])]:
            assert v not in seen, f'accessor {v} shared by {seen[v]} and {mesh["name"]}'
            seen[v] = mesh['name']

report = {}
for mesh in doc['meshes']:
    for pr in mesh['primitives']:
        P = g.accessor(pr['attributes']['POSITION']).astype(float)
        T = g.accessor(pr['indices']).reshape(-1, 3)
        lab = parts(P, T)
        tl = lab[T[:, 0]]
        cut = np.zeros(len(T), bool)
        dropped = []
        for c in np.unique(tl):
            sel = tl == c
            vs = np.unique(T[sel])
            q = P[vs]
            if q[:, 1].min() >= DROP and np.abs(q[:, 0]).max() < 0.13 and q[:, 2].min() > -0.10 \
                    and q[:, 2].max() < 0.17:
                cut |= sel
                dropped.append(int(sel.sum()))
        keep = T[~cut]
        used = np.unique(keep)
        remap = np.full(len(P), -1, np.int64)
        remap[used] = np.arange(len(used))
        for k, acc in pr['attributes'].items():
            g.set_accessor(acc, g.accessor(acc)[used])
        g.set_accessor(pr['indices'], remap[keep].reshape(-1))
        report[mesh['name']] = {'parts': dropped, 'triangles': f'{len(T)} -> {len(keep)}',
                                'vertices': f'{len(P)} -> {len(used)}'}
g.save(OUT)
for k, v in report.items():
    print('CUT', k, v)
print('WROTE', OUT)
