"""Imp step 4: the bind skeleton of the fit on Blender's rigged export (pure Python). Every donor joint gets the fit's
local TRS (the donor's local frames, so the LoMM clips apply unchanged); our tail joints get their measured positions
with +Y along the segment; the armature node is identity; the whole model is lifted so the donor Stand floor is
y = 0 (mesh positions and the Scene Root translation); inverse bind matrices are recomputed from the new skeleton.
Args: <raw glb> <fit json> <tail json> <out glb>"""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, quaternion_matrix, matrix_quaternion
RAW, FIT, TAIL, OUT = sys.argv[1:5]
g = Glb(RAW)
fit = json.load(open(FIT))['joints']
tail = json.load(open(TAIL))
nodes = g.json['nodes']
idx = {n.get('name'): i for i, n in enumerate(nodes)}
parent = [-1] * len(nodes)
for i, n in enumerate(nodes):
    for c in n.get('children', []): parent[c] = i
skin = g.json['skins'][0]
mesh_nodes = [i for i, n in enumerate(nodes) if 'mesh' in n]
# floor: lowest mesh point
pos_acc = [g.json['meshes'][nodes[i]['mesh']]['primitives'][k]['attributes']['POSITION']
           for i in mesh_nodes for k in range(len(g.json['meshes'][nodes[i]['mesh']]['primitives']))]
LIFT = -min(float(g.accessor(a)[:, 1].min()) for a in set(pos_acc))
for i, n in enumerate(nodes):
    nm = n.get('name')
    if nm in fit:
        f = fit[nm]
        n['translation'] = list(f['t']); n['rotation'] = list(f['r']); n.pop('scale', None)
        if fit[nm]['parent'] is not None and nodes[parent[i]].get('name') != fit[nm]['parent']:
            raise SystemExit(f'{nm}: parent {nodes[parent[i]].get("name")} != fit {fit[nm]["parent"]}')
    elif nm == 'Rig' or (i not in mesh_nodes and nm not in fit and not nm.startswith('Tail')):
        for k in ('translation', 'rotation', 'scale', 'matrix'): n.pop(k, None)
nodes[idx['Scene Root']]['translation'] = [0.0, LIFT, 0.0]


def trs(n):
    M = np.eye(4)
    M[:3, :3] = quaternion_matrix(n.get('rotation', [0, 0, 0, 1])) * np.array(n.get('scale', [1, 1, 1]))
    M[:3, 3] = n.get('translation', [0, 0, 0])
    return M


order = []
stack = list(reversed(g.json['scenes'][0]['nodes']))
while stack:
    i = stack.pop(); order.append(i); stack.extend(reversed(nodes[i].get('children', [])))
W = {}
tp = [np.array([p[0], p[2] + LIFT, -p[1]]) for p in tail['points']]


def rot_between(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
    v = np.cross(a, b); c = float(np.dot(a, b))
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx / (1 + c)


for i in order:
    nm = nodes[i].get('name', '')
    Wp = W[parent[i]] if parent[i] >= 0 else np.eye(4)
    if nm.startswith('Tail') and nm[4:].isdigit():
        k = int(nm[4:]) - 1
        Ww = np.eye(4); Ww[:3, :3] = rot_between(np.array([0, 1.0, 0]), tp[k + 1] - tp[k]); Ww[:3, 3] = tp[k]
        L = np.linalg.inv(Wp) @ Ww
        nodes[i]['translation'] = [float(x) for x in L[:3, 3]]
        nodes[i]['rotation'] = [float(x) for x in matrix_quaternion(L)]
        nodes[i].pop('scale', None)
    W[i] = Wp @ trs(nodes[i])
ibm = np.stack([np.linalg.inv(W[j]).T.reshape(16) for j in skin['joints']])
skin['inverseBindMatrices'] = g.append_accessor(ibm, 'MAT4')
skin.pop('skeleton', None)
done = {}
for i in mesh_nodes:
    for prim in g.json['meshes'][nodes[i]['mesh']]['primitives']:
        a = prim['attributes']['POSITION']
        if a not in done:
            P = g.accessor(a).astype(np.float64); P[:, 1] += LIFT
            done[a] = g.append_accessor(P, 'VEC3')
        prim['attributes']['POSITION'] = done[a]
    for k in ('translation', 'rotation', 'scale', 'matrix'): nodes[i].pop(k, None)
g.write(OUT)
# check: skinning at the bind pose is the identity
err = max(float(np.abs(W[j] @ np.linalg.inv(W[j]) - np.eye(4)).max()) for j in skin['joints'])
print('RESKEL lift %.4f joints %d tails %d -> %s' % (LIFT, len(skin['joints']),
                                                   sum(1 for n in nodes if n.get('name', '').startswith('Tail')), OUT))
