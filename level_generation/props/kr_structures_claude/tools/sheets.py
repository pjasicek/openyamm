#!/usr/bin/env python3
"""K8 review sheets: paint-over (left) against the game capture from the same camera (right), by
hesper_hive/tools/look_metrics.py, one sheet per landmark in output/hesper_hive/review/calibration/k8-<name>.jpg.

    tools/sheets.py [--prefix=k8r4] <capture round, e.g. k3> [name ...]
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
LOOK = REPO / 'level_generation/projects/hesper_hive/tools/look_metrics.py'
OUT = REPO / 'output/hesper_hive/review/calibration'

# Sheet name -> (label, [(paint-over name, capture shot name), ...]).
SHEETS = {
    'hall-of-sins': ('Hall of Sins', [('l07_hall_of_sins', 'l07_hall_of_sins')]),
    'ashgate': ('Ashgate', [('l03_ashgate_square', 'l03_ashgate_square'), ('ashgate_gate', 'ashgate_gate'),
                            ('kennel_hive', 'kennel_hive'), ('crucible_mouth', 'crucible_mouth')]),
    'derelict': ('Derelict on the Rift', [('derelict_close', 'derelict_close')]),
    'gap-fort': ('Brimstone Gap fort', [('l10_gap_fort', 'l10_gap_fort')]),
    'gate-mesa': ('Gate Mesa ring platform', [('gate_mesa_ring', 'gate_mesa_ring')]),
    'ossuary-skull': ('Ossuary skull (D07)', [('ossuary_skull', 'ossuary_skull')]),
    'gullet': ('The Gullet (D06)', [('gullet_throat', 'gullet_throat')]),
    'spawning-pits': ('Spawning Pits (D04)', [('l09_clutch_fields', 'l09_clutch_fields'),
                                              ('spawning_mound', 'spawning_mound')]),
}


def main():
    args = sys.argv[1:]
    prefix = 'k8'
    if args and args[0].startswith('--prefix='):
        prefix = args.pop(0).split('=', 1)[1]
    rnd = args[0]
    names = args[1:] or list(SHEETS)
    shots = REPO / 'output/hesper_hive/K8/kshots' / rnd
    OUT.mkdir(parents=True, exist_ok=True)
    for name in names:
        label, pairs = SHEETS[name]
        args = []
        for paint, shot in pairs:
            painting = HERE / 'concept' / paint / f'{paint}_paint.png'
            capture = next(shots.glob(f'*-{shot}.png'), None)
            if painting.exists() and capture:
                args += ['--pair', f'{label}: {paint}', str(painting), str(capture)]
        if args:
            subprocess.run([sys.executable, str(LOOK), '--kind', 'outdoor', '--sheet', str(OUT / f'{prefix}-{name}.jpg')]
                           + args, check=False, stdout=subprocess.DEVNULL)  # exit 1 = a metric misses
            print(OUT / f'{prefix}-{name}.jpg')


if __name__ == '__main__':
    main()
