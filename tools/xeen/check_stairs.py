#!/usr/bin/env python3
"""F83 (2026-11-27, DD-21 p1 "this needs more space", DD-15 p1 "maybe close this"): the room round each indoor flight.

    python3 tools/xeen/check_stairs.py                 # every Xeen indoor project (devdocs/xeen/briefs/*/L4)
    python3 tools/xeen/check_stairs.py --maps dd15,dd21

Reads each L4 `rooms.yml` (the studio's flights: `from`, `to`, `width`, `sides`, `open_below`) and reports:

- `stairs.foot`: the floor in front of a flight's foot (from the foot back along the flight's line to the room's wall
  or a standing platform, at its middle and both edges, the best of the three) is shorter than FOOT (160, more than
  two party widths): the party has to squeeze round a wall to step on (DD-21's landing: 64; DD-15's stairs: 128).
  A foot that stands in a doorway of its wall is fine.
- `stairs.slot`: the gap between a flight's cheek (`sides`) and the wall beside it is wide enough to walk into (at
  least PARTY, 2 x 37) but narrower than SLOT (a party's width and the studio's margin of 128): a long narrow lane
  walled off from the steps. Gaps under PARTY are cracks nobody enters; 0 is flush. Open sides (no cheeks) are not
  slots: the lane beside them is the stair's own side, stepped onto anywhere.
- `stairs.tunnel`: a flight `open_below` with `sides`: the cheeks stand on the floor, so the space under the steps is a
  closed tunnel between them, open only at the head's end, ending nowhere (DD-15's registry stair). Solid steps, or
  open sides, instead.

Exit 1 when a map has more findings than its ceiling in `tools/xeen/check_stairs_counts.yml` (maps not listed: 0;
`--write-counts` writes the current counts: lower the rows as maps are fixed). Gate in tools/xeen/regressions.sh.
"""
import argparse
import glob
import math
import os
import sys

import yaml

