#!/usr/bin/env python3
"""Install the Arcane v3 sounds: the offensive missiles and Time Stop's cast (only these ids; the other Arcane
sounds stay as v2 installed them).

    python3 -I level_generation/sounds/arcane_school_v3_20261209/install.py [--check]

- assets_dev/engine/audio/<name>.wav for the six redone missile sounds, time_stop_cast (47015, its impact at
  0.12 s: time_stop.py, moments.py) and the channel loop: 16-bit PCM, 48 kHz, stereo as mixed (mix/<name>.wav; the
  engine mixes at 48 kHz stereo, so it plays them unconverted). The ids and names of the redone sounds are unchanged
  (sounds.txt rows 47006, 47007, 47008, 47011, 47015, 47020, 47021), so the engine needs nothing new.
- engine/data_tables/sounds.txt gets one new row, 47022 arcane_missiles_channel (the held channel loop), right after
  47021 in the Arcane block; nothing else in the table changes.

Files are written as a temporary file and renamed (assets_dev files may share their inode with hard-link play
roots: the rename gives ours a new inode and leaves the other trees alone). snapshot_old.py must have kept the v2
files first. --check only reports what would change.

Note: v2's install.py rewrites the whole block 47001-47099 from v2's mixes; run after it, it would put the v2 files
back and drop 47022. Rerun this one after it if that ever happens.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
AUDIO = REPO / 'assets_dev/engine/audio'
TABLE = REPO / 'assets_dev/engine/data_tables/sounds.txt'
SOUNDS = {'arcane_missiles_charge': 47006, 'arcane_missile_launch': 47007, 'arcane_missile_impact': 47008,
          'arcane_power_draw': 47011, 'arcane_arrow_cast': 47020, 'arcane_arrow_impact': 47021,
          'time_stop_cast': 47015}
NEW = {'arcane_missiles_channel': 47022}
AFTER_ID = 47021


def write_atomic(path, data, check):
    if path.exists() and path.read_bytes() == data:
        return
    print(('would write ' if check else 'wrote ') + str(path.relative_to(REPO)))
    if check:
        return
    temp = path.with_name(path.name + '.tmp')
    temp.write_bytes(data)
    temp.chmod(0o644)
    temp.replace(path)


def pcm(source):
    """The mix as a clean 16-bit PCM WAV at 48 kHz (no metadata chunks)."""
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / 'pcm.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(source), '-map_metadata', '-1', '-ar', '48000',
                        '-c:a', 'pcm_s16le', '-fflags', '+bitexact', '-flags', '+bitexact', str(target)], check=True)
        return target.read_bytes()


def shipped_elsewhere(name):
    roots = [AUDIO] + sorted((REPO / 'assets_dev/worlds').glob('*/audio'))
    return [path for root in roots for path in root.rglob('*.wav')
            if path.stem.lower() == name and path != AUDIO / f'{name}.wav']


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for name in SOUNDS:
        if not (HERE / 'old_installed' / f'{name}.wav').exists():
            sys.exit(f'{name}: the v2 file is not kept yet (run snapshot_old.py first)')
    for name in list(SOUNDS) + list(NEW):
        if not (HERE / 'mix' / f'{name}.wav').exists():
            sys.exit(f'{name}: no mix (run mix.py)')
    for name in NEW:
        clashes = shipped_elsewhere(name)
        if clashes:
            sys.exit(f'{name} is already shipped elsewhere: {clashes}')

    lines = TABLE.read_text(newline='').split('\n')
    rows = {int(line.split('\t')[1]): line.split('\t')[0] for line in lines
            if not line.startswith('/') and len(line.split('\t')) > 1 and line.split('\t')[1].isdigit()}
    for name, sound_id in SOUNDS.items():
        if rows.get(sound_id) != name:
            sys.exit(f'sounds.txt: id {sound_id} is {rows.get(sound_id)!r}, expected {name}')

    for name in list(SOUNDS) + list(NEW):
        write_atomic(AUDIO / f'{name}.wav', pcm(HERE / 'mix' / f'{name}.wav'), args.check)

    changed = False
    for name, sound_id in NEW.items():
        row = f'{name}\t{sound_id}\tswap\t0\t'
        if row in lines:
            continue
        if sound_id in rows:
            sys.exit(f'sounds.txt: id {sound_id} is taken by {rows[sound_id]}')
        at = next(index for index, line in enumerate(lines)
                  if len(line.split('\t')) > 1 and line.split('\t')[1] == str(AFTER_ID))
        lines.insert(at + 1, row)
        changed = True
        print(f'row {sound_id} {name} after {AFTER_ID}')
    if changed:
        write_atomic(TABLE, '\n'.join(lines).encode(), args.check)


if __name__ == '__main__':
    main()
