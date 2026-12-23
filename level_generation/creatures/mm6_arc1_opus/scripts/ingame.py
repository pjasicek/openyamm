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
    'shore': ('oute3.odm', -3718.0, 3246.0, 1.0, 184.0),   # the same place, turned to the water: free sight far out
    'mm7': ('7out01.odm', 12552.0, 900.0, 193.0, 90.0),    # Emerald Island, the landing
    'grass': ('7out01.odm', 11300.0, 3300.0, 0.0, 270.0),  # Emerald Island, the meadow west of the road
    'dark': ('6t5.blv', 0.0, -2135.0, 125.0, 90.0),        # an MM6 tomb, just inside
    'mm8': ('out02.odm', 0.0, -4800.0, 81.0, 180.0),       # Ravenshore, the beach
    'xeen': ('xeen_dd09.blv', -6884.0, -1344.0, -501.0, 180.0),   # in front of Nathan, who stands there by himself (--placed)
}

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument('project', type=Path)
parser.add_argument('run')
parser.add_argument('--world', choices=SPOTS, required=True)
parser.add_argument('--ids', required=True, help='one to three monster ids, comma separated')
parser.add_argument('--lod', choices=['0', '1', '2', '3'])
parser.add_argument('--size', type=float, default=1.0)
parser.add_argument('--fight', action='store_true')
parser.add_argument('--spot', choices=['grass', 'dark', 'shore']); parser.add_argument('--strike', type=float, help='the first monster hostile and immobile at this distance: the shot'); parser.add_argument('--dead', action='store_true', help='all fallen'); parser.add_argument('--turn', type=float, default=0, help='bodies of the default shots turned by this many degrees'); parser.add_argument('--look', action='store_true'); parser.add_argument('--cand', action='store_true'); parser.add_argument('--near', action='store_true', help='HUD off: head and hands of each monster close up, all of them, and a shot from where LOD2 starts'); parser.add_argument('--placed', action='store_true', help='summon nobody, shoot who stands there'); parser.add_argument('--clip', help='play this clip on all three (they flee instead of fighting): turned 0, 60 and 90 degrees')
parser.add_argument('--dist', type=float, help='with --clip: distance to the party, 260 for one figure'); parser.add_argument('--side', type=float, default=0, help='with --clip: turn all by this many degrees more')
parser.add_argument('--gap', type=float, default=.12, help='with --strike: seconds between pictures'); parser.add_argument('--count', type=int, default=36)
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


sides = [(k - (len(ids) - 1) / 2) * 170 * args.size for k in range(len(ids))]
if args.look:
    steps = [{'wait': 1}, {'key': '`'}, {'wait': 0.25}]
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
elif args.strike:
    x, y = ahead(args.strike)
    steps = [{'wait': 1}, {'console': 'render hud off'}, {'wait': 0.2}, {'console': f'lua local c=evt.SummonMonstersById{{monster={ids[0]},count=1,radius=0,x={x},y={y},z={z0:g},yawDegrees={round((degrees + 180) % 360)},hostile=true}} assert(c==1)'},
             {'console': 'actor immobile last on'}, {'wait': 0.2}]
    for k in range(args.count):
        steps += [{'capture': f'strike_{k + 1:02d}'}, {'wait': args.gap}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=steps), 'debug.menu_input_tour_path'
elif args.dead:
    steps = [{'wait': 1}, {'console': 'render hud off'}, {'wait': 0.2}]
    for monster, side in zip(ids, sides):
        x, y = ahead(600 * args.size, side * 1.25)
        turned = round((degrees + 180) % 360)
        steps += [{'console': f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},'
                           f'z={z0:g},yawDegrees={turned},hostile=false}} assert(c==1)'},
                  {'wait': 0.05}, {'console': 'actor damage last 99999'}, {'wait': 0.05}]
    steps += [{'wait': 0.5}]
    for k in range(10):
        steps += [{'capture': f'dead_{k + 1:02d}'}, {'wait': 0.15}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=steps), 'debug.menu_input_tour_path'
elif args.clip:
    steps = [{'wait': 1}, {'key': '`'}, {'wait': 0.25}]
    for k, monster in enumerate(ids):
        x, y = ahead((args.dist or (330 if len(ids) > 1 else 260)) * args.size, (k - (len(ids) - 1) / 2) * 165 * args.size)
        steps += [{'text': f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z={z0:g},yawDegrees={round((degrees + 180 + args.side + (0, 60, 90)[k]) % 360)},hostile=false}} assert(c==1)'}, {'key': 'Return'}, {'wait': 0.25}, {'text': 'actor immobile last on'}, {'key': 'Return'}, {'wait': 0.25}]
    face = ''      # --side: FaceActorTo holds the facing, or the game turns her to the party
    if args.side:
        x, y = ahead((args.dist or (330 if len(ids) > 1 else 260)) * args.size); t = math.radians(degrees + 180 + args.side); face = f' evt.FaceActorTo(i,{round(x + 4000 * math.cos(t))},{round(y + 4000 * math.sin(t))},0)'
    steps += [{'text': f'lua for i=255,{254 + len(ids)} do evt.PlayActorClip(i,[[{args.clip}]],true){face} end'}, {'key': 'Return'}, {'wait': 0.1}, {'text': 'render hud off'}, {'key': 'Return'}, {'wait': 0.25}, {'key': '`'}]
    for k in range(20 if len(ids) > 1 else 40):
        steps += [{'capture': f'clip_{k + 1:02d}'}, {'wait': 0.05}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=steps), 'debug.menu_input_tour_path'