REPO = os.path.realpath(os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..'))
PARTY = 74.0          # 2 x the studio's party radius (37)
SLOT = PARTY + 128.0  # and the studio's margin (ChestKinds.h: a party's width and a margin kept clear)
FOOT = 160.0          # in front of a foot: more than two party widths, room to turn onto the first step
HIGH = 160.0          # a platform whose base is at least this over the floor is walked under
SIDE = {'s': 0, 'south': 0, 'e': 1, 'east': 1, 'n': 2, 'north': 2, 'w': 3, 'west': 3}


def edges(outline):
    return [(outline[i], outline[(i + 1) % len(outline)]) for i in range(len(outline))]


def ray_hit(p, d, segs):
    """Distance along unit d from p to the nearest segment."""
    best = math.inf
    for a, b in segs:
        ex, ey = b[0] - a[0], b[1] - a[1]
        den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-9:
            continue
        wx, wy = a[0] - p[0], a[1] - p[1]
        t = (wx * ey - wy * ex) / den
        u = (wx * d[1] - wy * d[0]) / den
        if t > 1e-6 and -1e-6 <= u <= 1 + 1e-6:
            best = min(best, t)
    return best


def wall_index(room, wall):
    o = room['outline']
    if isinstance(wall, int):
        return wall
    if isinstance(wall, str) and wall in SIDE and len(o) == 4:
        # the side names of a rectangle: the edge whose outward normal points that way
        want = {0: (0, -1), 1: (1, 0), 2: (0, 1), 3: (-1, 0)}[SIDE[wall]]
        for i, (a, b) in enumerate(edges(o)):
            dx, dy = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(dx, dy) or 1
            n = (dy / ln, -dx / ln)
            if abs(n[0] - want[0]) < 1e-6 and abs(n[1] - want[1]) < 1e-6:
                return i
        # clockwise outlines: the normal flips
        for i, (a, b) in enumerate(edges(o)):
            dx, dy = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(dx, dy) or 1
            n = (-dy / ln, dx / ln)
            if abs(n[0] - want[0]) < 1e-6 and abs(n[1] - want[1]) < 1e-6:
                return i
    return None


def doorways(rooms, openings, rid):
    """(segment, width) of each wall opening of room rid, as points on its outline."""
    out = []
    for op in openings:
        if op.get('in'):
            continue
        for me, other, key in (('from', 'to', 'from_wall'), ('to', 'from', 'to_wall')):
            if op.get(me) != rid:
                continue
            room = rooms.get(rid)
            if room is None or op.get('width') == 'full':
                continue
            i = wall_index(room, op.get(key)) if key in op else None
            if i is None:
                continue
            a, b = edges(room['outline'])[i]
            along = op.get('along', 0.5)
            if me == 'to':
                # the 'along' is measured on the from room's wall: take the from room's point and project it
                fr = rooms.get(op['from'])
                j = wall_index(fr, op.get('from_wall')) if fr and 'from_wall' in op else None
                if j is None:
                    continue
                fa, fb = edges(fr['outline'])[j]
                c = (fa[0] + (fb[0] - fa[0]) * along, fa[1] + (fb[1] - fa[1]) * along)
            else:
                c = (a[0] + (b[0] - a[0]) * along, a[1] + (b[1] - a[1]) * along)
            out.append((a, b, c, float(op.get('width', 256))))
    return out


def in_doorway(p, d, dist, doors):
    hit = (p[0] + d[0] * dist, p[1] + d[1] * dist)
    for a, b, c, w in doors:
        ex, ey = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(ex, ey) or 1
        off = abs((hit[0] - a[0]) * ey - (hit[1] - a[1]) * ex) / ln
        along = ((hit[0] - c[0]) * ex + (hit[1] - c[1]) * ey) / ln
        if off < 2 and abs(along) <= w / 2 - PARTY / 2:
            return True
    return False


def check_room(key, room, rooms, openings):
    found = []
    outline = room.get('outline')
    flights = room.get('flights') or []
    if not outline or not flights:
        return found
    segs = edges(outline)
    floor = room.get('floor', 0)
    for pl in (room.get('platforms') or []) + (room.get('pillars') or []):
        o = pl.get('outline')
        if o is None and 'at' in pl and 'size' in pl:
            (x, y), (w, h) = pl['at'], pl['size']
            o = [[x - w / 2, y - h / 2], [x + w / 2, y - h / 2], [x + w / 2, y + h / 2], [x - w / 2, y + h / 2]]
        if o and pl.get('base', 0) < HIGH:
            segs = segs + edges(o)
    doors = doorways(rooms, openings, room['id'])
    for n, fl in enumerate(flights):
        f, t = fl['from'], fl['to']
        dx, dy = t[0] - f[0], t[1] - f[1]
        run = math.hypot(dx, dy)
        if run < 1:
            continue
        d = (dx / run, dy / run)
        side = (-d[1], d[0])
        half = float(fl.get('width', 256)) / 2
        sides = fl.get('sides')
        thick = (sides.get('thickness', 16.0) if isinstance(sides, dict) else 16.0) if sides else 0.0
        where = f"{room['id']} flights[{n}] from {f} to {t}"
        # the other flights of the room are obstacles too
        others = []
        for m, g in enumerate(flights):
            if m == n:
                continue
            gd = (g['to'][0] - g['from'][0], g['to'][1] - g['from'][1])
            gl = math.hypot(*gd) or 1
            gs = (-gd[1] / gl, gd[0] / gl)
            gh = float(g.get('width', 256)) / 2
            q = [[g['from'][0] + gs[0] * gh, g['from'][1] + gs[1] * gh], [g['to'][0] + gs[0] * gh, g['to'][1] + gs[1] * gh],
                 [g['to'][0] - gs[0] * gh, g['to'][1] - gs[1] * gh], [g['from'][0] - gs[0] * gh, g['from'][1] - gs[1] * gh]]
            others += edges(q)
        allsegs = segs + others
        # the foot
        back = (-d[0], -d[1])
        best = 0.0
        for s in (0.0, half - PARTY / 2, -(half - PARTY / 2)):
            p = (f[0] + side[0] * s, f[1] + side[1] * s)
            dist = ray_hit(p, back, allsegs)
            if in_doorway(p, back, dist, doors):
                dist = math.inf
            best = max(best, dist)
        if best < FOOT - 0.5:
            found.append({'map': key, 'kind': 'stairs.foot', 'room': room['id'],
                          'text': f"{where}: {best:.0f} of floor in front of the foot (needs {FOOT:.0f})"})
        # the sides
        for s in (1, -1):
            gaps = []
            for frac in (0.15, 0.5, 0.85):
                c = (f[0] + dx * frac, f[1] + dy * frac)
                p = (c[0] + side[0] * s * (half + thick), c[1] + side[1] * s * (half + thick))
                gaps.append(ray_hit(p, (side[0] * s, side[1] * s), allsegs))
            g = min(gaps)
            if thick and PARTY <= g < SLOT - 0.5:
                found.append({'map': key, 'kind': 'stairs.slot', 'room': room['id'],
                              'text': f"{where}: a slot {g:.0f} wide beside its {'left' if s > 0 else 'right'} "
                                      f"{'cheek' if thick else 'side'} (walkable from {PARTY:.0f}, comfortable from {SLOT:.0f})"})
        if fl.get('open_below') and sides:
            found.append({'map': key, 'kind': 'stairs.tunnel', 'room': room['id'],
                          'text': f"{where}: open_below with sides: a closed tunnel {2 * half:.0f} wide under the steps"})
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--maps', default='', help='comma-separated keys (dd15,dd21); default every project')
    ap.add_argument('--counts', default=os.path.join(REPO, 'tools/xeen/check_stairs_counts.yml'),
                    help='the ceiling of findings per map (maps not listed: 0)')
    ap.add_argument('--write-counts', action='store_true', help='write the current counts as the ceilings')
    args = ap.parse_args()
    want = {m.replace('xeen_', '') for m in args.maps.split(',') if m}
    found = []
    for path in sorted(glob.glob(os.path.join(REPO, 'devdocs/xeen/briefs/*/L4/rooms.yml'))):
        key = path.split('/')[-3]
        if want and key not in want:
            continue
        data = yaml.safe_load(open(path)) or {}
        rooms = {r['id']: r for r in data.get('rooms') or [] if 'outline' in r}
        for room in rooms.values():
            found += check_room(key, room, rooms, data.get('openings') or [])
    counts = {}
    for x in found:
        counts[x['map']] = counts.get(x['map'], 0) + 1
    if args.write_counts:
        with open(args.counts, 'w') as out:
            out.write("# check_stairs.py ceilings: findings per map (F83, 2026-11-27). A map may not go above its row;\n"
                      "# lower a row when its map is fixed (--write-counts). Maps not listed: 0.\n")
            yaml.safe_dump({'counts': dict(sorted(counts.items()))}, out, sort_keys=False)
    ceil = (yaml.safe_load(open(args.counts)) or {}).get('counts', {}) if os.path.exists(args.counts) else {}
    bad = 0
    for x in found:
        print(f"xeen_{x['map']} {x['kind']}: {x['text']}")
    for key, n in sorted(counts.items()):
        if n > ceil.get(key, 0):
            print(f"xeen_{key}: {n} findings, above its ceiling {ceil.get(key, 0)}")
            bad += 1
    print(f"{len(found)} findings on {len(counts)} maps, {bad} maps above their ceiling")
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
