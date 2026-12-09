#!/usr/bin/env python3
"""Measure every processed take (out/<job>/vN.wav) and the v2 sounds as installed (old_installed/) with the listen
proxy (listen.py), to choose each layer's take by its role: review/takes.txt.

    python3 -I level_generation/sounds/arcane_school_v3_20261209/survey_takes.py [jobs...]
"""
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audiolib as al  # noqa: E402
import listen  # noqa: E402


def main():
    picks = yaml.safe_load((HERE / 'picks.yml').read_text())
    wanted = sys.argv[1:]
    lines = ['# v2 as installed (old_installed/)']
    for path in sorted((HERE / 'old_installed').glob('*.wav')):
        lines.append(listen.line(path.stem, listen.describe(al.read(path))))
    lines.append('')
    for job, entry in picks.items():
        if wanted and job not in wanted:
            continue
        lines.append(f"{job}  (auto {entry.get('auto')}, picked {entry.get('picked')}, choice {entry.get('choice')})")
        for variant in entry['variants']:
            m = listen.describe(al.read(HERE / 'out' / job / variant['file']))
            lines.append(listen.line('  ' + variant['file'], m))
    out = HERE / 'review'
    out.mkdir(exist_ok=True)
    (out / 'takes.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
