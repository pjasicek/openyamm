#!/usr/bin/env python3
"""In-game check of the candidate (--cand, mounted from work/cand/cooked; nothing is installed) or of an installed MM6-MM8 actor, for the lead of an Astra model (ORCHESTRATOR.md).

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
    'dark': ('6t5.blv', 0.0, -2135.0, 125.0, 90.0),        # an MM6 tomb, just inside (--world mm6 --spot dark)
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
parser.add_argument('--spot', choices=['dark'])
parser.add_argument('--clip', help='play this clip on all three (they flee instead of fighting): turned 0, 60 and 90 degrees')
parser.add_argument('--face', type=float, help='camera this far in front of each head (90)')
parser.add_argument('--turn', default='0,0,0', help='degrees each body is turned from facing the camera: 180 = back')
parser.add_argument('--gait', choices=['walk', 'chase'], help='one body from far, 36 pictures close together: chase = hostile, comes at the party; walk = three friendly ones wander'); parser.add_argument('--ruleset'); parser.add_argument('--slow', type=float, default=.2, help='game speed of the --gait film: a picture costs half a second'); parser.add_argument('--from', dest='far', type=float, default=1500)
parser.add_argument('--eye', type=float, help='slow film of one hostile body this far in front of the party (240): its attack from the player\'s eye'); parser.add_argument('--hits', type=int, default=0, help='with --eye: every n-th picture it takes a real hit of 1 point, so that attacks are cut short')
parser.add_argument('--cut', type=float, help='slow film: Attack from the side, cut by Hit after this many pictures')
parser.add_argument('--first', type=int, default=71, help='map index of the first body the run places: "Actor N immobile on" in game.log says which (Emerald Island 71, with --clip 96)')
parser.add_argument('--kill', type=int, help='with --eye: it dies at this picture'); parser.add_argument('--pitch', help='view angle in degrees, down is negative')
args = parser.parse_args()
if args.clip and args.first == 71: args.first = 96

map_file, x0, y0, z0, degrees = SPOTS[args.spot or args.world]
yaw = math.radians(degrees)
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
        x, y = ahead(330 * args.size, (k - (len(ids) - 1) / 2) * 175 * args.size)
        steps += [{'text': f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z={z0:g},yawDegrees={round((degrees + 180 + (0, 60, 90)[k]) % 360)},hostile=false}} assert(c==1)'}, {'key': 'Return'}, {'wait': 0.25}, {'text': 'actor immobile last on'}, {'key': 'Return'}, {'wait': 0.25}]
    steps += [{'text': f'lua for i={args.first},{args.first + 2} do evt.PlayActorClip(i,[[{args.clip}]],true) end'}, {'key': 'Return'}, {'wait': 0.1}]
    for k in range(20):
        steps += [{'capture': f'clip_{k + 1:02d}'}, {'wait': 0.05}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=direct(steps)), 'debug.menu_input_tour_path'
elif args.eye or args.cut:
    x, y = ahead(args.eye or 300); steps = [{'wait': 5}, {'console': 'render hud off'}, {'wait': .3}]
    if args.eye: steps += [{'console': f'lua local c=evt.SummonMonstersById{{monster={ids[0]},count=1,radius=0,x={x},y={y},z={z0:g},yawDegrees={round((degrees + 180) % 360)},hostile=true}} assert(c==1)'}, {'wait': .2}]
    else: steps += [{'console': f'lua local c=evt.SummonMonstersById{{monster={ids[0]},count=1,radius=0,x={x},y={y},z={z0:g},yawDegrees={round((degrees + 180 + int(args.turn.split(",")[0])) % 360)},hostile=false}} assert(c==1)'}, {'wait': .25}, {'console': 'actor immobile last on'}, {'wait': .25}, {'console': f'lua evt.PlayActorClip({args.first},[[Attack]],false,true)'}]
    for k in range(120 if args.eye else 90):
        if args.eye and args.hits and k % args.hits == args.hits - 1: steps += [{'console': f'actor damage {args.first} 1'}]
        if args.eye and args.kill == k: steps += [{'console': f'actor damage {args.first} 99999'}]
        if args.cut and k == int(args.cut): steps += [{'console': f'lua evt.PlayActorClip({args.first},[[Hit]],false,true)'}]
        steps += [{'capture': f'film_{k + 1:03d}'}, {'wait': .02}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=steps), 'debug.menu_input_tour_path'
elif args.gait:
    steps = [{'wait': 5}, {'console': 'render hud off'}, {'wait': .5}]
    for k, monster in enumerate(ids[:1] if args.gait == 'chase' else ids):
        x, y = ahead(args.far, 0 if args.gait == 'chase' else (k - 1) * 260)
        steps += [{'console': f'actor spawn {monster} 1 {x} {y} {z0:g}' + (' friendly' if args.gait == 'walk' else '')}, {'wait': .3}]
    for k in range(40 if args.gait == 'chase' else 170):
        steps += [{'capture': f'{args.gait}_{k + 1:02d}'}, {'wait': .04}]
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
    setup = ['render hud off']
    for monster, side, turn in zip(ids, sides, args.turn.split(',')):
        x, y = ahead(520 * args.size, side)
        setup += [f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z={z0},'
                  f'yawDegrees={(facing + int(turn)) % 360},hostile=false}} assert(c==1)', 'actor immobile last on']
    shots = []
    for name, back, pitch in (('close', -230, -0.02), ('near', 0, -0.08), ('mid', 1400, -0.04)):
        x, y = ahead(-back)
        shots.append(dict(name=name, commands=setup if not shots else [], position=[x, y, z0], yaw=yaw, pitch=pitch,
                          settle_seconds=3.0 if not shots else 1.5))
    if args.corpse:
        shots = []; cmd = setup + [f'lua for i={args.first},{args.first + 2} do evt.PlayActorClip(i,[[Dead]],true) end']
        for name, back in (('front', 1), ('behind', -1), ('front_close', .62), ('behind_close', -.62)):
            x, y = ahead(520 * args.size - 330 * back); shots.append(dict(name=name, commands=cmd if not shots else [], position=[x, y, z0], yaw=yaw if back > 0 else yaw + math.pi, pitch=-0.42 if abs(back) == 1 else -0.62, settle_seconds=3.0 if not shots else 1.5))
    if args.face:
        shots = []
        for k, side in enumerate(sides):
            x, y = ahead(520 * args.size - args.face, side)
            shots.append(dict(name=f'face_{k + 1}', commands=setup if not shots else [], position=[x, y, z0], yaw=yaw, pitch=0.0, settle_seconds=3.0 if not shots else 1.5))
    tour_data, setting = dict(output_dir=str(out), settle_seconds=1.5, exit=True, shots=shots), \
        'debug.screenshot_tour_path'
tour = out / 'tour.yml'
tour.write_text(yaml.safe_dump(tour_data, sort_keys=False))

command = [str(REPO / 'tools/heavy.sh'), '6', str(REPO / 'tools/run_game.sh'), '--isolated',
           f'{args.project.resolve().name}-{args.run}', '--world', args.world, '--map', map_file, '--position',
           str(x0), str(y0), str(z0), '--yaw-radians', str(yaw), '--pitch-degrees', args.pitch if args.pitch else '-18' if args.fight else '-24' if args.dead else '-10' if args.gait else '0', '--set', 'debug.immortal=true',
           '--set', f'{setting}={tour}', '--warmup', '2', '--seconds', '200' if args.gait or args.eye or args.cut else '70', *(['--set', f'debug.time_scale={args.slow}'] if args.gait or args.eye or args.cut else []), *(['--extra-mount', str(args.project.resolve()/'work/cand/cooked')] if args.cand else ['--extra-mount', str(args.project.resolve()/'work/before_install/assets_dev')] if args.old else []), '--set', 'video.vsync=true']
if args.ruleset:
    command += ['--ruleset', args.ruleset]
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
