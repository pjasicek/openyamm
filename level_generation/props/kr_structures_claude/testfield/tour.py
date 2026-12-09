#!/usr/bin/env python3
"""The test field's capture tour (engine screenshot tour, HUD off): writes output/kore/P/testfield/tour.yml.
Map units: x = (cell_x - 48) * 512, y = (48 - cell_y) * 512 (side 96); yaw radians (0 east, pi/2 north)."""
import math
from pathlib import Path

import yaml

OUT = Path('/home/pjasicek/github/OpenYAMM/output/kore/P/testfield')
EYE = 176


HALF = 48          # the field's side / 2 (96 since stint 4)


def P(cx, cy, z):
    return [round((cx - HALF) * 512), round((HALF - cy) * 512), z]


def yaw_to(a, b):
    return round(math.atan2(-(b[1] - a[1]), b[0] - a[0]), 3)


SHOTS = [
    ('terrace_east', P(16, 32, 2816 + EYE), 0.0, -0.12),
    ('hull_wall_from_field', P(26, 33, 1024 + EYE), math.pi, 0.32),
    ('hull_wall_close', P(15, 36, 1024 + EYE), 2.6, 0.2),
    ('cradles_front', P(31, 38.5, 1024 + EYE + 60), math.pi / 2, -0.22),
    ('cradles_close', P(27, 32.6, 1024 + EYE), math.pi / 2, -0.35),
    ('hedges_south', P(31, 25.5, 1024 + EYE), math.pi / 2, -0.05),
    ('fall_from_below', P(44, 47, 1024 + EYE), math.pi / 2, 1.05),
    ('fall_far', P(30, 54, 1024 + EYE), yaw_to((30, 54), (44, 44)), 0.3),
    ('crown_from_terrace', P(17, 26, 2816 + EYE), yaw_to((17, 26), (50, 14)), 0.12),
    ('tags_close', P(25.2, 27.2, 1024 + EYE), math.pi / 2, -0.25),
    # The broadleaf (kr_tree_broadleaf at (46, 22)) from the front at eye level, near (LOD0) and from farther off.
    ('broadleaf_near', P(46, 24.7, 1024 + EYE), math.pi / 2, 0.22),
    ('broadleaf_mid', P(46, 29.5, 1024 + EYE), math.pi / 2, 0.08),
    # Wave 1 (stint 2): the monorail, the Rind's ice, saplings and kit boxes.
    ('wave1_row', P(28.5, 56.5, 1024 + EYE), math.pi / 2, 0.12),
    ('wave1_ice', P(26.5, 53.2, 1024 + EYE), math.pi / 2, 0.05),
    ('wave1_fin', P(30, 58.5, 1024 + EYE), 2.75, 0.32),
    # Wave 1 gallery (stint 3; gen.py WAVE1_*): the Rind's big pieces, the kit row (y 59), the structures (y 6.5).
    ('wave1_dish', P(57.5, 38, 1024 + EYE), math.pi / 2, 0.3),
    ('wave1_dish_tunnel', P(57.5, 32.2, 1024 + EYE), math.pi / 2, 0.02),
    ('wave1_gate_spill', P(57, 52, 1024 + EYE), math.pi / 2, 0.22),
    ('wave1_fin_door', P(58, 63.4, 1024 + EYE), math.pi / 2, 0.5),
    ('wave1_row_a', P(15.5, 62.6, 1024 + EYE), math.pi / 2, -0.12),
    ('wave1_row_b', P(21.9, 62.6, 1024 + EYE), math.pi / 2, -0.12),
    ('wave1_row_c', P(28.3, 62.6, 1024 + EYE), math.pi / 2, -0.12),
    ('wave1_row_d', P(34.7, 62.6, 1024 + EYE), math.pi / 2, -0.12),
    ('wave1_row_e', P(38.5, 62.6, 1024 + EYE), math.pi / 2, -0.05),
    ('wave1_glasshouse_l', P(20, 15.5, 1024 + EYE), math.pi / 2, 0.12),
    ('wave1_structures', P(39, 13.5, 1024 + EYE), math.pi / 2, 0.08),
    # Wave 2 gallery (stint 4; gen.py WAVE2_*), framed as the views that paint each piece.
    ('wave2_tree_halt', P(76.5, 37, 1024 + EYE), yaw_to((76.5, 37), (78, 16)), 0.2),        # first_v6
    ('wave2_heartwood_door', P(78, 27.5, 1024 + EYE), math.pi / 2, 0.31),                   # first_v7
    ('wave2_spires', P(73.5, 55, 1024 + EYE), math.pi / 2, 0.07),                           # first_v5
    ('wave2_aqueduct', P(74, 46.5, 1024 + EYE), -math.pi / 2, 0.07),                        # first_v4
    ('wave2_lock_gate', P(81, 72, 1024 + EYE), 0.0, 0.1),                                   # first_v10
    ('wave2_aviary', P(86, 54, 1024 + EYE), math.pi / 2 + 0.15, 0.08),                     # first_v9
    ('wave2_row', P(75.5, 84.5, 1024 + EYE), -math.pi / 2, -0.08),
    ('wave2_petals', P(70, 80, 1024 + EYE), math.pi / 2, 0.12),
    ('wave2_trees', P(69, 39, 1024 + EYE), math.pi / 2, 0.1),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tour = {'output_dir': str(OUT / 'captures'), 'exit': True, 'settle_seconds': 2.5,
            'shots': [{'name': n, 'position': p, 'yaw': y, 'pitch': pt, 'commands': ['render hud off']}
                      for n, p, y, pt in SHOTS]}
    (OUT / 'tour.yml').write_text(yaml.safe_dump(tour, sort_keys=False))
    print(OUT / 'tour.yml')


main()
