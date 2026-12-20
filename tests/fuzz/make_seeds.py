#!/usr/bin/env python3
"""Seeds for the fuzz targets that have none committed in corpus/ (README.md, "Seeds on a clean checkout").

Writes <out>/<target>/ for odm, outdoor_lighting, lamps, nav, render and save, from files a clean checkout has:

- odm, outdoor_lighting, lamps: shipped files (the maps the harnesses read their companions against by default, so the
  seeds match them) and the example mod's outdoor map;
- nav, render: written here, one well-formed header and records for bmodel 0's first faces (the harness sets the
  geometry hash and counts to its map's; records the map does not have are refused, as the fuzzer's own are);
- save: a new MM7 game saved by a headless scenario run of the game (`--game`, default build/game/openyamm; under
  tools/heavy.sh 6), skipped with --no-save.

Usage: tests/fuzz/make_seeds.py [--out output/fuzz_seeds] [--game build/game/openyamm] [--no-save]
Then fuzz with both folders: the scratch corpus first, then tests/fuzz/corpus/<target> or <out>/<target>.
"""

import argparse
import pathlib
import shutil
import struct
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]

# Shipped files per target; the first of each is the companion's default map in the harness (FuzzOutdoorMap.h,
# FuzzLamps.cpp), so its seed passes the identity checks.
COPIED = {
    'odm': ['assets_dev/worlds/mm8/maps/out07.odm',
            'examples/mods/bloodmoon_isle/mods/bloodmoon_isle/maps/bloodmoonisle.odm'],
    'outdoor_lighting': ['assets_dev/worlds/mm8/maps/out07.lighting'],
    'lamps': ['assets_dev/worlds/hesper/maps/hh_cinder.lamps'],
}

# The records written for nav and render: bmodel 0, faces 0..N-1.
RECORD_FACES = 8


def header(magic, record_size, extra, count):
    # magic(8) version(4) header size(4) record size(4) flags-or-cell(4) geometry hash(8) bmodels(4) faces(4)
    # record count(4) reserved(4): 48 bytes; hash and counts are stamped by the harness.
    return magic + struct.pack('<IIII', 1, 48, record_size, extra) + struct.pack('<QIIII', 0, 0, 0, count, 0)


def nav_seed():
    data = header(b'OYMNAV1\0', 24, 0, RECORD_FACES)
    for face in range(RECORD_FACES):
        source_key = face  # bmodel 0 << 32 | face
        kind = 0  # Floor
        flags = 0x01  # walkable
        # Every second facet merges into the one before it (offset 1), as cooked floors do.
        merge = 1 if face % 2 == 1 else 0
        data += struct.pack('<QIII', source_key, 0, face, 0) + struct.pack('<BBH', kind, flags, merge)
    return data


def render_seed():
    data = header(b'OYMREN1\0', 24, 512, RECORD_FACES)
    for face in range(RECORD_FACES):
        data += struct.pack('<QIIhhI', face, 0, face, face % 3, face // 3, 0)
    return data


def write_save(out_dir, game):
    out_dir.mkdir(parents=True, exist_ok=True)
    save_path = (out_dir / 'mm7_new_game.oysav').resolve()
    scenario = out_dir / 'make_save_seed.yml'
    scenario.write_text(
        'id: fuzz.save_seed\n'
        'title: "A new MM7 game saved as the save fuzz target\'s seed (tests/fuzz/make_seeds.py)"\n'
        'world: mm7\n'
        'mode: faithful\n'
        'steps:\n'
        '  - new_game_flow: {start_map: out09.odm}\n'
        '  - advance_runtime: {seconds: 0.5}\n'
        f'  - save_game: {{name: seed, path: "{save_path}"}}\n')
    command = [str(ROOT / 'tools/heavy.sh'), '6', 'timeout', '600', str(game), '--headless-run-scenario',
               str(scenario.resolve()), '--scenario-no-color']
    log = out_dir / 'make_save_seed.log'
    with open(log, 'w') as output:
        result = subprocess.run(command, cwd=ROOT, stdout=output, stderr=subprocess.STDOUT)
    scenario.unlink()
    if result.returncode != 0 or not save_path.is_file():
        print(f'save: the game run failed (exit {result.returncode}); see {log}', file=sys.stderr)
        return False
    log.unlink()
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--out', default=str(ROOT / 'output/fuzz_seeds'))
    parser.add_argument('--game', default=str(ROOT / 'build/game/openyamm'))
    parser.add_argument('--no-save', action='store_true')
    args = parser.parse_args()
    out = pathlib.Path(args.out)
    ok = True

    for target, files in COPIED.items():
        folder = out / target
        folder.mkdir(parents=True, exist_ok=True)
        for relative in files:
            source = ROOT / relative
            if not source.is_file():
                print(f'{target}: missing {relative}', file=sys.stderr)
                ok = False
                continue
            shutil.copyfile(source, folder / source.name)

    for target, data in (('nav', nav_seed()), ('render', render_seed())):
        folder = out / target
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f'bmodel0_faces.{target}').write_bytes(data)

    if not args.no_save:
        ok = write_save(out / 'save', pathlib.Path(args.game)) and ok

    for folder in sorted(path for path in out.iterdir() if path.is_dir()):
        names = sorted(path.name for path in folder.iterdir())
        print(f'{folder}: {", ".join(names)}')

    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
