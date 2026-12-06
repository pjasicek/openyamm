#!/usr/bin/env python3
"""Install the Lizardfolk voices into the engine package.

    python3 level_generation/sounds/lizardfolk_voices_20261206/install.py [--check]

A voice is installed when its design has a saved voice (picks.yml `voice_id`) and every one of its lines is processed
(out/lz_<voice>_<slot>/<pick>). For each such voice:

- every line becomes assets_dev/engine/audio/voices/lizardfolk/v<voice>_<slot>.wav, IMA ADPCM at 22 050 Hz mono (the
  format of the MM6-MM8 and MM9 voices; the picks in out/ stay 16-bit PCM 48 kHz);
- engine/data_tables/sounds.txt gets its rows, sound 9400 + 100 (set - 97) + (slot - 5000), in one block after the
  last row below 9400 (the block is rewritten on every run);
- engine/data_tables/character_voices.txt gets the set's column (97-100): the slot rows its sound ids, the Man/Woman
  rows its sex, the Notes row its name; columns up to the highest installed set are kept, an uninstalled one in between
  all silent;
- engine/data_tables/character_data.txt gives the set's portrait (rows 79-82) the set as its default voice.

Files are written as a temporary file and renamed (assets_dev files may share their inode with hard-link play roots).
"""
import argparse
import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import script  # noqa: E402

TABLES = REPO / 'assets_dev/engine/data_tables'
AUDIO = REPO / 'assets_dev/engine/audio/voices/lizardfolk'
BLOCK_COMMENT = '/Lizardfolk voices (level_generation/sounds/lizardfolk_voices_20261206/install.py)'
FIRST_SET = 97
ID_BASE = 9400


def write(path, text, check, newline='\n'):
    if path.exists() and path.read_bytes() == text.encode():
        return False
    if not check:
        temp = path.with_name(path.name + '.tmp')
        with open(temp, 'w', newline='') as handle:
            handle.write(text)
        temp.replace(path)
    print(('would write ' if check else 'wrote ') + str(path.relative_to(REPO)))
    return True


def installable(picks):
    voices = []
    for voice in script.VOICES:
        if not (picks.get(f"vd_{voice['key']}") or {}).get('voice_id'):
            continue
        files = {}
        for slot in script.LINES:
            job = f"lz_{voice['key']}_{slot}"
            pick = (picks.get(job) or {}).get('choice') or (picks.get(job) or {}).get('picked')
            path = HERE / 'out' / job / pick if pick else None
            if path is None or not path.exists():
                print(f"{voice['key']}: {job} is not processed; the voice is not installed")
                files = None
                break
            files[slot] = path
        if files:
            voices.append((voice, files))
    return voices


def install_audio(voices, check):
    AUDIO.mkdir(parents=True, exist_ok=True)
    for voice, files in voices:
        for slot, source in sorted(files.items()):
            target = AUDIO / f"v{voice['key']}_{slot}.wav"
            if target.exists() and target.stat().st_mtime >= source.stat().st_mtime:
                continue
            if check:
                print(f'would convert {target.relative_to(REPO)}')
                continue
            temp = target.with_name(target.stem + '.tmp.wav')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(source), '-ac', '1', '-ar', '22050',
                            '-acodec', 'adpcm_ima_wav', str(temp)], check=True)
            temp.chmod(0o644)
            temp.replace(target)


def update_sounds(voices, check):
    path = TABLES / 'sounds.txt'
    lines = path.read_text(newline='').split('\n')
    kept = []
    for line in lines:
        cells = line.split('\t')
        if line == BLOCK_COMMENT:
            continue
        if len(cells) > 1 and cells[1].isdigit() and ID_BASE <= int(cells[1]) < ID_BASE + 400:
            continue
        kept.append(line)
    insert_at = 0
    for index, line in enumerate(kept):
        cells = line.split('\t')
        if not line.startswith('/') and len(cells) > 1 and cells[1].isdigit() and int(cells[1]) < ID_BASE:
            insert_at = index + 1
    block = [BLOCK_COMMENT] if voices else []
    for voice, files in voices:
        for slot in sorted(files):
            block.append(f"voices/lizardfolk/v{voice['key']}_{slot}\t{script.sound_id(voice, slot)}\tswap\t0\t")
    write(path, '\n'.join(kept[:insert_at] + block + kept[insert_at:]), check)


def update_voices(voices, check):
    path = TABLES / 'character_voices.txt'
    rows = [line.split('\t') for line in path.read_text(newline='').split('\r\n')]
    trailing = rows[-1] == ['']
    if trailing:
        rows = rows[:-1]
    old_sets = [int(cell) for cell in rows[0][1:] if cell.isdigit()]
    base_width = 1 + len([s for s in old_sets if s < FIRST_SET])
    installed = {voice['set']: (voice, files) for voice, files in voices}
    last = max(installed) if installed else FIRST_SET - 1
    sets = list(range(FIRST_SET, last + 1))

    for row in rows:
        row[:] = row[:base_width]
        name = row[0]
        for set_id in sets:
            voice, files = installed.get(set_id, (None, None))
            if row is rows[0]:
                cell = str(set_id)
            elif len(row) > 1 and row[1].isdigit() and 5000 <= int(row[1]) < 5100:
                slot = int(row[1])
                cell = str(script.sound_id(voice, slot)) if files and slot in files else '0'
            elif name in ('Man', 'Woman'):
                wanted = 'male' if name == 'Man' else 'female'
                cell = 'x' if voice and voice['sex'] == wanted else '-'
            elif name in ('Dragon', 'Undead Man', 'Undead Woman', 'Undead Dragon'):
                cell = '-'
            elif name == 'Notes':
                cell = voice['name'].lower() if voice else 'lizardfolk (not installed)'
            elif name in ('Name', 'World', ''):
                cell = ''
            else:
                cell = '0'
            row.append(cell)
    if any(len(row) != base_width + len(sets) for row in rows):
        raise SystemExit('character_voices.txt: uneven rows')
    text = '\r\n'.join('\t'.join(row) for row in rows) + ('\r\n' if trailing else '')
    write(path, text, check)


def update_portraits(voices, check):
    path = TABLES / 'character_data.txt'
    lines = path.read_text(newline='').split('\n')
    by_portrait = {voice['portrait']: voice['set'] for voice, _ in voices}
    for index, line in enumerate(lines):
        cells = line.split('\t')
        if cells[0].isdigit() and int(cells[0]) in by_portrait:
            cells[3] = str(by_portrait[int(cells[0])])
            lines[index] = '\t'.join(cells)
    write(path, '\n'.join(lines), check)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    picks = yaml.safe_load((HERE / 'picks.yml').read_text()) or {}
    voices = installable(picks)
    print('installable: ' + (', '.join(voice['key'] for voice, _ in voices) or 'none'))
    install_audio(voices, args.check)
    update_sounds(voices, args.check)
    update_voices(voices, args.check)
    update_portraits(voices, args.check)


if __name__ == '__main__':
    main()
