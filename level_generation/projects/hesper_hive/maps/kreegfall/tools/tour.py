#!/usr/bin/env python3
"""Write maps/kreegfall/tour.yml: the eleven landmark cameras of concept/kreegfall_art (gen.py VIEWS) plus an overview.

Angles as the engine's screenshot tour reads them: yaw in radians (0 east, counter-clockwise), pitch in radians."""
import math
import sys
from pathlib import Path

import yaml

MAP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MAP))
import gen


def main():
    shots = []
    for name, at, look, height in gen.VIEWS + [('overview_mesa', (36, 116), (90, 70), 900)]:
        x, y = gen.cell_to_map(at)
        tx, ty = gen.cell_to_map(look)
        z = gen.ground_z(at) + height
        tz = gen.ground_z(look) + 300
        yaw = math.atan2(ty - y, tx - x)
        pitch = math.atan2(tz - z, math.hypot(tx - x, ty - y))
        shots.append({'name': name, 'position': [x, y, z], 'yaw': round(yaw, 4), 'pitch': round(max(pitch, -0.5), 4)})
    out = {'output_dir': str(MAP.parents[4] / 'output/hesper_hive/K9/views'), 'settle_seconds': 2.0, 'exit': True,
           'shots': shots}
    (MAP / 'tour.yml').write_text('# Written by maps/kreegfall/tools/tour.py; do not edit.\n'
                                  + yaml.safe_dump(out, sort_keys=False))
    print(f'{len(shots)} shots')


if __name__ == '__main__':
    main()
