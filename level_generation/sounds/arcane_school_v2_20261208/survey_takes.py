#!/usr/bin/env python3
"""Measure every processed take (out/<job>/vN.wav) with the listen proxy, to choose each layer's take by its role
(review/takes.txt). The picks the mix uses are picks.yml's `choice` (written by hand, with a `listening:` reason),
else the tool's automatic pick.

    python3 -I level_generation/sounds/arcane_school_v2_20261208/survey_takes.py [jobs...]
"""
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audiolib as al  # noqa: E402


def main():
    picks = yaml.safe_load((HERE / 'picks.yml').read_text())
    wanted = sys.argv[1:]
    lines = []
    for job, entry in picks.items():
        if wanted and job not in wanted:
            continue
        lines.append(f"{job}  (auto {entry.get('auto')}, picked {entry.get('picked')})")
        for variant in entry['variants']:
            m = al.measure(al.read(HERE / 'out' / job / variant['file']))
            b = m['bands']
            lines.append(f"  {variant['file']} {m['seconds']:5.2f}s {m['channels']}ch punch {m['punch_db']:5.1f} "
                         f"crest {m['crest_db']:4.1f} <60 {m['sub_share']:.2f} <200 {m['low_share']:.2f} "
                         f"lm {b['lowmid']:.2f} mid {b['mid']:.2f} pr {b['presence']:.2f} "
                         f"hi {b['high'] + b['air']:.3f} cen {m['centroid_hz']:5d} ton {m['tonality']:.2f} "
                         f"tail {m['tail_s']:4.2f} w {m['width']:.2f} hit {m['hit_s']:.2f} "
                         f"hits {variant.get('hits', '-')} clip {variant.get('raw_clipped', 0)}")
    out = HERE / 'review'
    out.mkdir(exist_ok=True)
    (out / 'takes.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
