"""Where the tentacle keys jump: per clip, the worst local rotation step (node, key time) and the lowest tentacle
tip, plus the world direction of that bone around the jump. Usage: tent_probe.py <glb> <clip> [...]"""
import os
import re
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'claude_shared', 'floor'))
import glb_pose  # noqa: E402

path = sys.argv[1]
model = glb_pose.Model(glb_pose.Glb(path))
doc = model.glb.json
names = [n.get('name') for n in doc['nodes']]
tn = [i for i, n in enumerate(names) if re.fullmatch(r'Tent\d+_\d+', n or '')]
for clip in sys.argv[2:]:
    a = doc['animations'][model.clips[clip]]
    worst = (0, None, None)
    for ch in a['channels']:
        if ch['target']['node'] not in tn:
            continue
        s = a['samplers'][ch['sampler']]
        t = model.glb.accessor(s['input'])[:, 0]
        q = model.glb.accessor(s['output'])
        step = np.degrees(2 * np.arccos(np.clip(np.abs((q[1:] * q[:-1]).sum(1)), 0, 1)))
        k = int(step.argmax())
        if step[k] > worst[0]:
            worst = (float(step[k]), names[ch['target']['node']], float(t[k + 1]))
    print(clip, 'worst step', round(worst[0], 1), worst[1], 'at', worst[2])
    node = names.index(worst[1])
    for dt in (-2 / 30, -1 / 30, 0, 1 / 30):
        tt = worst[2] + dt
        W = model.world(model.sample(clip, tt))
        d = W[node][:3, :3] @ np.array([0, 1.0, 0])
        b = W[names.index('Box01')]
        print('   t', round(tt, 3), 'dir', np.round(d, 2), 'head', np.round(W[node][:3, 3], 2), 'brain up',
              np.round(b[:3, 1] / np.linalg.norm(b[:3, 1]), 2), 'brain y', round(float(b[1, 3]), 2))
