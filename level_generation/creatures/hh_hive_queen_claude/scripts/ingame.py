#!/usr/bin/env python3
"""In-game look without the boss fight: `model spawn` of the installed Queen (and egg sacs) through the Hesper root, a
Kreegan Drudge (198 units) summoned beside them for scale, poses scrubbed and paused.

    ingame.py <run> outside|inside [distance] [what: queen|sac|both]

outside: Kreegfall (the KC camera on the Ashgate square, red sky); inside: D04's Brood Nest (KC's
inside camera; the 15 m Queen meets its ceiling). Writes review/ingame/<run>/NN-<shot>.png and game.log."""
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
ROOT = Path(os.environ.get('QUEEN_ROOT', REPO / 'output/hesper_hive/root'))
run, where = sys.argv[1], sys.argv[2]
dist = float(sys.argv[3]) if len(sys.argv) > 3 else 3200
what = sys.argv[4] if len(sys.argv) > 4 else 'both'
STAGES = {'outside': ('hh_kreegfall.odm', (-2700.0, -7168.0, 1352.0), 1.5708),
          'inside': ('hh_d04.blv', (0.0, 5800.0, -96.0), 1.5708)}
map_name, origin, yaw = STAGES[where]
out = P / 'review/ingame' / run
out.mkdir(parents=True, exist_ok=True)


def ahead(d, side=0.0):
    return (round(origin[0] + math.cos(yaw) * d - math.sin(yaw) * side),
            round(origin[1] + math.sin(yaw) * d + math.cos(yaw) * side))


face = yaw + math.pi - math.pi / 2          # model front (-Y Blender = +Z glTF) toward the camera
queen = 'worlds/hesper/models/hh_hive_queen.glb'
sac = 'worlds/hesper/models/hh_queen_eggsac_actor.glb'
qx, qy = ahead(dist)
sx, sy = ahead(dist * 0.45, -dist * 0.22)
dx, dy = ahead(dist * 0.45, dist * 0.2)
floor = f'(evt.FloorHeight({{x}},{{y}},{origin[2] + 400}) or {origin[2]})'
shots = []


def zf(x, y):
    return f'lua local z=evt.FloorHeight({x},{y},{origin[2] + 600}) or {origin[2]} evt.SetMapVar("vz",math.floor(z))'


setup = []
qi, si = 0, 1 if what == 'both' else 0
if what in ('queen', 'both'):
    setup += [f'model spawn {queen} {qx} {qy} {{QZ}} 100 {face:.4f}', 'model play 0 Standing']
if what in ('sac', 'both'):
    setup += [f'model spawn {sac} {sx} {sy} {{SZ}} 80 {face:.4f}', f'model play {si} Standing']
setup += [f"lua local z=evt.FloorHeight({dx},{dy},{origin[2] + 600}) or {origin[2]} "
          f"local c, ids=evt.SummonMonstersById{{monster=10010,count=1,radius=0,x={dx},y={dy},z=z,"
          f"yawDegrees={round(math.degrees(yaw + math.pi)) % 360},hostile=false}} assert(c==1) "
          f"evt.SetActorImmobile(ids[1],true)"]
pitch = 0.12 if where == 'outside' else 0.05
shots.append(dict(name='standing', position=list(origin), yaw=yaw, pitch=pitch, commands=setup))
poses = [('Attack', 0.85), ('Spit', 0.8), ('Cast', 1.0), ('Scream', 1.3), ('ShieldRaise', 1.2), ('Enrage', 1.5),
         ('Death', 1.2), ('Dead', 0.5)] if what != 'sac' else []
sac_poses = {'Death': ('Death', 0.6), 'Dead': ('Dead', 0.1), 'Scream': ('Hatch', 0.75)}
for clip, t in poses:
    cmds = [f'model play {qi} {clip}', f'model scrub {qi} {t}', f'model pause {qi}']
    if what == 'both':
        sclip, st = sac_poses.get(clip, ('Hit', 0.1))
        cmds += [f'model play {si} {sclip}', f'model scrub {si} {st}', f'model pause {si}']
    shots.append(dict(name=clip.lower(), position=list(origin), yaw=yaw, pitch=pitch, commands=cmds))
if what == 'sac':
    for clip, t in (('Hatch', 0.75), ('Death', 0.3), ('Dead', 0.1)):
        shots.append(dict(name='sac_' + clip.lower(), position=list(origin), yaw=yaw, pitch=pitch,
                          commands=[f'model play 0 {clip}', f'model scrub 0 {t}', 'model pause 0']))


def game(tag, tour_path, seconds):
    record = out / f'{tag}.log'
    with record.open('w') as stream:
        subprocess.run([str(REPO / 'level_generation/projects/hesper_hive/tools/slot.sh'), '6',
                        str(REPO / 'tools/run_game.sh'), '--isolated', f'vc1-queen-{run}-{tag}', '--binary',
                        str(REPO / 'build-hesper/game/openyamm'), '--assets', str(ROOT), '--world', 'mm6', '--map',
                        map_name, '--position', *map(str, origin), '--yaw-radians', str(yaw), '--pitch-degrees', '0',
                        '--set', 'debug.actor_models=true', '--set', 'debug.immortal=true',
                        '--set', f'debug.screenshot_tour_path={tour_path}', '--warmup', '3', '--seconds', str(seconds)],
                       check=False, cwd=REPO, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=stream,
                       stderr=stream)
    m = re.search(r'^Isolated run: (.+)$', record.read_text(), re.M)
    if m and (Path(m[1]) / 'game.log').exists():
        shutil.copy2(Path(m[1]) / 'game.log', out / f'{tag}_game.log')
        return (out / f'{tag}_game.log').read_text()
    return ''


# the floor under each model: a probe tour reports evt.FloorHeight through a Lua error message (the console prints
# errors, not return values)
probe_dir = out / 'probe'
probe_dir.mkdir(exist_ok=True)
probe_cmds = [f"lua error('FLOORZ {k} '..tostring(evt.FloorHeight({x},{y},{origin[2] + (1500 if where == 'outside' else 300)})))"
              for k, (x, y) in (('Q', (qx, qy)), ('S', (sx, sy)))]
probe = probe_dir / 'tour.yml'
probe.write_text(yaml.safe_dump(dict(output_dir=str(probe_dir), settle_seconds=1.0, exit=True, shots=[
    dict(name='probe', position=list(origin), yaw=yaw, pitch=0.0, commands=probe_cmds)]), sort_keys=False))
log = game('probe', probe, 30)
zs = dict(re.findall(r'FLOORZ ([QS]) (-?[0-9.]+)', log))
qz = float(zs.get('Q', origin[2] - 170))
sz = float(zs.get('S', origin[2] - 170))
print('floor', zs)
for s in shots:
    s['commands'] = [c.replace('{QZ}', str(qz)).replace('{SZ}', str(sz)) for c in s['commands']]
tour = out / 'tour.yml'
tour.write_text(yaml.safe_dump(dict(output_dir=str(out), settle_seconds=1.5, exit=True, shots=shots), sort_keys=False))
log = game('render', tour, 40 + 6 * len(shots))
for line in log.splitlines():
    if re.search(r'model|Model|Warning|rror|Screenshot tour', line) and 'grass' not in line:
        print(line[:220])
print('shots', sorted(p.name for p in out.glob('*.png')))
