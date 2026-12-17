#!/usr/bin/env python3
"""Probe a held-prop pair for the grip check: the body's right-hand joints (parent, dominant vertex count), socket
nodes, clips and durations; the prop GLB's nodes and its mesh extent along its principal axis.
Usage: grip_probe_rob.py <body glb> <prop glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
jn = [names[j] for j in m.joints]
print('clips', {c: round(m.clip_times(c)[-1], 3) for c in m.clips})
dom = np.concatenate([p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]
                      for p in m.primitives if p['skinned']])
counts = np.bincount(dom, minlength=len(jn))
for i, n in enumerate(names):
    if not n:
        continue
    low = n.lower()
    if any(k in low for k in ('r_hand', 'r hand', 'r_finger', 'r finger', 'sword', 'socket', 'grip', 'xbase', 'weapon',
                              'r_forearm', 'r forearm', 'thumb', 'index', 'middle', 'ring', 'pinky')):
        par = names[m.parent[i]] if m.parent[i] >= 0 else None
        cnt = int(counts[jn.index(n)]) if n in jn else '-'
        print(f'{i:4d} {n:28s} parent {par!s:24s} verts {cnt} rest t {np.round(m.rest[i][0], 4)} '
              f'r {np.round(m.rest[i][1], 3)} s {np.round(m.rest[i][2], 3)}')
print('primitives', [(i, names[p['node']], len(p['positions']), p['skinned']) for i, p in enumerate(m.primitives)])
h = Glb(sys.argv[2])
print('prop nodes', [(n.get('name'), n.get('mesh'), n.get('translation'), n.get('rotation'), n.get('scale'))
                     for n in h.json['nodes']])
for mi, mesh in enumerate(h.json['meshes']):
    for pi, prim in enumerate(mesh['primitives']):
        P = h.accessor(prim['attributes']['POSITION']).astype(float)
        c = P.mean(0)
        w, v = np.linalg.eigh(np.cov((P - c).T))
        ax = v[:, -1]
        s = (P - c) @ ax
        print(f'prop mesh {mi} {mesh.get("name")} prim {pi}: {len(P)} verts bbox {P.min(0).round(3)} {P.max(0).round(3)}'
              f' axis {ax.round(3)} extent {s.min():.3f}..{s.max():.3f}')
