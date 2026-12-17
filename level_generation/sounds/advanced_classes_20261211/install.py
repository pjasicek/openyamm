#!/usr/bin/env python3
"""Install the Barbarian's and the Jarl's sounds into the engine package.

    python3 -I level_generation/sounds/advanced_classes_20261211/install.py [--check]

For every job of jobs.yml (its processed pick, out/<job>/<job>.wav: `choice` in picks.yml, else the automatic pick):

- the pick becomes assets_dev/engine/audio/advanced_classes/<job>.wav, 16-bit PCM at 48 kHz mono as processed
  (positional sounds; the Arcane v2 set is PCM at 48 kHz too);
- engine/data_tables/sounds.txt gets the rows in one block, ids 47201 upwards in jobs.yml order (47200-47299 is
  reserved for the advanced classes; the block is rewritten on every run);
- the class abilities' rows (layers/advanced_classes/spells.append.txt) take their cast sounds in the Spell Sound ID
  column (SPELL_SOUNDS; 162 Whirlwind has none: its loop starts with its first spin, which is its cast); nothing else
  in that file changes. A missing row stops the install before anything is written (rows are never appended here).
- a file in the target folder that no job installs any more is removed (Fire Rune's two, 2026-12-11).

The engine finds a sound by its file name anywhere in the merged audio tree, so a name another audio folder already
ships is refused. Files are written as a temporary file and renamed (assets_dev files may share their inode with
hard-link play roots). --check only reports what would change.

Two jobs do not install their ElevenLabs pick (user, 2026-12-11):
- Cleave's cast plays the sound the game already has for Cleave, the solo talent's `talent_cleave`
  (engine/audio/solo_talents/): its sounds.txt row names that file and nothing is copied (REUSED).
- Thunderclap's cast is the user's supplied `supplied/ThunderclapCaster.wav`, converted with ffmpeg to the same
  16-bit PCM at 48 kHz mono, one sound per cast (SUPPLIED).

Thunder Bolt replaced Fire Rune (2026-12-11; ADVANCED_CLASSES_IMPLEMENTATION.md, "The Jarl's Runes page"): Fire Rune's
two jobs keep their places, so their ids, and install supplied Warcraft III recordings under new names (RENAMED):
47204 `runes_thunder_bolt_launch` (`StormBoltLaunch.wav`, no voice line, its first second kept with a 0.3 s fade out, 7 dB louder: it peaks at -7.6 dB, the casts near -1)
and 47207 `runes_thunder_bolt_impact` (`ThunderBoltMissileDeath.wav`, whole). The user's later picks, also SUPPLIED:
Frenzy's cast `BerzerkerCaster.wav` (the Berserk self-buff, 2.1 s, no voice line) and Whirlwind's sound
`HeroBlademasterWhirlwind.wav`, which the game loops for the whole spin: its seam is crossfaded here (`loop_crossfade`:
the last 60 ms faded into the first, the loop that much shorter), so it repeats without a click. Their ElevenLabs takes
stay in out/ as the record. `supplied_spectra.py` draws the supplied files (review/supplied_spectra.png).
"""
import argparse
import io
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import yaml
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
AUDIO = REPO / 'assets_dev/engine/audio'
TARGET = AUDIO / 'advanced_classes'
TABLE = REPO / 'assets_dev/engine/data_tables/sounds.txt'
SPELLS = REPO / 'assets_dev/engine/layers/advanced_classes/spells.append.txt'
BLOCK_COMMENT = '/Advanced classes sounds (level_generation/sounds/advanced_classes_20261211/install.py)'
ID_BASE = 47201
ID_END = 47299
# Spell row -> the job whose sound is its Spell Sound ID (ID_BASE + the job's place in jobs.yml).
SPELL_SOUNDS = {155: 'fury_cleave_cast', 156: 'fury_second_wind_cast', 157: 'fury_frenzy_cast',
                158: 'runes_thunder_rune_cast', 159: 'runes_thunder_bolt_launch', 160: 'runes_thunderclap_cast',
                161: 'fury_terrify_cast', 162: None}
# Job -> the name it installs under (Fire Rune's two jobs became Thunder Bolt's sounds; their ElevenLabs takes in out/
# keep the jobs' names).
RENAMED = {'runes_fire_rune_cast': 'runes_thunder_bolt_launch', 'rune_fire_hit': 'runes_thunder_bolt_impact'}
SOUND_COLUMN = 19
# Job -> a sound the engine already ships (its row in sounds.txt names that file instead).
REUSED = {'fury_cleave_cast': 'talent_cleave'}
# Job -> a supplied recording installed under the job's name in place of the ElevenLabs pick.
# filter: an ffmpeg audio filter applied after the conversion; loop_crossfade: milliseconds of the end faded into the
# start for a sound the game loops.
SUPPLIED = {
    'runes_thunderclap_cast': {'path': HERE / 'supplied' / 'ThunderclapCaster.wav'},
    'runes_thunder_bolt_launch': {'path': HERE / 'supplied' / 'StormBoltLaunch.wav',
                                  'filter': 'atrim=0:1.0,afade=t=out:st=0.7:d=0.3,volume=7dB'},
    'runes_thunder_bolt_impact': {'path': HERE / 'supplied' / 'ThunderBoltMissileDeath.wav'},
    'fury_frenzy_cast': {'path': HERE / 'supplied' / 'BerzerkerCaster.wav'},
    'fury_whirlwind_spin': {'path': HERE / 'supplied' / 'HeroBlademasterWhirlwind.wav', 'loop_crossfade': 60},
}


