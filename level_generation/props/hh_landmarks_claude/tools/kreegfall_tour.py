#!/usr/bin/env python3
"""Write output/hesper_hive/K8/ktour_<round>.yml: the K2 landmark cameras (Kreegfall gen.py VIEWS, as K9's
tools/tour.py) for K8's landmarks, plus close views of the Ashgate pieces and the dungeon mouths without a K2 camera.

    tools/kreegfall_tour.py <round>
"""
import math
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/projects/hesper_hive/maps/kreegfall'))
import gen  # noqa: E402

K2 = {name: (at, look, h) for name, at, look, h in gen.VIEWS}
SHOTS = [
    ('l01_gate_mesa',) + K2['l01_gate_mesa'],
    ('l03_ashgate_square',) + K2['l03_ashgate_square'],
    ('l06_derelict',) + K2['l06_derelict'],
    ('derelict_close', (118, 93.6), (123.9, 92), 200),
    ('l07_hall_of_sins',) + K2['l07_hall_of_sins'],
    ('l08_ichor_mere',) + K2['l08_ichor_mere'],
    ('l09_clutch_fields',) + K2['l09_clutch_fields'],
    ('l10_gap_fort',) + K2['l10_gap_fort'],
    ('ashgate_gate', (56.5, 95.5), (64, 94), 200),
    ('kennel_hive', (78.5, 95.5), (83.5, 98.5), 200),
    ('crucible_mouth', (67, 94.6), (70, 91.6), 200),
    ('gullet_throat', (44.5, 42.5), (44, 36), 200),
    ('ossuary_skull', (99.5, 37.5), (97, 30), 200),
    ('spawning_mound', (117, 54), (116, 47), 200),
    ('gate_mesa_ring', (35.5, 117.5), (31.5, 120), 260),
    ('ashgate_over', (60, 112), (76, 94), 2600),
]


def main():
    rnd = sys.argv[1]
    shots = []
    for name, at, look, height in SHOTS:
        x, y = gen.cell_to_map(at)
        tx, ty = gen.cell_to_map(look)
        z = gen.ground_z(at) + height
        tz = gen.ground_z(look) + 300
        yaw = math.atan2(ty - y, tx - x)
        pitch = math.atan2(tz - z, math.hypot(tx - x, ty - y))
        shots.append({'name': name, 'position': [x, y, int(z)], 'yaw': round(yaw, 4),
                      'pitch': round(max(pitch, -0.5), 4)})
    out = {'output_dir': str(REPO / f'output/hesper_hive/K8/kshots/{rnd}'), 'settle_seconds': 2.0, 'exit': True,
           'shots': shots}
    path = REPO / f'output/hesper_hive/K8/ktour_{rnd}.yml'
    path.write_text(yaml.safe_dump(out, sort_keys=False))
    print(path)


if __name__ == '__main__':
    main()
