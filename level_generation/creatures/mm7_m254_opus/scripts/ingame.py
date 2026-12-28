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
    'mm8': ('out02.odm', 0.0, -4800.0, 81.0, 180.0),       # Ravenshore, the beach
    'dark': ('7d29.blv', -5169.0, -2600.0, 0.0, 90.0),     # Castle Harmondale, the entry hall, # (--world mm6 --spot dark)
}

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument('project', type=Path)
parser.add_argument('run')
parser.add_argument('--world', choices=SPOTS, required=True)
parser.add_argument('--ids', required=True, help='one to three monster ids, comma separated')
parser.add_argument('--lod', choices=['0', '1', '2', '3'])
parser.add_argument('--size', type=float, default=1.0)
parser.add_argument('--fight', action='store_true')
parser.add_argument('--look', action='store_true'); parser.add_argument('--cand', action='store_true'); parser.add_argument('--dead', action='store_true'); parser.add_argument('--corpse', action='store_true', help='the Dead pose of all three from both sides'); parser.add_argument('--old', action='store_true', help='the model before the install, from work/before_install')
parser.add_argument('--spot', choices=['dark']); parser.add_argument('--time', help='clock, HH:MM'); parser.add_argument('--view', type=float, help='view direction in degrees instead of the spot\'s')
parser.add_argument('--sprites', action='store_true', help='the original bitmaps instead of the models'); parser.add_argument('--clip', help='play this clip on all three (they flee instead of fighting): turned 0, 60 and 90 degrees')
parser.add_argument('--metres', help='all three from these distances, comma separated (152 units = 1 m)'); parser.add_argument('--beside', type=float, default=0, help='the whole line and the camera shifted sideways'); parser.add_argument('--place', type=float, default=520, help='how far ahead of the spot they stand')
parser.add_argument('--clean', action='store_true', help='no enemy bars'); parser.add_argument('--face', type=float, help='camera this far in front of each head (90)')
parser.add_argument('--turn', default='0,0,0', help='degrees each body is turned from facing the camera: 180 = back')
parser.add_argument('--gait', choices=['walk', 'chase'], help='one body from far, 36 pictures close together: chase = hostile, comes at the party; walk = three friendly ones wander'); parser.add_argument('--ruleset'); parser.add_argument('--slow', type=float, default=.2, help='game speed of the --gait film: a picture costs half a second'); parser.add_argument('--from', dest='far', type=float, default=1500)
parser.add_argument('--melee', type=float, help='one hostile body from this far, 48 pictures of its blows, level view from the eyes of the party')
parser.add_argument('--blow', type=float, help='one body from this far (152 units = 1 m), turned by --turn, plays Attack in slow motion: 40 pictures')
parser.add_argument('--start', type=float, default=0, help='the party stands this far ahead of the spot')
args = parser.parse_args()

map_file, x0, y0, z0, degrees = SPOTS[args.spot or args.world]
degrees = args.view if args.view is not None else degrees; yaw = math.radians(degrees); x0 += math.cos(yaw) * args.start; y0 += math.sin(yaw) * args.start
ids = [int(i) for i in args.ids.split(',')]
if not 1 <= len(ids) <= 3:
    parser.error('--ids takes one to three ids')
out = (args.project / 'review/ingame' / args.run).resolve()
out.mkdir(parents=True, exist_ok=True)


def ahead(distance, side=0.0):
    return (round(x0 + math.cos(yaw) * distance - math.sin(yaw) * side),
            round(y0 + math.sin(yaw) * distance + math.cos(yaw) * side))


def direct(steps):
    """Console lines as `console` steps: typed ones got lost when the busy GPU left 2 frames a second."""
    out, k = [], 0
    while k < len(steps):
        s = steps[k]
        if s.get('key') == '`': k += 1; continue
        if 'text' in s:
            out.append({'console': s['text']}); k += 1
            while k < len(steps) and ('wait' in steps[k] or steps[k].get('key') == 'Return'):
                if 'key' in steps[k]: k += 1; break
                k += 1
            continue
        out.append(s); k += 1
    if args.dead:      # all lines in one step, so that every body falls in the same frame
        lines = [s['console'] for s in out if 'console' in s]; first = next(i for i, s in enumerate(out) if 'console' in s)
        last = max(i for i, s in enumerate(out) if 'console' in s)
        out = out[:first] + [{'console': '\n'.join(lines)}] + out[last + 1:]
    return out


SLOW = .3      # pause after a console line; at 2 frames a second (busy GPU) shorter ones lose it
sides = [(k - (len(ids) - 1) / 2) * 170 * args.size for k in range(len(ids))]
if args.look:
    steps = [{'wait': 5}, {'key': '`'}, {'wait': 1.5}, {'text': 'render hud off'}, {'key': 'Return'}, {'wait': 0.2}]
    for k, monster in enumerate(ids):
        x, y = ahead(230 * args.size, (k - (len(ids) - 1) / 2) * 105 * args.size)
        turned = round((math.degrees(math.atan2(y0 - y, x0 - x)) + (40, 0, -40)[k]) % 360)
        steps += [{'text': f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},'
                           f'z={z0:g},yawDegrees={turned},hostile=false}} assert(c==1)'}, {'key': 'Return'},
                  {'wait': 0.25}, {'text': 'actor immobile last on'}, {'key': 'Return'}, {'wait': 0.25}]
    steps += [{'key': '`'}, {'wait': 1.5}]
    for k in range(4):
        steps += [{'capture': f'look_{k + 1:02d}'}, {'wait': 0.7}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=direct(steps)), 'debug.menu_input_tour_path'
