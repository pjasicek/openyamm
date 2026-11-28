"""Lane V-C2b: every reworked map-2 boss photographed in its own room (D08 Forgemaster, D10 Conductor, D11
Gatekeeper, D12 Ssekh/Mraal/Xith, D13 Hierarch) and Vreth in the Blooding Ring, on the live root (read only).

    vc2b_boss_rooms.py [key ...]      output/hesper_hive/V-C2/rooms/<key>/NN-*.png
    vc2b_boss_rooms.py sheet          output/hesper_hive/V-C2/rooms/boss_rooms.jpg

Positions are the builders' placements (maps/dNN/objects.yml `at`, room floor from rooms.yml); the camera stands
in front of the boss on its facing side at fighting distance, every actor is held immobile, the Gatekeeper's group
(120) is made visible. Two shots per boss: fighting distance and close.
"""
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

import yaml
from PIL import Image, ImageDraw

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
ROOT = REPO / 'output/hesper_hive/root'
OUT = REPO / 'output/hesper_hive/V-C2/rooms'

HOLD = 'lua for i=0,2000 do local x=evt.GetMapActorPosition(i) if x then evt.SetActorImmobile(i,true) end end'
# key: map, boss (x, y, floor z), facing (radians the boss looks along), distances, extra commands, eye height
BOSSES = {
    'd08_column': ('hh_d08.blv', (4473, -1248, 96), -math.pi / 2, (440, 340), [], 260),  # VD3 note: glass depth
    'vreth_ring': ('hh_vharakesh.odm', (4864, 6912, 2048), math.pi / 2, (900, 600), [], 170),  # Blooding Ring (89.5, 66.5)
    'd08_forgemaster': ('hh_d08.blv', (0, -10300, -704), math.pi / 2, (900, 560), [], 170),
    'd10_conductor': ('hh_d10.blv', (0, 1984, 3712), -math.pi / 2, (900, 600), [], 170),
    'd11_gatekeeper': ('hh_d11.blv', (0, 5300, 384), -math.pi / 2, (950, 620),
                       ['lua local z=evt.FloorHeight(0,5300,900) or 384 local n,ids=evt.SummonMonstersById{monster=10189,count=1,radius=0,'
                        'x=0,y=5300,z=z,yawDegrees=270,hostile=false} evt.SetActorImmobile(ids[1],true)'], 170),
    'd12_court': ('hh_d12.blv', (0, 5650, 192), -math.pi / 2, (1150, 800),
                  [f'lua local n,ids=evt.SummonMonstersById{{monster={m},count=1,radius=0,x={x},y=5640,z=192,yawDegrees=270,'
                   f'hostile=false}} evt.SetActorImmobile(ids[1],true)' for m, x in ((10186, -704), (10188, 0), (10187, 704))],
                  190),  # the placed court stays hidden until its levers: summon the three rows for the shot
    'd13_hierarch': ('hh_d13.blv', (-540, 0, -1536), -math.pi / 2, (1000, 700), [], 300),  # faces w, 680 from the wall, the core east: shot from the south
}


def tour(key):
    map_name, (bx, by, bz), facing, distances, extra, eye = BOSSES[key]
    directory = OUT / key
    directory.mkdir(parents=True, exist_ok=True)
    shots = []
    for n, distance in enumerate(distances):
        cx, cy = bx + math.cos(facing) * distance, by + math.sin(facing) * distance
        yaw = math.atan2(by - cy, bx - cx)
        commands = [HOLD] + extra if n == 0 else []
        shots.append(dict(name=f'{key}_{distance}', position=[round(cx), round(cy), bz + eye], yaw=round(yaw, 4),
                          pitch=-0.05, commands=commands + ['render hud off']))
    path = directory / 'tour.yml'
    path.write_text(yaml.safe_dump(dict(output_dir=str(directory), settle_seconds=2.5, exit=True, shots=shots),
                                   sort_keys=False))
    return path, shots


def run(key):
    map_name = BOSSES[key][0]
    path, shots = tour(key)
    first = shots[0]
    record = path.parent / 'run.log'
    start = time.time_ns()
    with record.open('w') as stream:
        subprocess.run([PROJECT / 'tools/vc2_heavy.sh', '6', REPO / 'tools/run_game.sh', '--isolated',
                        f'vc2b_rooms_{key}_{int(time.time())}', '--binary', REPO / 'build-hesper/game/openyamm',
                        '--assets', ROOT, '--world', 'mm6', '--map', map_name, '--position', *map(str, first['position']),
                        '--yaw-radians', str(first['yaw']), '--pitch-degrees', '0', '--set', 'debug.actor_models=true',
                        '--set', 'debug.immortal=true', '--set', f'debug.screenshot_tour_path={path}',
                        '--warmup', '3', '--seconds', str(30 + 8 * len(shots))],
                       check=True, cwd=REPO, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=stream,
                       stderr=stream)
    found = re.search(r'^Isolated run: (.+)$', record.read_text(), re.MULTILINE)
    if found:
        shutil.copy2(Path(found[1]) / 'game.log', path.parent / 'game.log')
    files = [path.parent / f'{i:02d}-{s["name"]}.png' for i, s in enumerate(shots, 1)]
    print(key, 'captured', sum(f.exists() and f.stat().st_mtime_ns > start for f in files), 'of', len(files))


def sheet():
    tiles = []
    for key in BOSSES:
        for f in sorted((OUT / key).glob('[0-9][0-9]-*.png')):
            tiles.append((f.stem.split('-', 1)[1], Image.open(f).convert('RGB').resize((800, 450))))
    cols = 2
    image = Image.new('RGB', (800 * cols, 480 * ((len(tiles) + cols - 1) // cols)), (12, 10, 10))
    draw = ImageDraw.Draw(image)
    for i, (title, tile) in enumerate(tiles):
        x, y = (i % cols) * 800, (i // cols) * 480
        draw.text((x + 8, y + 6), title, fill=(240, 232, 220))
        image.paste(tile, (x, y + 30))
    out = OUT / 'boss_rooms.jpg'
    image.save(out, quality=88)
    print('SHEET', out)


if __name__ == '__main__':
    keys = sys.argv[1:] or list(BOSSES)
    if keys == ['sheet']:
        sheet()
    else:
        for key in keys:
            run(key)
