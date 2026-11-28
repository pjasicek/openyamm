#!/usr/bin/env python3
"""Turn inside-out closed parts the right way out (Meshy returns a few spikes and plates with inward winding; the
engine culls back faces). For every primitive of every mesh: parts = triangles connected by shared positions; a closed
part with negative signed volume gets its triangles' winding reversed and its vertices' normals negated (in place in
the buffer). Usage: fix_winding.py <in.glb> <out.glb>"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))
from build_actor_lods import read_glb, write_glb

TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
doc, raw = read_glb(Path(sys.argv[1]))
buf = bytearray(raw)


def view(index):
    a = doc['accessors'][index]
    v = doc['bufferViews'][a['bufferView']]
    dtype = TYPES[a['componentType']]
    width = WIDTH[a['type']]
    stride = v.get('byteStride', 0) or np.dtype(dtype).itemsize * width
    if stride != np.dtype(dtype).itemsize * width:
        raise SystemExit('interleaved buffers are not handled')
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(buf, dtype, a['count'] * width, off).reshape(a['count'], width) if width > 1 else \
        np.frombuffer(buf, dtype, a['count'], off)


fixed = 0
seen_idx = set()
for mesh in doc['meshes']:
    for prim in mesh['primitives']:
        if prim['indices'] in seen_idx:
            continue
        seen_idx.add(prim['indices'])
        pos = view(prim['attributes']['POSITION']).astype(np.float64)
        idx = view(prim['indices'])
        tri = idx.reshape(-1, 3).astype(np.int64)
        _, weld = np.unique(np.round(pos, 6), axis=0, return_inverse=True)
        weld = weld.ravel()
        wt = weld[tri]
        n = weld.max() + 1
        e = np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]])
        _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False)
        part = lab[wt[:, 0]]
        p = pos[tri]
        vol6 = np.einsum('ij,ij->i', p[:, 0], np.cross(p[:, 1], p[:, 2]))
        flip = np.zeros(len(tri), bool)
        for k in np.unique(part):
            sel = part == k
            # closed: every undirected edge used exactly twice
            ed = np.sort(np.concatenate([wt[sel][:, [0, 1]], wt[sel][:, [1, 2]], wt[sel][:, [2, 0]]]), axis=1)
            _, cnt = np.unique(ed, axis=0, return_counts=True)
            if (cnt == 2).all() and vol6[sel].sum() < 0:
                flip |= sel
        if not flip.any():
            continue
        writable = np.frombuffer(buf, idx.dtype, idx.size, doc['bufferViews'][doc['accessors'][prim['indices']]['bufferView']]
                                 .get('byteOffset', 0) + doc['accessors'][prim['indices']].get('byteOffset', 0)).reshape(-1, 3)
        writable[flip] = writable[flip][:, [0, 2, 1]]
        if 'NORMAL' in prim['attributes']:
            a = doc['accessors'][prim['attributes']['NORMAL']]
            off = doc['bufferViews'][a['bufferView']].get('byteOffset', 0) + a.get('byteOffset', 0)
            nrm = np.frombuffer(buf, np.float32, a['count'] * 3, off).reshape(-1, 3)
            only = np.setdiff1d(np.unique(tri[flip]), np.unique(tri[~flip]))
            nrm[only] *= -1
        fixed += int(len(np.unique(part[flip])))
        print(mesh.get('name'), 'flipped parts', len(np.unique(part[flip])), 'triangles', int(flip.sum()))
write_glb(Path(sys.argv[2]), doc, buf)
print('fixed parts', fixed)
