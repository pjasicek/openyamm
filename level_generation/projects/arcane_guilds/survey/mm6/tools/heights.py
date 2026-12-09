"""Print the terrain vertex heights (world z) of a rectangle, one row per 512 units, north at the top.

    python3 -I tools/heights.py oute3 x0 y0 x1 y1
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey_lib import MapData, TILE  # noqa: E402


def main():
    stem = sys.argv[1]
    x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
    data = MapData(stem)
    c0, c1 = int(x0 / TILE + 64), int(x1 / TILE + 64)
    r0, r1 = int(64 - y1 / TILE), int(64 - y0 / TILE)
    print('      ' + ''.join(f'{(c - 64) * TILE:>6d}' for c in range(c0, c1 + 1)))
    for row in range(r0, r1 + 1):
        print(f'{(64 - row) * TILE:>6d}' + ''.join(f'{data.heights[row, c]:>6d}' for c in range(c0, c1 + 1)))
    print('tiles (r=road, w=water, .=dirt, g=grass, 3=third set)')
    for row in range(r0, r1):
        line = ''
        for c in range(c0, c1):
            t = int(data.tiles[row, c])
            line += 'r' if 198 <= t <= 233 else 'w' if 126 <= t <= 161 else 'g' if 90 <= t <= 125 else \
                '3' if 162 <= t <= 197 else '.'
        print(f'{(64 - row) * TILE:>6d} ' + line)


if __name__ == '__main__':
    main()
