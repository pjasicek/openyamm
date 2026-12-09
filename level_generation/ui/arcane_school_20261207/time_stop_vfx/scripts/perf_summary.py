#!/usr/bin/env python3
"""Summarises a run_perf.sh run: the per-second [FramePerf] lines of the isolated run's game.log, split into the
seconds before the cast (after the HUD went off) and the seconds of the stop (the cast's second up to 11 s later,
which holds the creation, the held stop and the shatter), and every frame hitch with what loaded around it.

  perf_summary.py <isolated run folder> [...]
"""
import re
import statistics
import sys
from pathlib import Path

FIELDS = ('avg_loop_us', 'avg_render_callback_us', 'cpu_p50_us', 'gpu_p50_us', 'gpu_p95_us')
STOP_SECONDS = 11


def summarise(folder):
    lines = (Path(folder) / 'game.log').read_text(errors='replace').splitlines()
    before, during = [], []
    phase = 'warmup'
    stop_left = 0
    for line in lines:
        if 'Menu tour: 4 wait' in line:
            phase = 'before'
        elif 'Menu tour:' in line and 'projectile cast 143' in line:
            phase = 'during'
            stop_left = STOP_SECONDS
        elif line.startswith('[FramePerf]'):
            values = dict(re.findall(r'(\w+)=([\d.]+)', line))
            row = {key: float(values.get(key, 'nan')) for key in FIELDS}
            if phase == 'before':
                before.append(row)
            elif phase == 'during' and stop_left > 0:
                during.append(row)
                stop_left -= 1
        elif 'HitchDetail]' in line.split(' ')[0] and line.startswith('[GameFrameHitchDetail]'):
            total = re.search(r'total_us=(\d+)', line).group(1)
            print(f'  hitch ({phase}): frame {int(total) / 1000:.1f} ms')
        elif line.startswith('[UiAssetLoadPerf]') or line.startswith('[AssetLoadWarning]'):
            print(f'  load ({phase}): {line[:140]}')
    print(f'{folder}')
    for label, rows in (('before the cast', before), ('during the stop', during)):
        if not rows:
            print(f'  {label}: no samples')
            continue
        medians = {key: statistics.median(row[key] for row in rows) / 1000 for key in FIELDS}
        text = ', '.join(f'{key} {value:.2f} ms' for key, value in medians.items())
        print(f'  {label} ({len(rows)} s, medians): {text}')


for argument in sys.argv[1:]:
    summarise(argument)
