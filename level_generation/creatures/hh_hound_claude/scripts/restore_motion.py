"""Keep the accepted Hound's original nine clips and verify the fitted Cerberus necks share their clock."""
import copy
from functools import cache
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'claude_shared/floor'))
from glb_pose import Glb, Model


def restore(path):
    original = Glb(PROJECT / 'source/hes_hound.glb')
    target = Glb(path)
    donor = Model(original)
    result = Model(target)
    names = {node['name']: i for i, node in enumerate(target.json['nodes']) if node.get('name')}
    base = {source: names[original.json['nodes'][source]['name']] for source in donor.joints}
    body_nodes = set(base.values())
    assert set(donor.clips) == set(result.clips)

    @cache
    def copy_accessor(index):
        return target.append_accessor(original.accessor(index), original.json['accessors'][index]['type'])

    duration = {}
    for name, original_index in donor.clips.items():
        source_clip = original.json['animations'][original_index]
        target_clip = target.json['animations'][result.clips[name]]
        duration[name] = max(donor.clip_times(name))
        # The two extra necks, jaws, glow and bite sockets belong to Cerberus. Their fitted keys are
        # already sampled on its 60 Hz export clock. Keep those channels on top of the accepted body.
        extra = [c for c in target_clip['channels'] if c['target']['node'] not in body_nodes]
        samplers = []
        channels = []
        extra_end = 0.0
        for channel in extra:
            sampler = target_clip['samplers'][channel['sampler']]
            extra_end = max(extra_end, float(target.accessor(sampler['input']).max()))
            channels.append(dict(channel, sampler=len(samplers)))
            samplers.append(sampler)
        if extra_end:
            assert abs(extra_end - duration[name]) < 1e-4, (name, extra_end, duration[name])
        for channel in source_clip['channels']:
            sampler = copy.copy(source_clip['samplers'][channel['sampler']])
            sampler['input'] = copy_accessor(sampler['input'])
            sampler['output'] = copy_accessor(sampler['output'])
            channels.append(dict(channel, sampler=len(samplers),
                                 target=dict(channel['target'], node=base[channel['target']['node']])))
            samplers.append(sampler)
        target_clip.update(channels=channels, samplers=samplers)

    result = Model(target)
    worst = 0.0
    for name, length in duration.items():
        assert abs(max(result.clip_times(name)) - length) < 1e-5, name
        for t in np.linspace(0, length, round(30 * length) + 1):
            expected = donor.world(donor.sample(name, t))
            actual = result.world(result.sample(name, t))
            worst = max(worst, max(float(np.abs(expected[i] - actual[j]).max()) for i, j in base.items()))
    assert worst < 1e-5, worst
    temporary = PROJECT / 'work' / (path.stem + '_motion.glb')
    target.write(temporary)
    compact = PROJECT.parent / 'hes_hound_codex/scripts/compact_glb.py'
    subprocess.run([sys.executable, str(compact), str(temporary), str(path)], check=True)
    info = {'durations_seconds': duration, 'verified_joints': len(base), 'sample_hz': 30,
            'maximum_joint_matrix_delta': worst}
    (PROJECT / 'review' / (path.stem + '_motion.json')).write_text(json.dumps(info, indent=2) + '\n')
    print(f'{path.name}: {len(duration)} native clip clocks and {len(base)} donor joints verified, max delta {worst:.8f}')


if __name__ == '__main__':
    restore(Path(sys.argv[1]).resolve())
