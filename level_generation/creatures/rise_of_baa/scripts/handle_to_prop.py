#!/usr/bin/env python3
"""A handle skinned into the body (the devil's whip grip) as a prop GLB in its joint's space, so fist_solve_rob.py
(which takes a prop rigid on a socket node) can solve a fist round it (lane F1, 2026-12-12).

Vertices of the first skinned mesh whose largest weight is on a joint matching --joints, and the triangles with all
three corners among them, moved into the first matching joint's bind space (its inverse bind matrix). One mesh, no
material. Usage: handle_to_prop.py <body glb> <out glb> --joints '^Whip_Grip$' [--mesh-index 0]"""
import argparse
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('out')
ap.add_argument('--joints', required=True)
ap.add_argument('--mesh-index', type=int, default=0, help='which skinned mesh node (0 = the first, LOD0)')
args = ap.parse_args()
rx = re.compile(args.joints)
g = Glb(args.body)
d = g.json
names = [n.get('name', '') for n in d['nodes']]
skin = d['skins'][0]
joints = skin['joints']
ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
match = [k for k, j in enumerate(joints) if rx.search(names[j])]
if not match:
    sys.exit('no joint matches')
nodes = [n for n in d['nodes'] if 'mesh' in n and 'skin' in n]
mesh = d['meshes'][nodes[args.mesh_index]['mesh']]
Ps, Is, base = [], [], 0
for prim in mesh['primitives']:
    P = g.accessor(prim['attributes']['POSITION'])[:, :3].astype(float)
    J = g.accessor(prim['attributes']['JOINTS_0']).astype(int)
    W = g.accessor(prim['attributes']['WEIGHTS_0'])
    dom = J[np.arange(len(J)), W.argmax(1)]
    keep = np.isin(dom, match)
    if not keep.any():
        continue
    I = g.accessor(prim['indices']).astype(int).reshape(-1, 3)
    tri = I[keep[I].all(1)]
    remap = -np.ones(len(P), int)
    remap[np.where(keep)[0]] = np.arange(keep.sum()) + base
    Ps.append(P[keep])
    Is.append(remap[tri])
    base += int(keep.sum())
P = np.concatenate(Ps)
I = np.concatenate(Is)
M = ibm[match[0]]
L = (M[:3, :3] @ P.T).T + M[:3, 3]
out = Glb.__new__(Glb)
out.json = {'asset': {'version': '2.0'}, 'buffers': [{'byteLength': 0}], 'scenes': [{'nodes': [0]}], 'scene': 0,
            'nodes': [{'name': 'handle', 'mesh': 0}], 'meshes': [{'name': 'handle', 'primitives': [{}]}]}
out.bin = bytearray()
pos = out.append_accessor(L.astype(np.float32), 'VEC3')
out.bin += b'\0' * (-len(out.bin) % 4)
idx = np.ascontiguousarray(I.reshape(-1), np.uint32)
out.json['bufferViews'].append({'buffer': 0, 'byteOffset': len(out.bin), 'byteLength': idx.nbytes})
out.bin += idx.tobytes()
out.json['accessors'].append({'bufferView': len(out.json['bufferViews']) - 1, 'componentType': 5125,
                              'count': len(idx), 'type': 'SCALAR'})
out.json['buffers'][0]['byteLength'] = len(out.bin)
out.json['meshes'][0]['primitives'][0] = {'attributes': {'POSITION': pos}, 'indices': len(out.json['accessors']) - 1}
out.write(args.out)
ext = L.max(0) - L.min(0)
print(f'handle: {len(L)} vertices, {len(I)} triangles, joint {names[joints[match[0]]]}, extent cm {np.round(ext * 100, 1)}')
