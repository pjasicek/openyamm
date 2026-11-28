"""Verify Pyre's accepted left-hand strike against the pre-fit source, live cook and Blender round trip."""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parents[2]
sys.path.insert(0, str(PROJECT.parent / 'claude_shared/floor'))
from glb_pose import Glb, Model


def joints(model, names, times):
    indices = {n.get('name'): i for i, n in enumerate(model.glb.json['nodes'])}
    return np.array([model.world(model.sample('Attack', t))[[indices[n] for n in names]] for t in times])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--roundtrip', type=Path)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    previous = Glb(PROJECT / 'work/pre_mm9_motion/hh_pyregog.glb')
    current = Glb(PROJECT / 'export/hh_pyregog.glb')
    for key in ('nodes', 'meshes', 'skins', 'materials', 'images', 'textures', 'samplers'):
        assert previous.json.get(key) == current.json.get(key), key
    assert current.bin[:len(previous.bin)] == previous.bin
    old_clips = {v['name']: v for v in previous.json['animations'] if v['name'] != 'Attack'}
    new_clips = {v['name']: v for v in current.json['animations'] if v['name'] != 'Attack'}
    assert len(old_clips) == 9 and old_clips == new_clips
    model = Model(current)
    times = np.array(model.clip_times('Attack'))
    names = ('B_L_Hand', 'B_R_Hand', 'B_L_Foot', 'B_R_Foot', 'B_Head', 'Socket_Orb', 'Socket_Crown')
    keyed = joints(model, names, times)
    reach = np.unravel_index(np.argmax(keyed[:, :2, 2, 3]), keyed[:, :2, 2, 3].shape)
    assert reach[1] == 0 and abs(times[reach[0]] - .5) < 1e-6, reach
    assert abs(times[-1] - .9) < 1e-6
    # The 48 Hz sweep crosses the 30 Hz input keys and matches the independent arm/wrist measurements.
    sweep = np.unique(np.r_[times, np.linspace(0, .9, 44)])
    samples = joints(model, names, sweep)
    feet = np.linalg.norm(samples[:, 2:4, :3, 3] - samples[0, 2:4, :3, 3], axis=2).max()
    floor = np.array([model.lowest('Attack', t) for t in sweep])
    assert feet < .002 and np.abs(floor).max() < .005, (feet, floor.min(), floor.max())
    mounted = Model(Glb(ROOT / 'output/hesper_hive/root/worlds/hesper/models/hh_pyregog.glb'))
    np.testing.assert_allclose(keyed, joints(mounted, names, times), atol=2e-5)
    with (ROOT / 'output/hesper_hive/root/worlds/hesper/data_tables/monster_data.txt').open() as handle:
        table = {r[0]: r for r in csv.reader(handle, delimiter='\t') if r}
    for monster in ('10040', '10041', '10042', '10049'):
        row = table[monster]
        assert row[17] == row[19] == 'Fire' and row[20:22] == ['65', 'Phys'] and row[23] == '0', row
        assert 'Fireball' in row[25]
    report = dict(duration=float(times[-1]), left_hand_impact=float(times[reach[0]]),
                  reach_m=float(keyed[reach[0], 0, 2, 3]), maximum_foot_motion_m=float(feet),
                  skin_floor_m=[float(floor.min()), float(floor.max())],
                  other_animations=sorted(new_clips), native_samples=len(times), socket_names=list(names[-2:]))
    if args.roundtrip:
        rebuilt = Model(Glb(args.roundtrip))
        difference = np.abs(keyed - joints(rebuilt, names, times)).max()
        assert difference < .00002, difference
        report['blender_roundtrip_max_matrix_error'] = float(difference)
    if args.out:
        args.out.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
