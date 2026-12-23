#!/usr/bin/env python3
"""In-game check of an installed MM6-MM8 actor, for the lead of an Astra model (ORCHESTRATOR.md).

    lead_ingame.py <project folder> <run name> --world mm7 --ids 253,254,255 [--lod 2] [--size 1.6]
    lead_ingame.py <project folder> <run name> --world mm7 --ids 253,254,255 --fight
    lead_ingame.py <project folder> <run name> --world mm7 --ids 253,254,255 --look

Default: up to three monsters side by side, immobile, shot close, near and mid; --lod forces one LOD (2
and 3 stand in for distance). --fight: the first one falls dead, then all of them run up hostile and strike. --look:
close up, bodies turned 40, 0 and -40 degrees away from the party, so the heads turn to the party (time runs, unlike in the default shots). --size moves the camera
and spreads them out for tall or wide bodies (1.6 for an ogre, 3 for a titan). Pictures: <project>/review/ingame/<run>/.
Runs the game minimized and silent, through tools/heavy.sh.
"""
import argparse
import math
import os
import re
import shutil
import subprocess
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[4]
# Open, flat ground in the morning light: map, x, y, z, view yaw in degrees. The mid shot steps back against the view.
SPOTS = {
    'mm6': ('oute3.odm', -3718.0, 3246.0, 1.0, 192.456),   # New Sorpigal, the shore
    'mm7': ('7out01.odm', 12552.0, 900.0, 193.0, 90.0),    # Emerald Island, the landing
    'grass': ('7out01.odm', 11300.0, 3300.0, 0.0, 270.0),   # Emerald Island, the meadow west of the road
    'dark': ('7d29.blv', -5169.0, -2600.0, 0.0, 90.0),     # Castle Harmondale, the entry hall
    'mm8': ('out02.odm', 0.0, -4800.0, 81.0, 180.0),       # Ravenshore, the beach
}

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument('project', type=Path)
parser.add_argument('run')
parser.add_argument('--world', choices=SPOTS, required=True)
parser.add_argument('--ids', required=True, help='one to three monster ids, comma separated')
parser.add_argument('--lod', choices=['0', '1', '2', '3'])
parser.add_argument('--size', type=float, default=1.0)
parser.add_argument('--fight', action='store_true'); parser.add_argument('--face', action='store_true', help='camera close to the heads'); parser.add_argument('--baa', action='store_true', help='play with the Rise of Baa layer: its infected peasants strike, plain peasants run away')
parser.add_argument('--fall', action='store_true', help='each of the ids walks about freely, then the first one dies of a blow of exactly its hit points (monster_data.txt)'); parser.add_argument('--turn', default='0,0,0', help='degrees each body is turned from facing the camera: 180 = back'); parser.add_argument('--spot', choices=['grass', 'dark']); parser.add_argument('--at', help='x,y,z,yaw instead of the spot'); parser.add_argument('--look', action='store_true'); parser.add_argument('--cand', action='store_true'); parser.add_argument('--before', action='store_true', help='mount the backup in work/before_install/: the model and rows from before the install')
args = parser.parse_args()

map_file, x0, y0, z0, degrees = SPOTS[args.spot or args.world]
if args.at:
    x0, y0, z0, degrees = map(float, args.at.split(','))
yaw = math.radians(degrees)
ids = [int(i) for i in args.ids.split(',')]
if not 1 <= len(ids) <= 3:
    parser.error('--ids takes one to three ids')
out = (args.project / 'review/ingame' / args.run).resolve()
out.mkdir(parents=True, exist_ok=True)


def ahead(distance, side=0.0):
    return (round(x0 + math.cos(yaw) * distance - math.sin(yaw) * side),
            round(y0 + math.sin(yaw) * distance + math.cos(yaw) * side))


sides = [(k - (len(ids) - 1) / 2) * 170 * args.size for k in range(len(ids))]
if args.look:
    steps = [{'wait': 1}, {'key': '`'}, {'wait': 0.25}, {'text': 'render hud off'}, {'key': 'Return'}, {'wait': 0.2}]
    for k, monster in enumerate(ids):
        x, y = ahead(230 * args.size, (k - (len(ids) - 1) / 2) * 105 * args.size)
        turned = round((math.degrees(math.atan2(y0 - y, x0 - x)) + (40, 0, -40)[k]) % 360)
        steps += [{'text': f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},'
                           f'z={z0:g},yawDegrees={turned},hostile=false}} assert(c==1)'}, {'key': 'Return'},
                  {'wait': 0.25}, {'text': 'actor immobile last on'}, {'key': 'Return'}, {'wait': 0.25}]
    steps += [{'key': '`'}, {'wait': 1.5}]
    for k in range(4):
        steps += [{'capture': f'look_{k + 1:02d}'}, {'wait': 0.7}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=steps), 'debug.menu_input_tour_path'