elif args.dead:
    steps = [{'wait': 5}, {'key': '`'}, {'wait': 1.5}, {'text': 'render hud off'}, {'wait': SLOW / 3}, {'key': 'Return'}, {'wait': SLOW}]
    for monster, side in zip(ids, sides):
        x, y = ahead(600 * args.size, side * 1.25)
        steps += [{'text': f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},'
                           f'z={z0:g},yawDegrees={round((degrees + 270 + int(args.turn.split(',')[0])) % 360)},hostile=false}} assert(c==1)'}, {'wait': SLOW / 3}, {'key': 'Return'},
                  {'wait': SLOW}, {'text': 'actor damage last 99999'}, {'wait': SLOW / 3}, {'key': 'Return'}, {'wait': SLOW}]
    steps += [{'key': '`'}, {'wait': 0.5}]
    for k in range(10):
        steps += [{'capture': f'dead_{k + 1:02d}'}, {'wait': 0.15}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=direct(steps)), 'debug.menu_input_tour_path'
elif args.clip:
    steps = [{'wait': 5}, {'key': '`'}, {'wait': 1.5}, {'text': 'render hud off'}, {'key': 'Return'}, {'wait': 0.2}]
    for k, monster in enumerate(ids):
        x, y = ahead(400 * args.size, (k - (len(ids) - 1) / 2) * 205 * args.size)
        steps += [{'text': f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z={z0:g},yawDegrees={round((degrees + 180 + (0, 60, 90)[k]) % 360)},hostile=false}} assert(c==1)\nactor immobile last on'}, {'key': 'Return'}, {'wait': 0.25}]
    steps += [{'text': f'lua for i=50,300 do pcall(evt.PlayActorClip,i,[[{args.clip}]],true) end'}, {'key': 'Return'}, {'wait': 0.1}]
    for k in range(20):
        steps += [{'capture': f'clip_{k + 1:02d}'}, {'wait': 0.05}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=direct(steps)), 'debug.menu_input_tour_path'
elif args.gait:
    steps = [{'wait': 5}, {'console': 'render hud off'}, {'wait': .5}]
    for k, monster in enumerate(ids[:1] if args.gait == 'chase' else ids):
        x, y = ahead(args.far, 0 if args.gait == 'chase' else (k - 1) * 260)
        steps += [{'console': f'actor spawn {monster} 1 {x} {y} {z0:g}' + (' friendly' if args.gait == 'walk' else '')}, {'wait': .3}]
    for k in range(40 if args.gait == 'chase' else 170):
        steps += [{'capture': f'{args.gait}_{k + 1:02d}'}, {'wait': .04}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=steps), 'debug.menu_input_tour_path'
elif args.melee:
    x, y = ahead(args.melee, args.beside); steps = [{'wait': 5}, {'console': 'render hud off'}, {'wait': .5}, {'console': f'actor spawn {ids[0]} 1 {x} {y} {z0:g}'}, {'wait': .6}]
    for k in range(48): steps += [{'capture': f'melee_{k + 1:02d}'}, {'wait': .05}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=steps), 'debug.menu_input_tour_path'
elif args.blow:
    x, y = ahead(args.blow, args.beside); steps = [{'wait': 5}, {'console': 'render hud off'}, {'wait': .5}, {'console': f'lua local c=evt.SummonMonstersById{{monster={ids[0]},count=1,radius=0,x={x},y={y},z={z0:g},yawDegrees={round((degrees + 180 + int(args.turn.split(",")[0])) % 360)},hostile=false}} assert(c==1)\nactor immobile last on'}, {'wait': 25.}, {'console': 'lua for i=50,300 do pcall(evt.PlayActorClip,i,[[Attack]],true) end'}, {'wait': 7.}]
    for k in range(40): steps += [{'capture': f'blow_{k + 1:02d}'}, {'wait': .03}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=steps), 'debug.menu_input_tour_path'
