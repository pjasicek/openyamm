#!/usr/bin/env python3
"""Film one monster casting or shooting at the party, slowed down, to judge the glow or sparkles on its hands.

    cast_film.py <out folder> --world mm7 --id 294 [--mount <extra mount>] [--distance 700] [--frames 60] [--slow 0.25]
"""
import argparse, math, os, subprocess
from pathlib import Path
import yaml
REPO = Path(__file__).resolve().parents[3]
SPOTS = {'mm6': ('oute3.odm', (-3718.0, 3246.0, 1.0), 192.456), 'mm7': ('7out01.odm', (12552.0, 900.0, 193.0), 90.0),
         'mm8': ('out02.odm', (0.0, -4800.0, 81.0), 180.0), 'mm9': ('thearena.blv', None, None), 'xeen': ('xeen_d3.odm', None, None)}
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('out', type=Path); p.add_argument('--world', choices=SPOTS, required=True); p.add_argument('--id', type=int, required=True)
p.add_argument('--mount', type=Path); p.add_argument('--distance', type=float, default=420); p.add_argument('--frames', type=int, default=70)
p.add_argument('--slow', type=float, default=0.25); p.add_argument('--position'); p.add_argument('--yaw', type=float); p.add_argument('--pitch', default='0'); p.add_argument('--ruleset', help='such as standard:rise_of_baa')
a = p.parse_args()
out = a.out.resolve(); out.mkdir(parents=True, exist_ok=True)
game_map, position, yaw = SPOTS[a.world]
if a.position: position = tuple(float(v) for v in a.position.split(','))
if a.yaw is not None: yaw = a.yaw
spawn = f'actor spawn {a.id} 1'
if position:
    r = math.radians(yaw)
    spawn += f' {position[0] + math.cos(r) * a.distance:.0f} {position[1] + math.sin(r) * a.distance:.0f} {position[2]:g}'
steps = [{'wait': 1.5}, {'console': f'render hud off\n{spawn}\nactor immobile last on'}, {'wait': 0.1}]
for k in range(a.frames):
    steps += [{'capture': f'cast_{k:03d}'}, {'wait': 0.04}]
tour = out / 'tour.yml'; tour.write_text(yaml.safe_dump(dict(output_dir=str(out), exit=True, steps=steps), sort_keys=False))
command = [str(REPO / 'tools/heavy.sh'), '6', str(REPO / 'tools/run_game.sh'), '--isolated', f'cast-film-{out.name}', '--world', a.world,
           '--map', game_map, *(['--position', *(str(v) for v in position), '--yaw-radians', str(math.radians(yaw)), '--pitch-degrees', a.pitch] if position else []),
           '--set', 'debug.immortal=true', '--set', f'debug.menu_input_tour_path={tour}', '--set', f'debug.time_scale={a.slow}',
           '--warmup', '2', '--seconds', '90', '--set', 'video.vsync=true', *(['--ruleset', a.ruleset] if a.ruleset else []), *(['--extra-mount', str(a.mount.resolve())] if a.mount else [])]
with (out / 'run.log').open('w') as log:
    code = subprocess.run(command, cwd=REPO, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=log, stderr=log).returncode
print('exit', code, len(list(out.glob('cast_*.png'))), 'pictures', out)
