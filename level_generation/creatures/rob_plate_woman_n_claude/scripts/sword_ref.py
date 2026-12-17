"""The sword as a prop GLB in its joint's own space, for fist_solve_rob.py before the actor is prepared
(tools/split_attachment.py needs a prepared actor GLB with LODs): the triangles whose three vertices are weighted
fully (>= 0.99) to the joint, positions through that joint's inverse bind matrix, one mesh node, no material.
Args: <body glb> <joint name> <out glb>"""
import json, struct, sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from glb_pose import Glb

src, joint, out = sys.argv[1:4]
g = Glb(src); doc = g.json
names = [n.get('name') for n in doc['nodes']]
skin = doc['skins'][0]; jn = [names[j] for j in skin['joints']]; k = jn.index(joint)
IBM = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)[k]
P, T = [], []
for mesh in doc['meshes']:
    for prim in mesh['primitives']:
        at = prim['attributes']
        if 'JOINTS_0' not in at: continue
        X = g.accessor(at['POSITION']).astype(float); J = g.accessor(at['JOINTS_0']).astype(int)
        W = g.accessor(at['WEIGHTS_0']).astype(float)
        full = np.where(J == k, W, 0).sum(1) >= 0.99
        tri = g.accessor(prim['indices']).astype(int).reshape(-1, 3)
        tri = tri[full[tri].all(1)]
        if not len(tri): continue
        used, inv = np.unique(tri, return_inverse=True)
        off = sum(len(p) for p in P)
        P.append((np.c_[X[used], np.ones(len(used))] @ IBM.T)[:, :3]); T.append(inv.reshape(-1, 3) + off)
P = np.concatenate(P).astype(np.float32); T = np.concatenate(T).astype(np.uint32)
pb, ib = P.tobytes(), T.tobytes()
d = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}],
     'nodes': [{'name': joint, 'mesh': 0}],
     'meshes': [{'name': joint, 'primitives': [{'attributes': {'POSITION': 0}, 'indices': 1}]}],
     'buffers': [{'byteLength': len(pb) + len(ib)}],
     'bufferViews': [{'buffer': 0, 'byteOffset': 0, 'byteLength': len(pb)},
                     {'buffer': 0, 'byteOffset': len(pb), 'byteLength': len(ib)}],
     'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': len(P), 'type': 'VEC3',
                    'min': P.min(0).tolist(), 'max': P.max(0).tolist()},
                   {'bufferView': 1, 'componentType': 5125, 'count': T.size, 'type': 'SCALAR'}]}
js = json.dumps(d).encode(); js += b' ' * (-len(js) % 4); bn = pb + ib; bn += b'\0' * (-len(bn) % 4)
with open(out, 'wb') as f:
    f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bn)))
    f.write(struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bn), 0x004E4942) + bn)
# the handle: principal axis and the radius profile along it near the joint (where the fist is)
c = P.mean(0); U = np.linalg.svd(P - c)[2][0]
s = (P - c) @ U; r = np.linalg.norm((P - c) - np.outer(s, U), axis=1)
s0 = (np.zeros(3) - c) @ U
print('SWORDREF', len(T), 'tris, axis', U.round(3).tolist(), 'joint along axis', round(float(s0), 3))
for a in np.arange(-0.15, 0.16, 0.025):
    m = np.abs(s - s0 - a) < 0.0125
    if m.any(): print(f'  along {a:+.3f}: radius median {np.median(r[m]) * 100:.2f} cm max {r[m].max() * 100:.2f} cm ({int(m.sum())} v)')