elif args.fight:
    x, y = ahead(480 * args.size)
    steps = [{'wait': 1}, {'key': '`'}, {'wait': 0.25}, {'text': 'render hud off'}, {'key': 'Return'}, {'wait': 0.25},
             {'text': f'actor spawn {ids[0]} 1 {x} {y} {z0:g} friendly'}, {'key': 'Return'}, {'wait': 0.8},
             {'text': 'actor damage last 99999'}, {'key': 'Return'}, {'wait': 0.1}, {'key': '`'}, {'wait': 0.1}]
    for k in range(12):
        steps += [{'capture': f'death_{k + 1:02d}'}, {'wait': 0.2}]
    steps += [{'key': '`'}, {'wait': 0.25}]
    for monster, side in zip(ids, sides):
        x, y = ahead(700, side * 1.3)
        steps += [{'text': f'actor spawn {monster} 1 {x} {y} {z0:g}'}, {'key': 'Return'}, {'wait': 0.25}]
    steps += [{'key': '`'}, {'wait': 0.1}]
    for k in range(12):
        steps += [{'capture': f'approach_{k + 1:02d}'}, {'wait': 0.12}]
    steps += [{'wait': 1.0}]
    for k in range(12):
        steps += [{'capture': f'fight_{k + 1:02d}'}, {'wait': 0.22}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=steps), 'debug.menu_input_tour_path'
else:
    facing = round((degrees + 180 + args.turn) % 360)
    setup = ['render hud off']
    for monster, side in zip(ids, sides):
        x, y = ahead(520 * args.size, side)
        setup += [f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z={z0},'
                  f'yawDegrees={facing},hostile=false}} assert(c==1)', 'actor immobile last on']
    shots = []
    for name, back, pitch in (('close', -230, -0.02), ('near', 0, -0.08), ('mid', 1400, -0.04)):
        x, y = ahead(-back)
        shots.append(dict(name=name, commands=setup if not shots else [], position=[x, y, z0], yaw=yaw, pitch=pitch,
                          settle_seconds=3.0 if not shots else 1.5))
    if args.near:
        shots = []
        for k, side in enumerate(sides):
            for name, dist, turn, up, pitch in (('head', 80, -.12, 6, -.02), ('head34', 80, .62, 6, -.02), ('headl', 80, -.9, 6, -.02), ('hands', 135, -.12, 0, -.40)):
                x, y = ahead(520 * args.size - dist * math.cos(turn), side + dist * math.sin(turn))
                shots.append(dict(name=f'{name}_{"abc"[k]}', commands=['render hud off'] + setup if not shots else [], position=[x, y, z0 + up], yaw=yaw - turn, pitch=pitch, settle_seconds=3.0 if not shots else 1.0))
        for name, back in (('all', -230), ('far1', 650), ('far2', 950), ('far3', 1250), ('far4', 1600), ('far5', 3600)):
            x, y = ahead(-back); shots.append(dict(name=name, commands=[], position=[x, y, z0], yaw=yaw, pitch=-.03, settle_seconds=1.5))
        x, y = ahead(520 * args.size + 290); shots.append(dict(name='back', commands=[], position=[x, y, z0], yaw=yaw + math.pi, pitch=-.03, settle_seconds=1.5))
    if args.placed:                                        # Nathan, then Sky, straight and from the side
        shots = [dict(name=f'{who}_{name}', commands=['render hud off'], position=[x0 - 220 + d * math.cos(t), y0 + dy + d * math.sin(t), z0], yaw=t + math.pi, pitch=-.06, settle_seconds=2.0)
                 for who, dy in (('nathan', 0), ('sky', -832)) for name, d, t in (('front', 150, .25), ('side', 230, .7))]
    tour_data, setting = dict(output_dir=str(out), settle_seconds=1.5, exit=True, shots=shots), \
        'debug.screenshot_tour_path'
if 'steps' in tour_data:                                   # console lines without the keyboard: text entry fails when another game window takes the focus
    tour_data['steps'] = [{'console': 'render hud off'}] + [{'console': q['text']} if 'text' in q else q for q in tour_data['steps'] if q.get('key') not in ('`', 'Return') and q.get('text') != 'render hud off']
tour = out / 'tour.yml'
tour.write_text(yaml.safe_dump(tour_data, sort_keys=False))

command = [str(REPO / 'tools/heavy.sh'), '6', str(REPO / 'tools/run_game.sh'), '--isolated',
           f'{args.project.resolve().name}-{args.run}', '--world', args.world, '--map', map_file, '--position',
           str(x0), str(y0), str(z0), '--yaw-radians', str(yaw), '--pitch-degrees', '-18' if args.fight else '-5' if args.clip else '-4' if args.strike else '-24' if args.dead else '0', '--set', 'debug.immortal=true',
           '--set', f'{setting}={tour}', '--warmup', '2', '--seconds', '110', *(['--extra-mount', str(args.project.resolve()/'work/cand/cooked')] if args.cand else []), '--set', 'video.vsync=true']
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
