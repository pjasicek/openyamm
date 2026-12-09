#!/usr/bin/env python3
"""Install the Arcane school sounds, v2 (the installer since 2026-12-08; it supersedes
level_generation/sounds/arcane_school_20261207/install.py).

    python3 -I level_generation/sounds/arcane_school_v2_20261208/install.py [--check] [--format pcm|adpcm]

For every name of NAMES whose mix exists (mix/<name>.wav, written by mix.py at 48 kHz stereo):

- assets_dev/engine/audio/<name>.wav: by default 16-bit PCM at 48 kHz, stereo as mixed (the engine mixes at 48 kHz
  stereo, engine/AudioSystem.cpp, so it plays the file unconverted). `--format adpcm` writes IMA ADPCM at 48 kHz
  instead (a quarter of the size; README.md says why PCM was chosen). A loop needs no padding in PCM; in ADPCM it is
  first resampled to whole ADPCM blocks so SDL adds no gap per repeat.
- engine/data_tables/sounds.txt gets the rows in one block, ids 47001 upwards in NAMES order (the order of v1, so ids
  47001-47019 keep their names, then 47020 arcane_arrow_cast and 47021 arcane_arrow_impact); the block is rewritten
  on every run (47000-47099 is reserved for Arcane).

The engine finds a sound by its file name anywhere in the merged audio tree, so a name another audio folder already
ships is refused. Files are written as a temporary file and renamed (assets_dev files may share their inode with
hard-link play roots: the rename gives ours a new inode and leaves the other trees alone). --check only reports what
would change.
"""
import argparse
import io
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
AUDIO = REPO / 'assets_dev/engine/audio'
TABLE = REPO / 'assets_dev/engine/data_tables/sounds.txt'
BLOCK_COMMENT = '/Arcane school sounds (level_generation/sounds/arcane_school_v2_20261208/install.py)'
OLD_COMMENTS = ('/Arcane school sounds (level_generation/sounds/arcane_school_20261207/install.py)', BLOCK_COMMENT)
ID_BASE = 47001
ID_END = 47099
ADPCM_BLOCK_BYTES = 1024
NAMES = ['arcane_force_wave', 'arcane_silence', 'arcane_mark', 'arcane_reaver_cast', 'arcane_reaver_impact',
         'arcane_missiles_charge', 'arcane_missile_launch', 'arcane_missile_impact', 'arcane_rune_place',
         'arcane_rune_detonate', 'arcane_power_draw', 'arcane_cage_cast', 'arcane_cage_break', 'arcane_mana_storm',
         'time_stop_cast', 'time_stop_loop', 'time_stop_tick', 'time_stop_tick_final', 'time_stop_end',
         'arcane_arrow_cast', 'arcane_arrow_impact']
LOOPS = {'time_stop_loop'}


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
    with tempfile.TemporaryDirectory(dir=REPO / 'build') as folder:
        target = Path(folder) / 'pcm.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(source), '-map_metadata', '-1', '-ar', '48000',
                        '-c:a', 'pcm_s16le', '-fflags', '+bitexact', '-flags', '+bitexact', str(target)], check=True)
        return target.read_bytes()


def whole_blocks(data):
    import numpy as np
    from scipy.io import wavfile
    from scipy.signal import resample
    rate, samples = wavfile.read(io.BytesIO(data))
    channels = 1 if samples.ndim == 1 else samples.shape[1]
    block = (ADPCM_BLOCK_BYTES - 4 * channels) * 8 // (4 * channels) + 1
    frames = -(-len(samples) // block) * block
    if frames == len(samples):
        return data
    audio = resample(samples.astype(np.float64), frames, axis=0)
    out = io.BytesIO()
    wavfile.write(out, rate, np.clip(np.round(audio), -32768, 32767).astype(np.int16))
    return out.getvalue()


def adpcm(data):
    with tempfile.TemporaryDirectory(dir=REPO / 'build') as folder:
        target = Path(folder) / 'adpcm.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'wav', '-i', 'pipe:0', '-map_metadata', '-1',
                        '-fflags', '+bitexact', '-flags', '+bitexact', '-c:a', 'adpcm_ima_wav',
                        '-block_size', str(ADPCM_BLOCK_BYTES), str(target)],
                       input=data, check=True)
        return target.read_bytes()


def other_names():
    names = set()
    for root in [AUDIO] + sorted((REPO / 'assets_dev/worlds').glob('*/audio')):
        for path in root.rglob('*.wav'):
            names.add(path.stem.lower())
    return names


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--format', choices=('pcm', 'adpcm'), default='pcm')
    args = parser.parse_args()
    installed = []
    for name in NAMES:
        source = HERE / 'mix' / f'{name}.wav'
        if not source.exists():
            sys.exit(f'{name}: no mix (run mix.py); the ids are positional, so every sound must be there')
        installed.append((name, source))
    if ID_BASE + len(installed) - 1 > ID_END:
        sys.exit('too many sounds for the id block')

    ours = {name for name, _ in installed}
    existing = {path.stem.lower() for path in AUDIO.glob('*.wav') if path.stem.lower() in ours}
    clashes = (other_names() - existing) & ours
    if clashes:
        sys.exit('names already shipped elsewhere: ' + ', '.join(sorted(clashes)))

    rows = []
    for index, (name, source) in enumerate(installed):
        data = pcm(source)
        if args.format == 'adpcm':
            data = adpcm(whole_blocks(data) if name in LOOPS else data)
        write_atomic(AUDIO / f'{name}.wav', data, args.check)
        rows.append(f'{name}\t{ID_BASE + index}\tswap\t0\t')

    lines = TABLE.read_text(newline='').split('\n')
    kept = []
    for line in lines:
        cells = line.split('\t')
        if line in OLD_COMMENTS:
            continue
        if len(cells) > 1 and cells[1].isdigit() and ID_BASE <= int(cells[1]) <= ID_END:
            continue
        kept.append(line)
    insert_at = 0
    for index, line in enumerate(kept):
        cells = line.split('\t')
        if not line.startswith('/') and len(cells) > 1 and cells[1].isdigit() and int(cells[1]) < ID_BASE:
            insert_at = index + 1
    block = [BLOCK_COMMENT] + rows
    write_atomic(TABLE, '\n'.join(kept[:insert_at] + block + kept[insert_at:]).encode(), args.check)
    for row in rows:
        print(row.rstrip('\t').replace('\t', ' '))


if __name__ == '__main__':
    main()
