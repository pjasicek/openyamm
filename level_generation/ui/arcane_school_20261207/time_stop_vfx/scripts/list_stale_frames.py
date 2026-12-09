#!/usr/bin/env python3
"""Lists, or with --delete removes, the creation_/shatter_ frame PNGs in captures/<name>/ that the current offsets of
extract_frames.py no longer write (left over from earlier offset lists).

python3 -I list_stale_frames.py [--delete] [outdoor] [indoor]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extract_frames  # noqa: E402


def current_names():
    names = {f'creation_{round(t * 1000):04d}.png' for t in extract_frames.CREATION}
    names |= {f'shatter_{"m" if t < 0 else "p"}{abs(round(t * 1000)):04d}.png' for t in extract_frames.SHATTER}
    return names


def main(arguments):
    delete = '--delete' in arguments
    folders = [name for name in arguments if name != '--delete'] or ['outdoor', 'indoor']
    keep = current_names()
    for name in folders:
        for path in sorted((extract_frames.CAPTURES / name).glob('*.png')):
            if path.name.startswith(('creation_', 'shatter_')) and not path.name.endswith('_sheet.png') \
                    and path.name not in keep:
                print(path)
                if delete:
                    path.unlink()


if __name__ == '__main__':
    main(sys.argv[1:])
