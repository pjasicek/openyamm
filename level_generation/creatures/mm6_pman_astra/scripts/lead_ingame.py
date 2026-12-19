#!/usr/bin/env python3
"""In-game check of the installed PeasantM1 A/B/C (607-609) in New Sorpigal: the three tiers summoned side by side,
immobile, shot near, mid and far (natural LOD switching), and with a forced LOD.
    ingame.py <run> [lod N]"""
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
lod = sys.argv[sys.argv.index('lod') + 1] if 'lod' in sys.argv else None
origin = (-3718.0, 3246.0, 1.0)
yaw = 3.359
out = P / 'review/ingame' / run
out.mkdir(parents=True, exist_ok=True)


def ahead(d, side=0.0, base=origin):
    return (round(base[0] + math.cos(yaw) * d - math.sin(yaw) * side),
            round(base[1] + math.sin(yaw) * d + math.cos(yaw) * side))


facing = round((math.degrees(yaw) + 180) % 360)
setup = []
for monster, side in ((607, -170), (608, 0), (609, 170)):
    x, y = ahead(520, side)
    setup += [f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z={origin[2]},'
              f'yawDegrees={facing},hostile=false}} assert(c==1)', 'actor immobile last on']
shots = []
for name, back, pitch in (('close', -230, -0.02), ('near', 0, -0.08), ('mid', 1400, -0.04), ('far', 3200, -0.02), ('very_far', 5200, -0.01)):
    x, y = ahead(-back)
    shots.append(dict(name=name, commands=setup if not shots else [], position=[x, y, origin[2]], yaw=yaw,
                      pitch=pitch, settle_seconds=3.0 if not shots else 1.5))
tour = out / 'tour.yml'
tour.write_text(yaml.safe_dump(dict(output_dir=str(out), settle_seconds=1.5, exit=True, shots=shots), sort_keys=False))
cmd = [str(REPO / 'tools/heavy.sh'), '6', str(REPO / 'tools/run_game.sh'), '--isolated', f'pman-astra-{run}',
       '--world', 'mm6', '--map', 'oute3.odm', '--position', *map(str, origin), '--yaw-radians', str(yaw),
       '--pitch-degrees', '0', '--set', 'debug.immortal=true', '--set', f'debug.screenshot_tour_path={tour}',
       '--warmup', '2', '--seconds', '70']
if lod is not None:
    cmd += ['--set', f'debug.model_lod={lod}']
record = out / 'render.log'
with record.open('w') as stream:
    subprocess.run(cmd, check=False, cwd=REPO, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=stream,
                   stderr=stream)
m = re.search(r'^Isolated run: (.+)$', record.read_text(), re.M)
if m and (Path(m[1]) / 'game.log').exists():
    shutil.copy2(Path(m[1]) / 'game.log', out / 'game.log')
    for line in (out / 'game.log').read_text().splitlines():
        if re.search(r'Screenshot tour console|mm6_pman|rror', line):
            print(line[:220])
print('shots', sorted(p.name for p in out.glob('*.png')))
