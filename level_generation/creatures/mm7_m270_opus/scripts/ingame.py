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
    'dark': ('6t5.blv', 0.0, -2135.0, 125.0, 90.0),        # an MM6 tomb, just inside (--world mm6 --spot dark)
}

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument('project', type=Path)
parser.add_argument('run')
parser.add_argument('--world', choices=SPOTS, required=True)
parser.add_argument('--ids', required=True, help='one to three monster ids, comma separated')
parser.add_argument('--lod', choices=['0', '1', '2', '3'])
parser.add_argument('--size', type=float, default=1.0)
parser.add_argument('--fight', action='store_true'); parser.add_argument('--cast', type=float, help='the first one stands this far away and casts at the party, slowed down (--slow)'); parser.add_argument('--side', type=float, default=0., help='--cast: this far to the side')
parser.add_argument('--look', action='store_true'); parser.add_argument('--eyes', type=float, help='the Fidget from this far in front of the face'); parser.add_argument('--cand', action='store_true'); parser.add_argument('--dead', action='store_true'); parser.add_argument('--corpse', action='store_true', help='the Dead pose of all three from both sides'); parser.add_argument('--old', action='store_true', help='the model before the install, from work/before_install')
parser.add_argument('--spot', choices=['dark']); parser.add_argument('--steps', action='store_true', help='10 and 20 m, two pictures each, a 10 cm step apart: flicker of fine patterns')
parser.add_argument('--clip', help='play this clip on all three (they flee instead of fighting): turned 0, 60 and 90 degrees')
parser.add_argument('--face', type=float, help='camera this far in front of each head (90)')
parser.add_argument('--turn', default='0,0,0', help='degrees each body is turned from facing the camera: 180 = back')
parser.add_argument('--gait', choices=['walk', 'chase'], help='one body from far, 36 pictures close together: chase = hostile, comes at the party; walk = three friendly ones wander'); parser.add_argument('--ruleset'); parser.add_argument('--slow', type=float, default=.2, help='game speed of the --gait film: a picture costs half a second'); parser.add_argument('--from', dest='far', type=float, default=1500)
parser.add_argument('--colour', action='store_true', help='each body whole from 2 m, all three from 5 and 10 m (117 units a metre)'); parser.add_argument('--mount', type=Path, help='another folder in place of work/cand/cooked')
parser.add_argument('--dist', help='comma list: shots from these distances, bodies side by side (far levels)'); parser.add_argument('--shadows', action='store_true', help='shadows on, best quality')
args = parser.parse_args()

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
        x, y = ahead((args.eyes or 230) * args.size, (k - (len(ids) - 1) / 2) * 105 * args.size)
        turned = round((math.degrees(math.atan2(y0 - y, x0 - x)) + (40, 0, -40)[k]) % 360)
        steps += [{'text': f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},'
                           f'z={z0:g},yawDegrees={turned},hostile=false}} assert(c==1)'}, {'key': 'Return'},
                  {'wait': 0.25}, {'text': 'actor immobile last on'}, {'key': 'Return'}, {'wait': 0.25}]
    steps += [{'key': '`'}, {'wait': 1.5}]
    if args.clip: steps += [{'console': f'lua for i=50,300 do pcall(evt.PlayActorClip,i,[[{args.clip}]],true) end'}, {'wait': .1}]
    for k in range(24 if args.clip else 4):
        steps += [{'capture': f'look_{k + 1:02d}'}, {'wait': 0.08 if args.clip else 0.7}]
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
elif args.cast:
    x, y = ahead(args.cast, args.side)
    steps = [{'wait': 1.5}, {'console': f'render hud off\nactor spawn {ids[0]} 1 {x} {y} {z0:g}\nactor immobile last on'}, {'wait': .1}]
    for k in range(90):
        steps += [{'capture': f'cast_{k + 1:02d}'}, {'wait': .04}]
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
    for name, back, pitch in ((('10m', 649, -.06), ('10m_step', 661, -.06), ('20m', 1818, -.04), ('20m_step', 1830, -.04)) if args.steps else (('close', -230, -0.02), ('near', 0, -0.08), ('mid', 1400, -0.04))):
        x, y = ahead(-back)
        shots.append(dict(name=name, commands=setup if not shots else [], position=[x, y, z0], yaw=yaw, pitch=pitch,
                          settle_seconds=3.0 if not shots else 1.5))
    if args.corpse:
        shots = []; cmd = setup + ['lua for i=50,300 do pcall(evt.PlayActorClip,i,[[Dead]],true) end']
        for name, back in (('front', 1), ('behind', -1), ('front_close', .62), ('behind_close', -.62)):
            x, y = ahead(520 * args.size - 330 * back); shots.append(dict(name=name, commands=cmd if not shots else [], position=[x, y, z0], yaw=yaw if back > 0 else yaw + math.pi, pitch=-0.42 if abs(back) == 1 else -0.62, settle_seconds=3.0 if not shots else 1.5))
    if args.face:
        shots = []
        for k, side in enumerate(sides):
            x, y = ahead(520 * args.size - args.face, side)
            shots.append(dict(name=f'face_{k + 1}', commands=setup if not shots else [], position=[x, y, z0], yaw=yaw, pitch=0.0, settle_seconds=3.0 if not shots else 1.5))
    if args.dist:
        shots = []
        for d in args.dist.split(','): x, y = ahead(520 * args.size - float(d)); shots.append(dict(name=f'd{int(d):05d}', commands=setup if not shots else [], position=[x, y, z0], yaw=yaw, pitch=-0.02, settle_seconds=3.0 if not shots else 1.5))
    if args.colour:
        shots = []
        for k, side in enumerate(sides):
            x, y = ahead(520 * args.size - 234, side); shots.append(dict(name=f'2m_{"abc"[k]}', commands=setup if not shots else [], position=[x, y, z0], yaw=yaw, pitch=-.30, settle_seconds=3.0 if not shots else 1.5))
        for name, d, pitch in (('5m', 585, -.10), ('10m', 1170, -.05)):
            x, y = ahead(520 * args.size - d); shots.append(dict(name=name, commands=[], position=[x, y, z0], yaw=yaw, pitch=pitch, settle_seconds=1.5))
    if args.eyes:          # the Fidget from the front, the clip started anew for every picture: eyes before, flaring, at the height, going out, after
        shots = []
        for name, back, wait in [(f'face_{int(w * 100):03d}', args.eyes, w) for w in (.3, .7, 1.0, 1.4, 1.8, 2.3)] + [('near_120', 330, 1.2), ('far_120', 900, 1.2)]:
            x, y = ahead(520 * args.size - back, sides[0]); shots.append(dict(name=name, commands=(setup if not shots else []) + ['lua for i=50,300 do pcall(evt.PlayActorClip,i,[[Fidget]],false) end'], position=[x, y, z0], yaw=yaw, pitch=0.0, settle_seconds=wait))
        shots.insert(0, dict(shots[0], name='first', commands=setup, settle_seconds=3.0)); shots[1]['commands'] = shots[2]['commands']
    tour_data, setting = dict(output_dir=str(out), settle_seconds=1.5, exit=True, shots=shots), \
        'debug.screenshot_tour_path'
