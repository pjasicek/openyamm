#!/usr/bin/env python3
"""Install the Arcane school sounds into the engine package (v1, SUPERSEDED: do not run).

SUPERSEDED on 2026-12-08 by level_generation/sounds/arcane_school_v2_20261208/install.py, which installs the v2 set
(layered mixes at 48 kHz stereo, ids 47001-47021). Running this would put the thin v1 picks back at 22 050 Hz mono
and drop 47020/47021 from sounds.txt. Kept as the record of how v1 was installed.

    python3 -I level_generation/sounds/arcane_school_20261207/install.py [--check]

For every job of jobs.yml whose pick is processed (picks.yml `choice`, else `picked`, in out/<job>/):

- the pick becomes assets_dev/engine/audio/<job>.wav, IMA ADPCM at 22 050 Hz mono like the engine's spell sounds
  (the picks in out/ stay 16-bit PCM); a loop is first resampled to whole ADPCM blocks so SDL adds no gap per repeat;
- engine/data_tables/sounds.txt gets the rows in one block, ids 47001 upwards in jobs.yml order (the block is
  rewritten on every run; 47000-47099 is clear of the engine's rows and of the world ranges from 50000).

The engine finds a sound by its file name anywhere in the merged audio tree, so a name another audio folder already
ships is refused. Files are written as a temporary file and renamed (assets_dev files may share their inode with
hard-link play roots). --check only reports what would change.
"""
import argparse
import io
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
AUDIO = REPO / 'assets_dev/engine/audio'
TABLE = REPO / 'assets_dev/engine/data_tables/sounds.txt'
BLOCK_COMMENT = '/Arcane school sounds (level_generation/sounds/arcane_school_20261207/install.py)'
ID_BASE = 47001
ID_END = 47099
ADPCM_BLOCK_BYTES = 512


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


def mono_22k(source):
    # Through a file: a WAV written to a pipe carries no sizes in its header.
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / 'mono.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(source), '-map_metadata', '-1', '-ac', '1',
                        '-ar', '22050', '-c:a', 'pcm_s16le', '-fflags', '+bitexact', '-flags', '+bitexact',
                        str(target)], check=True)
        return target.read_bytes()


def whole_blocks(data):
    import numpy as np
    from scipy.io import wavfile
    from scipy.signal import resample
    rate, samples = wavfile.read(io.BytesIO(data))
    block = (ADPCM_BLOCK_BYTES - 4) * 2 + 1
    frames = -(-len(samples) // block) * block
    if frames == len(samples):
        return data
    audio = resample(samples.astype(np.float64), frames)
    out = io.BytesIO()
    wavfile.write(out, rate, np.clip(np.round(audio), -32768, 32767).astype(np.int16))
    return out.getvalue()


def adpcm(data):
    with tempfile.TemporaryDirectory() as folder:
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
    args = parser.parse_args()
    jobs = yaml.safe_load((HERE / 'jobs.yml').read_text())
    jobs = jobs['jobs'] if isinstance(jobs, dict) else jobs
    picks = yaml.safe_load((HERE / 'picks.yml').read_text()) or {}
    installed = []
    for job in jobs:
        name = job['id']
        pick = (picks.get(name) or {}).get('choice') or (picks.get(name) or {}).get('picked')
        source = HERE / 'out' / name / f'{name}.wav'
        if not pick or not source.exists():
            print(f'{name}: not processed, left out')
            continue
        installed.append((name, source, bool(job.get('loop'))))
    if ID_BASE + len(installed) - 1 > ID_END:
        sys.exit('too many sounds for the id block')

    ours = {name for name, _, _ in installed}
    existing = {path.stem.lower() for path in AUDIO.glob('*.wav') if path.stem.lower() in ours}
    clashes = (other_names() - existing) & ours
    if clashes:
        sys.exit('names already shipped elsewhere: ' + ', '.join(sorted(clashes)))

    rows = []
    for index, (name, source, loop) in enumerate(installed):
        data = mono_22k(source)
        if loop:
            data = whole_blocks(data)
        write_atomic(AUDIO / f'{name}.wav', adpcm(data), args.check)
        rows.append(f'{name}\t{ID_BASE + index}\tswap\t0\t')

    lines = TABLE.read_text(newline='').split('\n')
    kept = []
    for line in lines:
        cells = line.split('\t')
        if line == BLOCK_COMMENT:
            continue
        if len(cells) > 1 and cells[1].isdigit() and ID_BASE <= int(cells[1]) <= ID_END:
            continue
        kept.append(line)
    insert_at = 0
    for index, line in enumerate(kept):
        cells = line.split('\t')
        if not line.startswith('/') and len(cells) > 1 and cells[1].isdigit() and int(cells[1]) < ID_BASE:
            insert_at = index + 1
    block = [BLOCK_COMMENT] + rows if rows else []
    write_atomic(TABLE, '\n'.join(kept[:insert_at] + block + kept[insert_at:]).encode(), args.check)
    for row in rows:
        print(row.rstrip('\t').replace('\t', ' '))


if __name__ == '__main__':
    main()
