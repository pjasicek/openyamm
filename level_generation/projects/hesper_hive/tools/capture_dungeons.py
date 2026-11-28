"""Photograph the four native Hesper dungeons and their played, saved encounter states."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from PIL import Image, ImageDraw
import yaml

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
OUT = REPO / 'output/hesper_hive'
ROOT = OUT / 'root'
SAVED_VIEWS = {
    'd01': {'smashed_north_vent': 'smashed_north_vent'},
    'd02': {'cage_doors': 'cages_released', 'jaw_gate': 'alpha_gate_open'},
    'd03': {'command': 'custodian_shield_down'},
    'd05': {'ward_spent': 'ward_spent', 'nave_spent': 'nave_spent'},
}


def run_game(key, command, log):
    with log.open('w') as stream:
        subprocess.run(['flock', OUT / 'locks' / f'hh_{key}.lock', PROJECT / 'tools/slot.sh', '6', *command],
                       cwd=REPO, check=True, stdout=stream, stderr=stream,
                       env={**os.environ, 'SDL_AUDIODRIVER': 'dummy', 'OPENYAMM_START_MINIMIZED': '1'})


def capture_tour(key, binary, directory, tour, launch):
    tour_path = directory / 'tour.yml'
    tour_path.write_text(yaml.safe_dump({**tour, 'output_dir': str(directory)}, sort_keys=False))
    log = directory / 'run.log'
    start = time.time_ns()
    run_game(key, [REPO / 'tools/run_game.sh', '--isolated', f'hh_{directory.name}', '--binary', binary,
                   '--assets', ROOT, '--world', 'mm6', *launch, '--set', 'debug.immortal=true', '--set',
                   f'debug.screenshot_tour_path={tour_path}', '--warmup', '0', '--seconds', '110'], log)
    run = re.search(r'^Isolated run: (.+)$', log.read_text(), re.MULTILINE)
    if not run:
        raise RuntimeError(f'Game run directory missing from {log}')
    shutil.copy2(Path(run[1]) / 'game.log', directory / 'game.log')
    record = (directory / 'game.log').read_text()
    if 'Actor model load failed:' in record or 'decoration models failed' in record:
        raise RuntimeError(f'Native model loading failed in {directory}')
    if any(error in record for error in ('Screenshot tour console: Usage:', 'Screenshot tour console: Lua error')):
        raise RuntimeError(f'Camera setup failed in {directory}')
    paths = [directory / f'{i:02d}-{shot["name"]}.png' for i, shot in enumerate(tour['shots'], 1)]
    if not all(path.is_file() and path.stat().st_mtime_ns >= start for path in paths):
        raise RuntimeError(f'Incomplete native tour in {directory}')
    return paths


def checkpoint_step(key, step):
    test = step.get('assert', {})
    if key == 'd01':
        return 7 in test.get('sprite_hidden', []) and {4, 8, 9} <= set(test.get('sprite_shown', []))
    if key == 'd02':
        return test.get('qbit_clear') == [120003]
    if key == 'd03':
        return 'shield_fraction' in test.get('actor_visible', {})
    return 9 in test.get('sprite_hidden', []) and 'qbit_clear' in test


def contact_sheet(paths, output):
    width = 420
    columns = min(3, len(paths))
    with Image.open(paths[0]) as first:
        height = round(first.height * width / first.width)
    sheet = Image.new('RGB', (columns * width, (height + 18) * ((len(paths) + columns - 1) // columns)))
    draw = ImageDraw.Draw(sheet)
    for i, path in enumerate(paths):
        x, y = i % columns * width, i // columns * (height + 18)
        with Image.open(path) as picture:
            sheet.paste(picture.resize((width, height), Image.Resampling.LANCZOS), (x, y))
        label = re.sub(r'^\d+-', '', path.stem).replace('_', ' ')
        draw.text((x + 3, y + height + 1), label, fill='white')
    sheet.save(output, quality=93)


def ward_cinematic(binary, saved, before):
    # The ordinary screenshot timer lets the cinematic clock and its 0.42-second beam cue run.
    startup = saved / 'cinematic.console'
    startup.write_text('destructible 1 damage 800\n')
    frames = []
    for name, delay in [('ignition', 0.25), ('collapse', 1.30)]:
        frame, record = saved / (name + '.png'), saved / (name + '-run.log')
        start = time.time_ns()
        run_game('d05', [REPO / 'tools/run_game.sh', '--isolated', f'hh_ward_{name}', '--binary', binary,
                         '--assets', ROOT, '--world', 'mm6', '--map', 'hh_d05.blv', '--position', '0', '3540', '0',
                         '--yaw-radians', '1.5708', '--pitch-degrees', '12', '--warmup', '1', '--seconds', '5',
                         '--set', 'debug.immortal=true', '--set', f'debug.startup_console_file={startup}',
                         '--set', f'debug.screenshot_path={frame}', '--set', f'debug.screenshot_delay_seconds={delay}'],
                 record)
        run = re.search(r'^Isolated run: (.+)$', record.read_text(), re.MULTILINE)
        if not run or 'Cinematic: ward_falls starts' not in (Path(run[1]) / 'game.log').read_text():
            raise RuntimeError(f'The Ward cinematic failed to start in {record}')
        if frame.stat().st_mtime_ns < start:
            raise RuntimeError(f'Stale cinematic frame {frame}')
        frames.append(frame)
    contact_sheet(frames, before / 'ward-cinematic.jpg')


def capture(key, binary):
    source = PROJECT / 'maps' / key
    before, saved = (OUT / 'D' / (key + suffix) for suffix in ('_final', '_saved'))
    for directory in (before, saved):
        directory.mkdir(parents=True, exist_ok=True)
    tour = yaml.safe_load((source / 'tour.yml').read_text())
    photos = capture_tour(key, binary, before, tour, ['--map', f'hh_{key}.blv'])
    scenario = yaml.safe_load((source / 'playtest.yml').read_text())
    last = max(i for i, step in enumerate(scenario['steps']) if checkpoint_step(key, step))
    checkpoint = saved / 'broken.oysave'
    scenario['steps'] = scenario['steps'][:last + 1] + [{'save_game': {'name': 'broken', 'path': str(checkpoint)}}]
    if key == 'd03':
        powered = saved / 'escorts_alive.oysave'
        first = next(i for i, step in enumerate(scenario['steps'])
                     if step.get('assert', {}).get('actor_visible', {}).get('shield_raised') is True)
        scenario['steps'].insert(first + 1, {'save_game': {'name': 'escorts_alive', 'path': str(powered)}})
    checkpoint_scenario = saved / 'checkpoint.yml'
    checkpoint_scenario.write_text(yaml.safe_dump(scenario, sort_keys=False))
    run_game(key, [binary, '--asset-root', ROOT, '--user-data', saved / 'user',
                   '--headless-run-scenario', checkpoint_scenario], saved / 'checkpoint.log')
    poses, destinations = [], []
    for index, shot in enumerate(tour['shots']):
        name = SAVED_VIEWS[key].get(shot['name'])
        if not name:
            continue
        pose = {field: shot[field] for field in ('position', 'yaw', 'pitch')}
        if key == 'd03':
            # The restored Custodian has chased the party. Present the same actor back on its original dais.
            pose['commands'] = ['actor shield 0', 'lua assert(evt.SetMapActorPosition(0,0,3334,24))',
                                'actor immobile 0 on']
        poses.append({'name': name, **pose})
        if name == shot['name']:
            destinations.append(photos[index])
        else:
            destinations.append(before / f'{len(photos) + 1:02d}-{name}.png')
            photos.append(destinations[-1])
    images = capture_tour(key, binary, saved, {**tour, 'shots': poses}, ['--save', checkpoint])
    if key == 'd03' and 'Screenshot tour console: Shield 0 (was 0%)' not in (saved / 'game.log').read_text():
        raise RuntimeError('The restored Custodian still has shield points at the comparison camera')
    for image, destination in zip(images, destinations, strict=True):
        shutil.copy2(image, destination)
    if key == 'd03':
        # The command-room pair uses two actual saves, each with the original placed boss at the same coordinates.
        powered_dir = saved / 'escorts_alive'
        powered_dir.mkdir(exist_ok=True)
        powered_pose = {**poses[0], 'name': 'command'}
        frame, = capture_tour(key, binary, powered_dir, {**tour, 'shots': [powered_pose]}, ['--save', powered])
        if 'Screenshot tour console: Shield 2500 (was 100%)' not in (powered_dir / 'game.log').read_text():
            raise RuntimeError('The original command-room camera did not see the supplied shield')
        shutil.copy2(frame, next(p for p in photos if p.stem.endswith('-command')))
    contact_sheet(photos, before / 'sheet.jpg')
    if key == 'd05':
        ward_cinematic(binary, saved, before)
    print(f'{key}: {len(photos)} native captures, {len(images)} from a fresh encounter save')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('maps', nargs='+', choices=SAVED_VIEWS)
    parser.add_argument('--binary', type=Path, default=REPO / 'build-hesper/game/openyamm')
    parser.add_argument('--joins', metavar='LABEL', help='photograph the fixed close-up tour under D/joins/<map>/<label>')
    args = parser.parse_args()
    if args.joins is not None and not re.fullmatch(r'[A-Za-z0-9_-]+', args.joins):
        parser.error('--joins requires a directory label containing letters, numbers, hyphens or underscores')
    binary = args.binary.resolve()
    for map_key in args.maps:
        if args.joins:
            directory = OUT / 'D/joins' / map_key / args.joins
            directory.mkdir(parents=True, exist_ok=True)
            tour = yaml.safe_load((PROJECT / 'maps' / map_key / 'join_tour.yml').read_text())
            photos = capture_tour(map_key, binary, directory, tour, ['--map', f'hh_{map_key}.blv'])
            for start in range(0, len(photos), 12):
                contact_sheet(photos[start:start + 12], directory / f'page-{start // 12 + 1}.jpg')
            print(f'{map_key}: {len(photos)} close-ups in {directory}')
        else:
            capture(map_key, binary)