def converted(supplied):
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / 'out.wav'
        command = ['ffmpeg', '-v', 'error', '-y', '-i', str(supplied['path']), '-ac', '1', '-ar', '48000']
        if 'filter' in supplied:
            command += ['-af', supplied['filter']]
        command += ['-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', str(target)]
        subprocess.run(command, check=True)
        data = target.read_bytes()
    if 'loop_crossfade' in supplied:
        data = crossfaded_loop(data, supplied['loop_crossfade'])
    return data


def crossfaded_loop(data, milliseconds):
    """The last `milliseconds` faded (equal power) into the first ones and dropped: played over and over, the end runs
    into the start with no step."""
    rate, samples = wavfile.read(io.BytesIO(data))
    samples = samples.astype(np.float64)
    count = int(rate * milliseconds / 1000)
    fade = np.linspace(0.0, 1.0, count)
    head = samples[:count] * np.sin(fade * np.pi / 2) + samples[-count:] * np.cos(fade * np.pi / 2)
    loop = np.concatenate([head, samples[count:-count]])
    out = io.BytesIO()
    wavfile.write(out, rate, np.clip(np.round(loop), -32768, 32767).astype(np.int16))
    return out.getvalue()


def write_atomic(path, data, check):
    if path.exists() and path.read_bytes() == data:
        return
    print(('would write ' if check else 'wrote ') + str(path.relative_to(REPO)))
    if check:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.tmp')
    temp.write_bytes(data)
    temp.chmod(0o644)
    temp.replace(path)


def sounds_table(names):
    text = TABLE.read_bytes().decode('utf-8')
    newline = '\r\n' if '\r\n' in text else '\n'
    lines = text.split(newline)
    kept = []
    for line in lines:
        fields = line.split('\t')
        if line == BLOCK_COMMENT:
            continue
        if len(fields) > 1 and fields[1].strip().isdigit() and ID_BASE - 1 <= int(fields[1]) <= ID_END:
            continue
        kept.append(line)
    while kept and kept[-1] == '':
        kept.pop()
    block = [BLOCK_COMMENT] + [f'{name}\t{ID_BASE + index}\tswap\t0\t' for index, name in enumerate(names)]
    return (newline.join(kept + block) + newline).encode('utf-8')


def spells_table(names):
    sound_ids = {}
    for spell, job in SPELL_SOUNDS.items():
        if job is None:
            sound_ids[spell] = 0
            continue
        if job not in names:
            sys.exit(f'spell {spell}: job {job} is not in jobs.yml')
        sound_ids[spell] = ID_BASE + names.index(job)
    text = SPELLS.read_bytes().decode('utf-8')
    newline = '\r\n' if '\r\n' in text else '\n'
    lines = text.split(newline)
    found = set()
    for index, line in enumerate(lines):
        fields = line.split('\t')
        if not fields[0].strip().isdigit():
            continue
        spell = int(fields[0])
        if spell in sound_ids:
            if spell in found:
                sys.exit(f'spell {spell} has two rows in {SPELLS.relative_to(REPO)}')
            if len(fields) <= SOUND_COLUMN:
                sys.exit(f'spell {spell}: no sound column')
            fields[SOUND_COLUMN] = str(sound_ids[spell])
            lines[index] = '\t'.join(fields)
            found.add(spell)
    missing = sorted(set(sound_ids) - found)
    if missing:
        sys.exit(f"spell row{'s' if len(missing) > 1 else ''} {', '.join(map(str, missing))} missing from "
                 f'{SPELLS.relative_to(REPO)}: add the row first (this installer only sets the sound column); '
                 'nothing was written')
    return newline.join(lines).encode('utf-8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    jobs = yaml.safe_load((HERE / 'jobs.yml').read_text())['jobs']
    names = [RENAMED.get(job.get('output', job['id']), job.get('output', job['id'])) for job in jobs]
    header = (REPO / 'assets_dev/engine/data_tables/spells.txt').read_text().split('\n')[0].split('\t')
    if header[SOUND_COLUMN].strip() != 'Spell Sound ID':
        sys.exit(f'spells.txt column {SOUND_COLUMN} is {header[SOUND_COLUMN]!r}, not the Spell Sound ID')
    spells = spells_table(names)      # first: a missing spell row stops the install before anything is written
    rows = []
    for name in names:
        if name in REUSED:
            reused = REUSED[name]
            if not list(AUDIO.rglob(f'{reused}.wav')):
                sys.exit(f'{reused}.wav (reused for {name}) is not shipped')
            stale = TARGET / f'{name}.wav'
            if stale.exists():
                print(('would remove ' if args.check else 'removed ') + str(stale.relative_to(REPO)))
                if not args.check:
                    stale.unlink()
            rows.append(reused)
            continue
        clashes = [path for path in AUDIO.rglob(f'{name}.wav') if path.parent != TARGET]
        if clashes:
            sys.exit(f'{name}.wav is already shipped at {clashes[0]}')
        if name in SUPPLIED:
            if not SUPPLIED[name]['path'].exists():
                sys.exit(f"missing supplied sound {SUPPLIED[name]['path']}")
            data = converted(SUPPLIED[name])
        else:
            source = HERE / 'out' / name / f'{name}.wav'
            if not source.exists():
                sys.exit(f'missing processed pick {source}')
            data = source.read_bytes()
        write_atomic(TARGET / f'{name}.wav', data, args.check)
        rows.append(name)
    for stale in sorted(TARGET.glob('*.wav')):
        if stale.stem not in rows:
            print(('would remove ' if args.check else 'removed ') + str(stale.relative_to(REPO)))
            if not args.check:
                stale.unlink()
    write_atomic(TABLE, sounds_table(rows), args.check)
    write_atomic(SPELLS, spells, args.check)


if __name__ == '__main__':
    main()
