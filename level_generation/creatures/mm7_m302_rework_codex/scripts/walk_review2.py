"""Measure joint motion over the whole Walking cycle, including the final frame's transition back to zero."""
from pathlib import Path
import json
import sys

import numpy as np
from scipy.spatial.transform import Rotation

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'claude_shared/floor'))
from glb_pose import Glb, Model

JOINTS = ('Thigh', 'Calf', 'Foot', 'Toe0', 'Spine', 'Pelvis', 'Head', 'UpperArm', 'Forearm',
          'Hand', 'Sword', 'Finger', 'Ponytail')


def sample(path, clip):
    model = Model(Glb(path))
    times = np.arange(48) * max(model.clip_times(clip)) / 48
    world = np.array([model.world(model.sample(clip, t)) for t in times])
    position = world[:, :, :3, 3]
    delta = (np.roll(position, -1, axis=0) - position) * 1000
    acceleration = delta - np.roll(delta, 1, axis=0)
    rotation = world[:, :, :3, :3]
    turns = np.roll(rotation, -1, axis=0) @ rotation.swapaxes(-1, -2)
    angles = np.rad2deg(Rotation.from_matrix(turns.reshape(-1, 3, 3)).magnitude().reshape(48, -1))

    result = {}
    for i, node in enumerate(model.glb.json['nodes']):
        name = node.get('name', '')
        if not any(part in name for part in JOINTS):
            continue
        step = np.linalg.norm(delta[:, i], axis=1)
        result[name] = dict(
            step_mm=round(float(step.max()), 2),
            step_frame=int(step.argmax()),
            wrap_mm=round(float(step[-1]), 2),
            peak_deg=round(float(angles[:, i].max()), 2),
            rotate_frame=int(angles[:, i].argmax()),
            wrap_deg=round(float(angles[-1, i]), 2),
            acc_mm=round(float(np.linalg.norm(acceleration[:, i], axis=1).max()), 2),
            y_span=round(float(np.ptp(position[:, i, 1])) * 1000, 2),
            y_step=round(float(abs(delta[:, i, 1]).max()), 2),
        )
    return result


if __name__ == '__main__':
    models = [
        ('installed', P/'work/before_rework/mm7_m302.glb', 'Walking'),
        ('previous', P/'work/walk_review2_before/export/mm7_m302.glb', 'Walking'),
        ('donor', P.parent/'mm9_peasantdm1_claude/source/mm9_lib/pmaledwarf.glb', 'walk'),
        ('revised', Path(sys.argv[1]), 'Walking'),
    ]
    print(json.dumps({tag: sample(path, clip) for tag, path, clip in models}, indent=2))
