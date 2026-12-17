#!/usr/bin/env python3
"""Install the Summoner's sounds into the engine package.

    python3 -I level_generation/sounds/summoner_20261211/install.py [--check]

For every job of jobs.yml (its processed pick, out/<job>/<job>.wav: `choice` in picks.yml, else the automatic pick):

- the pick becomes assets_dev/engine/audio/summoner/<job>.wav, 16-bit PCM at 48 kHz mono as processed (positional
  sounds; the Arcane v2 set is PCM at 48 kHz too);
- engine/data_tables/sounds.txt gets the rows in one block, ids 47101 upwards in jobs.yml order (47100-47199 is
  reserved for the Summoner; the block is rewritten on every run);
- the Summoning spells' rows (layers/summoner/spells.append.txt, 144-154) take their cast sounds (the first eleven
  jobs, in spell order) in the Spell Sound ID column; nothing else in that file changes.

The engine finds a sound by its file name anywhere in the merged audio tree, so a name another audio folder already
ships is refused. Files are written as a temporary file and renamed (assets_dev files may share their inode with
hard-link play roots). --check only reports what would change.
"""
import argparse
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
AUDIO = REPO / 'assets_dev/engine/audio'
TARGET = AUDIO / 'summoner'
TABLE = REPO / 'assets_dev/engine/data_tables/sounds.txt'
SPELLS = REPO / 'assets_dev/engine/layers/summoner/spells.append.txt'
BLOCK_COMMENT = '/Summoner sounds (level_generation/sounds/summoner_20261211/install.py)'
ID_BASE = 47101
ID_END = 47199
FIRST_SPELL = 144
SPELL_COUNT = 11
SOUND_COLUMN = 19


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
    text = SPELLS.read_bytes().decode('utf-8')
    newline = '\r\n' if '\r\n' in text else '\n'
    lines = text.split(newline)
    for index, line in enumerate(lines):
        fields = line.split('\t')
        if not fields[0].strip().isdigit():
            continue
        spell = int(fields[0])
        if FIRST_SPELL <= spell < FIRST_SPELL + SPELL_COUNT:
            if len(fields) <= SOUND_COLUMN:
                sys.exit(f'spell {spell}: no sound column')
            fields[SOUND_COLUMN] = str(ID_BASE + spell - FIRST_SPELL)
            lines[index] = '\t'.join(fields)
    return newline.join(lines).encode('utf-8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    jobs = yaml.safe_load((HERE / 'jobs.yml').read_text())['jobs']
    names = [job.get('output', job['id']) for job in jobs]
    header = (REPO / 'assets_dev/engine/data_tables/spells.txt').read_text().split('\n')[0].split('\t')
    if header[SOUND_COLUMN].strip() != 'Spell Sound ID':
        sys.exit(f'spells.txt column {SOUND_COLUMN} is {header[SOUND_COLUMN]!r}, not the Spell Sound ID')
    for name in names:
        source = HERE / 'out' / name / f'{name}.wav'
        if name == 'summon_empower_cast':
            # The unused rising Ward take replaces Empower's repeated low thumps.
            source = HERE / 'out/summon_ward_cast/v2.wav'
        if not source.exists():
            sys.exit(f'missing processed pick {source}')
        clashes = [path for path in AUDIO.rglob(f'{name}.wav') if path.parent != TARGET]
        if clashes:
            sys.exit(f'{name}.wav is already shipped at {clashes[0]}')
        write_atomic(TARGET / f'{name}.wav', source.read_bytes(), args.check)
    write_atomic(TABLE, sounds_table(names), args.check)
    write_atomic(SPELLS, spells_table(names), args.check)


if __name__ == '__main__':
    main()
