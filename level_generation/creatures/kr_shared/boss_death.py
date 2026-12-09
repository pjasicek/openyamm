#!/usr/bin/env python3
"""A boss's own death on a copied body (lane C; the orchestrator, 2026-12-05: bosses get deaths of their own), made
from the family's Death so the copy's rig and look stay: the boss first rears (or thrashes) on one node, shuddering,
then the family's death plays faster from that pose, the whole `--seconds` long; `Dead_Boss` holds its last pose.

    kr_shared/boss_death.py <in.glb> <out.glb> --node Thorax [--axis 1,0,0] [--degrees -35] [--rear 0.45]
        [--shudder 6] [--shudder-hz 11] [--roll 0] [--seconds 1.3] [--from Death] [--lift Body]

--axis is a model-space axis (glTF; +x is the creature's side axis, so a negative angle about +x lifts the front of a
+z-facing body); the extra turn is put on --node's local rotation in that axis's bind-space form and eases in over the
first half of --rear and out over the family death's first 0.25 s. --shudder (degrees) and --roll (degrees, about the
model's forward axis +z) wobble the same node while it rears. Every key is checked against the floor: where any
vertex would go under y = 0 the --lift node's translation is raised (low-passed), so the corpse rests on the floor as
the family's does. Clips `Death_Boss` and `Dead_Boss` are added; nothing else changes.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'claude_shared/floor'))
import glb_pose  # noqa: E402

FPS = 30


def axis_angle(axis, degrees):
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    a = np.radians(degrees)
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * k @ k


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('source')
    parser.add_argument('out')
    parser.add_argument('--node', required=True)
    parser.add_argument('--axis', default='1,0,0')
    parser.add_argument('--degrees', type=float, default=-35.0)
    parser.add_argument('--rear', type=float, default=0.45)
    parser.add_argument('--shudder', type=float, default=6.0)
    parser.add_argument('--shudder-hz', type=float, default=11.0)
    parser.add_argument('--roll', type=float, default=0.0)
    parser.add_argument('--seconds', type=float, default=1.3)
    parser.add_argument('--from', dest='clip', default='Death')
    parser.add_argument('--lift', required=True)
    args = parser.parse_args()

    glb = glb_pose.Glb(args.source)
    model = glb_pose.Model(glb)
    nodes = glb.json['nodes']
    index = {n.get('name'): i for i, n in enumerate(nodes)}
    node, lift = index[args.node], index[args.lift]
    rest = model.world({})
    bind = rest[node][:3, :3] / np.linalg.norm(rest[node][:3, :3], axis=0)
    axis = np.array([float(v) for v in args.axis.split(',')])
    source_end = model.clip_times(args.clip)[-1]
    times = np.arange(0, args.seconds + 1e-6, 1 / FPS)
    death_span = args.seconds - args.rear
    animation = glb.json['animations'][model.clips[args.clip]]
    targets = sorted({(c['target']['node'], c['target']['path']) for c in animation['channels']} |
                     {(node, 'rotation'), (lift, 'translation')})
    values = {key: [] for key in targets}
    for t in times:
        source_t = 0.0 if t < args.rear else (t - args.rear) / death_span * source_end
        local = model.sample(args.clip, source_t)
        if t < args.rear:
            weight = smooth(t / (args.rear * 0.5))
        else:
            weight = 1.0 - smooth((t - args.rear) / 0.25)
        wobble = weight * np.sin(2 * np.pi * args.shudder_hz * t) * args.shudder * (1 - smooth(t / args.rear) * 0.5)
        extra = axis_angle(axis, weight * args.degrees + wobble) @ axis_angle([0, 0, 1], weight * args.roll *
                                                                             np.sin(2 * np.pi * 2.5 * t))
        for (target, path) in targets:
            trs = local.get(target, model.rest[target])
            value = np.array(trs[{'translation': 0, 'rotation': 1, 'scale': 2}[path]], float)
            if target == node and path == 'rotation':
                q = glb_pose.quaternion_matrix(value)[:3, :3]
                q = q @ (bind.T @ extra @ bind)
                value = np.asarray(glb_pose.matrix_quaternion(np.vstack([np.c_[q, np.zeros(3)], [0, 0, 0, 1]])))
            values[(target, path)].append(value)
    # Floor: raise the lift node where the posed body would go under y = 0.
    clip = {'name': 'Death_Boss', 'channels': [], 'samplers': []}
    keys = glb.append_accessor(times.reshape(-1, 1), 'SCALAR')

    def pose_at(i, raise_by=0.0):
        local = {}
        for (target, path), series in values.items():
            trs = local.setdefault(target, [part.copy() for part in model.rest[target]])
            trs[{'translation': 0, 'rotation': 1, 'scale': 2}[path]] = series[i].copy()
        local[lift][0] = local[lift][0] + np.array([0, raise_by, 0])
        posed = model.skinned_positions(model.world(local))
        visible = model.visible_vertices(posed)
        return min(points[v, 1].min() for (points, _), v in zip(posed, visible) if len(v))
    lows = np.array([pose_at(i) for i in range(len(times))])
    parent_scale = np.linalg.norm(model.world({})[model.parent[lift]][:3, :3], axis=0)[1] if model.parent[lift] >= 0 \
        else 1.0
    raise_ = gaussian_filter1d(np.maximum(0.0, -lows), 1.0, mode='nearest')
    raise_ = np.maximum(raise_, np.maximum(0.0, -lows))
    for i in range(len(times)):
        values[(lift, 'translation')][i] = values[(lift, 'translation')][i] + np.array([0, raise_[i] / parent_scale, 0])
    for (target, path), series in values.items():
        data = np.array(series, np.float32)
        if path == 'rotation':
            for i in range(1, len(data)):
                if data[i] @ data[i - 1] < 0:
                    data[i] = -data[i]
        kind = 'VEC4' if path == 'rotation' else 'VEC3'
        clip['samplers'].append({'input': keys, 'output': glb.append_accessor(data, kind), 'interpolation': 'LINEAR'})
        clip['channels'].append({'sampler': len(clip['samplers']) - 1, 'target': {'node': target, 'path': path}})
    glb.json['animations'].append(clip)
    dead = {'name': 'Dead_Boss', 'channels': [], 'samplers': []}
    dead_keys = glb.append_accessor(np.array([[0.0], [1.0]], np.float32), 'SCALAR')
    for (target, path), series in values.items():
        data = np.array([series[-1], series[-1]], np.float32)
        dead['samplers'].append({'input': dead_keys, 'output': glb.append_accessor(data, 'VEC4' if path == 'rotation'
                                                                                    else 'VEC3'),
                                 'interpolation': 'LINEAR'})
        dead['channels'].append({'sampler': len(dead['samplers']) - 1, 'target': {'node': target, 'path': path}})
    glb.json['animations'].append(dead)
    glb.write(args.out)
    final = np.array([pose_at(i) for i in range(len(times))])
    print(f'Death_Boss {args.seconds} s ({args.rear} s rearing on {args.node}, then {args.clip} {source_end:.2f} s in '
          f'{death_span:.2f} s), raised up to {raise_.max():.4f}; lowest {final.min():.4f}, corpse {final[-1]:.4f}')


if __name__ == '__main__':
    main()
