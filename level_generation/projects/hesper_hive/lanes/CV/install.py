#!/usr/bin/env python3
"""Lane CV: install only CV's world files into assets_dev/worlds/hesper (copy and rename, as lane BL did), never a
full build.py sync (it would push other lanes' pending files). Run under the install lock:

    flock output/hesper_hive/world_install.lock python3 lanes/CV/install.py [--check]

Each table is installed only when its difference from the installed copy is CV's rows alone (object 23010, sounds
60312-60313, item 11202); otherwise it stops and names the foreign lines. The two WAVs are copied and added to the
package list (worlds/hesper/.package_files) as build.py would. The engine's effect data (projectile_library.yml,
projectiles.yml `objects`) is already in assets_dev. Afterwards `build.py --check` must list no CV file.
"""
import argparse
import difflib
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
REPO = PROJECT.parents[2]
WORLD_SOURCE = PROJECT / 'world'
PACKAGE = REPO / 'assets_dev/worlds/hesper'
SOUNDS = REPO / 'level_generation/sounds/hh_cv/out'
# file: the tokens one of CV's changed lines carries (first cell of a table row, or a YAML key)
TABLES = {
    'data_tables/object_descriptors.txt': ('HH cannon fireball\t', 'HH cannon plasma orb\t'),
    'data_tables/sounds.txt': ('hh_cannon_shot\t', 'hh_cannon_blast\t'),
    'data_tables/items.txt': ('11202\t',),
    'monster_projectiles.yml': ('  HHCannonOrb:', '  11202:', '  # Lane KL', '  # Lane CV', '  # orb and',
                                '  # impact sound', '  # Its shot'),
}
WAVS = {'audio/hesper/hh_cannon_shot.wav': SOUNDS / 'hh_cannon_shot/hh_cannon_shot.wav',
        'audio/hesper/hh_cannon_blast.wav': SOUNDS / 'hh_cannon_blast/hh_cannon_blast.wav'}


def foreign_lines(relative, tokens):
    old = (PACKAGE / relative).read_text().splitlines()
    new = (WORLD_SOURCE / relative).read_text().splitlines()
    changed = [line[1:] for line in difflib.unified_diff(old, new, lineterm='', n=0)
               if line[:1] in '+-' and not line.startswith(('+++', '---'))]
    return [line for line in changed if not line.startswith(tokens)]


def install(target, source, check):
    if target.exists() and target.read_bytes() == source.read_bytes():
        return False
    if not check:
        temporary = target.with_name(target.name + '.cv.tmp')
        shutil.copyfile(source, temporary)
        temporary.chmod(0o644)
        temporary.replace(target)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='say what would be installed; write nothing')
    args = parser.parse_args()
    subprocess.run([sys.executable, str(WORLD_SOURCE / 'tools/build_world.py')], check=True, cwd=REPO,
                   stdout=subprocess.DEVNULL)
    for relative, tokens in TABLES.items():
        foreign = foreign_lines(relative, tokens)
        if foreign:
            raise SystemExit(f'{relative}: lines that are not CV\'s differ; install by hand:\n  ' + '\n  '.join(foreign))
    done = []
    for relative in TABLES:
        if install(PACKAGE / relative, WORLD_SOURCE / relative, args.check):
            done.append(relative)
    for relative, source in WAVS.items():
        if install(PACKAGE / relative, source, args.check):
            done.append(relative)
    listing = PACKAGE / '.package_files'
    names = set(listing.read_text().split('\n')) - {''}
    missing = sorted(set(WAVS) - names)
    if missing and not args.check:
        temporary = listing.with_name(listing.name + '.cv.tmp')
        temporary.write_text('\n'.join(sorted(names | set(WAVS))) + '\n')
        temporary.replace(listing)
    print(('would install: ' if args.check else 'installed: ') + (', '.join(dict.fromkeys(done + missing)) or 'nothing'))
    if not args.check:
        result = subprocess.run([sys.executable, str(PROJECT / 'build.py'), '--check'], cwd=REPO,
                                capture_output=True, text=True)
        pending = [line for line in result.stdout.splitlines() if line.startswith(('would', 'write'))]
        ours = [line for line in pending if any(name in line for name in list(TABLES) + list(WAVS)
                                                + ['effects/projectiles.yml'])]
        print('build.py --check still lists:\n  ' + ('\n  '.join(pending) or '(nothing)'))
        if ours:
            raise SystemExit('CV files still pending: ' + '; '.join(ours))


if __name__ == '__main__':
    main()
