#!/usr/bin/env python3
"""Write maps/vharakesh/tour.yml: the twelve landmark cameras of concept/map2/art (gen.py VIEWS) plus two overviews.

Angles as the engine's screenshot tour reads them: yaw in radians (0 east, counter-clockwise), pitch in radians.
    python3 tools/tour.py [output dir]
"""
import math
import sys
from pathlib import Path

import yaml

MAP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MAP))
import gen  # noqa: E402


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else str(MAP.parents[4] / 'output/hesper_hive/V-O/views')
    shots = []
    # The Crown's views are painted after the shield's fall under the eclipse (Ward III): those shots come last, the
    # first of them sets both bits and reloads the map (the crown hook hides the dome and curtains on load).
    shelf = [v for v in gen.VIEWS if v[0] < 'l09'] + [('overview_shelf', (40, 118), (90, 70), 1400)]
    crown = [v for v in gen.VIEWS if v[0] >= 'l09'] + [('overview_crown', (102, 88), (104, 50), 2600)]
    for i, (name, at, look, height) in enumerate(shelf + crown, 1):
        x, y = gen.cell_to_map(at)
        tx, ty = gen.cell_to_map(look)
        z = gen.VIEW_Z.get(name, gen.ground_z(at) + height)
        tz = gen.ground_z(look) + gen.LOOK_HEIGHT.get(name, 300)
        yaw = math.atan2(ty - y, tx - x)
        pitch = math.atan2(tz - z, math.hypot(tx - x, ty - y))
        shot = {'name': name, 'position': [x, y, z], 'yaw': round(yaw, 4), 'pitch': round(max(pitch, -0.5), 4)}
        if i == 1:
            shot['commands'] = ['render hud off']           # review shots without the HUD (AGENTS.md)
        if name == crown[0][0]:
            shot['commands'] = ['qbit set 120071', 'qbit set 120054', 'reload map', 'render hud off']
            shot['settle_seconds'] = 5.0
        shots.append(shot)
    out = {'output_dir': out_dir, 'settle_seconds': 2.0, 'exit': True, 'shots': shots}
    (MAP / 'tour.yml').write_text('# Written by maps/vharakesh/tools/tour.py; do not edit.\n'
                                  + yaml.safe_dump(out, sort_keys=False))
    print(f'{len(shots)} shots -> {out_dir}')


if __name__ == '__main__':
    main()
