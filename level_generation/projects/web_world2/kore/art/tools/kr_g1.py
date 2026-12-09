#!/usr/bin/env python3
"""Lane T's gate sheet of one map's intended views (PLAN.md rule 13, K-34; T.md section 5, the G1 to G5 sheets).

    kr_g1.py <map key> <captures folder> --label r3 [--before r2 <earlier captures folder>] [--no-paintover]

For every shot of `views/tours/<key>.tour.yml` it finds the capture `NN-<view id>.png` in the captures folder, the
painting `views/raw/<view id>.png`, lane T's accepted paint-over (`art/look/paintovers/<view id>_paint.png`, or the
short form `<map>_<vN>_paint.png`) and, with --before, the same camera's capture of an earlier round; then
look_metrics.sheet() writes `output/kore/review/T/g1_<key>_<label>.jpg` and the numbers go to stdout, one line a view
with its verdict against the place's ranges and its own painting.
"""
import argparse
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
KORE = HERE.parents[1]
REPO = KORE.parents[3]
sys.path.insert(0, str(HERE))
import look_metrics  # noqa: E402


def capture_of(folder, view):
    return next(iter(sorted(Path(folder).glob(f'*{view}.png'))), None)


def paintover_of(view):
    short = '_'.join(view.split('_')[:2])
    for name in (f'{view}_paint.png', f'{short}_paint.png'):
        path = KORE / 'art/look/paintovers' / name
        if path.is_file():
            return path
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('key')
    ap.add_argument('captures', type=Path)
    ap.add_argument('--label', required=True)
    ap.add_argument('--before', nargs=2, metavar=('NAME', 'FOLDER'))
    ap.add_argument('--no-paintover', action='store_true')
    args = ap.parse_args()
    tour = KORE / 'views/tours' / f'{args.key}.tour.yml'
    shots = yaml.safe_load(tour.read_text())['shots']
    rows, paintovers, befores, missing = [], {}, {}, []
    ranges = look_metrics.load_ranges()
    for shot in shots:
        view = shot['name']
        capture = capture_of(args.captures, view)
        painting = KORE / 'views/raw' / f'{view}.png'
        if capture is None:
            missing.append(view)
            continue
        rows.append((view, painting, capture))
        paint = None if args.no_paintover else paintover_of(view)
        if paint:
            paintovers[view] = paint
        elif args.before:
            earlier = capture_of(args.before[1], view)
            if earlier:
                befores[view] = (args.before[0], earlier)
        m = look_metrics.measure(capture)
        misses = look_metrics.judge(m, look_metrics.place_of_view(view), look_metrics.measure(painting), ranges)
        print(f"{view}: {look_metrics.line(m)} -> {'pass' if not misses else 'misses: ' + '; '.join(misses)}")
    if not rows:
        print(f'{args.key}: no capture of any intended view in {args.captures}')
        return 1
    out = REPO / 'output/kore/review/T' / f'g1_{args.key}_{args.label}.jpg'
    look_metrics.sheet(rows, out, paintovers, befores)
    print(f'{out} ({len(rows)} views{", missing " + ", ".join(missing) if missing else ""})')
    return 0


if __name__ == '__main__':
    sys.exit(main())
