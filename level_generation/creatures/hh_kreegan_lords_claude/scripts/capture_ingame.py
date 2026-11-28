#!/usr/bin/env python3
"""Native captures of the K7a creatures at the standard MM6 art cameras (hesper capture_monsters.py's method), from a
scratch hard-link copy of the Hesper root (output/hesper_hive/K7a/root) whose actors.yml binds the new models to
existing rows (no monster rows exist yet: K10 merges binding.yml and monsters_proposal.yml).
    capture_ingame.py [outside|inside ...]"""
import math, os, re, shutil, subprocess, sys, time
from pathlib import Path
import yaml

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
ROOT = REPO / 'output/hesper_hive/K7a/root'
STAGES = {'outside': ('oute3.odm', (-3718, 3246, 1), 3.359), 'inside': ('6d19.blv', (1673, -2939, -47), 3.132)}
# label, monster id of the aliased row, camera distance, pitch
ACTORS = [('pitlord_a', 10010, 760, -0.02), ('pitlord_c', 10020, 820, 0.0), ('tyrant', 10011, 880, 0.02),
          ('harvester', 10049, 680, -0.04)]


def capture(setting):
    map_name, origin, yaw = STAGES[setting]
    directory = PROJECT / 'review/ingame' / setting
    directory.mkdir(parents=True, exist_ok=True)
    shots = []
    for label, monster, distance, pitch in ACTORS:
        x = round(origin[0] + math.cos(yaw) * distance)
        y = round(origin[1] + math.sin(yaw) * distance)
        facing = round((math.degrees(yaw) + 200) % 360)
        commands = []
        if shots:
            px = round(origin[0] - math.cos(yaw) * 600)
            py = round(origin[1] - math.sin(yaw) * 600)
            pz = 0 if setting == 'inside' else origin[2]
            commands.append(f"lua assert(evt.SetMapActorPosition(evt.GetMapVar('k7a_actor'),{px},{py},{pz}))")
        commands.append(f'lua local count, ids=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},'
                        f"z={origin[2]},yawDegrees={facing},hostile=true}} assert(count==1) evt.SetMapVar('k7a_actor',ids[1])")
        commands.append('actor immobile last on')
        shots.append(dict(name=label, position=list(origin), yaw=yaw, pitch=pitch, commands=commands))
    tour = directory / 'tour.yml'
    tour.write_text(yaml.safe_dump(dict(output_dir=str(directory), settle_seconds=1.5, exit=True, shots=shots),
                                   sort_keys=False))
    record = directory / 'render.log'
    start = time.time_ns()
    with record.open('w') as stream:
        subprocess.run([REPO / 'level_generation/projects/hesper_hive/tools/slot.sh', '6', REPO / 'tools/run_game.sh',
                        '--isolated', f'k7a_{setting}', '--binary', REPO / 'build-hesper/game/openyamm', '--assets', ROOT,
                        '--world', 'mm6', '--map', map_name, '--position', *map(str, origin), '--yaw-radians', str(yaw),
                        '--pitch-degrees', '0', '--set', 'debug.actor_models=true', '--set', 'debug.immortal=true',
                        '--set', f'debug.screenshot_tour_path={tour}', '--warmup', '2', '--seconds', '70'],
                       check=True, cwd=REPO, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=stream, stderr=stream)
    path = re.search(r'^Isolated run: (.+)$', record.read_text(), re.MULTILINE)
    log = Path(path[1]) / 'game.log'
    shutil.copy2(log, directory / 'game.log')
    text = log.read_text()
    bad = [l for l in text.splitlines() if 'model load failed' in l or 'Held item not shown' in l or 'not found' in l]
    print(setting, 'lua ok', text.count('Screenshot tour console: Lua ran.'), 'problems', bad[:5])
    for i, shot in enumerate(shots, 1):
        p = directory / f'{i:02d}-{shot["name"]}.png'
        print(p, p.is_file() and p.stat().st_mtime_ns > start)


if __name__ == '__main__':
    for s in sys.argv[1:] or STAGES:
        capture(s)
