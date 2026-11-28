#!/usr/bin/env python3
"""In-game check of the bound rows (10120 HH Ganglion A, 10129 HH Gullet Maw) in Agar's Laboratory or New Sorpigal:
the Maw summoned with one Ganglion beside it (its shield link), both immobile; shots: idle with the Ward shield up,
a hit on the shield, the Ganglion killed (shield break, Ganglion death), the Maw hit unshielded, the Maw killed.
    ingame_actors.py <run> [inside]"""
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

P = Path(__file__).resolve().parents[1]
REPO = P.parents[2]
run = sys.argv[1]
inside = 'inside' in sys.argv[2:]
hostile = 'true' if 'hostile' in sys.argv[2:] else 'false'
origin = (1673.0, -2939.0, -47.0) if inside else (-3718.0, 3246.0, 1.0)
yaw = 3.132 if inside else 3.359
out = P / 'review/ingame' / run
out.mkdir(parents=True, exist_ok=True)


def ahead(d, side=0.0):
    return (round(origin[0] + math.cos(yaw) * d - math.sin(yaw) * side),
            round(origin[1] + math.sin(yaw) * d + math.cos(yaw) * side))


facing = round((math.degrees(yaw) + 180) % 360)
mx, my = ahead(1100 if inside else 1400)
gx, gy = ahead(700 if inside else 900, -450)
z = 0 if inside else origin[2]


def summon(monster, x, y, var):
    return (f'lua local c, ids=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z={z},'
            f"yawDegrees={facing},hostile={hostile}}} assert(c==1) evt.SetMapVar('{var}',ids[1])")


setup = [summon(10120, gx, gy, 'k7b_gan'), 'actor immobile last on',
         summon(10129, mx, my, 'k7b_maw'), 'actor immobile last on']      # the Maw is `last`
if 'deaths' in sys.argv[2:]:
    # Death check: the Maw killed by lethal damage (the normal hit path), the Ganglion by evt.KillMapActor.
    shots = [dict(name='alive', commands=setup, settle_seconds=2.0),
             dict(name='maw_lethal_damage', commands=['actor damage last 999999 physical'], settle_seconds=1.2),
             dict(name='maw_after_3s', commands=[], settle_seconds=2.0),
             dict(name='ganglion_killmapactor', commands=["lua assert(evt.KillMapActor(evt.GetMapVar('k7b_gan')))"],
                  settle_seconds=3.0)]
else:
    shots = [dict(name='shielded', commands=setup + ['actor shield last'], settle_seconds=3.0),
             dict(name='hit_on_shield', commands=['actor shield last', 'actor damage last 200 physical',
                                                  'actor shield last'], settle_seconds=0.25),
             dict(name='forced_shell', commands=['actor shield last 4000', 'actor shield last'], settle_seconds=1.0),
             dict(name='forced_shell_hit', commands=['actor damage last 300 physical', 'actor shield last'],
                  settle_seconds=0.2)]
for s in shots:
    s.update(position=list(origin), yaw=yaw, pitch=-0.05)
tour = out / 'tour.yml'
tour.write_text(yaml.safe_dump(dict(output_dir=str(out), settle_seconds=1.5, exit=True, shots=shots), sort_keys=False))
record = out / 'render.log'
with record.open('w') as stream:
    subprocess.run([str(REPO / 'level_generation/projects/hesper_hive/tools/slot.sh'), '6', str(REPO / 'tools/run_game.sh'),
                    '--isolated', f'k7b-maw-{run}', '--binary', str(REPO / 'build-hesper/game/openyamm'),
                    '--assets', str(REPO / 'output/hesper_hive/root'), '--world', 'mm6',
                    '--map', '6d19.blv' if inside else 'oute3.odm', '--position', *map(str, origin),
                    '--yaw-radians', str(yaw), '--pitch-degrees', '0', '--set', 'debug.actor_models=true',
                    '--set', 'debug.immortal=true', '--set', f'debug.screenshot_tour_path={tour}',
                    '--warmup', '2', '--seconds', '60'],
                   check=False, cwd=REPO, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=stream, stderr=stream)
m = re.search(r'^Isolated run: (.+)$', record.read_text(), re.M)
if m and (Path(m[1]) / 'game.log').exists():
    shutil.copy2(Path(m[1]) / 'game.log', out / 'game.log')
    for line in (out / 'game.log').read_text().splitlines():
        if re.search(r'Screenshot tour console|Actor model|rror|shield', line):
            print(line[:220])
print('shots', sorted(p.name for p in out.glob('*.png')))
