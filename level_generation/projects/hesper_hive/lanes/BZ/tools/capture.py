#!/usr/bin/env python3
"""Lane BZ: photograph each moved light decoration's spot from the party's eye height, before and after.

    python3 lanes/BZ/tools/capture.py poses            write lanes/BZ/review/poses.json from lanes/BZ/before/records.json
    python3 lanes/BZ/tools/capture.py shoot <before|after> [d05 ...]
                                                       one tour per map on output/hesper_hive/root (assets_dev), shots
                                                       into lanes/BZ/review/<before|after>/<map>/

A pose looks at the old spot from the open side, with the doorway, stair or chest it crowded in view when it can;
the after shot uses the same pose, so the pair shows the spot cleared and where the light went.
"""
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

import yaml

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
PROJECT = LANE.parents[1]
REPO = PROJECT.parents[2]
ROOT = Path(__import__('os').environ.get('BZ_ROOT') or REPO / 'output/hesper_hive/root')
BINARY = REPO / 'build-hesper/game/openyamm'
sys.path.insert(0, str(PROJECT / 'tests'))
import deco_clearance as dc  # noqa: E402


def floor_z(d, x, y, z):
    import numpy as np
    best = -1e9
    for f in d.floors:
        if f.min[0] <= x <= f.max[0] and f.min[1] <= y <= f.max[1] and \
                dc.inside_polygon(np.array([x]), np.array([y]), f.points)[0]:
            fz = f.floor_z(x, y)
            if best < fz <= z + 40:
                best = fz
    return best


def poses():
    records = [r for r in json.loads((LANE / 'before/records.json').read_text()) if r['verdict'] != 'fine']
    out = {}
    by_map = {}
    for r in records:
        by_map.setdefault(r['map'], []).append(r)
    for stem, recs in by_map.items():
        d = dc.Dungeon(REPO / 'assets_dev', stem)
        lights = {x['name']: x for x in d.lights}
        shots = []
        for rec in recs:
            r = lights[rec['name']]
            d.passage(r)
            dist, ext = r['rays']
            target = None
            for o in d.openings:
                if any(o.label in reason for reason in rec['reasons']):
                    target = o.centre
                    break
            best = None
            for k in range(0, dc.RAYS):
                a = 2 * math.pi * k / dc.RAYS
                for reach in (560.0, 480.0, 400.0, 320.0):
                    if dist[k] - 60.0 < reach:
                        continue
                    cx, cy = r['x'] + math.cos(a) * reach, r['y'] + math.sin(a) * reach
                    # The camera stands in the light's own room, on its floor.
                    cz = floor_z(d, cx, cy, r['z'] + 200)
                    if d.room_at(cx, cy, cz + 24) != r['sector'] or abs(cz - r['z']) > 200:
                        continue
                    # Nothing else (a statue, a pillar's horn) stands between the camera and the light.
                    if any(dc.seg_distance((e['position']['x'], e['position']['y']), (cx, cy), (r['x'], r['y'])) < 110
                           and abs(e['position']['z'] - r['z']) < 200 and e['index'] != r['index']
                           and math.dist((e['position']['x'], e['position']['y']), (r['x'], r['y'])) > 60
                           for e in d.blv['entities']):
                        continue
                    score = reach
                    if target is not None:
                        to_deco = math.atan2(r['y'] - cy, r['x'] - cx)
                        to_door = math.atan2(target[1] - cy, target[0] - cx)
                        off = abs((to_door - to_deco + math.pi) % (2 * math.pi) - math.pi)
                        score += 400 if off < 0.5 else 0
                    score -= abs(cz - r['z'])
                    if best is None or score > best[0]:
                        best = (score, cx, cy, cz)
                    break
            if best is None:
                continue
            _, cx, cy, cz = best
            look = (r['x'], r['y'])
            if target is not None:
                look = ((r['x'] * 2 + target[0]) / 3, (r['y'] * 2 + target[1]) / 3)
            yaw = math.atan2(look[1] - cy, look[0] - cx)
            shots.append({'name': rec['name'], 'position': [round(cx), round(cy), round(cz)], 'yaw': round(yaw, 4),
                          'pitch': -0.18})
        out[stem] = shots
    (LANE / 'review').mkdir(parents=True, exist_ok=True)
    (LANE / 'review/poses.json').write_text(json.dumps(out, indent=1))
    print({k: len(v) for k, v in out.items()})


def shoot(which, keys):
    all_poses = json.loads((LANE / 'review/poses.json').read_text())
    for stem, shots in all_poses.items():
        key = stem.removeprefix('hh_')
        if keys and key not in keys:
            continue
        directory = LANE / 'review' / which / key
        directory.mkdir(parents=True, exist_ok=True)
        tour = {'output_dir': str(directory), 'settle_seconds': 1.5, 'exit': True,
                'shots': [dict(s, **({'commands': ['render hud off', 'render actors off', 'render creature_models off']} if i == 0 else {}))
                          for i, s in enumerate(shots)]}
        tour_path = directory / 'tour.yml'
        tour_path.write_text(yaml.safe_dump(tour, sort_keys=False))
        log = directory / 'run.log'
        start = time.time_ns()
        with log.open('w') as stream:
            subprocess.run([PROJECT / 'tools/slot.sh', '6', REPO / 'tools/run_game.sh', '--isolated',
                            f'bz_{which}_{key}', '--binary', BINARY, '--assets', ROOT, '--world', 'mm6', '--map',
                            f'{stem}.blv', '--set', 'debug.immortal=true', '--set',
                            f'debug.screenshot_tour_path={tour_path}', '--warmup', '0', '--seconds', '150'],
                           cwd=REPO, stdout=stream, stderr=stream, check=False,
                           env={**__import__('os').environ, 'SDL_AUDIODRIVER': 'dummy',
                                'OPENYAMM_START_MINIMIZED': '1'})
        run = re.search(r'^Isolated run: (.+)$', log.read_text(), re.MULTILINE)
        if run and (Path(run[1]) / 'game.log').exists():
            shutil.copy2(Path(run[1]) / 'game.log', directory / 'game.log')
        made = [p for p in directory.glob('*.png') if p.stat().st_mtime_ns >= start]
        print(f'{which} {key}: {len(made)} of {len(shots)} shots', flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'poses':
        poses()
    else:
        shoot(sys.argv[2], sys.argv[3:])
