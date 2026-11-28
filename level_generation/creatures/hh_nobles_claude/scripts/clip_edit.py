"""Silhouette clip edits (H-73) on the shared winged Noble rig: wing pose, wing stumps, crouch.

    clip_edit.py <in.glb> <out.glb> <spec.json>

spec: {"<clip name prefix>": {
    "rotate": {bone: [[ax, ay, az], degrees], ...}   post-multiplied (about the bone's own local axis), every key
    "damp": {bone: factor}                           rotation keys pulled toward the clip's mean (0 = unchanged,
                                                     1 = frozen at the mean): less flapping
    "scale": {bone: s}                               uniform scale channel on the bone (wing stumps)
    "offset": {bone: [dx, dy, dz]}                   added to the bone's translation keys (parent frame)
    "copy": {"from": clip, "time": t, "bones": [..], "blend": f}  rotation of those bones set to another clip's pose
                                                     at time t, blended with the original by f (1 = only the copy)
  }, ...}
Ops run in the order damp, copy, rotate, scale, offset. Every clip whose name starts with the prefix is edited
(new accessors are appended; the old ones stay referenced by other clips or become unused).
"""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402


def qmul(a, b):
    x1, y1, z1, w1 = np.moveaxis(a, -1, 0)
    x2, y2, z2, w2 = np.moveaxis(b, -1, 0)
    return np.stack([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2], -1)


def axis_angle(axis, degrees):
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    half = np.radians(degrees) / 2
    return np.array([*(axis * np.sin(half)), np.cos(half)])


def nlerp(a, b, f):
    b = np.where((np.sum(a * b, -1, keepdims=True) < 0), -b, b)
    q = a * (1 - f) + b * f
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def main():
    src, dst, spec_path = sys.argv[1:4]
    glb = glb_pose.Glb(src)
    model = glb_pose.Model(glb)
    doc = glb.json
    names = {n.get('name'): i for i, n in enumerate(doc['nodes'])}
    spec = json.loads(Path(spec_path).read_text())
    # "_duplicate": [[from prefix, to prefix], ...] copies those clips under the new prefix first (own samplers).
    for old, new in spec.pop('_duplicate', []):
        for animation in list(doc.get('animations', [])):
            if animation.get('name', '').startswith(old):
                copy = json.loads(json.dumps(animation))
                copy['name'] = new + animation['name'][len(old):]
                doc['animations'].append(copy)
                print('duplicated', animation['name'], '->', copy['name'])
    model = glb_pose.Model(glb)
    for prefix, ops in spec.items():
        for animation in doc.get('animations', []):
            if not animation.get('name', '').startswith(prefix):
                continue
            times = set()
            for s in animation['samplers']:
                times.update(glb.accessor(s['input'])[:, 0].tolist())
            span = [min(times), max(times)]

            def channel(node, path, default):
                for c in animation['channels']:
                    if c['target']['node'] == node and c['target']['path'] == path:
                        s = animation['samplers'][c['sampler']]
                        return s, glb.accessor(s['input'])[:, 0], glb.accessor(s['output']).astype(np.float64)
                inputs = np.array(span, np.float32)
                s = {'input': glb.append_accessor(inputs[:, None], 'SCALAR'), 'output': None,
                     'interpolation': 'LINEAR'}
                animation['samplers'].append(s)
                animation['channels'].append({'sampler': len(animation['samplers']) - 1,
                                              'target': {'node': node, 'path': path}})
                return s, inputs, np.tile(np.asarray(default, np.float64), (2, 1))

            def store(s, values, kind):
                s['output'] = glb.append_accessor(values, kind)

            rest = model.rest
            for bone, f in ops.get('damp', {}).items():
                n = names[bone]
                s, t, q = channel(n, 'rotation', rest[n][1])
                mean = q.mean(0)
                mean /= np.linalg.norm(mean)
                store(s, nlerp(q, np.tile(mean, (len(q), 1)), f), 'VEC4')
            if 'copy' in ops:
                c = ops['copy']
                pose = model.sample(c['from'], c['time'])
                for bone in c['bones']:
                    n = names[bone]
                    target = pose.get(n, [None, rest[n][1]])[1]
                    s, t, q = channel(n, 'rotation', rest[n][1])
                    store(s, nlerp(q, np.tile(target, (len(q), 1)), c.get('blend', 1.0)), 'VEC4')
            for bone, (axis, degrees) in ops.get('rotate', {}).items():
                n = names[bone]
                s, t, q = channel(n, 'rotation', rest[n][1])
                store(s, qmul(q, np.tile(axis_angle(axis, degrees), (len(q), 1))), 'VEC4')
            for bone, k in ops.get('scale', {}).items():
                n = names[bone]
                s, t, v = channel(n, 'scale', rest[n][2])
                store(s, np.full_like(v, k), 'VEC3')
            for bone, d in ops.get('offset', {}).items():
                n = names[bone]
                s, t, v = channel(n, 'translation', rest[n][0])
                store(s, v + np.asarray(d), 'VEC3')
            print('edited', animation['name'])
    glb.write(dst)


if __name__ == '__main__':
    main()
