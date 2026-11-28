"""K7b-bloat copy of output/hesper_hive/K7b/capture_k7b.py (itself from hesper_hive/tools/capture_monsters.py):
photograph a family summoned by id at the standard MM6 indoor and outdoor art cameras.
Usage: capture.py <family> [--subdir ingame_v2] [inside|outside ...]. The crawlers' v2 stands them 2.6x farther back
than the first sheet (whose bodies sat under the HUD portrait)."""

import argparse
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

import yaml

REPO = Path('/home/pjasicek/github/OpenYAMM')
PROJECT = REPO / 'level_generation/projects/hesper_hive'
CREATURES = REPO / 'level_generation/creatures'
ROOT = REPO / 'output/hesper_hive/root'
STAGES = {
    'outside': ('oute3.odm', (-3718, 3246, 1), 3.359),
    'inside': ('6d19.blv', (1673, -2939, -47), 3.132),
}
# Camera distance and pitch account for the 60-unit drone and 330-unit Custodian.
FAMILIES = {
    'crawler': [('acid_crawler', 10090, 430, -0.20), ('bile_crawler', 10091, 470, -0.19),
                ('corroder', 10092, 520, -0.18)],
    'bloat': [('bile_bloat', 10110, 560, -0.12), ('gall_bloat', 10111, 610, -0.11),
              ('plague_bloat', 10112, 660, -0.10)],
}


def capture(family, setting, subdir):
    map_name, origin, yaw = STAGES[setting]
    project = {'bloat': 'hh_bile_bloat_claude'}.get(family, f'hh_{family}_claude')
    directory = CREATURES / project / 'review' / subdir / setting
    directory.mkdir(parents=True, exist_ok=True)
    shots = []
    for label, monster, distance, pitch in FAMILIES[family]:
        x = round(origin[0] + math.cos(yaw) * distance)
        y = round(origin[1] + math.sin(yaw) * distance)
        facing = round((math.degrees(yaw) + 200) % 360)
        commands = []
        if shots:
            parked_x = round(origin[0] - math.cos(yaw) * 480)
            parked_y = round(origin[1] - math.sin(yaw) * 480)
            # Agar's camera stands halfway up the ramp. Its flat landing behind the camera is at z = 0.
            parked_z = 0 if setting == 'inside' else origin[2]
            commands.append(
                f"lua assert(evt.SetMapActorPosition(evt.GetMapVar('hesper_review_actor'),{parked_x},{parked_y},{parked_z}))"
            )
        # Keep the exact returned actor index, including on a map whose stock actor list has gaps.
        commands.append(
            f'lua local count, ids=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z={origin[2]},yawDegrees={facing},hostile=true}} '
            f"assert(count==1) evt.SetMapVar('hesper_review_actor',ids[1])"
        )
        commands.append('actor immobile last on')
        shots.append(dict(name=label, position=list(origin), yaw=yaw, pitch=pitch, commands=commands))
    tour = directory / 'tour.yml'
    tour.write_text(
        yaml.safe_dump(
            dict(output_dir=str(directory), settle_seconds=1.2, exit=True, shots=shots), sort_keys=False
        )
    )
    record = directory / 'render.log'
    start = time.time_ns()
    with record.open('w') as stream:
        subprocess.run(
            [
                PROJECT / 'tools/slot.sh',
                '6',
                REPO / 'tools/run_game.sh',
                '--isolated',
                f"k7b_{family}_{setting}_{subdir.replace('/', '_')}",
                '--binary',
                REPO / 'build-hesper/game/openyamm',
                '--assets',
                ROOT,
                '--world',
                'mm6',
                '--map',
                map_name,
                '--position',
                *map(str, origin),
                '--yaw-radians',
                str(yaw),
                '--pitch-degrees',
                '0',
                '--set',
                'debug.actor_models=true',
                '--set',
                'debug.immortal=true',
                '--set',
                f'debug.screenshot_tour_path={tour}',
                '--warmup',
                '2',
                '--seconds',
                '65',
            ],
            check=True,
            cwd=REPO,
            env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'},
            stdout=stream,
            stderr=stream,
        )
    path = re.search(r'^Isolated run: (.+)$', record.read_text(), re.MULTILINE)
    if not path:
        raise RuntimeError(f'The game produced no run record in {record}')
    game_log = directory / 'game.log'
    shutil.copy2(Path(path[1]) / 'game.log', game_log)
    log = game_log.read_text()
    if (
        'Actor model load failed:' in log
        or log.count('Screenshot tour console: Lua ran.') != 2 * len(shots) - 1
    ):
        raise RuntimeError(f'One or more native models or summons failed in {game_log}')
    for index, shot in enumerate(shots, 1):
        photo = directory / f'{index:02d}-{shot["name"]}.png'
        if not photo.is_file() or photo.stat().st_mtime_ns < start:
            raise RuntimeError(f'Missing current screenshot {photo}')
    print(f'{setting}: captured {len(shots)} actors in {directory}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('family', choices=FAMILIES)
    parser.add_argument('--subdir', default='ingame')
    parser.add_argument('settings', nargs='*', choices=STAGES, metavar='inside|outside')
    args = parser.parse_args()
    for stage in args.settings or STAGES:
        capture(args.family, stage, args.subdir)
