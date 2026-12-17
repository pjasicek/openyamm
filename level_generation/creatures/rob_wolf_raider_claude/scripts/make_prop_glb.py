"""The scimitar's prop GLB in the attachment convention the engine and the gates use (tools/split_attachment.py,
mm7_m246_sword.glb): one node named after the socket joint ('Sword') holding mesh 'Scimitar' with its positions in
that joint's space, i.e. the joint's inverse bind matrix (read from the body GLB) applied to the prop's bind-pose
positions in glTF space. Untextured (material 'scimitar', a plain base colour).
Usage: python3 make_prop_glb.py [body glb] [out glb]  (defaults export/check/rider_v1_check.glb,
export/check/rider_v1_scimitar.glb). Also reports the round trip: prop placed by the body's Sword joint at rest
against the Blender positions."""
import json
import struct
import sys
from pathlib import Path

import numpy as np

N = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

body = Path(sys.argv[1]) if len(sys.argv) > 1 else N / 'export' / 'check' / 'rider_v1_check.glb'
out = Path(sys.argv[2]) if len(sys.argv) > 2 else N / 'export' / 'check' / 'rider_v1_scimitar.glb'
D = np.load(N / 'work' / 'rider_pose_v1.npz', allow_pickle=True)
V, T, M = D['sword_v'].astype(np.float64), D['sword_t'].astype(np.int64), D['sword_rest']
g = Glb(str(body))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
sock = names.index('Sword')
k = m.joints.index(sock)
IB = m.inverse_binds[k]
Pw = (np.c_[V, np.ones(len(V))] @ M.T)[:, :3]                 # Blender world (bind pose)
Pg = np.c_[Pw[:, 0], Pw[:, 2], -Pw[:, 1]]                     # glTF (Y up)
Pj = (np.c_[Pg, np.ones(len(Pg))] @ IB.T)[:, :3]              # Sword joint space
W0 = m.world({})[sock]
back = (np.c_[Pj, np.ones(len(Pj))] @ W0.T)[:, :3]
err = float(np.abs(back - Pg).max())
nrm = np.zeros_like(Pj)
fn = np.cross(Pj[T[:, 1]] - Pj[T[:, 0]], Pj[T[:, 2]] - Pj[T[:, 0]])
for c in range(3):
    np.add.at(nrm, T[:, c], fn)
nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
binary = bytearray()
doc = {'asset': {'version': '2.0', 'generator': 'rob_wolf_raider_claude make_prop_glb.py'},
       'buffers': [{'byteLength': 0}], 'bufferViews': [], 'accessors': [],
       'materials': [{'name': 'scimitar', 'pbrMetallicRoughness': {'baseColorFactor': [0.78, 0.78, 0.8, 1.0],
                                                                    'metallicFactor': 0.6, 'roughnessFactor': 0.4}}],
       'meshes': [], 'nodes': [{'name': 'Sword', 'mesh': 0}], 'scenes': [{'nodes': [0]}], 'scene': 0}


def view(data, target):
    binary.extend(b'\0' * (-len(binary) % 4))
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data), 'target': target})
    binary.extend(data)
    return len(doc['bufferViews']) - 1


def accessor(arr, ctype, kind, target):
    arr = np.ascontiguousarray(arr)
    acc = {'bufferView': view(arr.tobytes(), target), 'componentType': ctype, 'count': int(len(arr)), 'type': kind}
    if kind == 'VEC3':
        acc['min'] = arr.min(0).tolist()
        acc['max'] = arr.max(0).tolist()
    doc['accessors'].append(acc)
    return len(doc['accessors']) - 1


pos = accessor(Pj.astype(np.float32), 5126, 'VEC3', 34962)
nor = accessor(nrm.astype(np.float32), 5126, 'VEC3', 34962)
idx = accessor(T.reshape(-1).astype(np.uint16 if T.max() < 65536 else np.uint32), 5123 if T.max() < 65536 else 5125,
               'SCALAR', 34963)
doc['meshes'].append({'name': 'Scimitar', 'primitives': [{'attributes': {'POSITION': pos, 'NORMAL': nor},
                                                          'indices': idx, 'material': 0}]})
binary.extend(b'\0' * (-len(binary) % 4))
doc['buffers'][0]['byteLength'] = len(binary)
js = json.dumps(doc, separators=(',', ':')).encode()
js += b' ' * (-len(js) % 4)
total = 12 + 8 + len(js) + 8 + len(binary)
with open(out, 'wb') as fh:
    fh.write(struct.pack('<III', 0x46546C67, 2, total))
    fh.write(struct.pack('<II', len(js), 0x4E4F534A))
    fh.write(js)
    fh.write(struct.pack('<II', len(binary), 0x004E4942))
    fh.write(bytes(binary))
L = float(np.ptp(Pj @ np.array([0, 1.0, 0])))
print('PROP', out.name, f'{len(T)} triangles, {len(Pj)} vertices; joint-space extent along +Y {L:.4f}; '
      f'round trip max error {err:.2e}; joint-space axes: +Y tip {Pj[:, 1].max():.3f}, pommel {Pj[:, 1].min():.3f}')
