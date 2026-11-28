#!/usr/bin/env python3
"""In-game check without monster rows (ingame.py <run> [yaw offset] [inside]): `model spawn` of the installed GLBs in New Sorpigal (the MM6 outdoor art
camera) through the Hesper root, with a Kreegan Drudge (198 units) summoned beside them for scale, poses scrubbed
and paused. Writes review/ingame/<run>/NN-<shot>.png and game.log.
    ingame.py <run name> [yaw offset radians]"""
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
ROOT = REPO / 'output/hesper_hive/root'
run = sys.argv[1]
yaw_off = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
inside = len(sys.argv) > 3 and sys.argv[3] == 'inside'
origin = (1673.0, -2939.0, -47.0) if inside else (-3718.0, 3246.0, 1.0)
yaw = 3.132 if inside else 3.359
map_name = '6d19.blv' if inside else 'oute3.odm'
out = P / 'review/ingame' / run
out.mkdir(parents=True, exist_ok=True)


def ahead(d, side=0.0):
    return (round(origin[0] + math.cos(yaw) * d - math.sin(yaw) * side),
            round(origin[1] + math.sin(yaw) * d + math.cos(yaw) * side))


face = yaw + math.pi + yaw_off          # the model's front toward the camera
maw = 'worlds/hesper/models/hh_gullet_maw.glb'
gan = 'worlds/hesper/models/hh_ganglion.glb'
mx, my = ahead(1100 if inside else 1500)
gx, gy = ahead(700 if inside else 900, -420)
dx, dy = ahead(800 if inside else 1150, 420)
z = 0 if inside else 0
shots = []


def shot(name, commands, pitch=-0.06, dist=0.0):
    shots.append(dict(name=name, position=list(origin), yaw=yaw, pitch=pitch, commands=commands))


setup = [f'model spawn {maw} {mx} {my} {z} 100 {face:.4f}', 'model play 0 Standing',
         f'model spawn {gan} {gx} {gy} {z} 100 {face:.4f}', 'model play 1 Standing',
         f"lua local c, ids=evt.SummonMonstersById{{monster=10010,count=1,radius=0,x={dx},y={dy},z={z},"
         f"yawDegrees={round(math.degrees(face)) % 360},hostile=false}} assert(c==1)",
         'actor immobile last on']
shot('standing', setup)
for clip, t in (('Attack', 0.72), ('Spit', 0.6), ('Swallow', 0.7), ('Death', 1.0), ('Dead', 0.5)):
    shot(clip.lower(), [f'model play 0 {clip}', f'model scrub 0 {t}', 'model pause 0',
                        f'model play 1 {"Death" if clip in ("Death", "Dead") else "Hit"}',
                        f'model scrub 1 {1.0 if clip == "Death" else (2.0 if clip == "Dead" else 0.1)}', 'model pause 1'])
tour = out / 'tour.yml'
tour.write_text(yaml.safe_dump(dict(output_dir=str(out), settle_seconds=1.5, exit=True, shots=shots),
                               sort_keys=False))
record = out / 'render.log'
with record.open('w') as stream:
    subprocess.run([str(REPO / 'level_generation/projects/hesper_hive/tools/slot.sh'), '6', str(REPO / 'tools/run_game.sh'),
                    '--isolated', f'k7b-maw-{run}', '--binary', str(REPO / 'build-hesper/game/openyamm'),
                    '--assets', str(ROOT), '--world', 'mm6', '--map', map_name, '--position', *map(str, origin),
                    '--yaw-radians', str(yaw), '--pitch-degrees', '0', '--set', 'debug.actor_models=true',
                    '--set', 'debug.immortal=true', '--set', f'debug.screenshot_tour_path={tour}',
                    '--warmup', '2', '--seconds', '70'],
                   check=False, cwd=REPO, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=stream, stderr=stream)
m = re.search(r'^Isolated run: (.+)$', record.read_text(), re.M)
if m and (Path(m[1]) / 'game.log').exists():
    shutil.copy2(Path(m[1]) / 'game.log', out / 'game.log')
    log = (out / 'game.log').read_text()
    for line in log.splitlines():
        if re.search(r'model|Model|Warning|rror|Screenshot tour', line) and 'grass' not in line:
            print(line[:220])
print('shots', sorted(p.name for p in out.glob('*.png')))
