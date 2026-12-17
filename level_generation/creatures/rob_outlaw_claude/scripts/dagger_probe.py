#!/usr/bin/env python3
"""The base's built-in daggers (vertices rigid on Ybasesword / Ybasedagger, mm6_thf_rebuild_claude extract_daggers.py)
in their node's bind frame: vertex count, bounds, principal axis, the blade end (wider cross-section), the grip
section, per LOD primitive triangle counts. Usage: dagger_probe.py <glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
doc = g.doc
names = [n.get('name') for n in doc['nodes']]
skin = doc['skins'][0]
joints = skin['joints']
ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
for node in ('Ybasesword', 'Ybasedagger'):
    ji = [names[j] for j in joints].index(node)
    for mi, m in enumerate(doc['meshes']):
        for pi, pr in enumerate(m['primitives']):
            a = pr['attributes']
            if 'JOINTS_0' not in a:
                continue
            J = g.accessor(a['JOINTS_0'])
            W = g.accessor(a['WEIGHTS_0']).astype(float)
            dom = J[np.arange(len(J)), np.argmax(W, 1)]
            v = np.flatnonzero(dom == ji)
            if not len(v):
                continue
            tri = g.accessor(pr['indices']).reshape(-1, 3)
            t_in = np.isin(tri, v).all(1).sum()
            if mi != 0:
                print(f'{node} mesh {m["name"]} prim {pi}: vertices {len(v)} triangles {t_in}')
                continue
            P = g.accessor(a['POSITION']).astype(float)[v]
            L = (ibm[ji] @ np.c_[P, np.ones(len(P))].T).T[:, :3]
            c = L.mean(0)
            u, s, vt = np.linalg.svd(L - c)
            ax = vt[0]
            proj = (L - c) @ ax
            lo, hi = proj.min(), proj.max()
            bins = np.linspace(lo, hi, 11)
            width = [float(np.linalg.norm((L - c)[(proj >= b0) & (proj <= b1)] - np.outer(proj[(proj >= b0) & (proj <= b1)], ax), axis=1).max())
                     if ((proj >= b0) & (proj <= b1)).any() else 0 for b0, b1 in zip(bins[:-1], bins[1:])]
            print(f'{node} mesh {m["name"]} prim {pi}: vertices {len(v)} triangles {t_in}; local centre {np.round(c, 4).tolist()} '
                  f'axis {np.round(ax, 3).tolist()} length {hi - lo:.4f} second axis {np.round(vt[1], 3).tolist()} '
                  f'extents {np.round(s / np.sqrt(len(L)), 4).tolist()}')
            print('   widths along the axis (10 bins, low to high end):', np.round(width, 4).tolist())
            print('   low end', np.round(c + lo * ax, 4).tolist(), 'high end', np.round(c + hi * ax, 4).tolist())
