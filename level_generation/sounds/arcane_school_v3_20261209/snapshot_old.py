#!/usr/bin/env python3
"""Keep the v2 files of the six redone sounds as the game played them (assets_dev/engine/audio, byte for byte) in
old_installed/, for the comparison on the review page. Run once, before install.py; it never overwrites a kept copy.

    python3 -I level_generation/sounds/arcane_school_v3_20261209/snapshot_old.py
"""
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
AUDIO = REPO / 'assets_dev/engine/audio'
NAMES = ['arcane_arrow_cast', 'arcane_arrow_impact', 'arcane_missiles_charge', 'arcane_missile_launch',
         'arcane_missile_impact', 'arcane_power_draw', 'time_stop_cast']


def main():
    target = HERE / 'old_installed'
    target.mkdir(exist_ok=True)
    for name in NAMES:
        kept = target / f'{name}.wav'
        if kept.exists():
            print('kept already', kept.name)
            continue
        shutil.copyfile(AUDIO / f'{name}.wav', kept)
        print('kept', kept.name)


if __name__ == '__main__':
    main()