tour = out / 'tour.yml'
tour.write_text(yaml.safe_dump(tour_data, sort_keys=False))

PRIV = args.project.resolve() / 'work/private_game'      # private hard-linked copy (private_game.sh)
command = [str(REPO / 'level_generation/creatures/opus_wave/wave_heavy.sh'), 'g', '6', 'python3', '-B', str(PRIV / 'run_game.py'), '--binary', str(PRIV / 'openyamm'), '--assets', str(PRIV / 'assets'), '--settings', str(PRIV / 'settings.ini'),
           f'{args.project.resolve().name}-{args.run}', '--world', args.world, '--map', map_file, '--position',
           str(x0), str(y0), str(z0), '--yaw-radians', str(yaw), '--pitch-degrees', '-18' if args.fight else '-24' if args.dead else '-10' if args.gait else '0', '--set', 'debug.immortal=true', '--set', 'video.vsync=true',
           '--set', f'{setting}={tour}', '--warmup', '2', '--seconds', '150' if args.gait or args.cast else '70', *(['--set', f'debug.time_scale={args.slow}'] if args.gait or args.cast else []), *(['--extra-mount', str((args.mount or args.project/'work/cand/cooked').resolve())] if args.cand or args.mount else ['--extra-mount', str(args.project.resolve()/'work/before_install/assets_dev')] if args.old else []), '--set', 'video.vsync=true']
if args.ruleset:
    command += ['--ruleset', args.ruleset]
if args.lod:
    command += ['--set', f'debug.model_lod={args.lod}']
if args.shadows:
    command += ['--set', 'video.shadows=true', '--set', 'video.model_shadow_quality=3']
record = out / 'render.log'
with record.open('w') as stream:
    result = subprocess.run(command, check=False, cwd=PRIV, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy', 'LOCAL': '1', 'TMPDIR': str(args.project.resolve() / 'work/tmp')},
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
