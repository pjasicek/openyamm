#!/usr/bin/env python3
"""Ceiling clearance of a BLV for a collision height (remake_d, D-243's Ice Troll at height 200).

    ceiling_check.py <stem> <height> [--rows 11692,11072]   (run from the repository root)

Samples every walkable floor face of assets_dev/worlds/xeen/maps/<stem>.blv on a 32-unit grid, measures the first
solid face over the floor (mm9r_common's density.World), and prints the share of floor area under the height, the
lowest clearances by sector, and the clearance over each placed actor of the given rows."""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'level_generation/projects/mm9r_common'))
sys.path.insert(0, str(ROOT))
from dungeon import density                       # noqa: E402
from tools.mm_export.map_export import parse_blv_file        # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stem')
    ap.add_argument('height', type=float)
    ap.add_argument('--rows', default='')
    args = ap.parse_args()
    maps = ROOT / 'assets_dev/worlds/xeen/maps'
    blv = parse_blv_file(maps / f'{args.stem}.blv')['payload']
    scene = yaml.safe_load((maps / f'{args.stem}.scene.yml').read_text())
    world = density.World(blv, scene, set())
    by_sector = defaultdict(list)
    total = low = 0
    for rec in world.floors:
        if not rec['walkable'] or rec['kind'] == 'water':
            continue
        (x0, y0), (x1, y1) = rec['low'], rec['high']
        for x in np.arange(x0 + 16, x1, 32):
            for y in np.arange(y0 + 16, y1, 32):
                if not density._inside(x, y, rec['ring']):
                    continue
                n, p = rec['normal'], rec['point']
                z = p[2] - (n[0] * (x - p[0]) + n[1] * (y - p[1])) / n[2]
                top, _ = world.first_over(x, y, z)
                if top is None:
                    continue
                clear = top - z
                total += 1
                low += clear < args.height
                by_sector[rec['sector']].append(clear)
    print(f'{args.stem}: {total} floor samples, {low} ({100 * low / max(total, 1):.1f} %) under {args.height:.0f}')
    worst = sorted((min(v), s, float(np.median(v))) for s, v in by_sector.items())
    for m, s, med in worst[:8]:
        print(f'  sector {s:4}: lowest {m:6.0f}, median {med:6.0f}')
    rows = {int(r) for r in args.rows.split(',') if r}
    text = (maps / f'{args.stem}.scene.yml').read_text()
    for match in re.finditer(r'monster_info_id: (\d+)\n(?:.*\n)*?\s+position:\n\s+x: (-?\d+)\n\s+y: (-?\d+)\n\s+z: (-?\d+)',
                             text):
        if int(match.group(1)) not in rows:
            continue
        x, y, z = (float(match.group(i)) for i in (2, 3, 4))
        fz, _ = world.floor(x, y, z + 8)
        top, _ = world.first_over(x, y, fz if fz is not None else z)
        print(f'  row {match.group(1)} at ({x:.0f}, {y:.0f}, {z:.0f}): floor {fz}, ceiling clearance '
              f'{None if top is None or fz is None else round(top - fz)}')


if __name__ == '__main__':
    main()
