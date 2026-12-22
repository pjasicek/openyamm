"""Which armours let a thin strip of the outfit show at their edge, and would another shift hide it?

usage: python armour_fit.py <doll type> <row[:layer dir],...> [item,...]
A strip is a run of body pixels at most RUN wide between the armour and the background in one row of the picture.
Prints per armour the strip pixels at the present shift (item_visuals.txt) and at the best shift within REACH of it.
"""
import sys

import numpy as np

import armour_sheet as sheet
import poses

rp, TABLES = sheet.rp, sheet.TABLES
RUN, REACH, SIZE = 18, 3, (350, 756)
ROWS = slice(180, 440)  # shoulder to hip


def strips(body, armour):
    """Body pixels of short runs that touch the armour on one side and the background on the other."""
    left, count = body & ~armour, 0
    for y in range(ROWS.start, ROWS.stop):
        line = np.flatnonzero(np.diff(np.concatenate([[0], left[y].view(np.int8), [0]])))
        for a, b in zip(line[::2], line[1::2]):
            if b - a <= RUN and a > 0 and b < SIZE[0] and armour[y, a - 1] != armour[y, b]:
                count += int(b - a)
    return count


def moved(mask, point):
    out = np.zeros(SIZE[::-1], bool)
    x, y = 2 * point[0], 2 * point[1]
    part = mask[max(0, -y):SIZE[1] - y, max(0, -x):SIZE[0] - x]
    out[max(0, y):max(0, y) + part.shape[0], max(0, x):max(0, x) + part.shape[1]] = part
    return out


def main():
    kind, dolls = int(sys.argv[1]), [v.partition(':') for v in sys.argv[2].split(',')]
    only = {int(v) for v in sys.argv[3].split(',')} if len(sys.argv) > 3 else None
    icons = rp.AssetIndex(rp.declared_icon_roots())
    points = rp.read_complex_picture_offsets(TABLES / 'complex_item_pictures.txt')
    shifts = rp.read_portrait_picture_adjustments(TABLES / 'complex_item_picture_offsets.txt')
    bodies = {}
    for row, _, folder in dolls:
        names, at = poses.assets(int(row)), poses.geometry(int(row))
        image = poses.placed(poses.layer(names, 'bod', folder or poses.ICONS), at['bod'], SIZE)
        bodies[int(row)] = np.asarray(image)[..., 3] > 128
    print('item', 'name', 'shift', 'strips per doll', '-> best shift', 'strips', sep='\t')
    for i, item in sheet.armours().items():
        if only and i not in only or i not in points or kind >= len(points[i]):
            continue
        name, path, suffix = rp.resolve_item_asset(item, kind, True, 'runtime', icons)
        if path is None or suffix == '':
            continue
        mask = np.asarray(rp.load_layer(path, color_key=True, tier=icons.tier(path)))[..., 3] > 128
        base, now = points[i][kind], sheet.placement(i, kind)

        def total(shift):
            return [strips(body, moved(mask, [base[k] + shifts.get((row - 1, i), (0, 0))[k] + shift[k]
                                              for k in (0, 1)])) for row, body in bodies.items()]
        present = total(now)
        tries = {(now[0] + dx, now[1] + dy): None for dx in range(-REACH, REACH + 1) for dy in range(-REACH, REACH + 1)}
        tries = {s: total(s) for s in tries} if sum(present) > 40 * len(bodies) else {now: present}
        best = min(tries, key=lambda s: (sum(tries[s]) + 20 * (abs(s[0] - now[0]) + abs(s[1] - now[1]))))
        print(i, item.name, now, present, '->', best, tries[best], sep='\t', flush=True)


if __name__ == '__main__':
    main()
