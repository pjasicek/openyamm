#!/usr/bin/env python3
"""The Outlaw's cape cut (coordinator 2026-12-11: tiers A and B lose the base's cloak, C keeps it). One definition
for the step-1 renders (references_hd/nocloak_base/) and the step-4 per-tier hidden-cape material.

Definition, on the LOD0 body primitive (mesh 0 "Thief", primitive 0, the body set):
- the cloak is the connected component (vertices welded by position, 1e-5 m) that holds the Cloak_* joints: component
  0 of cloak_probe.py, 2589 triangles, one piece with the hood's outside and the neck;
- a vertex of it is HOOD when its dominant joint (largest weight) is a Head or Neck joint (names containing "Head" or
  "Neck": Bip01 Head, Bip01 Head_h, Bip01 Neck, Bip01 Neck_h), otherwise CAPE;
- a triangle of the component is cape unless its three corners are HOOD: the hood and a short mantle stay (down to
  y 1.45 m in the bind pose), 1599 cape triangles go.
Other meshes (LOD1-3 and every shadow mesh, any primitive): each vertex takes the label of the nearest LOD0 body vertex
(bind pose), and a triangle is cape when its three corners are cloak-component vertices and not all three are HOOD;
as on LOD0. Primitives of the head set (material name containing "Head": the face, mask and hood inside) are never cut.

API: cape_masks(glb) -> {(mesh, primitive): bool array per triangle}; cut(glb) removes them from the index buffers.
Usage: cloak_cut.py <in glb> [<out glb>]   (no out: report only)"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

HOOD_KEYS = ('Head', 'Neck')


def _components(P, T):
    key = np.round(P / 1e-5).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    n = weld.max() + 1
    a = np.r_[weld[T[:, 0]], weld[T[:, 1]], weld[T[:, 2]]]
    b = np.r_[weld[T[:, 1]], weld[T[:, 2]], weld[T[:, 0]]]
    _, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)
    return lab[weld]


def lod0_labels(g):
    """LOD0 body positions and per-vertex labels: in_cloak (bool), hood (bool)."""
    doc = g.doc
    names = [n.get('name') for n in doc['nodes']]
    jn = [names[j] for j in doc['skins'][0]['joints']]
    pr = doc['meshes'][0]['primitives'][0]
    P = g.accessor(pr['attributes']['POSITION']).astype(float)
    T = g.accessor(pr['indices']).reshape(-1, 3)
    J = g.accessor(pr['attributes']['JOINTS_0'])
    W = g.accessor(pr['attributes']['WEIGHTS_0']).astype(float)
    dom = J[np.arange(len(J)), np.argmax(W, 1)]
    lab = _components(P, T)
    cloak_j = [i for i, n in enumerate(jn) if n.startswith('Cloak_')]
    comp = Counter(lab[np.isin(dom, cloak_j)].tolist()).most_common(1)[0][0]
    in_cloak = lab == comp
    hood = in_cloak & np.array([any(k in jn[j] for k in HOOD_KEYS) for j in dom])
    return P, T, in_cloak, hood


def cape_masks(g):
    doc = g.doc
    P0, T0, in_cloak, hood = lod0_labels(g)
    tree = cKDTree(P0)
    out = {}
    for mi, mesh in enumerate(doc['meshes']):
        for pi, pr in enumerate(mesh['primitives']):
            if 'Head' in doc['materials'][pr.get('material', 0)].get('name', ''):
                continue
            T = g.accessor(pr['indices']).reshape(-1, 3)
            if mi == 0 and pi == 0:
                c, h = in_cloak, hood
            else:
                _, near = tree.query(g.accessor(pr['attributes']['POSITION']).astype(float))
                c, h = in_cloak[near], hood[near]
            m = c[T].all(1) & ~h[T].all(1)
            if m.any():
                out[(mi, pi)] = m
    return out


def cut(g):
    """Remove the cape triangles from every index buffer; returns {mesh name / primitive: (before, removed)}."""
    rep = {}
    masks = cape_masks(g)
    seen = set()
    for (mi, pi), m in masks.items():
        pr = g.doc['meshes'][mi]['primitives'][pi]
        assert pr['indices'] not in seen, 'shared index accessor'
        seen.add(pr['indices'])
        T = g.accessor(pr['indices']).reshape(-1, 3)
        g.set_accessor(pr['indices'], T[~m].reshape(-1))
        rep[f"{g.doc['meshes'][mi]['name']}/{pi}"] = (int(len(T)), int(m.sum()))
    return rep


if __name__ == '__main__':
    g = Glb(sys.argv[1])
    if len(sys.argv) > 2:
        rep = cut(g)
        g.save(sys.argv[2])
    else:
        rep = {f"{g.doc['meshes'][mi]['name']}/{pi}": (int(m.size), int(m.sum())) for (mi, pi), m in cape_masks(g).items()}
    for k, (n, r) in rep.items():
        print(f'{k:24s} triangles {n:6d}  cape {r:5d}')
    print(json.dumps({'cape_triangles': {k: r for k, (n, r) in rep.items()}}))
