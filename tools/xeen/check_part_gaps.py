#!/usr/bin/env python3
"""Parts of one building that leave a slit between them, or a part open at its top (F99, 2026-12-17).

The player's pins of 2026-12-17 (X1 p057-p059 the witch tower's drums and door housing, X3/X4 the temple and chapel
bell towers, D1 the forge) found buildings whose parts stood a few units apart: from the street a dark slit runs up
between two walls that read as one house, and the witch tower's drums were open at their tops where the next drum
did not cover them. Over every L4 sketch (devdocs/xeen/briefs/*/L4/sketch.yml), errors:

  parts.gap       two box or round parts of one building, on the same footing (`bottom`), overlapping more than 32
                  along one axis and standing GAP_LEAST to GAP_MOST apart along the other: a slit between walls.
                  Joined parts touch or overlap; parts meant to stand apart stand more than GAP_MOST apart
  parts.open_top  a closed part (walls, no `posts`) with `roof: none`, not a ruin, with no part of the building
                  standing on its top (the studio closes the top round a narrower part on it, closeSteppedTops) and
                  none round its top (a jetty's upper storey): the party sees into it from above

Not judged: a slit a third part fills (a pier's cutwater between it and its nose), a part on posts (an open shed, a porch, a lean-to on posts: its side is open anyway), and the pairs in
tools/xeen/check_part_gaps_kept.yml (map, building glob, the two part ids, reason). Exit 1 on an error.

Usage: tools/xeen/check_part_gaps.py [map key ...]      (x1, d4, xd27: default every L4 sketch)
"""

from __future__ import annotations

import fnmatch
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BRIEFS = ROOT / 'devdocs' / 'xeen' / 'briefs'
KEPT = Path(__file__).resolve().parent / 'check_part_gaps_kept.yml'

GAP_LEAST = 1.0      # closer than this the walls touch (the studio rounds to whole units)
GAP_MOST = 96.0      # farther apart than this the parts read as two things with a lane between
OVERLAP = 32.0       # the parts face each other along at least this much
COVER_SLACK = 8.0    # a part on another's top covers it to within this


def buildings(node, found):
    if isinstance(node, dict):
        if isinstance(node.get('parts'), list):
            found.append(node)
        for value in node.values():
            buildings(value, found)
    elif isinstance(node, list):
        for value in node:
            buildings(value, found)
    return found


def extent(part):
    """(x0, y0, x1, y1) of a box or round part in its building's frame, or None."""
    at = part.get('at')
    if not isinstance(at, list) or len(at) < 2:
        return None
    if 'size' in part:
        return at[0], at[1], at[0] + part['size'][0], at[1] + part['size'][1]
    if 'radius' in part:
        r = part['radius']
        return at[0] - r, at[1] - r, at[0] + r, at[1] + r
    return None


def kept_entries():
    if KEPT.exists():
        return yaml.safe_load(KEPT.read_text()) or []
    return []


def is_kept(kept, key, name, a, b, rule):
    for entry in kept:
        if entry.get('map') != key or entry.get('rule', 'parts.gap') != rule:
            continue
        if not fnmatch.fnmatch(name, entry.get('building', '*')):
            continue
        if {a, b} == set(entry.get('parts') or []) or (rule == 'parts.open_top' and a in (entry.get('parts') or [])):
            return entry.get('reason', '')
    return None


