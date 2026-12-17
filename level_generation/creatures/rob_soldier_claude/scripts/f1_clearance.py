"""Confirm view-dependent overlap with a separating axis in skinned world space.

Sample the entire B/C Attack at 240 Hz plus the exact reported 0.119 frame.
Project every head vertex and every attached prop vertex onto a common axis.
A positive gap separates the convex hulls and hence all their triangles.
"""
from pathlib import Path
import sys
import numpy as np

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'claude_shared/floor'))
from glb_pose import Glb, Model


def separation(head, prop):
    # Find candidate directions between the two convex point sets. Even if
    # the iteration stops early, only the measured projected gap is reported.
    r = prop.mean(axis=0) - head.mean(axis=0)
    gap = -np.inf
    for _ in range(45):
        direction = r / max(np.linalg.norm(r), 1e-12)
        i = np.argmax(head @ direction)
        j = np.argmin(prop @ direction)
        p = prop[j] - head[i]
        gap = max(gap, float(p @ direction))
        if np.linalg.norm(r) - gap < 1e-5:
            break
        delta = p - r
        r += delta * np.clip(-r @ delta / max(delta @ delta, 1e-12), 0, 1)
    return gap


def main(body):
    glb = Glb(body)
    model = Model(glb)
    socket = next(i for i, n in enumerate(glb.json['nodes']) if n.get('name') == 'Xbase')
    prop = Glb(P / 'export/rob_soldier_glaive.glb')
    points = np.concatenate([prop.accessor(p['attributes']['POSITION'])
                             for p in prop.json['meshes'][0]['primitives']])
    clip = 'Attack'
    times = np.unique(np.r_[np.arange(0, max(model.clip_times(clip)), 1 / 240), model.clip_times(clip), .119])
    skeleton = [model.world(model.sample(clip, t)) for t in times]
    for level in range(4):
        head = glb.json['meshes'][level]['primitives'][1]
        ids = np.unique(glb.accessor(head['indices']).astype(int))
        attr = {k: glb.accessor(a)[ids] for k, a in head['attributes'].items()}
        v = np.c_[attr['POSITION'], np.ones(len(ids))]
        j = attr['JOINTS_0'].astype(int)
        gaps = []
        for world in skeleton:
            pal = world[model.joints] @ model.inverse_binds
            mesh = np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', attr['WEIGHTS_0'], pal[j]), v)[:, :3]
            s = world[socket]
            held = points @ s[:3, :3].T + s[:3, 3]
            gaps.append(separation(mesh, held))
        print(body.name, level, len(gaps), 'samples', round(min(gaps) * 1000, 2), 'mm min at',
              round(times[np.argmin(gaps)], 5), 's. At 0.119 s', round(gaps[list(times).index(.119)] * 1000, 2), 'mm')
        assert min(gaps) > 0


if __name__ == '__main__':
    for body in map(Path, sys.argv[1:]):
        main(body)

