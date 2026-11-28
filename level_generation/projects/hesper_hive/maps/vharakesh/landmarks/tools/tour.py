#!/usr/bin/env python3
"""Write an engine screenshot tour of a group's painting cameras (registry SHOTS, true cells) for its test field
or for V-O's built Vharakesh:

    tools/tour.py <group> <round> [--map] [name ...]
writes output/hesper_hive/VL/tour_<group>_<round>.yml with shots into output/hesper_hive/VL/shots/<group>/<round>/.
On a test field the ground is level at field.GROUND; on Vharakesh it is read from V-O's gen.ground_z when present.
"""
import math
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'tools'))
import registry  # noqa: E402
import field  # noqa: E402

REPO = HERE.parents[5]
VL = REPO / 'output/hesper_hive/VL'


def ground_fn(on_map):
    if on_map:
        sys.path.insert(0, str(HERE.parent))
        import gen  # noqa: E402  (V-O's generator)
        return gen.ground_z
    return lambda cell: field.GROUND


def main():
    args = sys.argv[1:]
    on_map = '--map' in args
    if on_map:
        args.remove('--map')
    group, rnd, names = args[0], args[1], set(args[2:])
    gz = ground_fn(on_map)
    out_dir = VL / 'shots' / group / rnd
    shots = []
    for s in registry.shots([group], close=True):
        if names and s['name'] not in names:
            continue
        x, y = registry.cell_to_map(s['cam'])
        tx, ty = registry.cell_to_map(s['look'])
        z = gz(s['cam']) + s['eye']
        tz = gz(s['look']) + s['look_h']
        yaw = math.atan2(ty - y, tx - x)
        pitch = math.atan2(tz - z, math.hypot(tx - x, ty - y))
        shots.append({'name': s['name'], 'position': [round(x), round(y), int(z)], 'yaw': round(yaw, 4),
                      'pitch': round(max(min(pitch, 0.6), -0.6), 4)})
    tour = {'output_dir': str(out_dir), 'settle_seconds': 2.0, 'exit': True, 'shots': shots}
    path = VL / f'tour_{group}_{rnd}.yml'
    path.write_text(yaml.safe_dump(tour, sort_keys=False))
    print(path)


if __name__ == '__main__':
    main()