def check_sketch(key, sketch, kept):
    errors, notes = [], []
    for building in buildings(sketch, []):
        name = str(building.get('id') or building.get('building') or '?')
        if building.get('index') is not None:
            name = '%s#%s' % (name, building['index'])
        ruined = bool(building.get('ruin'))
        parts = [p for p in building['parts'] if isinstance(p, dict)]
        boxes = [(p, extent(p)) for p in parts]
        boxes = [(p, e) for p, e in boxes if e is not None]
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                (pa, a), (pb, b) = boxes[i], boxes[j]
                if float(pa.get('bottom') or 0) != float(pb.get('bottom') or 0):
                    continue
                if pa.get('posts') or pb.get('posts'):
                    continue
                over_x = min(a[2], b[2]) - max(a[0], b[0])
                over_y = min(a[3], b[3]) - max(a[1], b[1])
                gap_x = max(b[0] - a[2], a[0] - b[2])
                gap_y = max(b[1] - a[3], a[1] - b[3])
                gap = gap_x if over_y > OVERLAP else gap_y if over_x > OVERLAP else None
                if gap is None or not GAP_LEAST <= gap <= GAP_MOST:
                    continue
                # the slit between them, filled by a third part (a pier's cutwater between it and its nose)
                if over_y > OVERLAP and gap == gap_x:
                    slit = (min(a[2], b[2]), max(a[1], b[1]), max(a[0], b[0]), min(a[3], b[3]))
                else:
                    slit = (max(a[0], b[0]), min(a[3], b[3]), min(a[2], b[2]), max(a[1], b[1]))
                if any(c[0] <= slit[0] + 1 and c[2] >= slit[2] - 1 and c[1] < slit[3] and slit[1] < c[3]
                       and c[1] <= slit[1] + 1 and c[3] >= slit[3] - 1 for pc, c in boxes if pc is not pa and pc is not pb):
                    continue
                ida, idb = str(pa.get('id')), str(pb.get('id'))
                reason = is_kept(kept, key, name, ida, idb, 'parts.gap')
                if reason is not None:
                    notes.append('kept parts.gap %s %s: %s and %s %g apart (%s)' % (key, name, ida, idb, gap, reason))
                    continue
                errors.append('ERROR parts.gap %s %s: parts %s and %s stand %g apart, facing each other: a slit '
                              'between their walls; join them (touch or overlap) or set them more than %g apart'
                              % (key, name, ida, idb, gap, GAP_MOST))
        for part, box in boxes:
            if part.get('roof') != 'none' or part.get('posts') or ruined or part.get('ruin'):
                continue
            top = float(part.get('bottom') or 0) + float(part.get('wall_height') or 256)
            covered = False
            for other, ob in boxes:
                if other is part:
                    continue
                o_bottom = float(other.get('bottom') or 0)
                o_top = o_bottom + float(other.get('wall_height') or 256)
                overlaps = ob[0] < box[2] and box[0] < ob[2] and ob[1] < box[3] and box[1] < ob[3]
                covers = ob[0] <= box[0] + COVER_SLACK and ob[1] <= box[1] + COVER_SLACK \
                    and ob[2] >= box[2] - COVER_SLACK and ob[3] >= box[3] - COVER_SLACK
                # a part standing on its top: the studio closes the top round it (closeSteppedTops, F99)
                if overlaps and abs(o_bottom - top) <= 1.0:
                    covered = True
                # a wider part round its top (a jetty's upper storey over the ground floor's walls)
                elif covers and o_bottom - COVER_SLACK <= top <= o_top + COVER_SLACK \
                        and (other.get('roof') != 'none' or o_top > top + COVER_SLACK):
                    covered = True
                if covered:
                    break
            if covered:
                continue
            pid = str(part.get('id'))
            reason = is_kept(kept, key, name, pid, pid, 'parts.open_top')
            if reason is not None:
                notes.append('kept parts.open_top %s %s: %s (%s)' % (key, name, pid, reason))
                continue
            errors.append('ERROR parts.open_top %s %s: part %s has `roof: none` and nothing standing on its top: '
                          'the party sees into it from above; give it a roof (flat at least) or stand the next part '
                          'on it' % (key, name, pid))
    return errors, notes


def main(argv):
    keys = argv or sorted(p.name for p in BRIEFS.iterdir() if (p / 'L4' / 'sketch.yml').exists())
    kept = kept_entries()
    errors, notes = [], []
    for key in keys:
        path = BRIEFS / key / 'L4' / 'sketch.yml'
        if not path.exists():
            continue
        sketch = yaml.load(path.read_text(), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader)) or {}
        e, n = check_sketch(key, sketch, kept)
        errors += e
        notes += n
    for line in notes:
        print(line)
    for line in errors:
        print(line)
    print('check_part_gaps: %d error(s) over %d sketch(es)' % (len(errors), len(keys)))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
