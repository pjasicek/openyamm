#!/usr/bin/env python3
"""In-game check of an installed MM6-MM8 actor, for the lead of an Astra model (ORCHESTRATOR.md).

    lead_ingame.py <project folder> <run name> --world mm7 --ids 253,254,255 [--lod 2] [--size 1.6]
    lead_ingame.py <project folder> <run name> --world mm7 --ids 253,254,255 --fight
    lead_ingame.py <project folder> <run name> --world mm7 --ids 253,254,255 --look

Default: up to three monsters side by side, immobile, shot close, near and mid; --lod forces one LOD (2
and 3 stand in for distance). --fight: the first one falls dead, then all of them run up hostile and strike. --look:
close up, bodies turned 40, 0 and -40 degrees away from the party, so the heads turn to the party (time runs, unlike in the default shots). --size moves the camera
and spreads them out for tall or wide bodies (1.6 for an ogre, 3 for a titan). Pictures: <project>/review/stopB3/game/<run>/.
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

REPO = Path(__file__).resolve().parents[3]
# Open, flat ground in the morning light: map, x, y, z, view yaw in degrees. The mid shot steps back against the view.
SPOTS = {
    'mm6': ('oute3.odm', -3718.0, 3246.0, 1.0, 192.456),   # New Sorpigal, the shore
    'mm7': ('7out01.odm', 12552.0, 900.0, 193.0, 90.0),    # Emerald Island, the landing
    'mm8': ('out02.odm', 0.0, -4800.0, 81.0, 180.0),       # Ravenshore, the beach
}

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument('project', type=Path)
parser.add_argument('run')
parser.add_argument('--world', choices=SPOTS, required=True)
parser.add_argument('--ids', required=True, help='one to three monster ids, comma separated')
parser.add_argument('--lod', choices=['0', '1', '2', '3'])
parser.add_argument('--size', type=float, default=1.0)
parser.add_argument('--fight', action='store_true')
parser.add_argument('--look', action='store_true')
parser.add_argument('--old',action='store_true')
parser.add_argument('--dungeon',action='store_true')
args=parser.parse_args()
if args.dungeon: SPOTS['mm7']=('7d22.blv',3560,-16039,-4351,270.)

map_file, x0, y0, z0, degrees = SPOTS[args.world]
yaw = math.radians(degrees)
ids = [int(i) for i in args.ids.split(',')]
if not 1 <= len(ids) <= 3:
    parser.error('--ids takes one to three ids')
out = (args.project / 'review/claude'/os.environ.get('STOP','stopB')/'game' / args.run).resolve()
out.mkdir(parents=True, exist_ok=True)


def ahead(distance, side=0.0):
    return (round(x0 + math.cos(yaw) * distance - math.sin(yaw) * side),
            round(y0 + math.sin(yaw) * distance + math.cos(yaw) * side))


sides = [(k - (len(ids) - 1) / 2) * 170 * args.size for k in range(len(ids))]
if args.run=='corpse':
    setup=['render hud off']
    for monster,side in zip(ids,sides):
        x,y=ahead(820,side*1.35)
        setup.extend([f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z={z0},yawDegrees={round((degrees+180)%360)},hostile=false}} assert(c==1)','actor immobile last on'])
    setup.append('lua for i=71,73 do evt.PlayActorClip(i,[[Dead]],true) end')
    shots=[]
    for name,distance in [('front',305),('behind',-305)]:
        x,y=ahead(820-distance)
        shots.append(dict(name=name,commands=setup if not shots else [],position=[x,y,z0],yaw=yaw if distance>0 else yaw+math.pi,pitch=-.36,settle_seconds=2.0))
    x,y=ahead(820,410)
    shots.append(dict(name='side',position=[x,y,z0],yaw=yaw-math.pi/2,pitch=-.41,settle_seconds=1.5))
    tour_data,setting=dict(output_dir=str(out),settle_seconds=1.5,exit=True,shots=shots),'debug.screenshot_tour_path'
elif args.look:
    steps = [{'wait': 3}, {'console':'render hud off'}, {'wait': .4}, {'key': '`'}, {'wait': 0.25}]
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
elif args.fight:
    x, y = ahead(480 * args.size)
    steps=[{'wait':3},{'console':'render hud off'},{'wait':.3},
           {'console':f'lua local c=evt.SummonMonstersById{{monster={ids[0]},count=1,radius=0,x={x},y={y},z={z0},yawDegrees=355,hostile=false}} assert(c==1)'},
           {'wait':.48},{'console':'actor damage last 99999'}]
    for k in range(12):
        steps += [{'capture': f'death_{k + 1:02d}'}, {'wait': 0.075 if k<9 else .4}]
    for monster, side in zip(ids, sides):
        x, y = ahead(700, side * 1.3)
        steps += [{'console': f'actor spawn {monster} 1 {x} {y} {z0:g}'}, {'wait': .2}]
    for k in range(12):
        steps += [{'capture': f'approach_{k + 1:02d}'}, {'wait': 0.12}]
    for k in range(20):
        steps += [{'capture': f'fight_{k + 1:02d}'}, {'wait': 0.13}]
    tour_data, setting = dict(output_dir=str(out), exit=True, steps=steps), 'debug.menu_input_tour_path'
else:
    behind='back' in args.run; facing = round((degrees + (0 if behind and args.dungeon else 180)) % 360)      # dungeon: he turns round (a wall is behind him); outdoors the camera goes round him
    setup = ['render hud off'] + (['render original_sprites x1'] if args.run.startswith('sprite') else [])      # the original sprite at the same place and light
    for monster, side in zip(ids, sides):
        x, y = ahead(520 * args.size, side)
        setup += [f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z={z0},'
                  f'yawDegrees={facing},hostile=false}} assert(c==1)', 'actor immobile last on']
    shots = []
    for name, back, pitch in (('close', -230, -0.02), ('near', 0, -0.08), ('mid', 0 if args.dungeon else 1400, -0.04)):
        x, y = ahead(-back)
        if behind and not args.dungeon:
            if name=='mid': continue
            x, y = ahead(1040 + back)
        shots.append(dict(name=name, commands=setup if not shots else [], position=[x, y, z0], yaw=yaw+(math.pi if behind and not args.dungeon else 0), pitch=pitch,
                          settle_seconds=3.0 if not shots else 1.5))
    if args.run=='switch':
        # Recede from LOD0 then return, straddling both hysteresis bands in 60° vertical FOV.
        shots=[]
        for t in (515,475,425,191,169,77,67,81,95,206,234,520,580):
            distance=(.5+450*math.sqrt(3)/t)*2.027293*114.5
            x,y=ahead(520-round(distance+12))
            shots.append(dict(name=f'px{t}',commands=setup if not shots else [],position=[x,y,z0],
                              yaw=yaw,pitch=-.015,settle_seconds=2 if not shots else .8))
    if args.run in ('day','old_day','sprite_day'):
        for index,side in enumerate(sides):
            x,y=ahead(398,side)
            shots.append(dict(name='tier_'+str(index),commands=[],position=[x,y,z0],yaw=yaw,pitch=.04,settle_seconds=.7))
    tour_data, setting = dict(output_dir=str(out), settle_seconds=1.5, exit=True, shots=shots), \
        'debug.screenshot_tour_path'
tour = out / 'tour.yml'
tour.write_text(yaml.safe_dump(tour_data, sort_keys=False))

PRIV=args.project.resolve()/'work/claude/private_game'
command=['python3','-B',str(PRIV/'run_game.py'),'--binary',str(PRIV/'openyamm'),'--assets',str(PRIV/'assets'),'--settings',str(PRIV/'settings.ini'),
           f'{args.project.resolve().name}-{args.run}', '--world', args.world, '--map', map_file, '--position',
           str(x0), str(y0), str(z0), '--yaw-radians', str(yaw), '--pitch-degrees', '-18' if args.fight else '0', '--set', 'debug.immortal=true',
           '--set', f'{setting}={tour}', '--warmup', '2', '--seconds', '70','--set','video.vsync=true','--set','video.keep_corpses=true']
if not args.old: command+=['--extra-mount',str(args.project.resolve()/'work/claude/cand/cooked')]
if args.lod:
    command += ['--set', f'debug.model_lod={args.lod}']
record = out / 'render.log'
with record.open('w') as stream:
    result = subprocess.run(command, check=False, cwd=PRIV, env={**os.environ, 'SDL_AUDIODRIVER':'dummy','OPENYAMM_START_MINIMIZED':'1'},
                            stdout=stream, stderr=stream)
match = re.search(r'^Isolated run: (.+)$', record.read_text(), re.M)
if match and (Path(match[1]) / 'game.log').exists():
    shutil.copy2(Path(match[1]) / 'game.log', out / 'game.log')
    for line in (out / 'game.log').read_text(errors='replace').splitlines():
        if re.search(r'Screenshot tour console|model.*(refus|fail|error)|\berror\b', line, re.I):
            print(line[:220])
pictures = sorted(out.glob('*.png'))
print(f'exit {result.returncode}, {len(pictures)} pictures in {out}')

assert result.returncode==0 and len(pictures)>=(36 if args.fight else 2)
