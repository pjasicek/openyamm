"""Quantify the v9 thumb-index web on the original and eased arms at all 48 Hz Fidget samples."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "claude_shared" / "floor"))
from glb_pose import Glb, Model

models = [Model(Glb(x)) for x in sys.argv[1:]]
assert len(models) == 2
m = models[0]
nodes = [n.get('name') for n in m.glb.json['nodes']]
hand = nodes.index('Bip01 L Hand')
names = np.array([nodes[j] for j in m.joints])
body = m.primitives[0]
joints = names[body['joints']]
weights = body['weights']
thumb = (weights * np.char.startswith(joints, 'Bip01 L Thumb')).sum(1)
palm = (weights * ((joints == 'Bip01 L Hand') | np.char.startswith(joints, 'Bip01 L Index'))).sum(1)
web = (thumb > 0) & (thumb < 1) & (thumb + palm > .90)
tri = body['triangles']
edges = np.concatenate([tri[:, [i, (i+1) % 3]] for i in range(3)])
edges = np.unique(np.sort(edges, axis=1), axis=0)
edges = edges[web[edges].any(1)]
print(int(web.sum()), 'thumb/palm transition vertices,', len(edges), 'adjacent edges')
assert web.any()


def lengths(vertices):
    return np.linalg.norm(vertices[edges[:, 0]] - vertices[edges[:, 1]], axis=1)


def local(model, time):
    world = model.world(model.sample('Fidget', time))
    points, _ = model.skinned_positions(world)[0]
    return (points - world[hand, :3, 3]) @ np.linalg.inv(world[hand, :3, :3]).T


bind = lengths(body['positions'])
assert bind.min() > 0
worst, delta = np.zeros(2), 0
for t in np.arange(217) / 48:
    poses = [local(model, float(t)) for model in models]
    stretch = np.array([lengths(pose) / bind for pose in poses])
    worst = np.maximum(worst, stretch.max(axis=1))
    delta = max(delta, np.linalg.norm((poses[0] - poses[1])[web], axis=1).max())
print('worst edge stretch', worst, 'edge', edges[stretch[1].argmax()])
print('maximum hand-local web shift in 217 frames (mm)', 1000*delta)
assert delta < 1.e-6 and np.max(np.abs(worst - worst[0])) < 1.e-5
