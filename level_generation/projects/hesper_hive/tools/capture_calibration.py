#!/usr/bin/env python3
"""Capture a Hesper calibration tour at 10:00. Run the live pod tour with --pods."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

import yaml


PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
OUT = REPO / 'output/hesper_hive'


def capture(args):
    tour = yaml.safe_load(args.tour.read_text())
    directory = args.out.resolve()
    directory.mkdir(parents=True, exist_ok=True)
    tour['output_dir'] = str(directory)
    if args.pods:
        # Advancing a whole hour next to the pod fires its summoning timers before the photograph.
        # Set the clock before map entry and slow playback so both poses stay within that minute.
        save = directory/'saves/before_pod.oysav'
        save.parent.mkdir(exist_ok=True)
        seed = directory/'prepare-pod.yml'
        seed.write_text(yaml.safe_dump({'id': 'hesper.calibration_pod', 'world': 'mm6', 'mode': 'faithful', 'steps': [
            {'new_game_flow': {'start_map': 'oute3.odm'}}, {'console': {'line': 'time set 10:00'}},
            {'load_map': {'map': args.map}}, {'save_game': {'name': 'before_pod', 'path': str(save)}}]}))
        with (directory/'prepare-pod.log').open('w') as stream:
            subprocess.run([PROJECT/'tools/slot.sh', '6', args.binary.resolve(), '--asset-root', args.root.resolve(),
                            '--user-data', directory, '--headless-run-scenario', seed], cwd=directory,
                           stdout=stream, stderr=stream, check=True, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'})
        damage = next(i for i, step in enumerate(tour['steps']) if step.get('console', '').startswith('actor damage'))
        # Menu waits use wall time. Preserve exactly the authored 0.43 seconds of death animation.
        tour['steps'][damage + 1]['wait'] *= 10
        files = [step['capture'] + '.png' for step in tour['steps'] if 'capture' in step]
        launch = ['--save', save, '--position', '-3968', '2112', '1200', '--yaw-radians', '2.8501',
                  '--pitch-degrees', '2.4', '--set', 'debug.time_scale=0.1']
        setting = 'menu_input_tour_path'
    else:
        for shot in tour['shots']:
            shot.setdefault('time', '10:00')
        files = [f"{i:02d}-{s['name']}.png" for i, s in enumerate(tour['shots'], 1)]
        launch = []
        setting = 'screenshot_tour_path'
    tour_path = directory / 'tour.yml'
    tour_path.write_text(yaml.safe_dump(tour, sort_keys=False))
    log = directory / 'run.log'
    start = time.time_ns()
    with log.open('w') as stream:
        subprocess.run([PROJECT / 'tools/slot.sh', '6', REPO / 'tools/run_game.sh', '--isolated',
                        'hh_cal_' + directory.name, '--world', 'mm6', '--map', args.map,
                        '--binary', args.binary.resolve(), '--assets', args.root.resolve(), *launch,
                        '--warmup', '0', '--seconds', '140', '--set', 'debug.immortal=true',
                        '--set', f'debug.{setting}={tour_path}'], check=True, cwd=REPO,
                       stdout=stream, stderr=stream, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'})
    run_log = log.read_text()
    match = re.search(r'^Isolated run: (.+)$', run_log, re.MULTILINE)
    if not match:
        raise RuntimeError(run_log)
    record = Path(match[1])
    for filename in ('game.log', 'run.json'):
        shutil.copy2(record / filename, directory / filename)
    result = json.loads((directory / 'run.json').read_text())
    if result['loaded_map'] != args.map or result['exit_code'] != 0:
        raise RuntimeError(f'Wrong map or failed playback in {directory}')
    for filename in files:
        frame = directory / filename
        if not frame.is_file() or frame.stat().st_mtime_ns < start:
            raise RuntimeError(f'Missing fresh capture {frame}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tour', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--root', type=Path, default=OUT / 'root')
    parser.add_argument('--binary', type=Path, default=REPO / 'build-hesper/game/openyamm')
    parser.add_argument('--map', default='hh_cinder.odm')
    parser.add_argument('--pods', action='store_true')
    capture(parser.parse_args())
