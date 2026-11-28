#!/usr/bin/env python3
"""Lane CV: desktop input tours that fire the Blaster Cannon (11202) at two Ganglions and capture the bolt and burst.

    python3 make_tours.py <out_dir>     writes <out_dir>/tour_outdoor.yml and tour_indoor.yml (captures in
                                        <out_dir>/<place>/)

Outdoors: Kreegfall's arrival point facing north (open ground, the KS death tours' spot). Indoors: MM8's d06.blv
facing west (tests/scenarios/rulesets/maw_solo_chaining_arrows_indoor.yml: a straight hall; Hesper's halls are
cramped at the range the cannon needs). The map's monsters are killed, two Ganglions (10120: stationary,
no attack) summoned side by side ahead, the cannon put in the first member's hand, then one shot (`action: attack`)
and a run of captures through flight and burst. run.sh runs them at debug.time_scale 0.35.
"""
import math
import sys
from pathlib import Path

PLACES = {
    # name: (map, party x y z, yaw radians, target distance)
    'outdoor': ('hh_kreegfall.odm', (-23552.0, -20480.0, 3585.0), math.pi / 2, 1300),
    'indoor': ('d06.blv', (296.0, -640.0, 0.0), math.pi, 420),
}
FRAMES = 22
STEP = 0.07


def tour(place, out_dir):
    _, (x, y, z), yaw, distance = PLACES[place]
    tx = x + math.cos(yaw) * distance
    ty = y + math.sin(yaw) * distance
    side_x, side_y = -math.sin(yaw) * 110, math.cos(yaw) * 110
    lines = [f'output_dir: {out_dir / place}', 'exit: true', 'steps:', '- wait: 2',
             '- console: actor kill 9000', '- wait: 3',
             f'- console: tp {x:.0f} {y:.0f} {z:.0f} {yaw:.4f} -4',
             '- console: doll 1 equip mainhand 11202', '- console: skill set Blaster 10 G', '- console: hp full',
             '- console: render hud off',
             f'- console: actor spawn 10120 1 {tx:.0f} {ty:.0f} {z + 40:.0f}', '- console: actor immobile last on',
             f'- console: actor spawn 10120 1 {tx + side_x:.0f} {ty + side_y:.0f} {z + 40:.0f}',
             '- console: actor immobile last on', '- wait: 3', f'- console: tp {x:.0f} {y:.0f} {z:.0f} {yaw:.4f} -4',
             '- wait: 1.5', '- capture: f00_ready', '- action: attack']
    for frame in range(1, FRAMES + 1):
        lines += [f'- wait: {STEP}', f'- capture: f{frame:02d}']
    lines += ['- wait: 1.0', '- console: hp show', '- capture: f99_after']
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for place in PLACES:
        (out / f'tour_{place}.yml').write_text(tour(place, out))
