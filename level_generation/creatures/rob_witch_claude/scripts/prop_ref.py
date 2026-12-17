"""A held prop's reference GLB for fist_solve_rob.py from a skinned export before the LODs (split_attachment.py needs
the LOD extras): the vertices and triangles dominated by JOINT, in that joint's bind space (its inverse bind matrix),
as one node with one mesh (positions and indices only).
Usage: prop_ref.py <in glb> <joint> <out glb>"""
import json, struct, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

src, joint, dst = sys.argv[1], sys.argv[2], sys.argv[3]
g = Glb(Path(src)); m = Model(g); doc = g.json
names = [n.get('name') for n in doc['nodes']]
k = [names[j] for j in m.joints].index(joint)
IBM = m.inverse_binds[k]
for p in m.primitives:
    if not p['skinned']: continue
    dom = p['joints'][np.arange(len(p['positions'])), np.argmax(p['weights'], 1)]
    sel = dom == k
    if not sel.any(): continue
    tri = p['triangles'][sel[p['triangles']].all(1)]
    used = np.unique(tri); remap = -np.ones(len(sel), int); remap[used] = np.arange(len(used))
    X = p['positions'][used]; X = (np.c_[X, np.ones(len(X))] @ IBM.T)[:, :3].astype(np.float32)
    I = remap[tri].astype(np.uint32).ravel()
    break
else:
    raise SystemExit(f'no vertices on {joint}')
binary = X.tobytes() + I.tobytes()
out = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': joint, 'mesh': 0}],
       'meshes': [{'name': joint, 'primitives': [{'attributes': {'POSITION': 0}, 'indices': 1}]}],
       'buffers': [{'byteLength': len(binary)}],
       'bufferViews': [{'buffer': 0, 'byteOffset': 0, 'byteLength': X.nbytes},
                       {'buffer': 0, 'byteOffset': X.nbytes, 'byteLength': I.nbytes}],
       'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': len(X), 'type': 'VEC3',
                      'min': X.min(0).tolist(), 'max': X.max(0).tolist()},
                     {'bufferView': 1, 'componentType': 5125, 'count': len(I), 'type': 'SCALAR'}]}
js = json.dumps(out).encode(); js += b' ' * (-len(js) % 4); binary += b'\0' * (-len(binary) % 4)
blob = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binary)) + struct.pack('<II', len(js), 0x4E4F534A) + js \
    + struct.pack('<II', len(binary), 0x004E4942) + binary
Path(dst).write_bytes(blob)
print('PROPREF', joint, len(X), 'verts', len(I) // 3, 'tris', 'extent', np.round(X.min(0), 3).tolist(), np.round(X.max(0), 3).tolist())