elif args.fall:
    hp = {int(q[0]): int(q[4]) for q in (l.split('\t') for l in (REPO / 'assets_dev/engine/data_tables/monster_data.txt').read_text(errors='replace').splitlines()) if q[0].isdigit() and q[4].isdigit()}
    steps = [{'wait': 1}, {'console': 'render hud off'}, {'wait': 1.0}]
    for monster, side in zip(ids[1:], sides):
        x, y = ahead(560, side); steps += [{'console': f'actor spawn {monster} 1 {x} {y} {z0:g} friendly'}, {'wait': 0.3}]
    for k in range(24):
        steps += [{'capture': f'walk_{k + 1:02d}'}, {'wait': 0.35}]
    x, y = ahead(330); steps += [{'console': f'actor spawn {ids[0]} 1 {x} {y} {z0:g} friendly'}, {'wait': 0.3}, {'console': 'actor immobile last on'}, {'wait': 0.4}, {'console': f'actor damage last {hp[ids[0]]}'}]
    for k in range(22):
        steps += [{'capture': f'fall_{k + 1:02d}'}, {'wait': 0.08}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=steps), 'debug.menu_input_tour_path'
elif args.fight:
    x, y = ahead(480 * args.size)
    steps = [{'wait': 1}, {'console': 'render hud off'}, {'wait': 1.0},
             {'console': f'actor spawn {ids[0]} 1 {x} {y} {z0:g} friendly'}, {'wait': 0.8},
             {'console': 'actor damage last 99999'}, {'wait': 0.1}]
    for k in range(12):
        steps += [{'capture': f'death_{k + 1:02d}'}, {'wait': 0.2}]
    for monster, side in zip(ids, sides):
        x, y = ahead(700, side * 1.3)
        steps += [{'console': f'actor spawn {monster} 1 {x} {y} {z0:g}'}, {'wait': 0.7}]
    for k in range(12):
        steps += [{'capture': f'approach_{k + 1:02d}'}, {'wait': 0.12}]
    steps += [{'wait': 1.0}]
    for k in range(30 if args.baa else 12):
        steps += [{'capture': f'fight_{k + 1:02d}'}, {'wait': 0.12 if args.baa else 0.22}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=steps), 'debug.menu_input_tour_path'
else:
    facing = round((degrees + 180) % 360)
    setup = ['render hud off']
    for monster, side, turn in zip(ids, sides, args.turn.split(',')):
        x, y = ahead(520 * args.size, side)
        setup += [f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z={z0},'
                  f'yawDegrees={(facing + int(turn)) % 360},hostile=false}} assert(c==1)', 'actor immobile last on']
    shots = []
    for name, back, pitch in ((('face', -520 * args.size + 125, -0.30), ('bust', -520 * args.size + 190, -0.30)) if args.face else (('close', -230, -0.02), ('near', 0, -0.08), ('mid', 1400, -0.04))):
        x, y = ahead(-back)
        shots.append(dict(name=name, commands=setup if not shots else [], position=[x, y, z0], yaw=yaw, pitch=pitch,
                          settle_seconds=3.0 if not shots else 1.5))
    tour_data, setting = dict(output_dir=str(out), settle_seconds=1.5, exit=True, shots=shots), \
        'debug.screenshot_tour_path'
tour = out / 'tour.yml'
tour.write_text(yaml.safe_dump(tour_data, sort_keys=False))

command = [str(REPO / 'tools/heavy.sh'), '6', str(REPO / 'tools/run_game.sh'), '--isolated',
           f'{args.project.resolve().name}-{args.run}', '--world', args.world, '--map', map_file, '--position',
           str(x0), str(y0), str(z0), '--yaw-radians', str(yaw), '--pitch-degrees', '-18' if args.fight or args.fall else '0', '--set', 'debug.immortal=true',
           '--set', f'{setting}={tour}', '--warmup', '2', '--seconds', '70', *(['--extra-mount', str(args.project.resolve()/'work/cand/cooked')] if args.cand else ['--extra-mount', str(args.project.resolve()/'work/before_install/assets_dev')] if args.before else []), '--set', 'video.vsync=true']
if args.baa:
    command += ['--ruleset', 'mmerge:rise_of_baa']
if args.lod:
    command += ['--set', f'debug.model_lod={args.lod}']
record = out / 'render.log'
with record.open('w') as stream:
    result = subprocess.run(command, check=False, cwd=REPO, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'},
                            stdout=stream, stderr=stream)
match = re.search(r'^Isolated run: (.+)$', record.read_text(), re.M)
if match and (Path(match[1]) / 'game.log').exists():
    shutil.copy2(Path(match[1]) / 'game.log', out / 'game.log')
    for line in (out / 'game.log').read_text(errors='replace').splitlines():
        if re.search(r'Screenshot tour console|model.*(refus|fail|error)|\berror\b', line, re.I):
            print(line[:220])
pictures = sorted(out.glob('*.png'))
print(f'exit {result.returncode}, {len(pictures)} pictures in {out}')
assert result.returncode==0 and pictures