elif args.fight:
    x, y = ahead(480 * args.size)
    steps = [{'wait': 5}, {'key': '`'}, {'wait': 1.5}, {'text': 'render hud off'}, {'wait': SLOW / 3}, {'key': 'Return'}, {'wait': SLOW},
             {'text': f'actor spawn {ids[0]} 1 {x} {y} {z0:g} friendly'}, {'wait': SLOW / 3}, {'key': 'Return'}, {'wait': 0.8},
             {'text': 'actor damage last 99999'}, {'wait': SLOW / 3}, {'key': 'Return'}, {'wait': 0.1}, {'key': '`'}, {'wait': 0.1}]
    for k in range(12):
        steps += [{'capture': f'death_{k + 1:02d}'}, {'wait': 0.2}]
    steps += [{'key': '`'}, {'wait': 1.5}]
    for monster, side in zip(ids, sides):
        x, y = ahead(700, side * 1.3)
        steps += [{'text': f'actor spawn {monster} 1 {x} {y} {z0:g}'}, {'wait': SLOW / 3}, {'key': 'Return'}, {'wait': SLOW}]
    steps += [{'key': '`'}, {'wait': 0.1}]
    for k in range(12):
        steps += [{'capture': f'approach_{k + 1:02d}'}, {'wait': 0.12}]
    steps += [{'wait': 1.0}]
    for k in range(30):
        steps += [{'capture': f'fight_{k + 1:02d}'}, {'wait': 0.12}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=direct(steps)), 'debug.menu_input_tour_path'
else:
    facing = round((degrees + 180) % 360)
    setup = ['render hud off'] + ([f'time set {args.time}'] if args.time else []) + (['render original_sprites x1'] if args.sprites else [])
    for monster, side, turn in zip(ids, sides, args.turn.split(',')):
        x, y = ahead(args.place * args.size, side + args.beside)
        setup += [f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z={z0},'
                  f'yawDegrees={(facing + int(turn)) % 360},hostile=false}} assert(c==1)', 'actor immobile last on']
    shots = []
    for name, back, pitch in (('close', -250, -0.02), ('near', -60, -0.05), ('mid', 700, -0.04)) if not args.spot else (('close', -250, -0.02), ('near', -60, -0.05)):
        x, y = ahead(-back)
        shots.append(dict(name=name, commands=setup if not shots else [], position=[x, y, z0], yaw=yaw, pitch=pitch,
                          settle_seconds=3.0 if not shots else 1.5))
    if args.metres:
        shots = []
        for m in args.metres.split(','):
            x, y = ahead(args.place - float(m) * 152, args.beside); shots.append(dict(name=f'{int(m):02d}m', commands=setup if not shots else [], position=[x, y, z0], yaw=yaw, pitch=-.02, settle_seconds=3.0 if not shots else 1.5))
    if args.corpse:
        shots = []; cmd = setup + ['lua for i=50,300 do pcall(evt.PlayActorClip,i,[[Dead]],true) end']
        for name, back in (('front', 1), ('behind', -1), ('front_close', .62), ('behind_close', -.62)):
            x, y = ahead(520 * args.size - 330 * back); shots.append(dict(name=name, commands=cmd if not shots else [], position=[x, y, z0], yaw=yaw if back > 0 else yaw + math.pi, pitch=-0.42 if abs(back) == 1 else -0.62, settle_seconds=3.0 if not shots else 1.5))
    if args.face:
        shots = []
        for k, side in enumerate(sides):
            x, y = ahead(520 * args.size - args.face, side)
            shots.append(dict(name=f'face_{k + 1}', commands=setup if not shots else [], position=[x, y, z0 + 72], yaw=yaw, pitch=0.0, settle_seconds=3.0 if not shots else 1.5))
    tour_data, setting = dict(output_dir=str(out), settle_seconds=1.5, exit=True, shots=shots), \
        'debug.screenshot_tour_path'
tour = out / 'tour.yml'
tour.write_text(yaml.safe_dump(tour_data, sort_keys=False))

PRIV = args.project.resolve() / 'work/private_game'      # private copy of program, data and settings: while a release is prepared nothing is read from the shared tree
command = ['python3', '-B', str(PRIV / 'run_game.py'), '--binary', str(PRIV / 'openyamm'), '--assets', str(PRIV / 'assets'), '--settings', str(PRIV / 'settings.ini'),
           f'{args.project.resolve().name}-{args.run}', '--world', args.world, '--map', map_file, '--position',
           str(x0), str(y0), str(z0), '--yaw-radians', str(yaw), '--pitch-degrees', '-3' if args.melee else '-5' if args.blow else '-14' if args.clip else '-18' if args.fight else '-24' if args.dead else '-10' if args.gait else '0', '--set', 'debug.immortal=true',
           '--set', f'{setting}={tour}', '--warmup', '2', '--seconds', '150' if args.gait or args.blow else '70', *(['--set', f'debug.time_scale={args.slow}'] if args.gait or args.blow else []), *(['--extra-mount', str(args.project.resolve()/'work/cand/cooked')] if args.cand else ['--extra-mount', str(args.project.resolve()/'work/before_install/assets_dev')] if args.old else []), '--set', 'video.vsync=true', *(['--set', 'gameplay.enemy_health_bars=off'] if args.clean else [])]
if args.ruleset:
    command += ['--ruleset', args.ruleset]
if args.lod:
    command += ['--set', f'debug.model_lod={args.lod}']
record = out / 'render.log'
with record.open('w') as stream:
    result = subprocess.run(command, check=False, cwd=PRIV, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy', 'TMPDIR': str(args.project.resolve() / 'work/tmp')},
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
