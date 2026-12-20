#!/usr/bin/env python3
"""Write the island's coarse height grid into sketch.yml (heights.grid.rows).

The grid holds one spot height every 4 cells (32 x 32 values in units of 32 map units), sampled at the node in the
middle of each 4 x 4 block: node [4 * i + 2, 4 * j + 2]. Outside the coast it is 0 (the sea floor at sea level);
inside, the land rises from the beach with the distance to the coast, plus three hills. Height points, terraces
and the road bed in sketch.yml refine it; the build rounds it into smooth ground.

Run it once after changing the coast or the hills, then `oymap fmt` and `oymap validate`:
    python3 make_heights.py sketch.yml
"""
import math
import re
import sys

# The coast, clockwise from the west point, in cells: the same points as the two sea bodies in sketch.yml.
COAST = [(45, 62), (46, 56), (49, 51), (54, 47), (60, 45), (68, 45), (74, 47), (79, 51), (82, 56), (83, 62),
         (82, 67), (79, 72), (74, 76), (68, 79), (61, 79), (55, 77), (50, 73), (47, 68)]

# Hills: (segment start, segment end, radius in cells, height added in map units).
HILLS = [
    ((51, 56), (51, 67), 4.5, 800),   # the west ridge
    ((73, 52), (73, 52), 5.0, 320),   # the knoll under the north-east woods
    ((64, 71), (64, 71), 6.0, 192),   # the shrine hill
]


def inside(x, y):
    hit = False
    count = len(COAST)
    for i in range(count):
        x1, y1 = COAST[i]
        x2, y2 = COAST[(i + 1) % count]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit


def segment_distance(x, y, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    length = dx * dx + dy * dy
    t = 0.0 if length == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / length))
    return math.hypot(x - (ax + t * dx), y - (ay + t * dy))


def coast_distance(x, y):
    count = len(COAST)
    return min(segment_distance(x, y, COAST[i], COAST[(i + 1) % count]) for i in range(count))


def height(x, y):
    if not inside(x, y):
        return 0
    d = coast_distance(x, y)
    h = 48 + 36 * min(d, 10)
    for a, b, radius, rise in HILLS:
        s = segment_distance(x, y, a, b)
        if s < radius:
            h += rise * 0.5 * (1 + math.cos(math.pi * s / radius))
    return h


def main():
    path = sys.argv[1]
    rows = []
    for j in range(32):
        rows.append([int(round(height(4 * i + 2, 4 * j + 2) / 32)) for i in range(32)])
    text = open(path).read()
    line = '    rows: ' + str(rows).replace(' ', '').replace(',', ', ')
    text, count = re.subn(r'^    rows: .*$', line, text, count=1, flags=re.M)
    if count != 1:
        sys.exit('sketch.yml has no heights.grid.rows line')
    open(path, 'w').write(text)


if __name__ == '__main__':
    main()
