#!/usr/bin/env python3
"""Put the accepted source clips back, key for key, on a re-exported body (the Blender round trip resamples them):
every animation channel of the source GLB replaces the target's same-named clip, mapped by node name. Verifies the
joint world matrices of both files at 30 Hz over every clip (the round trip keeps the joints' rest frames), writes
the target compacted in place and review/<stem>_motion.json.
Usage: restore_motion.py <source.glb> <target.glb>"""
import copy
from functools import cache
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'claude_shared/floor'))
from glb_pose import Glb, Model   # noqa: E402


def restore(source, path):
    original = Glb(source)
    target = Glb(path)
    donor = Model(original)
    result = Model(target)
    names = {node['name']: i for i, node in enumerate(target.json['nodes']) if node.get('name')}
    src_names = {i: node.get('name') for i, node in enumerate(original.json['nodes'])}
    assert set(donor.clips) == set(result.clips), (sorted(donor.clips), sorted(result.clips))
    base = {s: names[original.json['nodes'][s]['name']] for s in donor.joints}

    @cache
    def copy_accessor(index):
        return target.append_accessor(original.accessor(index), original.json['accessors'][index]['type'])

    duration = {}
    for name, original_index in donor.clips.items():
        source_clip = original.json['animations'][original_index]
        target_clip = target.json['animations'][result.clips[name]]
        duration[name] = max(donor.clip_times(name))
        samplers, channels = [], []
        for channel in source_clip['channels']:
            node = names.get(src_names[channel['target']['node']])
            if node is None:
                continue
            sampler = copy.copy(source_clip['samplers'][channel['sampler']])
            sampler['input'] = copy_accessor(sampler['input'])
            sampler['output'] = copy_accessor(sampler['output'])
            channels.append(dict(channel, sampler=len(samplers), target=dict(channel['target'], node=node)))
            samplers.append(sampler)
        target_clip.update(channels=channels, samplers=samplers)
    result = Model(target)
    worst = 0.0
    for name, length in duration.items():
        for t in np.linspace(0, length, max(2, round(30 * length) + 1)):
            expected = donor.world(donor.sample(name, t))
            actual = result.world(result.sample(name, t))
            worst = max(worst, max(float(np.abs(expected[i] - actual[j]).max()) for i, j in base.items()))
    assert worst < 1e-4, worst
    temporary = PROJECT / 'work' / (path.stem + '_motion.glb')
    target.write(temporary)
    compact = PROJECT.parent / 'hes_hound_codex/scripts/compact_glb.py'
    subprocess.run([sys.executable, str(compact), str(temporary), str(path)], check=True)
    info = {'source': str(source), 'durations_seconds': duration, 'verified_joints': len(base), 'sample_hz': 30,
            'maximum_joint_matrix_delta': worst}
    (PROJECT / 'review').mkdir(exist_ok=True)
    (PROJECT / 'review' / (path.stem + '_motion.json')).write_text(json.dumps(info, indent=2) + '\n')
    print(f'{path.name}: {len(duration)} source clips restored, {len(base)} joints verified, max delta {worst:.8f}')


if __name__ == '__main__':
    restore(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
