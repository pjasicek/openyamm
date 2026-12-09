#!/usr/bin/env python3
"""C-07 Arborist: the floor pass on the rig's clips (humanoid playbook, "Feet and locomotion": a floor pass per frame).
The hoof feet hang lower under the ankle than the set's feet, so every retargeted clip sinks about 7 units at 320
tall. Each clip's pelvis path is raised per frame: by the Standing sink (a constant) or more where a sole still goes
under the floor; the death by the whole body's lowest point, the constant fading out as it falls, so the corpse
lies on the floor. Edits the GLB in place (pelvis translation samplers only).

    floor_pass.py <rig glb>
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
import glb_pose  # noqa: E402

DEATHS = ('Death', 'Dead')
PLANTED = ('Walking', 'Hit')    # the lowest foot on the floor in every frame (the hoof rolls unlike the set's heel)


def main():
    path = sys.argv[1]
    glb = glb_pose.Glb(path)
    model = glb_pose.Model(glb)
    nodes = glb.json['nodes']
    names = [nodes[j]['name'] for j in model.joints]
    primitive = model.primitives[0]
    bones = primitive['joints'][:, 0]
    feet = np.isin(bones, [names.index('B_R_Foot'), names.index('B_L_Foot')])
    pelvis = next(i for i, n in enumerate(nodes) if n.get('name') == 'B_Pelvis')

    def lows(clip):
        times = model.clip_times(clip)
        sole, body = [], []
        for t in times:
            points = model.skinned_positions(model.world(model.sample(clip, t)))[0][0]
            sole.append(points[feet, 1].min())
            body.append(points[:, 1].min())
        return np.array(times), np.array(sole), np.array(body)

    _, stand_sole, _ = lows('Standing')
    constant = max(0.0, -stand_sole.min())
    for animation in glb.json['animations']:
        clip = animation['name']
        times, sole, body = lows(clip)
        if clip in DEATHS:
            fade = 1.0 - (times - times[0]) / max(times[-1] - times[0], 1e-6) if clip == 'Death' else np.zeros(len(times))
            raise_ = np.maximum(-body, constant * fade)
        elif clip in PLANTED:
            raise_ = -sole
        else:
            raise_ = np.maximum(constant, -sole)
        channel = next(c for c in animation['channels']
                       if c['target']['node'] == pelvis and c['target']['path'] == 'translation')
        sampler = animation['samplers'][channel['sampler']]
        keys = glb.accessor(sampler['input'])[:, 0]
        values = glb.accessor(sampler['output']).astype(np.float64)
        values[:, 1] += np.interp(keys, times, raise_)
        sampler['output'] = glb.append_accessor(values, 'VEC3')
        print(f'{clip:9s} raised {raise_.min() * 320:5.1f} .. {raise_.max() * 320:5.1f} units')
    glb.write(path)


if __name__ == '__main__':
    main()
