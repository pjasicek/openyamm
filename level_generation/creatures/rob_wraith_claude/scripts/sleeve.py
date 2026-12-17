"""Bend the hanging end of the right sleeve during Attack without moving the wrist.
Usage: sleeve.py <crowned input.glb> <output.glb>
"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rise_of_baa/scripts'))
from corpse_fix import Glb, add_nodes, smoothstep
from glb_pose import Model

g = Glb(sys.argv[1])
m = Model(g)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
parents = ['B_R_ForearmTwist', 'B_R_Hand']
cloth = ['B_R_Sleeve', 'B_R_Cuff']
assert not any(n in names for n in cloth)
add_nodes(g, [dict(parent=p, name=n, joint=True) for p, n in zip(parents, cloth)])
skin, = doc['skins']
joints = skin['joints']
ids = [joints.index(names.index(p)) for p in parents]
child = joints[-2:]
ibm = g.accessor(skin['inverseBindMatrices'])[ids[0]].reshape(4, 4).T
# Split the existing two influences across matching child joints. With the new joints
# at rest the skinning is identical, including the shadow meshes and all distant levels.
for mesh in doc['meshes']:
    a = mesh['primitives'][0]['attributes']
    P = g.accessor(a['POSITION']) @ ibm[:3, :3].T + ibm[:3, 3]
    J = g.accessor(a['JOINTS_0']).astype(int)
    W = g.accessor(a['WEIGHTS_0'])
    d = .66 * P[:, 1] + .75 * P[:, 2]
    selected = (d > .20) & (P[:, 2] > .085) & (W * (J == ids[0])).sum(1).astype(bool)
    selected &= ((W == 0) | np.isin(J, ids)).all(1)
    original = W.sum(1)
    assert selected.sum() >= 5, mesh['name']
    mix = np.clip((d[selected] - .20) / .16, 0, 1)
    weights = np.stack([(W[selected] * (J[selected] == j)).sum(1) for j in ids], 1)
    split = np.hstack((weights * (1 - mix[:, None]), weights * mix[:, None]))
    order = np.argsort(-split, axis=1)
    J[selected] = np.array(ids + [joints.index(n) for n in child])[order]
    W[selected] = np.take_along_axis(split, order, axis=1)
    assert np.allclose(W.sum(1), original, atol=1e-6)
    assert np.allclose(W[selected].sum(1), 1, atol=.001), (mesh['name'], original.min(), original.max())
    print(mesh['name'], selected.sum(), 'cloth vertices')
    for key, data, dtype, code in [('JOINTS_0', J, 'u1', 5121), ('WEIGHTS_0', W, '<f4', 5126)]:
        acc = doc['accessors'][a[key]]
        view = doc['bufferViews'][acc['bufferView']]
        assert acc['componentType'] == code and not view.get('byteStride') and not acc.get('byteOffset')
        start = view.get('byteOffset', 0)
        buf = data.astype(dtype).tobytes()
        assert len(buf) == view['byteLength']
        g.bin[start:start + len(buf)] = buf

# The same bend in world space for both influences, so the wrist cannot split the hem.
attack, = [a for a in doc['animations'] if a['name'] == 'Attack']
ts = np.linspace(0, m.clip_times('Attack')[-1], 91)
time = g.append_accessor(ts, 'SCALAR')
keys = [[], []]
for t in ts:
    W = m.world(m.sample('Attack', t))
    forearm = W[names.index(parents[0])]
    angle = 110 * smoothstep((t - .35) / .27) * smoothstep((.96 - t) / .27)
    pivot = np.array([0, .13, .14])
    turn = np.eye(4)
    # Fold diagonally toward the floor on the outside of the elbow.
    turn[:3, :3] = Rotation.from_rotvec(np.radians(angle) * np.array([.45, -.55, .70])).as_matrix()
    turn[:3, 3] = pivot - turn[:3, :3] @ pivot
    motion = forearm @ turn @ np.linalg.inv(forearm)
    for p, frames in zip(parents, keys):
        base = W[names.index(p)]
        frames.append(np.linalg.inv(base) @ motion @ base)

for node, frames in zip(child, keys):
    mats = np.stack(frames)
    quats = Rotation.from_matrix(mats[:, :3, :3]).as_quat(canonical=True)
    assert np.all((quats[:-1] * quats[1:]).sum(1) > 0)
    for path, kind, array in [('rotation', 'VEC4', quats), ('translation', 'VEC3', mats[:, :3, 3])]:
        attack['channels'].append(dict(sampler=len(attack['samplers']), target=dict(node=node, path=path)))
        attack['samplers'].append(dict(input=time, output=g.append_accessor(array, kind), interpolation='LINEAR'))
g.write(sys.argv[2])
