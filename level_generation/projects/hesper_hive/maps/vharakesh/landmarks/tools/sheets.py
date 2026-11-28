#!/usr/bin/env python3
"""V-L review sheets by hesper_hive/tools/look_metrics.py: per shot, the map-2 painting and the paint-over target
(when made) against the game capture from the same camera.

    tools/sheets.py <group> <round> [--prefix vl] [name ...]
writes output/hesper_hive/review/calibration/<prefix>-<shot>.jpg
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import registry  # noqa: E402

REPO = HERE.parents[5]
LOOK = REPO / 'level_generation/projects/hesper_hive/tools/look_metrics.py'
ART = REPO / 'level_generation/projects/hesper_hive/concept/map2/art'
OUT = REPO / 'output/hesper_hive/review/calibration'


def main():
    args = sys.argv[1:]
    prefix = 'vl'
    if '--prefix' in args:
        i = args.index('--prefix')
        prefix = args[i + 1]
        args = args[:i] + args[i + 2:]
    group, rnd, names = args[0], args[1], set(args[2:])
    shots = REPO / 'output/hesper_hive/VL/shots' / group / rnd
    OUT.mkdir(parents=True, exist_ok=True)
    for s in registry.shots([group]):
        if names and s['name'] not in names:
            continue
        capture = next(shots.glob(f"*{s['name']}*.png"), None)
        if not capture:
            print('no capture', s['name'])
            continue
        pairs = ['--pair', f"{s['name']}: painting", str(ART / s['painting']), str(capture)]
        paint = HERE / 'concept' / s['name'] / f"{s['name']}_paint.png"
        if paint.exists():
            pairs += ['--pair', f"{s['name']}: paint-over target", str(paint), str(capture)]
        sheet = OUT / f"{prefix}-{s['name']}.jpg"
        subprocess.run([sys.executable, str(LOOK), '--kind', 'outdoor', '--sheet', str(sheet)] + pairs, check=False,
                       stdout=subprocess.DEVNULL)
        print(sheet)


if __name__ == '__main__':
    main()
