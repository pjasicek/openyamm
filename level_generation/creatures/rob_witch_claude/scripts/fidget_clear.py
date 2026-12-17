"""Ease the wand arm out while it passes the hip. Apply to v9 after the floor pass, before attachment split."""
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "claude_shared" / "floor"))
from glb_pose import Glb, Model


def ease(x):
    x = max(0., min(x, 1.))
    return x*x*(3 - 2*x)


def target(g):
    arm = next(i for i, n in enumerate(g.json['nodes']) if n.get('name') == 'Bip01 L UpperArm')
    clip = next(a for a in g.json['animations'] if a['name'] == 'Fidget')
    channel, = [c for c in clip['channels'] if c['target'] == {'node': arm, 'path': 'rotation'}]
    sampler = clip['samplers'][channel['sampler']]
    out = sampler['output']
    assert sum(s['output'] == out for a in g.json['animations'] for s in a['samplers']) == 1
    acc = g.json['accessors'][out]
    view = g.json['bufferViews'][acc['bufferView']]
    assert acc['type'] == 'VEC4' and acc['componentType'] == 5126 and view.get('byteStride', 16) == 16
    offset = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    return arm, g.accessor(sampler['input'])[:, 0], np.frombuffer(g.bin, dtype='<f4', offset=offset,
                                                               count=4*acc['count']).reshape(-1, 4), acc


def correct(src, dst):
    g = Glb(src)
    m = Model(g)
    arm, times, rotations, acc = target(g)
    result = rotations.copy()
    for i, (t, q) in enumerate(zip(times, rotations)):
        amplitude = ease((float(t) - .70) / .60) * ease((2.60 - float(t)) / .80)
        if amplitude == 0:
            continue
        parent = m.world(m.sample('Fidget', float(t)))[m.parent[arm], :3, :3]
        parent = Rotation.from_matrix(parent / np.linalg.norm(parent, axis=0))
        # glTF is Y-up. Negative angle around world Z swings the MM9 L (screen left) arm out.
        outward = Rotation.from_euler('z', -4 * amplitude, degrees=True)
        local = (parent.inv() * outward * parent * Rotation.from_quat(q)).as_quat()
        result[i] = -local if local @ q < 0 else local
    rotations[:] = result
    for name in ('min', 'max'):
        if name in acc:
            acc[name] = getattr(rotations, name)(axis=0).tolist()
    g.write(dst)


def verify(before, after):
    """Check that the split body differs solely within the rotation stream (plus any derived bounds)."""
    a, b = Glb(before), Glb(after)
    _, times, old, source = target(a)
    _, new_times, new, dest = target(b)
    assert np.array_equal(times, new_times)
    changed = np.any(new != old, axis=1)
    assert changed.any() and np.all((times[changed] > .70 - 1e-6) & (times[changed] < 2.60 + 1e-6))
    angles = np.degrees((Rotation.from_quat(old).inv() * Rotation.from_quat(new)).magnitude())
    assert angles.max() < 4.001
    print(int(changed.sum()), 'of', len(times), 'keys adjusted, max degrees', angles.max())
    new[:] = old
    for key in ('min', 'max'):
        if key in source:
            dest[key] = source[key]
    assert a.json == b.json and a.bin == b.bin, 'unexpected additional changes'
    print('All remaining bytes of both split bodies and all other channels match.')


if __name__ == '__main__':
    if sys.argv[1] == '--verify':
        verify(*sys.argv[2:])
    else:
        correct(*sys.argv[1:])
