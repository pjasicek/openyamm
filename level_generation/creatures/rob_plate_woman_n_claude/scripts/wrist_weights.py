"""Plate Woman. Blend the bracer rim and remove forearm weights from the hand beyond it, on every level."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
from glb_pose import Glb

g = Glb(sys.argv[1])
d = g.json
names = [d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
arm, hand = [names.index('Bip01 L ' + bone) for bone in ('Forearm', 'Hand')]
wrist = np.linalg.inv(g.accessor(d['skins'][0]['inverseBindMatrices'])[hand].reshape(4,4).T)[:3,3]
assert -.65 < wrist[0] < -.62


def attr(index):
    a = d['accessors'][index]
    v = d['bufferViews'][a['bufferView']]
    assert a['type'] == 'VEC4' and not a.get('normalized') and 'byteStride' not in v
    dtype = {5121: 'u1', 5123: '<u2', 5126: '<f4'}[a['componentType']]
    start = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(g.bin, dtype=dtype, count=4*a['count'], offset=start).reshape(-1,4)


seen = set()
for mesh in d['meshes']:
    for pr in mesh['primitives']:
        at = pr['attributes']
        if at['WEIGHTS_0'] in seen:
            continue
        seen.add(at['WEIGHTS_0'])
        x = g.accessor(at['POSITION'])[:, 0]
        joints = attr(at['JOINTS_0'])
        weights = attr(at['WEIGHTS_0'])
        touched = 0
        for i in np.flatnonzero((x < wrist[0] + .035) & ((joints == arm) | (joints == hand)).any(1)):
            pairs = {int(j): float(w) for j, w in zip(joints[i], weights[i]) if w > 0}
            total = pairs.pop(arm, 0) + pairs.pop(hand, 0)
            if total <= 0:
                continue
            t = np.clip((wrist[0] + .035 - x[i]) / .046, 0., 1.)
            t = t*t*(3-2*t)
            pairs[arm], pairs[hand] = total*(1-t), total*t
            new = sorted(pairs.items(), key=lambda pair: -pair[1])[:4]
            joints[i], weights[i] = 0, 0
            for k, (j, w) in enumerate(new):
                joints[i,k], weights[i,k] = j, w
            weights[i] /= weights[i].sum()
            touched += 1
        if touched:
            print(mesh['name'], touched)
            assert np.max(np.abs(weights.sum(1) - 1)) < .0001
g.write(sys.argv[2])
